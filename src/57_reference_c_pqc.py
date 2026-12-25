#!/usr/bin/env python3
"""T-035: reference-C (PQClean "clean") PQC benchmark on the same host.

The manuscript reports a Python/Rust software backend that is 8-13x slower than
OpenSSL's C provider and cannot say whether the gap is algorithmic, specific to
that wrapper, or SIMD-related. This driver clones PQClean at a recorded commit,
compiles the portable reference C implementations of ML-KEM-768 and ML-DSA-44
with MSVC at /O2 and no SIMD flags, and times keygen/encaps/decaps/sign on the
benchmark host. The C sources are in src/reference_c/.

Extension experiment: hashed plan in writing/reference_c_pqc_plan.json.
Writes results/reference_c_pqc.json and results/reference_c_pqc.md; no committed
benchmark output is overwritten.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PQ_DIR = Path(r"C:\Windows\Temp\opencode\PQClean")
BUILD = Path(r"C:\Windows\Temp\opencode\pqc_ref_build")
SRC = ROOT / "src" / "reference_c"
OUT = ROOT / "results" / "reference_c_pqc.json"
OUT_MD = ROOT / "results" / "reference_c_pqc.md"
PLAN = ROOT / "writing" / "reference_c_pqc_plan.json"
PQCLEAN_REPO = "https://github.com/PQClean/PQClean.git"


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=900)


def ensure_pqclean() -> str:
    if not (PQ_DIR / "crypto_kem" / "ml-kem-768" / "clean").exists():
        PQ_DIR.parent.mkdir(parents=True, exist_ok=True)
        r = run(["git", "clone", "--depth", "1", PQCLEAN_REPO, str(PQ_DIR)])
        if r.returncode != 0:
            raise SystemExit(f"git clone failed: {r.stderr[-800:]}")
    r = run(["git", "rev-parse", "HEAD"], cwd=PQ_DIR)
    if r.returncode != 0:
        raise SystemExit("cannot read PQClean commit")
    return r.stdout.strip()


def find_vcvars() -> str:
    for base in (Path(r"C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools"),
                 Path(r"C:\Program Files\Microsoft Visual Studio\2022\BuildTools"),
                 Path(r"C:\Program Files\Microsoft Visual Studio\2022\Community")):
        p = base / "VC" / "Auxiliary" / "Build" / "vcvars64.bat"
        if p.exists():
            return str(p)
    raise SystemExit("vcvars64.bat not found; install MSVC build tools")


def compile_bench() -> Path:
    BUILD.mkdir(parents=True, exist_ok=True)
    obj_dir = BUILD / "obj"
    obj_dir.mkdir(exist_ok=True)
    exe = BUILD / "pqc_ref_bench.exe"
    kem = PQ_DIR / "crypto_kem" / "ml-kem-768" / "clean"
    dsa = PQ_DIR / "crypto_sign" / "ml-dsa-44" / "clean"
    common = PQ_DIR / "common"
    groups = [("kem", kem), ("dsa", dsa), ("common", common)]
    sources = (
        [str(p) for p in sorted(kem.glob("*.c"))]
        + [str(p) for p in sorted(dsa.glob("*.c"))]
        + [str(common / "fips202.c"), str(SRC / "randombytes_win.c"),
           str(SRC / "pqc_ref_bench.c")]
    )
    includes = " ".join(f'/I"{d}"' for d in (kem, dsa, common))
    # KEM and DSA share file names (ntt.c, poly.c, reduce.c, polyvec.c,
    # symmetric-shake.c), so each object gets a group prefix.
    lines = ["@echo off", f'call "{find_vcvars()}" >nul']
    objs = []
    for src in sources:
        p = Path(src)
        group = next((g for g, d in groups if d in p.parents), "bench")
        obj = obj_dir / f"{group}_{p.stem}.obj"
        objs.append(str(obj))
        lines.append(f'cl /nologo /O2 /W0 /c {includes} /Fo:"{obj}" "{src}"')
        lines.append("if errorlevel 1 exit /b 1")
    lines.append(f'link /nologo /OUT:"{exe}" ' + " ".join(f'"{o}"' for o in objs)
                 + " bcrypt.lib")
    lines.append("exit /b %ERRORLEVEL%")
    bat = BUILD / "build.bat"
    bat.write_text("\r\n".join(lines) + "\r\n", encoding="utf-8")
    r = run(["cmd", "/c", str(bat)], cwd=BUILD)
    if r.returncode != 0 or not exe.exists():
        raise SystemExit(f"compile failed:\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
    return exe


def main() -> int:
    spec = {
        "added_after_frozen_plan": True,
        "reason": "T-035: reference-C PQC build to test whether the software/native gap is "
                  "algorithmic, wrapper-specific or SIMD-related",
        "implementation": "PQClean clean (portable C, no SIMD)",
        "compiler_flags": "/O2 /W0, no /arch:AVX2, MSVC 2022",
        "iterations": {"kem": 1000, "sign": 200},
        "committed_outputs_overwritten": False,
    }
    spec_text = json.dumps(spec, indent=2, sort_keys=True)
    if not PLAN.exists():
        PLAN.parent.mkdir(parents=True, exist_ok=True)
        PLAN.write_text(json.dumps({**spec, "created_utc": utc_now(),
                                    "plan_sha256": hashlib.sha256(spec_text.encode()).hexdigest()},
                                   indent=2, sort_keys=True), encoding="utf-8")

    commit = ensure_pqclean()
    exe = compile_bench()
    r = run([str(exe), "1000"])
    if r.returncode != 0:
        raise SystemExit(f"benchmark failed:\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
    body = r.stdout[r.stdout.index("{"):]
    c_res = json.loads(body)

    software = json.loads((ROOT / "results" / "pqc_benchmark.json").read_text(encoding="utf-8")) \
        if (ROOT / "results" / "pqc_benchmark.json").exists() else {}
    native = json.loads((ROOT / "results" / "native_pqc_benchmark.json").read_text(encoding="utf-8")) \
        if (ROOT / "results" / "native_pqc_benchmark.json").exists() else {}

    out = {
        "_meta": {**spec, "measured_utc": utc_now(), "pqclean_commit": commit,
                  "pqclean_repo": PQCLEAN_REPO,
                  "c_sources_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                       for p in sorted(SRC.glob("*.c"))}},
        "reference_c": c_res,
        "software_backend": software.get("ml_kem_768", software.get("kem", {})),
        "native_openssl": native.get("ml_kem_768", native.get("kem", {})),
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    ops = c_res["operations"]
    md = ["# Reference-C (PQClean clean) PQC benchmark", "",
          f"PQClean commit `{commit}`; compiled with MSVC `/O2` and no SIMD flags; "
          f"1,000 iterations for KEM operations, 200 for signing. "
          f"Shared-secret match: {c_res['shared_secret_match']}; "
          f"signature verifies: {c_res['signature_verify_ok']}.", "",
          "| Operation | Mean (ms) | Median (ms) | p95 (ms) | SD (ms) |", "|---|---:|---:|---:|---:|"]
    for name, v in ops.items():
        md.append(f"| {name} | {v['mean_us'] / 1000:.4f} | {v['median_us'] / 1000:.4f} | "
                  f"{v['p95_us'] / 1000:.4f} | {v['sd_us'] / 1000:.4f} |")
    md.append("")
    OUT_MD.write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))
    print(f"wrote {OUT} and {OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
