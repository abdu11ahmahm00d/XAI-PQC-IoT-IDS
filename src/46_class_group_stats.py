"""Per-class group statistics for the duplicate-family reading (T-024/T-040).

For ToN-IoT seed 42: rows, unique coarse-quantised groups, largest group and
label conflicts for xss and ransomware, plus how many groups contain both.
The exact-hash numbers are kept beside them as a reference because the coarse
keys are what the reported split now groups on. Writes
results/class_group_stats.json.
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness as H  # noqa: E402
from adapters import get_adapter  # noqa: E402

ROOT = H.ROOT
OUT = ROOT / "results" / "class_group_stats.json"
CLASSES = ["xss", "ransomware", "mitm"]


def group_stats(keys, labels) -> dict:
    frame = pd.DataFrame({"key": list(keys), "label": labels})
    sizes = frame.groupby("key").size()
    labels_per_group = frame.groupby("key")["label"].agg(lambda s: set(s))
    out = {
        "n_groups": int(len(sizes)),
        "largest_group": int(sizes.max()),
        "classes": {},
    }
    for cls in CLASSES:
        rows = frame[frame["label"] == cls]
        g = rows.groupby("key").size()
        out["classes"][cls] = {
            "rows": int(len(rows)),
            "unique_groups": int(len(g)),
            "largest_group": int(g.max()) if len(g) else 0,
            "mean_group": round(float(g.mean()), 2) if len(g) else 0.0,
        }
    conflicts = {cls: 0 for cls in CLASSES}
    for labs in labels_per_group:
        if len(labs) > 1:
            for cls in CLASSES:
                if cls in labs:
                    conflicts[cls] += 1
    out["groups_with_conflicting_labels"] = {c: int(v) for c, v in conflicts.items()}
    out["groups_containing_xss_and_ransomware"] = int(
        sum(1 for labs in labels_per_group if {"xss", "ransomware"} <= labs)
    )
    return out


def main() -> int:
    adapter = get_adapter("ton_iot")
    X, _, y_multi = H.clean_frame(adapter)
    coarse = group_stats(H.coarse_group_keys(X), y_multi.values)
    exact = group_stats(H.feature_group_keys(X), y_multi.values)
    out = {
        "dataset": "ton_iot",
        "seed": 42,
        "n_rows": int(len(y_multi)),
        "group_key": "coarse_quantile_q20_c32",
        "group_params": {
            "group_max_card": H.GROUP_MAX_CARD,
            "quantile_bins": H.GROUP_QUANTILE_BINS,
        },
        **coarse,
        "exact_reference": {"group_key": "exact_feature_hash", **exact},
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
