"""Tree-complexity accounting for the cost story (T-048).

Reports, per dataset (seed 42, multi-class LightGBM), the trees per output,
mean leaves and mean depth, and the product T*L*D^2 that TreeSHAP cost should
follow, beside the measured all-class ms/alert. Writes
results/tree_complexity.json.
"""
import json
import sys
from pathlib import Path

import joblib
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness as H  # noqa: E402

ROOT = H.ROOT
OUT = ROOT / "results" / "tree_complexity.json"


def depth_of(node) -> int:
    if "leaf_index" in node or "leaf_value" in node:
        return 0
    return 1 + max(depth_of(node["left_child"]), depth_of(node["right_child"]))


def main() -> int:
    out = {}
    for ds in ("ton_iot", "unsw_nb15", "edge_iiot"):
        model = joblib.load(ROOT / "artifacts" / "models" / ds / "seed_42" / "multiclass_lgbm.joblib")
        dump = model.booster_.dump_model()
        n_classes = int(dump["num_class"])
        trees = dump["tree_info"]
        leaves = [t["num_leaves"] for t in trees]
        depths = [depth_of(t["tree_structure"]) for t in trees]
        per_output = len(trees) // n_classes
        cost = json.loads((ROOT / "results" / "xai_cost_protocol" / ds / "seed_42" / "multiclass.json")
                          .read_text(encoding="utf-8"))
        out[ds] = {
            "n_classes": n_classes,
            "trees_total": len(trees),
            "trees_per_output": int(per_output),
            "mean_leaves": round(float(np.mean(leaves)), 2),
            "mean_depth": round(float(np.mean(depths)), 2),
            "tld2": round(per_output * float(np.mean(leaves)) * float(np.mean(depths)) ** 2, 1),
            "measured_all_ms": round(float(cost["shap_all_classes_ms_per_alert"]), 2),
        }
    order_tld2 = sorted(out, key=lambda d: out[d]["tld2"])
    order_meas = sorted(out, key=lambda d: out[d]["measured_all_ms"])
    out["_order_by_tld2"] = order_tld2
    out["_order_by_measured"] = order_meas
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
