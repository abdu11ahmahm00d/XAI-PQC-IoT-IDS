"""proto/service ablation (T-020): are they just port proxies?

For each dataset at seed 42, multi-class: fit LightGBM on the full retained
feature set, then on the same set with proto and service removed, and
report the macro-F1 change. A large change would mean these columns carry
the information of the dropped port fields.

Writes results/proto_service_ablation.json.
"""
import json
import sys
from pathlib import Path

from lightgbm import LGBMClassifier
from sklearn.metrics import f1_score

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness as H  # noqa: E402
from adapters import get_adapter  # noqa: E402

ROOT = H.ROOT
OUT = ROOT / "results" / "proto_service_ablation.json"


def fit_score(X_tr, y_tr, X_te, y_te):
    m = LGBMClassifier(n_estimators=200, n_jobs=H.THREADS, random_state=42,
                       verbose=-1, class_weight="balanced", **{k: v for k, v in H.LGBM_COMMON.items()
                       if k not in ("n_estimators", "class_weight")})
    m.fit(X_tr, y_tr)
    return f1_score(y_te, m.predict(X_te), average="macro")


def main() -> int:
    out = {}
    for ds in ("ton_iot", "unsw_nb15", "edge_iiot"):
        data = H.prepare_split(get_adapter(ds), 42)
        X_tr, X_te = data["X_train"], data["X_test"]
        y_tr, y_te = data["y_multi_train"], data["y_multi_test"]
        keep = [c for c in X_tr.columns if c not in ("proto", "service")]
        full = fit_score(X_tr, y_tr, X_te, y_te)
        ablated = fit_score(X_tr[keep], y_tr, X_te[keep], y_te)
        out[ds] = {"macro_f1_full": round(full, 4), "macro_f1_without_proto_service": round(ablated, 4),
                   "delta": round(full - ablated, 4),
                   "n_features_full": int(X_tr.shape[1]), "n_features_ablated": len(keep)}
        print(f"{ds}: full {full:.4f} ablated {ablated:.4f} delta {full - ablated:+.4f}", flush=True)
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
