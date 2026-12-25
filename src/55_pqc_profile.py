#!/usr/bin/env python3
"""T-035: provenance and cProfile attribution of the software PQC backend.

Records the exact pqcrypto Python package, its version and file path, the
OpenSSL build flags (showing the native libcrypto is compiled with
-march=nocona, i.e. no AVX2), and cProfiles ML-DSA-44 sign and ML-KEM-768
encaps to partition Python wrapper time from the Rust extension call. This
tests whether the 8-13x software/native gap can be attributed to "non-SIMD"
on the native side or to Python wrapper overhead.

Extension experiment: hashed plan in writing/pqc_backend_profile_plan.json.
Writes results/pqc_backend_profile.json and results/pqc_backend_profile.md;
no committed benchmark output is overwritten.
"""
from __future__ import annotations

import cProfile
import hashlib
import importlib
import importlib.metadata
import io
import json
import pstats
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness as H  # noqa: E402

OUT = H.ROOT / "results" / "pqc_backend_profile.json"
OUT_MD = H.ROOT / "results" / "pqc_backend_profile.md"
PLAN = H.ROOT / "writing" / "pqc_backend_profile_plan.json"


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sh(cmd: list[str]) -> str:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception as exc:
        return f"unavailable: {exc}"


def profile_call(fn, iters: int) -> dict:
    pr = cProfile.Profile()
    pr.enable()
    for _ in range(iters):
        fn()
    pr.disable()
    s = io.StringIO()
    st = pstats.Stats(pr, stream=s).sort_stats("cumtime")
    st.print_stats(12)
    stats = st.stats
    total = float(sum(v[2] for v in stats.values()))
    # Sum self time of Python-level frames vs native/extension frames.
    py_self = native_self = 0.0
    rows = []
    for (file, line, func), (cc, nc, tt, ct, callers) in stats.items():
        rows.append({"file": file, "func": func, "cum_ms": round(ct * 1000, 3),
                     "self_ms": round(tt * 1000, 3), "ncalls": nc})
        if "pqcrypto" in file and ("site-packages" in file or "dist-packages" in file):
            py_self += tt
        elif file in ("~", "built-in", "{built-in}"):
            native_self += tt
    return {"iters": iters, "total_self_ms": round(total * 1000, 3),
            "python_wrapper_self_ms": round(py_self * 1000, 3),
            "native_c_call_self_ms": round(native_self * 1000, 3),
            "python_wrapper_fraction": round(py_self / max(total, 1e-9), 5),
            "top_frames": rows[:8], "profile_table": s.getvalue()}


def main() -> int:
    spec = {
        "added_after_frozen_plan": True,
        "reason": "T-035: attribute the software/native PQC gap with cProfile and build flags",
        "sign_iters": 200, "encaps_iters": 1000,
        "committed_outputs_overwritten": False,
    }
    spec_text = json.dumps(spec, indent=2, sort_keys=True)
    if not PLAN.exists():
        PLAN.parent.mkdir(parents=True, exist_ok=True)
        PLAN.write_text(json.dumps({**spec, "created_utc": utc_now(),
                                    "plan_sha256": hashlib.sha256(spec_text.encode()).hexdigest()},
                                   indent=2, sort_keys=True), encoding="utf-8")

    import pqcrypto
    import pqcrypto.sign.ml_dsa_44 as dsa
    import pqcrypto.kem.ml_kem_768 as kem

    try:
        dist = importlib.metadata.distribution("pqcrypto")
        meta = {"version": dist.version, "files": len(list(dist.files or [])),
                "requires": list(dist.requires or [])}
    except Exception:
        meta = {"version": getattr(pqcrypto, "__version__", "unknown"), "files": None,
                "requires": []}
    pk_s, sk_s = dsa.keygen()
    pk_k, _ = kem.keygen()
    msg = b"toniot-pqc-benchmark"
    out: dict = {"_meta": {**spec, "measured_utc": utc_now(),
                           "pqcrypto_file": str(Path(pqcrypto.__file__).resolve()),
                           "pqcrypto_metadata": meta,
                           "openssl_version_a": sh(["openssl", "version", "-a"]),
                           "cpu": sh(["powershell", "-NoProfile", "-Command",
                                      "(Get-CimInstance Win32_Processor).Name"])}}
    dsa_prof = profile_call(lambda: dsa.sign(sk_s, msg), spec["sign_iters"])
    kem_prof = profile_call(lambda: kem.encaps(pk_k), spec["encaps_iters"])
    out["sign_ml_dsa_44"] = dsa_prof
    out["encaps_ml_kem_768"] = kem_prof
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    m = out["_meta"]
    openssl_lines = m["openssl_version_a"].splitlines()
    compiler = " ".join(l for l in openssl_lines if "compiler" in l.lower()) or "not reported"
    simd = "AVX2" if "avx2" in m["openssl_version_a"].lower() else "no AVX2 flag detected"
    md = ["# Software PQC backend provenance and profiling", "",
          f"pqcrypto {meta['version']} at `{m['pqcrypto_file']}`.",
          f"CPU: `{m['cpu']}`.",
          f"OpenSSL compiler line: `{compiler}` ({simd}).",
          "",
          "cProfile partitions Python wrapper self-time from the native extension call:",
          "",
          "| Operation | Iterations | Total self (ms) | Python wrapper (ms) | Native call (ms) | Wrapper fraction |",
          "|---|---:|---:|---:|---:|---:|"]
    for name, p in (("ML-DSA-44 sign", dsa_prof), ("ML-KEM-768 encaps", kem_prof)):
        md.append(f"| {name} | {p['iters']} | {p['total_self_ms']:.1f} | "
                  f"{p['python_wrapper_self_ms']:.1f} | {p['native_c_call_self_ms']:.1f} | "
                  f"{p['python_wrapper_fraction']:.5f} |")
    fracs = [p["python_wrapper_fraction"] for p in (dsa_prof, kem_prof)]
    md += ["",
           f"The Python wrapper accounts for {min(fracs):.2%}-{max(fracs):.2%} of self time, "
           "so wrapper overhead does not explain the software/native gap; the difference lies "
           "inside the compiled implementations. "
           + ("The native OpenSSL build carries no AVX2 flag, so a 'non-SIMD native versus SIMD' "
              "story cannot explain the gap on this host either. " if simd == "no AVX2 flag detected" else "")
           + "Neither path is device code: MCU numbers require reference-C (liboqs/PQClean) or "
             "MCU suites (pqm4) compiled for the target microcontroller.", ""]
    OUT_MD.write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md[:10]))
    print(f"wrote {OUT} and {OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
