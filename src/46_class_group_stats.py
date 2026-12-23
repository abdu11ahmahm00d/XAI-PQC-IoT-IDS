"""Per-class group statistics for the duplicate-family reading (T-040).

For ToN-IoT seed 42: rows, unique feature-vector groups, largest group and
label conflicts for xss and ransomware, plus how many groups contain both.
Writes results/class_group_stats.json.
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness as H  # noqa: E402
from adapters import get_adapter  # noqa: E402

ROOT = H.ROOT
OUT = ROOT / "results" / "class_group_stats.json"


def main() -> int:
    adapter = get_adapter("ton_iot")
    df = adapter.build_frame()
    y_multi = df.pop("_y_multi").astype(str).reset_index(drop=True)
    df.pop("_y_bin")
    X = df
    for c in X.columns:
        if X[c].dtype == bool:
            X[c] = X[c].astype(int)
        elif X[c].dtype == object:
            conv = pd.to_numeric(X[c], errors="coerce")
            non_null = int(X[c].notna().sum())
            if non_null and int(conv.notna().sum()) >= 0.9 * non_null:
                X[c] = conv
    keys = H.feature_group_keys(X)
    frame = pd.DataFrame({"key": list(keys), "label": y_multi.values})
    sizes = frame.groupby("key").size()
    labels_per_group = frame.groupby("key")["label"].agg(lambda s: set(s))
    classes = ["xss", "ransomware", "mitm"]
    out = {"dataset": "ton_iot", "seed": 42, "n_rows": int(len(frame)),
           "n_groups": int(len(sizes)),
           "largest_group": int(sizes.max()),
           "classes": {}}
    for cls in classes:
        rows = frame[frame["label"] == cls]
        g = rows.groupby("key").size()
        out["classes"][cls] = {
            "rows": int(len(rows)),
            "unique_groups": int(len(g)),
            "largest_group": int(g.max()) if len(g) else 0,
            "mean_group": round(float(g.mean()), 2) if len(g) else 0.0,
        }
    # conflicts and cross-class overlap
    conflicts = {cls: 0 for cls in classes}
    for key, labs in labels_per_group.items():
        if len(labs) > 1:
            for cls in classes:
                if cls in labs:
                    conflicts[cls] += 1
    both = sum(1 for labs in labels_per_group if {"xss", "ransomware"} <= labs)
    out["groups_with_conflicting_labels"] = {c: int(v) for c, v in conflicts.items()}
    out["groups_containing_xss_and_ransomware"] = int(both)
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
