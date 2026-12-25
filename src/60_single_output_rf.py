#!/usr/bin/env python3
"""T-051: does a single-output Random Forest projection exist, and what does it cost?

The reviewer objected that the RF explainer comparison used one seed, 200 alerts
and only the unconstrained forest, and that a single-output projection might
exist. A single-output projection does exist: train one binary forest per class
(one-vs-rest), so each forest predicts a scalar and TreeSHAP returns one array.
This script builds it and times it against the shared multi-output forest and
LightGBM on the same alerts.

Design: ToN-IoT multi-class, three seeds, one grouped split per seed, 50 alert
rows shared by every explainer within the seed, alternating explainer order.

Extension experiment: hashed plan in writing/single_output_rf_plan.json.
Writes results/single_output_rf.json/.md; no committed result is overwritten.
"""
from __future__ import annotations

import hashlib
import io
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier

sys.path.insert(0, str(Path(__file__).resolve().parent))

import harness as H  # noqa: E402
from adapters import ton_iot  # noqa: E402

ROOT = H.ROOT
OUT = ROOT / "results" / "single_output_rf.json"
OUT_MD = ROOT / "results" / "single_output_rf.md"
PLAN = ROOT / "writing" / "single_output_rf_plan.json"
SEEDS = [42, 2024, 2025]
N_ALERTS = 50
N_TREES = 250
REPEATS = 3


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ensure_plan() -> dict:
    spec = {
        "added_after_frozen_plan": True,
        "reason": "T-051: build and time a one-vs-rest single-output RF projection",
        "dataset": "ton_iot", "task": "multiclass", "seeds": SEEDS,
        "n_alerts": N_ALERTS, "n_trees": N_TREES, "repeats": REPEATS,
        "protocol": "same alert rows and grouped split within a seed; alternating "
                    "explainer order; TreeSHAP tree_path_dependent",
        "committed_outputs_overwritten": False,
    }
    text = json.dumps(spec, indent=2, sort_keys=True)
    if not PLAN.exists():
        PLAN.parent.mkdir(parents=True, exist_ok=True)
        PLAN.write_text(json.dumps({**spec, "created_utc": utc_now(),
                                    "plan_sha256": hashlib.sha256(text.encode()).hexdigest()},
                                   indent=2, sort_keys=True), encoding="utf-8")
    return spec


def size_mb(model) -> float:
    buf = io.BytesIO()
    joblib.dump(model, buf)
    return buf.getbuffer().nbytes / (1024 * 1024)


def time_shap(explainer, X) -> tuple[float, float]:
    import shap  # noqa: F401  (ensures the TreeExplainer cache is warm)

    _ = explainer.shap_values(X.iloc[:5])
    times = []
    for _ in range(REPEATS):
        t0 = time.perf_counter()
        _ = explainer.shap_values(X)
        times.append(time.perf_counter() - t0)
    return float(np.mean(times)) * 1000.0, float(np.std(times)) * 1000.0


