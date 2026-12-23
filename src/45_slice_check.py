"""Verify the one-output slice on every saved multi-class model (T-031).

The cost protocol's alerted-class attribution uses a one-output slice of the
LightGBM ensemble. This checks the slice against the full model for 50 test
rows of each dataset/seed model, all classes, and records the maximum
absolute difference. Writes results/slice_equivalence.json.
"""
import importlib.util
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import shap

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness as H  # noqa: E402
from adapters import get_adapter  # noqa: E402

ROOT = H.ROOT
OUT = ROOT / "results" / "slice_equivalence.json"
N_ROWS = 50


def load_cost_module():
    spec = importlib.util.spec_from_file_location("cost19", Path(__file__).resolve().parent / "19_explanation_cost.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def as_arr(sv, n_classes, n_rows):
    if isinstance(sv, list):
        return np.stack([np.asarray(x) for x in sv], axis=2)  # (n, f, c)
    arr = np.asarray(sv)
    if arr.ndim == 3 and arr.shape[0] == n_classes and arr.shape[1] == n_rows:
        return arr.transpose(1, 2, 0)
    return arr


def main() -> int:
    cost19 = load_cost_module()
    out = {}
    for ds in ("ton_iot", "unsw_nb15", "edge_iiot"):
        data = H.prepare_split(get_adapter(ds), 42)
        model = joblib.load(ROOT / "artifacts" / "models" / ds / "seed_42" / "multiclass_lgbm.joblib")
        booster = model.booster_
        n_classes = len(model.classes_)
        X = data["X_test"].sample(N_ROWS, random_state=0)
        full = as_arr(shap.TreeExplainer(booster, feature_perturbation="tree_path_dependent").shap_values(X),
                      n_classes, len(X))
        worst = 0.0
        for c in range(n_classes):
            sliced = cost19.slice_booster(booster, n_classes, c)
            sv = np.asarray(shap.TreeExplainer(sliced, feature_perturbation="tree_path_dependent").shap_values(X))
            worst = max(worst, float(np.max(np.abs(sv - full[:, :, c]))))
        out[ds] = {"n_classes": int(n_classes), "n_rows": int(len(X)), "max_abs_diff": worst}
        print(f"{ds}: classes {n_classes}, max abs diff {worst:.2e}", flush=True)
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
