"""Null reference for the model-randomisation Spearman (T-033).

Leaf-value shuffling keeps splits and covers, so a high rho can be expected
by construction. This computes the null band: rho between independent leaf
randomisations of the same model, compared with rho of the original model
against each randomisation, on ToN-IoT multi-class seed 42.
Writes results/shap_null_reference.json.
"""
import importlib.util
import json
import sys
from pathlib import Path

import joblib
import numpy as np
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness as H  # noqa: E402
from adapters import get_adapter  # noqa: E402

ROOT = H.ROOT
OUT = ROOT / "results" / "shap_null_reference.json"
N_RANDOMISATIONS = 20
N_ALERTS = 200


def load_six():
    spec = importlib.util.spec_from_file_location("faith", Path(__file__).resolve().parent / "06_xai_faithfulness.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main() -> int:
    faith = load_six()
    data = H.prepare_split(get_adapter("ton_iot"), 42)
    model = joblib.load(ROOT / "artifacts" / "models" / "ton_iot" / "seed_42" / "multiclass_lgbm.joblib")
    X_test = data["X_test"]
    y_pred = model.predict(X_test)
    normal_id = list(data["class_names"]).index("normal")
    alert_idx = np.where(y_pred != normal_id)[0]
    rng = np.random.default_rng(42)
    chosen = rng.choice(alert_idx, size=min(N_ALERTS, len(alert_idx)), replace=False)
    X_alerts = X_test.iloc[chosen]

    base = faith.importance_vector(model, X_alerts, data["feature_names"], data["class_names"], "multiclass")
    vecs = []
    rho_orig = []
    for s in range(N_RANDOMISATIONS):
        rb = faith.randomise_leaf_values(model, 1000 + s)
        v = faith.importance_vector(rb, X_alerts, data["feature_names"], data["class_names"], "multiclass")
        vecs.append(v)
        rho_orig.append(float(spearmanr(base, v).statistic))
    rho_null = [float(spearmanr(vecs[i], vecs[i + 1]).statistic) for i in range(len(vecs) - 1)]

    out = {
        "dataset": "ton_iot", "task": "multiclass", "seed": 42,
        "n_randomisations": N_RANDOMISATIONS,
        "rho_original_vs_randomised": {"mean": round(float(np.mean(rho_orig)), 4),
                                       "min": round(float(np.min(rho_orig)), 4),
                                       "max": round(float(np.max(rho_orig)), 4)},
        "rho_null_between_randomisations": {"mean": round(float(np.mean(rho_null)), 4),
                                            "sd": round(float(np.std(rho_null, ddof=1)), 4),
                                            "p05": round(float(np.percentile(rho_null, 5)), 4),
                                            "max": round(float(np.max(rho_null)), 4)},
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
