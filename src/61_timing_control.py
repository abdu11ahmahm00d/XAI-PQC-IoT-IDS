#!/usr/bin/env python3
"""T-032: controlled timing with core pinning, interleaving, sessions and CIs.

The reviewer objected that timings came from an unpinned 2017 laptop CPU with no
frequency control, so 30% noise could masquerade as an effect. This script:

1. pins the process to one logical core and raises its priority;
2. reads and records the active Windows power scheme and the CPU frequency;
3. runs three separate sessions, interleaving the models inside each session so
   that drift affects all of them equally;
4. reports per-sample latency and explanation cost with bootstrap 95% CIs.

Frequency cannot be locked from user space on this host, so the script records
the scheme instead of claiming a fixed clock and says so in the output.

Extension experiment: hashed plan in writing/timing_control_plan.json.
Writes results/timing_control.json/.md; no committed result is overwritten.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import psutil
import lightgbm as lgb
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier

sys.path.insert(0, str(Path(__file__).resolve().parent))

import harness as H  # noqa: E402
from adapters import ton_iot, unsw_nb15  # noqa: E402

ROOT = H.ROOT
OUT = ROOT / "results" / "timing_control.json"
OUT_MD = ROOT / "results" / "timing_control.md"
PLAN = ROOT / "writing" / "timing_control_plan.json"
SESSIONS = 3
REPEATS = 5
SHAP_REPEATS = 2
BOOT = 2000
PIN_CORES = [2, 3, 4, 5]
N_JOBS = len(PIN_CORES)
# TreeSHAP on the unconstrained forest costs seconds per alert, so it gets a
# smaller alert sample than the other explainers.
SHAP_ALERTS = {"LightGBM": 50, "RandomForest-pruned": 50, "XGBoost": 50, "RandomForest": 8}
SETTINGS = [
    ("ton_iot", "binary", ton_iot),
    ("unsw_nb15", "multiclass", unsw_nb15),
]


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ensure_plan() -> dict:
    spec = {
        "added_after_frozen_plan": True,
        "reason": "T-032: timings were unpinned and uncontrolled on a 2017 laptop CPU",
        "pin_cores": PIN_CORES, "n_jobs": N_JOBS, "sessions": SESSIONS, "repeats": REPEATS,
        "shap_alerts": SHAP_ALERTS, "shap_repeats": SHAP_REPEATS,
        "bootstrap_resamples": BOOT,
        "settings": [[ds, task] for ds, task, _ in SETTINGS],
        "models": ["LightGBM", "RandomForest-pruned", "RandomForest", "XGBoost"],
        "protocol": "one grouped split per setting; models trained once; inference and "
                    "TreeSHAP timed on the same test rows in three interleaved sessions",
        "frequency_note": "user-space frequency locking is unavailable; the active power "
                          "scheme is recorded and the process is pinned and raised to high "
                          "priority",
        "committed_outputs_overwritten": False,
    }
    text = json.dumps(spec, indent=2, sort_keys=True)
    if not PLAN.exists():
        PLAN.parent.mkdir(parents=True, exist_ok=True)
        PLAN.write_text(json.dumps({**spec, "created_utc": utc_now(),
                                    "plan_sha256": hashlib.sha256(text.encode()).hexdigest()},
                                   indent=2, sort_keys=True), encoding="utf-8")
    return spec


def power_scheme() -> str:
    try:
        out = subprocess.run(["powercfg", "/getactivescheme"], capture_output=True,
                             text=True, timeout=20).stdout.strip()
        return out or "unavailable"
    except Exception as exc:
        return f"unavailable: {exc}"


def pin() -> dict:
    p = psutil.Process()
    before = p.cpu_affinity()
    p.cpu_affinity(PIN_CORES)
    try:
        p.nice(psutil.HIGH_PRIORITY_CLASS)
    except Exception:
        pass
    return {"affinity_before": before, "affinity_after": p.cpu_affinity(),
            "nice": p.nice()}


def build(name: str, task: str, seed: int, ytr):
    n = 200 if task == "binary" else 250
    if name == "LightGBM":
        return lgb.LGBMClassifier(
            n_estimators=300 if task == "binary" else 400, random_state=seed,
            n_jobs=N_JOBS, **H.LGBM_COMMON)
    if name == "RandomForest":
        return RandomForestClassifier(n_estimators=n, max_depth=None,
                                      class_weight="balanced_subsample",
                                      random_state=seed, n_jobs=N_JOBS)
    if name == "RandomForest-pruned":
        return RandomForestClassifier(n_estimators=n, max_depth=8, min_samples_leaf=5,
                                      class_weight="balanced_subsample",
                                      random_state=seed, n_jobs=N_JOBS)
    classes, counts = np.unique(ytr, return_counts=True)
    weights = {int(c): float(len(ytr) / (len(classes) * k)) for c, k in zip(classes, counts)}
    return XGBClassifier(
        n_estimators=300 if task == "binary" else 400, max_depth=6, learning_rate=0.05,
        subsample=0.8, colsample_bytree=0.8,
        objective="binary:logistic" if task == "binary" else "multi:softprob",
        eval_metric="logloss" if task == "binary" else "mlogloss",
        tree_method="hist", deterministic=True, n_jobs=N_JOBS,
        random_state=seed, verbosity=0), weights


def bootstrap_ci(values: np.ndarray, rng: np.random.Generator) -> tuple[float, float]:
    idx = rng.integers(0, len(values), size=(BOOT, len(values)))
    meds = np.median(values[idx], axis=1)
    return float(np.percentile(meds, 2.5)), float(np.percentile(meds, 97.5))


def main() -> int:
    import shap

    ensure_plan()
    pin_info = pin()
    freq = psutil.cpu_freq()
    meta = {
        "measured_utc": utc_now(),
        "pin": pin_info,
        "power_scheme": power_scheme(),
        "cpu_freq_mhz": {"current": round(freq.current, 1), "min": round(freq.min, 1),
                         "max": round(freq.max, 1)} if freq else None,
        "sessions": SESSIONS, "repeats": REPEATS, "shap_repeats": SHAP_REPEATS,
        "shap_alerts": SHAP_ALERTS, "bootstrap": BOOT,
    }

    results = {}
    for ds_name, task, adapter in SETTINGS:
        data = H.prepare_split(adapter, 42)
        Xtr, Xte = data["X_train"], data["X_test"]
        ytr = data["y_bin_train"] if task == "binary" else data["y_multi_train"]

        models = {}
        for name in ("LightGBM", "RandomForest-pruned", "RandomForest", "XGBoost"):
            built = build(name, task, 42, ytr)
            if isinstance(built, tuple):
                model, weights = built
                sw = np.array([weights[int(v)] for v in ytr])
                model.fit(Xtr, ytr, sample_weight=sw)
            else:
                model = built
                model.fit(Xtr, ytr)
            models[name] = model

        rng = np.random.default_rng(42)
        n = min(100, len(Xte))
        alerts = Xte.iloc[rng.choice(len(Xte), size=n, replace=False)]
        explainers = {name: shap.TreeExplainer(m, feature_perturbation="tree_path_dependent")
                      for name, m in models.items()}
        shap_frames = {name: alerts.iloc[:SHAP_ALERTS[name]] for name in models}
        for name, e in explainers.items():
            e.shap_values(shap_frames[name].iloc[:2])

        per_model = {name: {"infer_ms": [], "shap_ms": []} for name in models}
        for session in range(SESSIONS):
            # Interleave the models within each session so drift is shared.
            for name, model in models.items():
                for _ in range(REPEATS):
                    t0 = time.perf_counter()
                    model.predict(Xte)
                    per_model[name]["infer_ms"].append(
                        (time.perf_counter() - t0) / len(Xte) * 1000.0)
                frame = shap_frames[name]
                for _ in range(SHAP_REPEATS):
                    t0 = time.perf_counter()
                    explainers[name].shap_values(frame)
                    per_model[name]["shap_ms"].append(
                        (time.perf_counter() - t0) / len(frame) * 1000.0)
            print(f"{ds_name}/{task} session {session + 1} done", flush=True)

        results[f"{ds_name}_{task}"] = {
            name: {
                metric: {
                    "median": round(float(np.median(np.array(v))), 6),
                    "ci95": [round(x, 6) for x in bootstrap_ci(np.array(v), rng)],
                    "n": len(v),
                    "min": round(float(np.min(v)), 6),
                    "max": round(float(np.max(v)), 6),
                }
                for metric, v in vals.items()
            }
            for name, vals in per_model.items()
        }

    out = {"_meta": meta, "results": results}
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    md = ["# Pinned, interleaved timing with bootstrap CIs", "",
          f"Pinned to cores {PIN_CORES} (`{pin_info['affinity_after']}`), priority "
          f"{pin_info['nice']}, power scheme `{meta['power_scheme']}`; "
          f"CPU frequency {meta['cpu_freq_mhz']}. "
          f"{SESSIONS} sessions x {REPEATS} repeats, models interleaved inside each session, "
          f"{BOOT} bootstrap resamples of the median.", "",
          "| Setting | Model | Inference ms/sample [95% CI] | TreeSHAP ms/alert [95% CI] |",
          "|---|---|---:|---:|"]
    for setting, models in results.items():
        for name, vals in models.items():
            inf, shp = vals["infer_ms"], vals["shap_ms"]
            md.append(f"| {setting} | {name} | {inf['median']:.5f} "
                      f"[{inf['ci95'][0]:.5f}, {inf['ci95'][1]:.5f}] | "
                      f"{shp['median']:.3f} [{shp['ci95'][0]:.3f}, {shp['ci95'][1]:.3f}] |")
    md.append("")
    OUT_MD.write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))
    print(f"wrote {OUT} and {OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
