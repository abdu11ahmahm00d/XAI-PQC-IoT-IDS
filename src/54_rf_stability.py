#!/usr/bin/env python3
"""T-041: 20 repeated grouped splits for the bimodal Random Forest verdict.

The eight-seed ToN-IoT multi-class Random Forest mean (0.9023 +/- 0.0701) hides
a bimodal distribution (0.817-0.818 on three seeds, 0.951-0.957 on five).
This script evaluates 20 additional grouped splits (seeds 100..119) for both
Random Forest and LightGBM on ToN-IoT multi-class, reports every seed's
macro-F1 plus median, IQR, mean +/- SD, min/max and the gap between modes,
and combines the existing eight master seeds from results/runs.csv.

Extension experiment: hashed plan in writing/rf_stability_plan.json.
Writes results/rf_stability_20splits.json and results/rf_stability_20splits.md.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score

sys.path.insert(0, str(Path(__file__).resolve().parent))
from adapters import get_adapter  # noqa: E402
import harness as H  # noqa: E402

SEEDS = list(range(100, 120))
MASTER = [42, 123, 2024, 7, 13, 19, 2025, 2026]
OUT = H.ROOT / "results" / "rf_stability_20splits.json"
OUT_MD = H.ROOT / "results" / "rf_stability_20splits.md"
PLAN = H.ROOT / "writing" / "rf_stability_plan.json"


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def summarize(vals: list[float]) -> dict:
    a = np.asarray(vals, dtype=float)
    q1, med, q3 = np.percentile(a, [25, 50, 75])
    return {
        "n": int(len(a)), "mean": round(float(a.mean()), 5),
        "sd": round(float(a.std(ddof=1)), 5),
        "median": round(float(med), 5), "q1": round(float(q1), 5),
        "q3": round(float(q3), 5), "iqr": round(float(q3 - q1), 5),
        "min": round(float(a.min()), 5), "max": round(float(a.max()), 5),
    }


def mode_gap(vals: list[float]) -> dict:
    """Two-mode split at the widest interior gap in sorted macro-F1 values."""
    a = np.sort(np.asarray(vals, dtype=float))
    gaps = np.diff(a)
    i = int(gaps.argmax())
    low, high = a[: i + 1], a[i + 1:]
    return {"gap": round(float(gaps[i]), 5),
            "n_low": int(len(low)), "n_high": int(len(high)),
            "low_mean": round(float(low.mean()), 5), "high_mean": round(float(high.mean()), 5),
            "cut_between": [round(float(a[i]), 5), round(float(a[i + 1]), 5)]}


def main() -> int:
    spec = {
        "added_after_frozen_plan": True,
        "reason": "T-041: 20 repeated grouped splits for the bimodal RF verdict",
        "dataset": "ton_iot", "task": "multiclass",
        "seeds": SEEDS, "models": ["RandomForest", "LightGBM"],
        "committed_outputs_overwritten": False,
    }
    spec_text = json.dumps(spec, indent=2, sort_keys=True)
    if not PLAN.exists():
        PLAN.parent.mkdir(parents=True, exist_ok=True)
        PLAN.write_text(json.dumps({**spec, "created_utc": utc_now(),
                                    "plan_sha256": hashlib.sha256(spec_text.encode()).hexdigest()},
                                   indent=2, sort_keys=True), encoding="utf-8")

    adapter = get_adapter("ton_iot")
    fresh: dict[str, list[float]] = {"RandomForest": [], "LightGBM": []}
    for seed in SEEDS:
        data = H.prepare_split(adapter, seed)
        y_train, y_test = data["y_multi_train"], data["y_multi_test"]
        for name in ("RandomForest", "LightGBM"):
            model = H.build_model("rf" if name == "RandomForest" else "lgbm",
                                  "multiclass", seed)
            model.fit(data["X_train"], y_train)
            pred = model.predict(data["X_test"])
            f1 = float(f1_score(y_test, pred, average="macro", zero_division=0))
            fresh[name].append(round(f1, 6))
            print(f"seed {seed} {name}: macro-F1 {f1:.4f}", flush=True)
            del model

    runs = pd.read_csv(H.ROOT / "results" / "runs.csv")
    master = {}
    for name, pattern in (("RandomForest", "RandomForest"), ("LightGBM", "LightGBM")):
        sub = runs[(runs.dataset == "ton_iot") & (runs.task == "multiclass") &
                   (runs.model == pattern) & (runs.seed.isin(MASTER))]
        master[name] = {int(r.seed): round(float(r.macro_f1), 6) for _, r in sub.iterrows()}

    out: dict = {"_meta": {**spec, "measured_utc": utc_now()},
                 "fresh_20": fresh, "master_8": master}
    for name in fresh:
        out[name] = {"fresh_20": summarize(fresh[name]),
                     "fresh_20_modes": mode_gap(fresh[name]),
                     "master_8": summarize(list(master[name].values())),
                     "combined_28": summarize(fresh[name] + list(master[name].values())),
                     "combined_28_modes": mode_gap(fresh[name] + list(master[name].values()))}
    md = ["# ToN-IoT multi-class stability over 28 grouped splits",
          "",
          "20 fresh grouped splits (seeds 100-119) plus the 8 master seeds from `runs.csv`.",
          "",
          "| Model | n | Mean +/- SD | Median [Q1, Q3] | Min-Max | Widest mode gap | Low / high counts |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for name in ("RandomForest", "LightGBM"):
        s, g = out[name]["combined_28"], out[name]["combined_28_modes"]
        md.append(f"| {name} | {s['n']} | {s['mean']:.4f} +/- {s['sd']:.4f} | "
                  f"{s['median']:.4f} [{s['q1']:.4f}, {s['q3']:.4f}] | "
                  f"{s['min']:.4f}-{s['max']:.4f} | {g['gap']:.4f} | "
                  f"{g['n_low']} / {g['n_high']} |")
    md += ["", "Per-seed values (20 fresh splits):", "",
           "| Seed | RandomForest | LightGBM |", "|---|---:|---:|"]
    for i, seed in enumerate(SEEDS):
        md.append(f"| {seed} | {fresh['RandomForest'][i]:.4f} | {fresh['LightGBM'][i]:.4f} |")
    md.append("")
    OUT_MD.write_text("\n".join(md), encoding="utf-8")
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT} and {OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
