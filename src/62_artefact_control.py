#!/usr/bin/env python3
"""T-054 control: separate feature removal from the split change.

`58_artefact_feature_audit.py` drops the transport-artefact columns before the
grouped split, so both the feature set and the split change. This control keeps
the original split (group keys computed on the full feature set) and removes the
same columns only from the training and test matrices. If performance collapses
here too, the artefact fields carried the signal; if it stays high, the collapse
in the main rerun came from the coarser grouping instead.

Writes results/artefact_split_control.json/.md.
"""
from __future__ import annotations

import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

import harness as H  # noqa: E402
from adapters import edge_iiot  # noqa: E402
from artefact_list import DROP_ARTEFACT  # noqa: E402

ROOT = H.ROOT
OUT = ROOT / "results" / "artefact_split_control.json"
OUT_MD = ROOT / "results" / "artefact_split_control.md"
SEEDS = [42, 123, 2024]


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main() -> int:
    runs = []
    for seed in SEEDS:
        data = H.prepare_split(edge_iiot, seed)
        drop = [c for c in DROP_ARTEFACT if c in data["feature_names"]]
        for task in ("binary", "multiclass"):
            ytr = data["y_bin_train"] if task == "binary" else data["y_multi_train"]
            yte = data["y_bin_test"] if task == "binary" else data["y_multi_test"]
            for kind in ("lgbm", "rf"):
                Xtr = data["X_train"].drop(columns=drop)
                Xte = data["X_test"].drop(columns=drop)
                model = H.build_model(kind, task, seed)
                t0 = time.perf_counter()
                model.fit(Xtr, ytr)
                y_pred = model.predict(Xte)
                metrics = H.evaluate(yte, y_pred, binary=(task == "binary"))
                runs.append({"seed": seed, "task": task,
                             "model": "RandomForest" if kind == "rf" else "LightGBM",
                             "n_features": int(Xtr.shape[1]),
                             "train_seconds": round(time.perf_counter() - t0, 2),
                             **{k: round(v, 6) for k, v in metrics.items()}})
                print(f"seed {seed} {task} {kind} macro_f1={metrics['macro_f1']:.4f}",
                      flush=True)

    summary = {}
    base = pd.read_csv(ROOT / "results" / "runs.csv")
    base = base[(base["dataset"] == "edge_iiot") & (base["seed"].isin(SEEDS))]
    for task in ("binary", "multiclass"):
        for model in ("LightGBM", "RandomForest"):
            sel = [r for r in runs if r["task"] == task and r["model"] == model]
            v = [r["macro_f1"] for r in sel]
            b = base[(base["task"] == task) & (base["model"] == model)].sort_values("seed")
            by_seed = {int(r["seed"]): r["macro_f1"] for r in b.itertuples()}
            deltas = [r["macro_f1"] - by_seed[r["seed"]] for r in sel if r["seed"] in by_seed]
            summary[f"{task}_{model}"] = {
                "macro_f1_mean": round(float(np.mean(v)), 6),
                "macro_f1_sd": round(float(np.std(v, ddof=1)), 6),
                "baseline_macro_f1_mean": round(float(np.mean(list(by_seed.values()))), 6),
                "paired_delta_mean": round(float(np.mean(deltas)), 6) if deltas else None,
                "paired_delta_min": round(float(np.min(deltas)), 6) if deltas else None,
                "paired_delta_max": round(float(np.max(deltas)), 6) if deltas else None,
                "n": len(v),
            }
    out = {"_meta": {"measured_utc": utc_now(), "seeds": SEEDS,
                     "note": "original grouped split kept (keys from all features); "
                             "artefact columns removed only from the model matrices"},
           "summary": summary, "runs": runs}
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    md = ["# Artefact removal on the original split (control)", "",
          "Same grouped splits as the reported run; the artefact columns are dropped from the "
          "model matrices only, so the split is unchanged. Deltas are paired by seed against "
          "the reported run for the same three seeds.", "",
          "| Task / model | Macro-F1 (artefacts dropped, same split) | Reported | Paired delta |",
          "|---|---:|---:|---:|"]
    for key, s in summary.items():
        d = "" if s["paired_delta_mean"] is None else f"{s['paired_delta_mean']:+.4f}"
        md.append(f"| {key} | {s['macro_f1_mean']:.4f} \u00b1 {s['macro_f1_sd']:.4f} | "
                  f"{s['baseline_macro_f1_mean']:.4f} | {d} |")
    md.append("")
    OUT_MD.write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
