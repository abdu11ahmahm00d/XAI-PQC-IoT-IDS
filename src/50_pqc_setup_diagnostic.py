#!/usr/bin/env python3
"""T-058 diagnostic: separate OpenSSL EVP setup from the PQC operation.

The committed native benchmark calls ``EVP_PKEY_CTX_new_from_pkey``, an init
call and (for ML-KEM encapsulation) a length query inside every timed
iteration, symmetric with neither decapsulation nor the classical baseline.
``src/22_native_pqc_benchmark.py`` now caches the encaps length query per key;
this script additionally times the operation on a pre-built context and
reports setup-inclusive and setup-exclusive numbers in the same session, so
the encaps/decaps asymmetry can be attributed.

Extension experiment: plan hash is recorded in
``writing/pqc_setup_diagnostic_plan.json``. The committed native benchmark
CSV, backend comparison and path JSON are never overwritten by this script.
"""
from __future__ import annotations

import ctypes
import hashlib
import importlib.util
import json
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness as H  # noqa: E402

ROOT = H.ROOT
OUT = ROOT / "results" / "pqc_setup_diagnostic.json"
PLAN = ROOT / "writing" / "pqc_setup_diagnostic_plan.json"
ITER_BLOCKS = 20
BLOCK_ITERS = 50
WARMUP = 30


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_pqc_module():
    spec = importlib.util.spec_from_file_location(
        "native_pqc_module", ROOT / "src" / "22_native_pqc_benchmark.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def stats(vals: list[float]) -> dict:
    a = np.asarray(vals, dtype=float)
    return {
        "mean": round(float(a.mean()), 4),
        "median": round(float(np.median(a)), 4),
        "p95": round(float(np.percentile(a, 95)), 4),
        "sd": round(float(a.std(ddof=1)), 4),
    }


def main() -> int:
    spec_text = json.dumps({
        "added_after_frozen_plan": True,
        "reason": "T-058: attribute the native ML-KEM encaps/decaps asymmetry to EVP setup.",
        "methods": ["percall (new ctx + init + op + free)", "prectx (pre-built ctx, op only)"],
        "blocks": ITER_BLOCKS, "block_iters": BLOCK_ITERS, "warmup": WARMUP,
        "interleaving": "percall and prectx alternate each block",
        "committed_outputs_overwritten": False,
    }, indent=2, sort_keys=True)
    if not PLAN.exists():
        PLAN.parent.mkdir(parents=True, exist_ok=True)
        PLAN.write_text(json.dumps({
            **json.loads(spec_text),
            "created_utc": utc_now(),
            "plan_sha256": hashlib.sha256(spec_text.encode("utf-8")).hexdigest(),
        }, indent=2, sort_keys=True), encoding="utf-8")

    mod = load_pqc_module()
    nc = mod.NativeCrypto(mod.find_libcrypto())
    c_size_t = ctypes.c_size_t
    out: dict = {"_meta": {
        "measured_utc": utc_now(),
        "python": platform.python_version(),
        "openssl": nc.lib.OpenSSL_version(0).decode(),
        "blocks": ITER_BLOCKS, "block_iters": BLOCK_ITERS,
        "total_iters": ITER_BLOCKS * BLOCK_ITERS, "warmup": WARMUP,
        "interleaving": "percall and prectx alternate each block",
        "note": "All four timings share one process, one key pair per algorithm and alternating blocks.",
    }}

    for alg in ("ML-KEM-512", "ML-KEM-768", "ML-KEM-1024"):
        pkey = nc.keygen(alg)
        ectx = nc.PKEY_CTX_new_from_pkey(None, pkey, None)
        nc._check(nc.encapsulate_init(ectx, None), "encaps_init")
        ctlen, sslen = c_size_t(), c_size_t()
        nc._check(nc.encapsulate(ectx, None, ctypes.byref(ctlen), None,
                                 ctypes.byref(sslen)), "encaps_len")
        ctlen_v, sslen_v = ctlen.value, sslen.value
        # A real ciphertext for decapsulation.
        ct_buf = (ctypes.c_ubyte * ctlen_v)()
        ss_buf = (ctypes.c_ubyte * sslen_v)()
        nc._check(nc.encapsulate(ectx, ct_buf, ctypes.byref(ctlen),
                                 ss_buf, ctypes.byref(sslen)), "encaps_ct")
        ct = bytes(bytearray(ct_buf[:ctlen.value]))
        dctx = nc.PKEY_CTX_new_from_pkey(None, pkey, None)
        nc._check(nc.decapsulate_init(dctx, None), "decaps_init")

        def encaps_percall():
            return nc.encaps(pkey)

        def encaps_prectx():
            ct_b = (ctypes.c_ubyte * ctlen_v)()
            ss_b = (ctypes.c_ubyte * sslen_v)()
            l1, l2 = c_size_t(ctlen_v), c_size_t(sslen_v)
            nc._check(nc.encapsulate(ectx, ct_b, ctypes.byref(l1),
                                     ss_b, ctypes.byref(l2)), "encaps")

        def encaps_prectx_len():
            l1, l2 = c_size_t(), c_size_t()
            nc._check(nc.encapsulate(ectx, None, ctypes.byref(l1), None,
                                     ctypes.byref(l2)), "encaps_len")
            ct_b = (ctypes.c_ubyte * l1.value)()
            ss_b = (ctypes.c_ubyte * l2.value)()
            nc._check(nc.encapsulate(ectx, ct_b, ctypes.byref(l1),
                                     ss_b, ctypes.byref(l2)), "encaps")

        def decaps_percall():
            return nc.decaps(pkey, ct)

        def decaps_prectx():
            ss_b = (ctypes.c_ubyte * 64)()
            n = c_size_t(len(ct))
            nc._check(nc.decapsulate(dctx, ss_b, ctypes.byref(n),
                                     nc._arr(ct), len(ct)), "decaps")

        fns = {
            "encaps_percall": encaps_percall,
            "encaps_prectx": encaps_prectx,
            "encaps_prectx_len": encaps_prectx_len,
            "decaps_percall": decaps_percall,
            "decaps_prectx": decaps_prectx,
        }
        for fn in fns.values():
            for _ in range(WARMUP):
                fn()
        samples = {k: [] for k in fns}
        for b in range(ITER_BLOCKS):
            order = list(fns) if b % 2 == 0 else list(reversed(list(fns)))
            for k in order:
                fn = fns[k]
                vals = []
                for _ in range(BLOCK_ITERS):
                    a = time.perf_counter_ns()
                    fn()
                    vals.append((time.perf_counter_ns() - a) / 1e6)
                samples[k].extend(vals)
        res = {k: stats(v) for k, v in samples.items()}
        res["encaps_percall_over_decaps_percall"] = round(
            res["encaps_percall"]["median"] / res["decaps_percall"]["median"], 3)
        res["encaps_prectx_over_decaps_prectx"] = round(
            res["encaps_prectx"]["median"] / res["decaps_prectx"]["median"], 3)
        res["encaps_setup_overhead_ms"] = round(
            res["encaps_percall"]["median"] - res["encaps_prectx"]["median"], 4)
        res["encaps_len_query_overhead_ms"] = round(
            res["encaps_prectx_len"]["median"] - res["encaps_prectx"]["median"], 4)
        res["decaps_setup_overhead_ms"] = round(
            res["decaps_percall"]["median"] - res["decaps_prectx"]["median"], 4)
        out[alg] = res
        nc.PKEY_CTX_free(ectx)
        nc.PKEY_CTX_free(dctx)
        nc.free(pkey)
        print(f"{alg}: encaps/decaps percall {res['encaps_percall_over_decaps_percall']:.2f}x, "
              f"prectx {res['encaps_prectx_over_decaps_prectx']:.2f}x; "
              f"encaps setup {res['encaps_setup_overhead_ms']:.4f} ms, "
              f"len query {res['encaps_len_query_overhead_ms']:.4f} ms, "
              f"decaps setup {res['decaps_setup_overhead_ms']:.4f} ms", flush=True)

    for alg in ("ML-DSA-44", "ML-DSA-65", "ML-DSA-87"):
        pkey = nc.keygen(alg)
        msg = b"toniot-pqc-benchmark"
        sig = nc.sign(pkey, msg)
        sctx = nc.MD_CTX_new()
        vctx = nc.MD_CTX_new()
        sig_buf_type = ctypes.c_ubyte * len(sig)
        msg_bytes = nc._arr(msg)
        sig_bytes = nc._arr(sig)

        def sign_percall():
            return nc.sign(pkey, msg)

        def sign_prectx():
            # MD_CTX is reused; EVP_DigestSignInit must still run per digest.
            nc._check(nc.DigestSignInit(sctx, None, None, None, pkey), "sign_init")
            sb = sig_buf_type()
            n = c_size_t(len(sb))
            nc._check(nc.DigestSign(sctx, sb, ctypes.byref(n), msg_bytes, len(msg)), "sign")

        def verify_percall():
            return nc.verify(pkey, msg, sig)

        def verify_prectx():
            nc._check(nc.DigestVerifyInit(vctx, None, None, None, pkey), "verify_init")
            nc._check(nc.DigestVerify(vctx, sig_bytes, len(sig), msg_bytes, len(msg)), "verify")

        fns = {"sign_percall": sign_percall, "sign_prectx": sign_prectx,
               "verify_percall": verify_percall, "verify_prectx": verify_prectx}
        for fn in fns.values():
            for _ in range(WARMUP):
                fn()
        samples = {k: [] for k in fns}
        for b in range(ITER_BLOCKS):
            order = list(fns) if b % 2 == 0 else list(reversed(list(fns)))
            for k in order:
                vals = []
                for _ in range(BLOCK_ITERS):
                    a = time.perf_counter_ns()
                    fns[k]()
                    vals.append((time.perf_counter_ns() - a) / 1e6)
                samples[k].extend(vals)
        res = {k: stats(v) for k, v in samples.items()}
        res["sign_setup_overhead_ms"] = round(
            res["sign_percall"]["median"] - res["sign_prectx"]["median"], 4)
        res["verify_setup_overhead_ms"] = round(
            res["verify_percall"]["median"] - res["verify_prectx"]["median"], 4)
        out[alg] = res
        nc.MD_CTX_free(sctx)
        nc.MD_CTX_free(vctx)
        nc.free(pkey)
        print(f"{alg}: sign setup {res['sign_setup_overhead_ms']:.4f} ms, "
              f"verify setup {res['verify_setup_overhead_ms']:.4f} ms", flush=True)

    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
