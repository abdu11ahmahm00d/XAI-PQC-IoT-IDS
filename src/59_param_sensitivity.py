#!/usr/bin/env python3
"""T-028: eight-seed capacity sweep for LightGBM leaves, RF depth and XGBoost depth.

The earlier sensitivity check used three seeds, one bound and LightGBM only. This
script holds the grouped split fixed within a seed and varies one capacity bound
at a time on ToN-IoT multi-class, the setting where the model verdict matters.
Each configuration is scored on the same test rows as the reported configuration,
so the comparison is paired by seed.

Extension experiment: hashed plan in writing/param_sensitivity_plan.json.
Writes results/param_sensitivity_8seeds.json/.md; no committed result is
overwritten.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score
from xgboost import XGBClassifier

sys.path.insert(0, str(Path(__file__).resolve().parent))

import harness as H  # noqa: E402
from adapters import ton_iot  # noqa: E402

ROOT = H.ROOT
OUT = ROOT / "results" / "param_sensitivity_8seeds.json"
OUT_MD = ROOT / "results" / "param_sensitivity_8seeds.md"
PLAN = ROOT / "writing" / "param_sensitivity_plan.json"
SEEDS = [42, 123, 2024, 7, 13, 19, 2025, 2026]

# (label, max_depth, min_samples_leaf); None depth is the unconstrained forest.
RF_CONFIGS = [
    ("reported (depth=None, leaf=1)", None, 1),
    ("depth=None, leaf=5", None, 5),
    ("depth=12, leaf=5", 12, 5),
    ("depth=8, leaf=5", 8, 5),
    ("depth=6, leaf=5", 6, 5),
]
LGBM_LEAVES = [31, 63, 127]
XGB_DEPTHS = [3, 6, 9]


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ensure_plan() -> dict:
    spec = {
        "added_after_frozen_plan": True,
        "reason": "T-028: the capacity sensitivity check used three seeds, one bound and "
                  "LightGBM only",
        "dataset": "ton_iot", "task": "multiclass",
        "seeds": SEEDS,
        "lgbm_num_leaves": LGBM_LEAVES,
        "rf_max_depth": [[label, d, leaf] for label, d, leaf in RF_CONFIGS],
        "xgb_max_depth": XGB_DEPTHS,
        "held_fixed": {"lgbm_n_estimators": 400, "rf_n_estimators": 250,
                       "xgb_n_estimators": 400, "learning_rate": 0.05},
        "design": "one grouped split per seed, shared across configurations; paired by seed",
        "committed_outputs_overwritten": False,
    }
    text = json.dumps(spec, indent=2, sort_keys=True)
    if not PLAN.exists():
        PLAN.parent.mkdir(parents=True, exist_ok=True)
        PLAN.write_text(json.dumps({**spec, "created_utc": utc_now(),
                                    "plan_sha256": hashlib.sha256(text.encode()).hexdigest()},
                                   indent=2, sort_keys=True), encoding="utf-8")
    return spec


def score(model, Xte, yte) -> float:
    return float(f1_score(yte, model.predict(Xte), average="macro", zero_division=0))


def main() -> int:
    ensure_plan()
    rows = []
    for seed in SEEDS:
        data = H.prepare_split(ton_iot, seed)
        Xtr, Xte = data["X_train"], data["X_test"]
        ytr, yte = data["y_multi_train"], data["y_multi_test"]

        for leaves in LGBM_LEAVES:
            cfg = dict(H.LGBM_COMMON)
            cfg["num_leaves"] = leaves
            m = lgb.LGBMClassifier(n_estimators=400, random_state=seed,
                                   n_jobs=H.THREADS, **cfg)
            t0 = time.perf_counter()
            m.fit(Xtr, ytr)
            rows.append({"family": "LightGBM", "setting": f"num_leaves={leaves}",
                         "seed": seed, "macro_f1": round(score(m, Xte, yte), 6),
                         "train_seconds": round(time.perf_counter() - t0, 2)})
            print(f"seed {seed} lgbm leaves={leaves}", flush=True)

        for label, depth, leaf in RF_CONFIGS:
            m = RandomForestClassifier(n_estimators=250, max_depth=depth,
                                       min_samples_leaf=leaf,
                                       class_weight="balanced_subsample",
                                       random_state=seed, n_jobs=H.THREADS)
            t0 = time.perf_counter()
            m.fit(Xtr, ytr)
            rows.append({"family": "RandomForest", "setting": label, "seed": seed,
                         "macro_f1": round(score(m, Xte, yte), 6),
                         "train_seconds": round(time.perf_counter() - t0, 2)})
            print(f"seed {seed} rf {label}", flush=True)

        classes, counts = np.unique(ytr, return_counts=True)
        weights = {int(c): float(len(ytr) / (len(classes) * k)) for c, k in zip(classes, counts)}
        sw = np.array([weights[int(v)] for v in ytr])
        for depth in XGB_DEPTHS:
            m = XGBClassifier(
                n_estimators=400, max_depth=depth, learning_rate=0.05,
                subsample=0.8, colsample_bytree=0.8, objective="multi:softprob",
                eval_metric="mlogloss", tree_method="hist", deterministic=True,
                n_jobs=H.THREADS, random_state=seed, verbosity=0)
            t0 = time.perf_counter()
            m.fit(Xtr, ytr, sample_weight=sw)
            rows.append({"family": "XGBoost", "setting": f"max_depth={depth}",
                         "seed": seed, "macro_f1": round(score(m, Xte, yte), 6),
                         "train_seconds": round(time.perf_counter() - t0, 2)})
            print(f"seed {seed} xgb depth={depth}", flush=True)

    df = pd.DataFrame(rows)
    summary = {}
    for (family, setting), g in df.groupby(["family", "setting"], sort=False):
        vals = g.sort_values("seed")["macro_f1"].to_numpy()
        summary[f"{family} | {setting}"] = {
            "n": int(len(vals)),
            "mean": round(float(vals.mean()), 6),
            "sd": round(float(vals.std(ddof=1)), 6),
            "min": round(float(vals.min()), 6),
            "max": round(float(vals.max()), 6),
            "range": round(float(vals.max() - vals.min()), 6),
        }
    # Paired deltas against the reported configuration within each family.
    paired = {}
    for family, reported in (("LightGBM", "num_leaves=63"),
                             ("RandomForest", "reported (depth=None, leaf=1)"),
                             ("XGBoost", "max_depth=6")):
        base = df[(df.family == family) & (df.setting == reported)].set_index("seed")["macro_f1"]
        for setting in df[df.family == family].setting.unique():
            if setting == reported:
                continue
            cur = df[(df.family == family) & (df.setting == setting)].set_index("seed")["macro_f1"]
            d = (cur - base).dropna()
            paired[f"{family} | {setting} vs {reported}"] = {
                "mean_delta": round(float(d.mean()), 6),
                "sd_delta": round(float(d.std(ddof=1)), 6),
                "min_delta": round(float(d.min()), 6),
                "max_delta": round(float(d.max()), 6),
            }

    out = {"_meta": {"measured_utc": utc_now(), "seeds": SEEDS, "dataset": "ton_iot",
                     "task": "multiclass", "n_rows": int(len(df))},
           "summary": summary, "paired_deltas": paired,
           "runs": rows}
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    md = ["# ToN-IoT multi-class capacity sweep over eight seeds", "",
          "One grouped split per seed, shared by every configuration in that seed; "
          "macro-F1 on the same test rows, so differences are paired.", "",
          "| Family | Setting | n | Mean | SD | Min | Max |", "|---|---|---:|---:|---:|---:|---:|"]
    for key, s in summary.items():
        fam, setting = key.split(" | ", 1)
        md.append(f"| {fam} | {setting} | {s['n']} | {s['mean']:.4f} | {s['sd']:.4f} | "
                  f"{s['min']:.4f} | {s['max']:.4f} |")
    md += ["", "## Paired differences against the reported configuration", "",
           "| Comparison | Mean delta | SD | Min | Max |", "|---|---:|---:|---:|---:|"]
    for key, d in paired.items():
        md.append(f"| {key} | {d['mean_delta']:+.4f} | {d['sd_delta']:.4f} | "
                  f"{d['min_delta']:+.4f} | {d['max_delta']:+.4f} |")
    md.append("")
    OUT_MD.write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))
    print(f"wrote {OUT} and {OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
