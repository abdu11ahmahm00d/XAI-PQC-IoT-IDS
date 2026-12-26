#!/usr/bin/env python3
"""Random-split versus coarse-grouped-split detection comparison.

Reads the archived random-split findings (the pre-grouping archive beside the
paper folder) and the current grouped-split findings, and writes the table
quoted in Section 4.2. Multi-class metric is macro-F1; binary is F1. Same seeds
and hyperparameters; only the split changed.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RANDOM = ROOT.parent / "_pre_grouped_archive" / "results" / "findings_all.json"
GROUPED = ROOT / "results" / "findings_all.json"
OUT = ROOT / "results" / "random_vs_grouped.md"
DISPLAY = {"ton_iot": "ToN-IoT", "unsw_nb15": "UNSW-NB15", "edge_iiot": "Edge-IIoTset"}
TASKS = [("binary", "f1"), ("multiclass", "macro_f1")]
MODELS = ["LightGBM", "RandomForest"]


def main() -> int:
    if not RANDOM.exists():
        raise SystemExit(f"missing random-split archive: {RANDOM}")
    rnd = json.loads(RANDOM.read_text(encoding="utf-8"))
    grp = json.loads(GROUPED.read_text(encoding="utf-8"))
    lines = [
        "# Random versus grouped split (8 seeds, mean +/- SD)",
        "",
        "Random split from `_pre_grouped_archive/results/findings_all.json`; grouped split",
        "from `results/findings_all.json`. Multi-class metric is macro-F1; binary is F1.",
        "Same seeds and hyperparameters; only the split changed.",
        "",
        "| Dataset | Task | Model | Random | Grouped | Change |",
        "|---|---|---|---:|---:|---:|",
    ]
    for ds in ("ton_iot", "unsw_nb15", "edge_iiot"):
        for task, metric in TASKS:
            for model in MODELS:
                key = f"{task}/{model}"
                a = rnd[ds]["by_task_model"][key][metric]
                b = grp[ds]["by_task_model"][key][metric]
                lines.append(
                    f"| {DISPLAY[ds]} | {task} | {model.replace('RandomForest', 'Random Forest')} | "
                    f"{a['mean']:.4f} +/- {a['sd']:.4f} | {b['mean']:.4f} +/- {b['sd']:.4f} | "
                    f"{b['mean'] - a['mean']:+.4f} |"
                )
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
