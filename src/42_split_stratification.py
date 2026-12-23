"""Split-stratification sensitivity (T-025).

Compares the greedy class-balanced grouped split used in the paper with
sklearn's StratifiedGroupKFold on the same groups and labels, measuring how
far each per-class test share departs from the nominal 20%. Writes
results/split_stratification.json.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness as H  # noqa: E402
from adapters import get_adapter  # noqa: E402

ROOT = H.ROOT
OUT = ROOT / "results" / "split_stratification.json"
SEED = 42


def clean_frame(ds):
    adapter = get_adapter(ds)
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
    return adapter, X, y_multi


def shares(y, index, names):
    counts = np.bincount(np.asarray(y)[index], minlength=len(names))
    return counts / counts.sum()


def deviation(frac, overall):
    return float(np.max(np.abs(frac - overall)))


def main() -> int:
    out = {}
    for ds in ("ton_iot", "unsw_nb15", "edge_iiot"):
        _, X, y_multi = clean_frame(ds)
        names = sorted(y_multi.unique())
        codes = pd.Categorical(y_multi, categories=names).codes
        keys = H.feature_group_keys(X)
        tr, te, fold, frac, n_groups = H.grouped_folds(keys, y_multi, SEED)
        overall = shares(codes, np.arange(len(codes)), names)
        greedy = shares(codes, te, names)

        best = None
        gk = np.asarray(keys)
        sgk = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEED)
        for k, (tr2, te2) in enumerate(sgk.split(X, codes, groups=gk)):
            f = len(te2) / len(X)
            if best is None or abs(f - 0.2) < abs(best[0] - 0.2):
                best = (f, te2)
        alt = shares(codes, best[1], names)

        out[ds] = {
            "n_groups": int(n_groups), "test_fraction": round(float(frac), 4),
            "greedy_max_abs_deviation": round(deviation(greedy, overall), 4),
            "sgkf_max_abs_deviation": round(deviation(alt, overall), 4),
            "greedy_worst_class": names[int(np.argmax(np.abs(greedy - overall)))],
            "sgkf_worst_class": names[int(np.argmax(np.abs(alt - overall)))],
            "greedy_shares": {c: round(float(v), 3) for c, v in zip(names, greedy)},
            "sgkf_shares": {c: round(float(v), 3) for c, v in zip(names, alt)},
        }
        print(f"{ds}: greedy max dev {out[ds]['greedy_max_abs_deviation']:.3f}, "
              f"SGKF {out[ds]['sgkf_max_abs_deviation']:.3f} "
              f"({out[ds]['greedy_worst_class']} vs {out[ds]['sgkf_worst_class']})", flush=True)
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
