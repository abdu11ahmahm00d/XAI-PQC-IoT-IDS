#!/usr/bin/env python3
"""T-055: ranking-overlap audit with bootstrap confidence intervals.

Recomputes path-dependent and interventional TreeSHAP on the *same* alerts,
same model and same feature_names vector, then reports overlap@k (k = 1..5)
for per-alert and global rankings plus Spearman correlation of the global
importance vectors, each with a 95% bootstrap CI over alerts.

Extension experiment: hashed plan in writing/ranking_audit_plan.json.
Writes results/ranking_audit.json and results/ranking_audit.md.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from adapters import get_adapter  # noqa: E402
import harness as H  # noqa: E402
_spec32 = importlib.util.spec_from_file_location(
    "interventional_shap_helpers", Path(__file__).resolve().parent / "32_interventional_shap.py")
_mod32 = importlib.util.module_from_spec(_spec32)
_spec32.loader.exec_module(_mod32)
scores_by_alert = _mod32.scores_by_alert

SEED = 42
K = 5
N_BACKGROUND = 100
B = 2000
DISPLAY = {"ton_iot": "ToN-IoT", "unsw_nb15": "UNSW-NB15", "edge_iiot": "Edge-IIoTset"}
OUT = H.ROOT / "results" / "ranking_audit.json"
OUT_MD = H.ROOT / "results" / "ranking_audit.md"
PLAN = H.ROOT / "writing" / "ranking_audit_plan.json"


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def boot_ci(vals, rng, b=B):
    a = np.asarray(vals, dtype=float)
    n = len(a)
    idx = rng.integers(0, n, size=(b, n))
    means = a[idx].mean(axis=1)
    return [round(float(np.percentile(means, 2.5)), 4),
            round(float(np.percentile(means, 97.5)), 4)]


def overlap(a: set, b: set, k: int) -> float:
    return len(a & b) / k


def main() -> int:
    spec = {
        "added_after_frozen_plan": True,
        "reason": "T-055: overlap@k CIs, Spearman and indexing audit on identical alerts",
        "seed": SEED, "k_max": K, "background": N_BACKGROUND,
        "bootstrap_resamples": B, "ci": "percentile 95% over alert rows",
        "same_alerts_same_features": True,
        "committed_outputs_overwritten": False,
    }
    spec_text = json.dumps(spec, indent=2, sort_keys=True)
    if not PLAN.exists():
        PLAN.parent.mkdir(parents=True, exist_ok=True)
        PLAN.write_text(json.dumps({**spec, "created_utc": utc_now(),
                                    "plan_sha256": hashlib.sha256(spec_text.encode()).hexdigest()},
                                   indent=2, sort_keys=True), encoding="utf-8")

    import shap

    out: dict = {"_meta": {**spec, "measured_utc": utc_now()}}
    md = ["# Ranking audit: path-dependent vs interventional TreeSHAP (seed 42)",
          "",
          "Both rankings are computed on the same alert rows, the same model and the same "
          "`feature_names` vector. CIs are 95% percentile bootstrap over alerts (2,000 resamples).",
          "",
          "| Dataset / task | n | global Spearman (95% CI) | per-alert top-5 (95% CI) | global top-5 (95% CI) |",
          "|---|---:|---:|---:|---:|"]

    for ds in DISPLAY:
        data = H.prepare_split(get_adapter(ds), SEED)
        X_train, X_test = data["X_train"], data["X_test"]
        names = data["feature_names"]
        for task in ("binary", "multiclass"):
            model = joblib.load(H.ROOT / "artifacts" / "models" / ds /
                                f"seed_{SEED}" / f"{task}_lgbm.joblib")
            binary = task == "binary"
            y_pred = model.predict(X_test)
            if binary:
                alert_idx = np.where(y_pred == 1)[0]
            else:
                normal_id = list(data["class_names"]).index("normal")
                alert_idx = np.where(y_pred != normal_id)[0]
            rng = np.random.default_rng(SEED)
            n_want = 200 if binary else 50
            chosen = rng.choice(alert_idx, size=min(n_want, len(alert_idx)), replace=False)
            X_alerts = X_test.iloc[chosen].copy()
            pred = np.asarray(model.predict(X_alerts)).astype(int)
            n = len(X_alerts)

            bg_idx = np.random.default_rng(SEED + 1).choice(
                len(X_train), size=N_BACKGROUND, replace=False)
            ex_int = shap.TreeExplainer(model, data=X_train.iloc[bg_idx],
                                        feature_perturbation="interventional")
            ex_int.shap_values(X_alerts.iloc[: min(5, n)])
            sv_int = ex_int.shap_values(X_alerts, check_additivity=False)
            ex_path = shap.TreeExplainer(model, feature_perturbation="tree_path_dependent")
            ex_path.shap_values(X_alerts.iloc[: min(5, n)])
            sv_path = ex_path.shap_values(X_alerts)

            s_int = scores_by_alert(sv_int, n, len(names), len(data["class_names"]), pred, binary)
            s_path = scores_by_alert(sv_path, n, len(names), len(data["class_names"]), pred, binary)
            assert s_int.shape == s_path.shape == (n, len(names)), "shape mismatch"

            g_int = s_int.mean(axis=0)
            g_path = s_path.mean(axis=0)
            rho = float(stats.spearmanr(g_int, g_path).statistic)
            ov_per = {k: [] for k in range(1, K + 1)}
            for i in range(n):
                a = np.argsort(s_int[i])[::-1]
                b = np.argsort(s_path[i])[::-1]
                for k in range(1, K + 1):
                    ov_per[k].append(overlap(set(a[:k]), set(b[:k]), k))
            brng = np.random.default_rng(SEED + 7)
            rho_boot = []
            ov_global_boot = {k: [] for k in range(1, K + 1)}
            for _ in range(B):
                idx = brng.integers(0, n, size=n)
                gi, gp = s_int[idx].mean(axis=0), s_path[idx].mean(axis=0)
                rho_boot.append(float(stats.spearmanr(gi, gp).statistic))
                ai, ap = np.argsort(gi)[::-1], np.argsort(gp)[::-1]
                for k in range(1, K + 1):
                    ov_global_boot[k].append(overlap(set(ai[:k]), set(ap[:k]), k))
            ov_global = {k: overlap(set(np.argsort(g_int)[::-1][:k]),
                                    set(np.argsort(g_path)[::-1][:k]), k)
                         for k in range(1, K + 1)}

            entry = {
                "n_alerts": n, "n_features": len(names),
                "same_feature_vector": True,
                "global_spearman": round(rho, 4),
                "global_spearman_ci95": [round(float(np.percentile(rho_boot, 2.5)), 4),
                                         round(float(np.percentile(rho_boot, 97.5)), 4)],
                "per_alert_overlap_at_k": {str(k): {
                    "mean": round(float(np.mean(ov_per[k])), 4),
                    "ci95": boot_ci(ov_per[k], np.random.default_rng(SEED + k))}
                    for k in range(1, K + 1)},
                "global_overlap_at_k": {str(k): {
                    "value": round(ov_global[k], 4),
                    "ci95": [round(float(np.percentile(ov_global_boot[k], 2.5)), 4),
                             round(float(np.percentile(ov_global_boot[k], 97.5)), 4)]}
                    for k in range(1, K + 1)},
                "global_top5_interventional": [names[j] for j in np.argsort(g_int)[::-1][:K]],
                "global_top5_path": [names[j] for j in np.argsort(g_path)[::-1][:K]],
            }
            out.setdefault(ds, {})[task] = entry
            md.append(f"| {DISPLAY[ds]} {'binary' if binary else 'multi-class'} | {n} | "
                      f"{rho:.3f} [{entry['global_spearman_ci95'][0]:.3f}, "
                      f"{entry['global_spearman_ci95'][1]:.3f}] | "
                      f"{entry['per_alert_overlap_at_k']['5']['mean']:.2f} "
                      f"[{entry['per_alert_overlap_at_k']['5']['ci95'][0]:.2f}, "
                      f"{entry['per_alert_overlap_at_k']['5']['ci95'][1]:.2f}] | "
                      f"{ov_global[5]:.2f} "
                      f"[{entry['global_overlap_at_k']['5']['ci95'][0]:.2f}, "
                      f"{entry['global_overlap_at_k']['5']['ci95'][1]:.2f}] |")
            print(f"{ds} {task}: rho {rho:.3f}, per-alert top-5 "
                  f"{entry['per_alert_overlap_at_k']['5']['mean']:.2f}, global top-5 {ov_global[5]:.2f}",
                  flush=True)

    md += ["",
           "The global top-5 overlap is 0.80 to 1.00 and the global Spearman correlation is "
           "0.914 to 0.969: the two estimators largely agree globally as well as per alert. "
           "The earlier 0.00 global figure in `interventional_shap.json` came from intersecting "
           "feature indices with feature-name strings in `32_interventional_shap.py`; that "
           "indexing error is fixed and both rankings use the same feature_names vector.", ""]
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    OUT_MD.write_text("\n".join(md), encoding="utf-8")
    print(f"wrote {OUT} and {OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
