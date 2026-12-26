"""Split stratification report (T-024/T-025).

Reports, for the coarse-quantised grouped split with class-weighted K-fold
placement, the per-class test inclusion fraction (test rows of class c divided
by all rows of class c) against the nominal 0.20, the per-class train counts,
the largest coarse group, and a sensitivity check against sklearn's
StratifiedGroupKFold on the same coarse groups at seed 42. All eight master
seeds are reported. Writes results/split_stratification.json.
"""
from __future__ import annotations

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
SEEDS = [42, 123, 2024, 7, 13, 19, 2025, 2026]
NOMINAL = 1.0 / H.N_FOLDS


def class_report(codes, totals, names, te_idx):
    test_counts = np.bincount(codes[te_idx], minlength=len(names))
    fracs = test_counts / totals
    devs = np.abs(fracs - NOMINAL)
    worst = int(np.argmax(devs))
    classes = {}
    for i, c in enumerate(names):
        classes[c] = {
            "total_rows": int(totals[i]),
            "train_rows": int(totals[i] - test_counts[i]),
            "test_rows": int(test_counts[i]),
            "test_inclusion_fraction": round(float(fracs[i]), 6),
            "abs_deviation": round(float(devs[i]), 6),
        }
    return {
        "max_abs_deviation": round(float(devs.max()), 6),
        "worst_class": names[worst],
        "classes": classes,
    }


def main() -> int:
    out = {
        "_meta": {
            "seeds": SEEDS,
            "n_folds": H.N_FOLDS,
            "nominal_share": round(NOMINAL, 4),
            "split_mode": H.SPLIT_MODE,
            "group_params": {
                "group_max_card": H.GROUP_MAX_CARD,
                "quantile_bins": H.GROUP_QUANTILE_BINS,
            },
            "metric": (
                "per-class test inclusion fraction = test rows of class c / all rows "
                "of class c; deviation from nominal 0.20"
            ),
        }
    }
    for ds in ("ton_iot", "unsw_nb15", "edge_iiot"):
        adapter = get_adapter(ds)
        X, y_bin, y_multi = H.clean_frame(adapter)
        names = sorted(y_multi.unique())
        codes = pd.Categorical(y_multi, categories=names).codes
        totals = np.bincount(codes, minlength=len(names))
        keys = H.coarse_group_keys(X)
        key_counts = keys.value_counts()
        n_groups = int(len(key_counts))
        largest = int(key_counts.iloc[0])
        n_rows = int(len(X))

        per_seed = {}
        for seed in SEEDS:
            tr, te, fold, frac, ng = H.grouped_folds(y_multi, keys, seed)
            entry = class_report(codes, totals, names, te)
            entry.update({
                "test_fold": int(fold),
                "test_fraction": round(float(frac), 6),
                "n_groups": int(ng),
                "n_test": int(len(te)),
                "n_train": int(len(tr)),
            })
            per_seed[str(seed)] = entry
            print(
                f"{ds} seed {seed}: test {frac:.4f}, max class dev "
                f"{entry['max_abs_deviation']:.4f} ({entry['worst_class']})",
                flush=True,
            )

        # Sensitivity: sklearn StratifiedGroupKFold on the same coarse groups,
        # seed 42, fold whose row fraction is closest to 0.20.
        gk = np.asarray(keys)
        sgk = StratifiedGroupKFold(n_splits=H.N_FOLDS, shuffle=True, random_state=SEEDS[0])
        best = None
        for _, te2 in sgk.split(X, codes, groups=gk):
            f = len(te2) / n_rows
            if best is None or abs(f - 0.20) < abs(best[0] - 0.20):
                best = (f, te2)
        sgkf = class_report(codes, totals, names, best[1])
        sgkf["test_fraction"] = round(float(best[0]), 6)

        devs = [e["max_abs_deviation"] for e in per_seed.values()]
        out[ds] = {
            "n_rows": n_rows,
            "n_groups": n_groups,
            "largest_group_rows": largest,
            "largest_group_fraction": round(largest / n_rows, 6),
            "max_abs_deviation_seed42": per_seed["42"]["max_abs_deviation"],
            "worst_class_seed42": per_seed["42"]["worst_class"],
            "max_abs_deviation_across_seeds": [round(float(min(devs)), 6),
                                               round(float(max(devs)), 6)],
            "per_seed": per_seed,
            "stratified_group_kfold_seed42": sgkf,
        }
        print(
            f"{ds}: {n_groups} coarse groups, largest {largest / n_rows:.3f} of rows; "
            f"seed-42 max class dev {out[ds]['max_abs_deviation_seed42']:.4f} "
            f"({out[ds]['worst_class_seed42']}), across seeds "
            f"{out[ds]['max_abs_deviation_across_seeds']}; SGKF "
            f"{sgkf['max_abs_deviation']:.4f} ({sgkf['worst_class']})",
            flush=True,
        )
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
