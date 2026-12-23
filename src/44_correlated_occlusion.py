"""Correlated-group occlusion (T-034).

Single-feature occlusion leaves redundant carriers in place, so a small
probability drop can mean redundancy rather than irrelevance. For ToN-IoT
binary seed 42 this compares occluding the top-5 features alone with
occluding each top-5 feature together with every partner correlated above
0.9 on the training rows. Writes results/correlated_occlusion.json.
"""
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import shap

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness as H  # noqa: E402
from adapters import get_adapter  # noqa: E402

ROOT = H.ROOT
OUT = ROOT / "results" / "correlated_occlusion.json"
K = 5
N_ALERTS = 200
R_THRESHOLD = 0.9


def occlusion_stats(model, X_base, X_occ):
    base = model.predict_proba(X_base)
    occ = model.predict_proba(X_occ)
    cls = base.argmax(axis=1)
    n = len(base)
    b = base[np.arange(n), cls]
    o = occ[np.arange(n), cls]
    return {"mean_probability_drop": round(float(np.mean(b - o)), 6),
            "flip_rate": round(float(np.mean(occ.argmax(axis=1) != cls)), 6)}


def main() -> int:
    data = H.prepare_split(get_adapter("ton_iot"), 42)
    model = joblib.load(ROOT / "artifacts" / "models" / "ton_iot" / "seed_42" / "binary_lgbm.joblib")
    X_test, feature_names = data["X_test"], data["feature_names"]
    y_pred = model.predict(X_test)
    alert_idx = np.where(y_pred == 1)[0]
    rng = np.random.default_rng(42)
    chosen = rng.choice(alert_idx, size=min(N_ALERTS, len(alert_idx)), replace=False)
    X_alerts = X_test.iloc[chosen].copy()

    corr = pd.DataFrame(np.asarray(data["X_train"], dtype=float), columns=feature_names).corr().abs()
    partners = {i: [j for j in range(len(feature_names)) if j != i and corr.iloc[i, j] > R_THRESHOLD]
                for i in range(len(feature_names))}

    explainer = shap.TreeExplainer(model)
    sv = explainer.shap_values(X_alerts)
    arr = np.asarray(sv)
    scores = np.abs(arr[:, :, -1]) if arr.ndim == 3 else np.abs(arr)
    median_vec = H.occlusion_replacement(data)

    X_single = X_alerts.to_numpy(dtype=float).copy()
    X_group = X_alerts.to_numpy(dtype=float).copy()
    group_sizes = []
    for i in range(len(X_alerts)):
        top = np.argsort(scores[i])[::-1][:K]
        group = set(int(j) for j in top)
        for j in top:
            group.update(partners[int(j)])
        group_sizes.append(len(group))
        for j in top:
            X_single[i, j] = median_vec[j]
        for j in group:
            X_group[i, j] = median_vec[j]

    rng2 = np.random.default_rng(777)
    X_rand = X_alerts.to_numpy(dtype=float).copy()
    for i in range(len(X_alerts)):
        for j in rng2.choice(len(feature_names), size=K, replace=False):
            X_rand[i, j] = median_vec[j]

    def frame(a):
        return pd.DataFrame(a, columns=feature_names, index=X_alerts.index)

    out = {
        "dataset": "ton_iot", "task": "binary", "seed": 42, "n_alerts": len(X_alerts),
        "correlation_threshold": R_THRESHOLD,
        "mean_group_size": round(float(np.mean(group_sizes)), 2),
        "max_group_size": int(max(group_sizes)),
        "single": occlusion_stats(model, X_alerts, frame(X_single)),
        "group": occlusion_stats(model, X_alerts, frame(X_group)),
        "random": occlusion_stats(model, X_alerts, frame(X_rand)),
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
