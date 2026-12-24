#!/usr/bin/env python3
"""T-047 and T-051: three-objective front and baseline explanation costs.

Adds inference latency as a third Pareto objective (macro-F1, serialized size,
ms/sample) over all eight seeds of fair_baselines.csv, and measures paired
TreeSHAP all-class cost for LightGBM, Random Forest, pruned Random Forest and
XGBoost on the same alert rows at seed 42, with alternating explainer order.

Extension experiment: hashed plan in writing/three_objective_plan.json.
Outputs results/three_objective_front.json, results/baseline_explainer_cost.json
and results/baseline_explainer_cost.md; no committed file is overwritten.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from adapters import get_adapter  # noqa: E402
import harness as H  # noqa: E402

_fb_spec = importlib.util.spec_from_file_location(
    "fb", Path(__file__).resolve().parent / "16_fair_baselines.py")
_fb = importlib.util.module_from_spec(_fb_spec)
_fb_spec.loader.exec_module(_fb)

SEED = 42
REPEATS = 3
DISPLAY = {"ton_iot": "ToN-IoT", "unsw_nb15": "UNSW-NB15", "edge_iiot": "Edge-IIoTset"}
MODELS = ["LightGBM", "RandomForest", "RandomForest-pruned", "ExtraTrees", "XGBoost"]
COST_MODELS = ["LightGBM", "RandomForest", "RandomForest-pruned", "XGBoost"]
PLAN = H.ROOT / "writing" / "three_objective_plan.json"
OUT_FRONT = H.ROOT / "results" / "three_objective_front.json"
OUT_COST = H.ROOT / "results" / "baseline_explainer_cost.json"
OUT_COST_MD = H.ROOT / "results" / "baseline_explainer_cost.md"


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def front(points: list[tuple], greater_is_better: list[bool]) -> set[str]:
    """Non-dominated set for mixed objectives."""
    out = set()
    for i, (name, vals) in enumerate(points):
        dominated = False
        for j, (name2, vals2) in enumerate(points):
            if i == j:
                continue
            ge = all((v2 >= v if g else v2 <= v) for v, v2, g in zip(vals, vals2, greater_is_better))
            strict = any((v2 > v if g else v2 < v) for v, v2, g in zip(vals, vals2, greater_is_better))
            if ge and strict:
                dominated = True
                break
        if not dominated:
            out.add(name)
    return out


def front_report() -> dict:
    df = pd.read_csv(H.ROOT / "results" / "fair_baselines.csv")
    out: dict = {}
    md = ["# Three-objective Pareto front (8-seed means, seed-independent)",
          "",
          "Objectives: maximise macro-F1, minimise serialized size (MB), minimise inference "
          "(ms/sample). '2-obj' is the published macro-F1 vs size front; '3-obj' adds latency.",
          "",
          "| Dataset / task | 2-obj front | 3-obj front | dropped by latency |",
          "|---|---|---|---|"]
    for (ds, task), g in df.groupby(["dataset", "task"], sort=True):
        means = g.groupby("model")[["macro_f1", "model_size_mb", "infer_ms_per_sample"]].mean()
        pts2 = [(m, (float(r.macro_f1), float(r.model_size_mb))) for m, r in means.iterrows()]
        pts3 = [(m, (float(r.macro_f1), float(r.model_size_mb), float(r.infer_ms_per_sample)))
                for m, r in means.iterrows()]
        f2 = front(pts2, [True, False])
        f3 = front(pts3, [True, False, False])
        out.setdefault(ds, {})[task] = {
            "models": {m: {k: round(float(v), 6) for k, v in means.loc[m].items()} for m in means.index},
            "front_2obj": sorted(f2), "front_3obj": sorted(f3),
            "dropped_by_latency": sorted(f2 - f3),
        }
        md.append(f"| {DISPLAY.get(ds, ds)} {'binary' if task == 'binary' else 'multi-class'} | "
                  f"{', '.join(sorted(f2))} | {', '.join(sorted(f3))} | "
                  f"{', '.join(sorted(f2 - f3)) or 'none'} |")
    (H.ROOT / "results" / "three_objective_front.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return out


def build(name: str, task: str, seed: int, y_train):
    if name == "LightGBM":
        return H.build_model("lgbm", task, seed)
    return _fb.build_model(name, task, seed, y_train)


def fit(model, X_train, y_train, binary: bool):
    if isinstance(model, _fb.XGBClassifier):
        classes, counts = np.unique(y_train, return_counts=True)
        weights = {int(c): float(len(y_train) / (len(classes) * k)) for c, k in zip(classes, counts)}
        model.fit(X_train, y_train, sample_weight=np.array([weights[int(v)] for v in y_train]))
    else:
        model.fit(X_train, y_train)


def cost_report() -> dict:
    import shap

    out: dict = {"_meta": {
        "measured_utc": utc_now(), "seed": SEED, "repeats": REPEATS,
        "protocol": "TreeSHAP all-class on identical alert rows; alternating explainer order",
        "n_alerts": {"binary": 200, "multiclass": 50},
        "note": "XGBoost multi-class TreeExplainer returns one array per class in a single call; "
                "no separate one-output slice is timed for XGBoost or Random Forest.",
    }}
    md = ["# Baseline TreeSHAP cost (seed 42, paired session)",
          "",
          "All-class attribution on the same alert rows selected by the LightGBM detector; "
          "explainer order alternated across 3 repeats. ms/alert is per-repeat mean +/- SD.",
          "",
          "| Dataset / task | LightGBM | RandomForest | RF-pruned | XGBoost | RF / LGBM |",
          "|---|---:|---:|---:|---:|---:|"]

    for ds in ("ton_iot", "unsw_nb15", "edge_iiot"):
        data = H.prepare_split(get_adapter(ds), SEED)
        X_test = data["X_test"]
        out[ds] = {}
        for task in ("binary", "multiclass"):
            binary = task == "binary"
            y_train = data["y_bin_train"] if binary else data["y_multi_train"]
            lgbm = joblib.load(H.ROOT / "artifacts" / "models" / ds /
                               f"seed_{SEED}" / f"{task}_lgbm.joblib")
            y_pred = lgbm.predict(X_test)
            if binary:
                alert_idx = np.where(y_pred == 1)[0]
            else:
                normal_id = list(data["class_names"]).index("normal")
                alert_idx = np.where(y_pred != normal_id)[0]
            rng = np.random.default_rng(SEED)
            n_want = 200 if binary else 50
            chosen = rng.choice(alert_idx, size=min(n_want, len(alert_idx)), replace=False)
            X_alerts = X_test.iloc[chosen]
            n = len(X_alerts)

            models = {}
            explainers = {}
            for name in COST_MODELS:
                m = build(name, task, SEED, y_train)
                fit(m, data["X_train"], y_train, binary)
                ex = shap.TreeExplainer(m, feature_perturbation="tree_path_dependent")
                ex.shap_values(X_alerts.iloc[: min(5, n)])
                models[name], explainers[name] = m, ex
            vals = {name: [] for name in COST_MODELS}
            for rep in range(REPEATS):
                order = COST_MODELS if rep % 2 == 0 else list(reversed(COST_MODELS))
                for name in order:
                    t0 = time.perf_counter()
                    explainers[name].shap_values(X_alerts)
                    vals[name].append((time.perf_counter() - t0) / n * 1000)
            stats = {name: {"mean_ms": round(float(np.mean(v)), 4),
                            "median_ms": round(float(np.median(v)), 4),
                            "sd_ms": round(float(np.std(v, ddof=1)), 4)}
                     for name, v in vals.items()}
            stats["_ratio_rf_over_lgbm"] = round(
                stats["RandomForest"]["median_ms"] / stats["LightGBM"]["median_ms"], 2)
            stats["_ratio_rf_pruned_over_lgbm"] = round(
                stats["RandomForest-pruned"]["median_ms"] / stats["LightGBM"]["median_ms"], 2)
            stats["_ratio_xgb_over_lgbm"] = round(
                stats["XGBoost"]["median_ms"] / stats["LightGBM"]["median_ms"], 2)
            stats["_n_alerts"] = n
            out[ds][task] = stats
            md.append(f"| {DISPLAY[ds]} {'binary' if binary else 'multi-class'} | "
                      f"{stats['LightGBM']['median_ms']:.2f} | "
                      f"{stats['RandomForest']['median_ms']:.1f} | "
                      f"{stats['RandomForest-pruned']['median_ms']:.1f} | "
                      f"{stats['XGBoost']['median_ms']:.1f} | "
                      f"{stats['_ratio_rf_over_lgbm']:.1f}x |")
            print(f"{ds} {task}: LGBM {stats['LightGBM']['median_ms']:.2f}, "
                  f"RF {stats['RandomForest']['median_ms']:.1f}, "
                  f"RF-pruned {stats['RandomForest-pruned']['median_ms']:.1f}, "
                  f"XGB {stats['XGBoost']['median_ms']:.1f} ms/alert", flush=True)
            del models, explainers
    OUT_COST_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    OUT_COST.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    return out


def main() -> int:
    spec = {
        "added_after_frozen_plan": True,
        "reason": "T-047/T-051: three-objective front with latency and baseline explanation costs",
        "seed": SEED, "repeats": REPEATS,
        "committed_outputs_overwritten": False,
    }
    spec_text = json.dumps(spec, indent=2, sort_keys=True)
    if not PLAN.exists():
        PLAN.parent.mkdir(parents=True, exist_ok=True)
        PLAN.write_text(json.dumps({**spec, "created_utc": utc_now(),
                                    "plan_sha256": hashlib.sha256(spec_text.encode()).hexdigest()},
                                   indent=2, sort_keys=True), encoding="utf-8")
    fronts = front_report()
    costs = cost_report()
    OUT_FRONT.write_text(json.dumps(fronts, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT_FRONT} and {OUT_COST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