def main() -> int:
    import shap

    ensure_plan()
    per_seed = []
    for seed in SEEDS:
        data = H.prepare_split(ton_iot, seed)
        Xtr, Xte = data["X_train"], data["X_test"]
        ytr = data["y_multi_train"]
        classes = np.arange(len(data["class_names"]))

        rng = np.random.default_rng(seed)
        n = min(N_ALERTS, len(Xte))
        chosen = rng.choice(len(Xte), size=n, replace=False)
        X_alerts = Xte.iloc[chosen]

        # Shared multi-output forest: one model, K outputs per call.
        shared = RandomForestClassifier(
            n_estimators=N_TREES, max_depth=None, class_weight="balanced_subsample",
            random_state=seed, n_jobs=H.THREADS)
        shared.fit(Xtr, ytr)
        shared_ms, shared_sd = time_shap(
            shap.TreeExplainer(shared, feature_perturbation="tree_path_dependent"), X_alerts)

        # One-vs-rest projection: K forests, each with a scalar output. Each forest
        # is measured and released so the peak footprint stays at one model.
        forests_size, per_class_ms, per_class_sd = 0.0, {}, {}
        t0 = time.perf_counter()
        for c in classes:
            f = RandomForestClassifier(
                n_estimators=N_TREES, max_depth=None, class_weight="balanced_subsample",
                random_state=seed, n_jobs=H.THREADS)
            f.fit(Xtr, (ytr == c).astype(int))
            forests_size += size_mb(f)
            ms, sd = time_shap(
                shap.TreeExplainer(f, feature_perturbation="tree_path_dependent"), X_alerts)
            per_class_ms[data["class_names"][c]] = round(ms, 3)
            per_class_sd[data["class_names"][c]] = round(sd, 3)
            del f
        build_s = time.perf_counter() - t0

        lgbm = H.build_model("lgbm", "multiclass", seed)
        lgbm.fit(Xtr, ytr)
        lgbm_ms, lgbm_sd = time_shap(
            shap.TreeExplainer(lgbm, feature_perturbation="tree_path_dependent"), X_alerts)

        per_seed.append({
            "seed": seed,
            "n_alerts": int(n),
            "n_classes": int(len(classes)),
            "shared_multi_output": {
                "ms": round(shared_ms, 3), "sd_ms": round(shared_sd, 3),
                "size_mb": round(size_mb(shared), 2)},
            "single_output_projection": {
                "per_class_ms": per_class_ms,
                "per_class_sd_ms": per_class_sd,
                "mean_per_class_ms": round(float(np.mean(list(per_class_ms.values()))), 3),
                "all_classes_total_ms": round(float(sum(per_class_ms.values())), 3),
                "size_mb_all": round(forests_size, 2),
                "build_seconds": round(build_s, 2)},
            "lightgbm": {"ms": round(lgbm_ms, 3), "sd_ms": round(lgbm_sd, 3),
                         "size_mb": round(size_mb(lgbm), 2)},
        })
        print(f"seed {seed} done", flush=True)

    summary = {}
    for key in ("shared_multi_output", "lightgbm"):
        summary[f"{key}_ms_mean"] = round(
            float(np.mean([s[key]["ms"] for s in per_seed])), 3)
    summary["single_output_per_class_ms_mean"] = round(
        float(np.mean([s["single_output_projection"]["mean_per_class_ms"] for s in per_seed])), 3)
    summary["single_output_all_classes_ms_mean"] = round(
        float(np.mean([s["single_output_projection"]["all_classes_total_ms"] for s in per_seed])), 3)
    summary["single_output_size_mb_mean"] = round(
        float(np.mean([s["single_output_projection"]["size_mb_all"] for s in per_seed])), 2)
    summary["shared_size_mb_mean"] = round(
        float(np.mean([s["shared_multi_output"]["size_mb"] for s in per_seed])), 2)
    summary["ratio_all_classes_over_shared"] = round(
        summary["single_output_all_classes_ms_mean"] / summary["shared_multi_output_ms_mean"], 2)

    out = {"_meta": {"measured_utc": utc_now(), "seeds": SEEDS, "n_alerts": N_ALERTS,
                     "n_trees": N_TREES, "repeats": REPEATS}, "summary": summary,
           "per_seed": per_seed}
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    md = ["# Single-output Random Forest projection (ToN-IoT multi-class)", "",
          f"{len(SEEDS)} seeds, {N_ALERTS} shared alert rows per seed, {N_TREES} trees per forest, "
          f"TreeSHAP mean of {REPEATS} repetitions. The projection trains one binary "
          "forest per class (one-vs-rest), so every forest has a scalar output.", "",
          "| Quantity | Mean over seeds |", "|---|---:|",
          f"| Shared multi-output RF, all classes in one call | "
          f"{summary['shared_multi_output_ms_mean']:.1f} ms |",
          f"| Single-output RF, one class | {summary['single_output_per_class_ms_mean']:.1f} ms |",
          f"| Single-output RF, all {len(per_seed[0]['single_output_projection']['per_class_ms'])} "
          f"classes | {summary['single_output_all_classes_ms_mean']:.1f} ms |",
          f"| LightGBM multi-class, all classes in one call | "
          f"{summary['lightgbm_ms_mean']:.1f} ms |",
          f"| Serialized size, all class forests | {summary['single_output_size_mb_mean']:.1f} MB |",
          f"| Serialized size, shared forest | {summary['shared_size_mb_mean']:.1f} MB |",
          "", "## Per-class single-output cost (ms)", ""]
    names = list(per_seed[0]["single_output_projection"]["per_class_ms"])
    md.append("| Seed | " + " | ".join(names) + " |")
    md.append("|---|" + "---:|" * len(names))
    for s in per_seed:
        vals = [f"{s['single_output_projection']['per_class_ms'][c]:.2f}" for c in names]
        md.append(f"| {s['seed']} | " + " | ".join(vals) + " |")
    md.append("")
    OUT_MD.write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))
    print(f"wrote {OUT} and {OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
