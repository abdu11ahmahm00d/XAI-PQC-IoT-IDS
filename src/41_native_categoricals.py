"""Native categoricals versus ordinal encoding (T-022).

LightGBM can treat integer-coded categorical columns as categorical
partitions instead of ordered thresholds. This fits both ways on the same
grouped split (seed 42, multi-class) and compares macro-F1 and the top-5
global SHAP ranking. Writes results/native_categoricals.json.
"""
import json
import sys
from pathlib import Path

import numpy as np
import shap
from lightgbm import LGBMClassifier
from sklearn.metrics import f1_score

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness as H  # noqa: E402
from adapters import get_adapter  # noqa: E402

ROOT = H.ROOT
OUT = ROOT / "results" / "native_categoricals.json"


def fit_score(data, cat_idx):
    kw = dict(n_estimators=200, n_jobs=H.THREADS, random_state=42,
              verbose=-1, class_weight="balanced",
              **{k: v for k, v in H.LGBM_COMMON.items() if k not in ("n_estimators", "class_weight")})
    if cat_idx:
        kw["categorical_feature"] = cat_idx
    m = LGBMClassifier(**kw)
    m.fit(data["X_train"], data["y_multi_train"])
    f1 = f1_score(data["y_multi_test"], m.predict(data["X_test"]), average="macro")
    return m, f1


def top5(model, data):
    X = data["X_test"].iloc[:200]
    ex = shap.TreeExplainer(model)
    sv = ex.shap_values(X)
    arr = np.abs(np.stack(sv, axis=2)) if isinstance(sv, list) else np.abs(np.asarray(sv))
    if arr.ndim == 3:
        imp = arr.mean(axis=(0, 2))
    else:
        imp = arr.mean(axis=0)
    order = np.argsort(imp)[::-1][:5]
    return [data["feature_names"][j] for j in order]


def main() -> int:
    out = {}
    for ds in ("ton_iot", "unsw_nb15", "edge_iiot"):
        data = H.prepare_split(get_adapter(ds), 42)
        cat_idx = [data["feature_names"].index(c) for c in data["cat_cols"]]
        m_ord, f_ord = fit_score(data, [])
        m_cat, f_cat = fit_score(data, cat_idx)
        t_ord, t_cat = top5(m_ord, data), top5(m_cat, data)
        overlap = len(set(t_ord) & set(t_cat)) / 5
        out[ds] = {"n_categoricals": len(cat_idx), "macro_f1_ordinal": round(f_ord, 4),
                "macro_f1_native": round(f_cat, 4), "delta": round(f_cat - f_ord, 4),
                "top5_overlap": round(overlap, 2),
                "top5_ordinal": t_ord, "top5_native": t_cat}
        print(f"{ds}: ordinal {f_ord:.4f} native {f_cat:.4f} delta {f_cat - f_ord:+.4f} "
              f"top5 overlap {overlap:.1f}", flush=True)
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
