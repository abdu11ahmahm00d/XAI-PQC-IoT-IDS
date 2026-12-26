#!/usr/bin/env python3
"""Resumable rerun of the split-dependent pipeline under the coarse split.

T-024/T-025 replaced the exact-hash grouped split with a coarse-quantised,
class-stratified group split (writing/coarse_stratified_split_plan.json). Every
step below is skipped when its output already exists (or already carries the
new split_mode), so the job can be stopped and relaunched at any point. With
--budget-minutes > 0 it exits early with BUDGET_REACHED so a caller can
relaunch instead of being killed mid-step; 0 means no budget limit.
"""
from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
FIG = ROOT / "figures"
LOG = ROOT / "_rerun_coarse.log"

SPLIT_MODE = "grouped_coarse_hash_stratified"
DATASETS = ["ton_iot", "unsw_nb15", "edge_iiot"]
SEEDS = [42, 123, 2024, 7, 13, 19, 2025, 2026]
TASKS = ["binary", "multiclass"]
FAIR_MODELS = ["RandomForest", "RandomForest-pruned", "ExtraTrees", "LightGBM", "XGBoost"]

START = time.time()


def log(msg: str) -> None:
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")
    print(line, flush=True)


def run(label: str, args: list[str]) -> bool:
    log("START " + label)
    t0 = time.time()
    p = subprocess.run(
        [sys.executable, "-W", "ignore", *args],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    dt = time.time() - t0
    with LOG.open("a", encoding="utf-8") as fh:
        if p.stdout:
            fh.write(p.stdout if p.stdout.endswith("\n") else p.stdout + "\n")
        if p.stderr:
            fh.write(p.stderr if p.stderr.endswith("\n") else p.stderr + "\n")
    if p.returncode != 0:
        log(f"ERROR exit {p.returncode} ({dt:.0f}s) {label}")
        return False
    log(f"OK ({dt:.0f}s) {label}")
    return True


# ---------------------------------------------------------------- checks
def json_ok(p: Path) -> bool:
    """A JSON output counts as done only if it parses (a full disk can leave 0 bytes)."""
    if not p.exists():
        return False
    try:
        json.loads(p.read_text(encoding="utf-8"))
        return True
    except Exception:
        return False


def read_csv_dicts(p: Path) -> list[dict]:
    if not p.exists():
        return []
    try:
        with p.open("r", encoding="utf-8", newline="") as fh:
            return list(csv.DictReader(fh))
    except Exception:
        return []


def seed_done(ds: str, s: int) -> bool:
    p = RES / ds / f"seed_{s}" / "seed_metrics.json"
    if not json_ok(p):
        return False
    try:
        m = json.loads(p.read_text(encoding="utf-8"))
        return m.get("split_mode") == SPLIT_MODE
    except Exception:
        return False


def all_seeds_done() -> bool:
    return all(seed_done(d, s) for d in DATASETS for s in SEEDS)


def cost_done(ds: str, s: int, t: str) -> bool:
    return json_ok(RES / "xai_cost_protocol" / ds / f"seed_{s}" / f"{t}.json")


def cost_ds_done(ds: str) -> bool:
    return all(cost_done(ds, s, t) for s in SEEDS for t in TASKS)


def cost_all_done() -> bool:
    return all(cost_ds_done(d) for d in DATASETS)


def rf_cost_done(t: str) -> bool:
    return json_ok(RES / "rf_explainer_cost" / f"paired_ton_iot_{t}.json")


def alert_done(ds: str, s: int, t: str) -> bool:
    return json_ok(RES / "alert_protocol" / ds / f"seed_{s}" / f"{t}.json")


def alert_all_done() -> bool:
    return all(alert_done(d, s, t) for d in DATASETS for s in SEEDS for t in TASKS)


def faith_done(ds: str, s: int, t: str) -> bool:
    return json_ok(RES / "xai_faithfulness" / ds / f"seed_{s}" / f"{t}.json")


def local_done(ds: str, s: int, t: str) -> bool:
    return json_ok(RES / "xai_local_faithfulness" / ds / f"seed_{s}" / f"{t}.json")


def deletion_done(ds: str, s: int, t: str) -> bool:
    return json_ok(RES / "xai_deletion_curves" / ds / f"seed_{s}" / f"{t}.json")


def fair_done(ds: str, s: int, t: str) -> bool:
    rows = read_csv_dicts(RES / "fair_baselines.csv")
    ids = {r.get("run_id") for r in rows}
    wanted = {f"{ds}_s{s}_{t}_{m}" for m in FAIR_MODELS}
    return wanted.issubset(ids)


def all_fair_done() -> bool:
    return all(fair_done(d, s, t) for d in DATASETS for s in SEEDS for t in TASKS)


def attrib_done(ds: str, s: int, t: str) -> bool:
    return json_ok(RES / "xai_attribution_baselines" / ds / f"seed_{s}" / f"{t}.json")


def all_attrib_done() -> bool:
    return all(attrib_done(d, s, t) for d in DATASETS for s in SEEDS for t in TASKS)


def mlp_rows() -> int:
    return len(read_csv_dicts(RES / "mlp_baseline.csv"))


def size_sweep_count(ds: str) -> int:
    return sum(1 for r in read_csv_dicts(RES / "size_sweep.csv")
               if r.get("dataset") == ds)


# ---------------------------------------------------------------- partial-output prep
def prep_strip_size_sweep(ds: str) -> None:
    """Drop partial rows for one dataset before rerunning its sweep (script appends)."""
    p = RES / "size_sweep.csv"
    if not p.exists():
        return
    rows = read_csv_dicts(p)
    n = sum(1 for r in rows if r.get("dataset") == ds)
    if 0 < n < 20:
        log(f"prep: stripping {n} partial size_sweep rows for {ds}")
        keep = [r for r in rows if r.get("dataset") != ds]
        fields = ["dataset", "task", "learner", "setting", "macro_f1", "size_mb", "fit_s"]
        with p.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            for r in keep:
                w.writerow({k: r.get(k, "") for k in fields})


def prep_reset_partial(path: Path, expected: int, label: str) -> None:
    """Reset a partial append-only CSV so a rerun starts clean for that script."""
    if not path.exists():
        return
    rows = read_csv_dicts(path)
    if 0 < len(rows) < expected:
        log(f"prep: removing partial {label} ({len(rows)}/{expected} rows)")
        path.unlink()


def prep_variance() -> None:
    prep_reset_partial(RES / "variance_decomposition.csv", 54, "variance_decomposition")


def prep_equal_budget() -> None:
    prep_reset_partial(RES / "equal_budget_tuning.csv", 27, "equal_budget_tuning")


PREP = {
    **{f"size_sweep {d}": (lambda d=d: prep_strip_size_sweep(d)) for d in DATASETS},
    "variance_decomposition": prep_variance,
    "equal_budget_tuning": prep_equal_budget,
}


# ---------------------------------------------------------------- steps
def build_steps() -> list[tuple[str, list[str]]]:
    steps: list[tuple[str, list[str]]] = []

    # 1. Split diagnostics first: they run directly off the split code and
    #    verify T-024/T-025 before the expensive benchmark starts.
    if not json_ok(RES / "split_stratification.json"):
        steps.append(("split_stratification", ["src/42_split_stratification.py"]))
    if not json_ok(RES / "class_group_stats.json"):
        steps.append(("class_group_stats", ["src/46_class_group_stats.py"]))
    if not json_ok(RES / "near_duplicate.json"):
        steps.append(("near_duplicate", ["src/40_near_duplicate.py"]))

    # 2. Main eight-seed benchmark (24 runs).
    for d in DATASETS:
        for s in SEEDS:
            if not seed_done(d, s):
                steps.append((f"run_dataset {d} {s}",
                              ["src/run_dataset.py", "--dataset", d, "--seed", str(s)]))
    if not all_seeds_done():
        return steps

    # 3. Core aggregates that only need runs.csv / seed_metrics.
    if not json_ok(RES / "findings_all.json"):
        steps.append(("aggregate", ["src/aggregate.py"]))
    if len(read_csv_dicts(RES / "paired_differences.csv")) < 6:
        steps.append(("paired_differences", ["src/11_paired_differences.py"]))
    if not json_ok(RES / "research_strengthening_findings.json"):
        steps.append(("research_strengthening", ["src/14_research_strengthening.py"]))
    if not json_ok(RES / "grouped_split_class_fractions.json"):
        steps.append(("class_fraction_report", ["src/27_class_fraction_report.py"]))
    if not json_ok(RES / "num_leaves_sensitivity.json"):
        steps.append(("num_leaves_sensitivity", ["src/25_num_leaves_sensitivity.py"]))

    # 4. Alert authentication protocol (48 combos, then aggregate).
    for d in DATASETS:
        for s in SEEDS:
            for t in TASKS:
                if not alert_done(d, s, t):
                    steps.append((f"alert_protocol {d} {s} {t}",
                                  ["src/17_alert_protocol.py", "--dataset", d,
                                   "--seed", str(s), "--task", t]))
    if alert_all_done() and not json_ok(RES / "alert_protocol_findings.json"):
        steps.append(("alert_protocol aggregate", ["src/17_alert_protocol.py", "--aggregate"]))

    # 5. Explanation-cost protocol (per dataset --all resumes internally).
    for d in DATASETS:
        if not cost_ds_done(d):
            steps.append((f"explanation_cost {d}",
                          ["src/19_explanation_cost.py", "--dataset", d, "--all"]))
    cost_agg_done = (json_ok(RES / "xai_cost_protocol_summary.json")
                     and json_ok(RES / "alert_path_budget.json"))
    if (cost_all_done() and json_ok(RES / "alert_protocol_findings.json")
            and not cost_agg_done):
        steps.append(("explanation_cost aggregate",
                      ["src/19_explanation_cost.py", "--aggregate"]))

    # 6. Paired RF explainer cost (seed 42 ToN-IoT).
    if not all(rf_cost_done(t) for t in TASKS):
        steps.append(("rf_explainer_cost",
                      ["src/20_rf_explainer_cost.py", "--dataset", "ton_iot", "--all"]))
    if all(rf_cost_done(t) for t in TASKS) and not (RES / "rf_explainer_cost_summary.md").exists():
        steps.append(("rf_explainer_cost aggregate",
                      ["src/20_rf_explainer_cost.py", "--aggregate"]))

    # 7. Faithfulness, local faithfulness, deletion curves, fair baselines.
    for d in DATASETS:
        for s in SEEDS:
            for t in TASKS:
                if not faith_done(d, s, t):
                    steps.append((f"faithfulness {d} {s} {t}",
                                  ["src/06_xai_faithfulness.py", "--dataset", d,
                                   "--seed", str(s), "--task", t]))
    if all(faith_done(d, s, t) for d in DATASETS for s in SEEDS for t in TASKS):
        if not json_ok(RES / "faithfulness_findings.json"):
            steps.append(("aggregate_faithfulness", ["src/aggregate_faithfulness.py"]))

    for d in DATASETS:
        for s in SEEDS:
            for t in TASKS:
                if not local_done(d, s, t):
                    steps.append((f"local_faithfulness {d} {s} {t}",
                                  ["src/12_local_faithfulness.py", "--dataset", d,
                                   "--seed", str(s), "--task", t]))
    if all(local_done(d, s, t) for d in DATASETS for s in SEEDS for t in TASKS):
        if not json_ok(RES / "local_faithfulness_findings.json"):
            steps.append(("local_faithfulness aggregate",
                          ["src/12_local_faithfulness.py", "--aggregate"]))

    for d in DATASETS:
        for s in SEEDS:
            for t in TASKS:
                if not deletion_done(d, s, t):
                    steps.append((f"deletion_curves {d} {s} {t}",
                                  ["src/15_deletion_curves.py", "--dataset", d,
                                   "--seed", str(s), "--task", t]))
    if all(deletion_done(d, s, t) for d in DATASETS for s in SEEDS for t in TASKS):
        if not json_ok(RES / "deletion_curve_findings.json"):
            steps.append(("deletion_curves aggregate",
                          ["src/15_deletion_curves.py", "--aggregate"]))

    # Fair baselines are slow and feed only the capacity-matched tables.
    for d in DATASETS:
        for s in SEEDS:
            for t in TASKS:
                if not fair_done(d, s, t):
                    steps.append((f"fair_baselines {d} {s} {t}",
                                  ["src/16_fair_baselines.py", "--dataset", d,
                                   "--seed", str(s), "--task", t]))
    if all_fair_done() and not json_ok(RES / "fair_baselines_findings.json"):
        steps.append(("fair_baselines aggregate",
                      ["src/16_fair_baselines.py", "--aggregate"]))

    # 8. MLP baseline and attribution baselines (internally resumable --all).
    if mlp_rows() < 48:
        steps.append(("mlp_baseline all", ["src/28_mlp_baseline.py", "--all"]))
    elif not json_ok(RES / "mlp_baseline_findings.json"):
        steps.append(("mlp_baseline aggregate", ["src/28_mlp_baseline.py", "--aggregate"]))

    if not all_attrib_done():
        steps.append(("attribution_baselines all", ["src/30_attribution_baselines.py", "--all"]))
    elif not json_ok(RES / "attribution_baselines_findings.json"):
        steps.append(("attribution_baselines aggregate",
                      ["src/30_attribution_baselines.py", "--aggregate"]))

    # 9. Extension analyses (seed 42 probes and eight-seed sensitivity blocks).
    if not json_ok(RES / "batch_vs_single_v2.json"):
        steps.append(("batch_vs_single", ["src/31_batch_vs_single.py"]))
    if not json_ok(RES / "interventional_shap.json"):
        steps.append(("interventional_shap", ["src/32_interventional_shap.py"]))
    if not json_ok(RES / "alert_loop_timing.json"):
        steps.append(("alert_loop_timing", ["src/33_alert_loop_timing.py"]))
    for d in DATASETS:
        if size_sweep_count(d) < 20:
            steps.append((f"size_sweep {d}", ["src/34_size_sweep.py", d]))
    if len(read_csv_dicts(RES / "variance_decomposition.csv")) < 54:
        steps.append(("variance_decomposition", ["src/35_variance_decomposition.py"]))
    eq_rows = read_csv_dicts(RES / "equal_budget_tuning.csv")
    if len(eq_rows) < 27:
        steps.append(("equal_budget_tuning",
                      ["src/36_equal_budget_tuning.py", "ton_iot", "multiclass"]))
    if len(read_csv_dicts(RES / "size_sweep_multiseed.csv")) < 180:
        steps.append(("size_sweep_multiseed", ["src/37_size_sweep_multiseed.py"]))
    if not json_ok(RES / "proto_service_ablation.json"):
        steps.append(("proto_service_ablation", ["src/38_proto_service_ablation.py"]))
    if not json_ok(RES / "native_categoricals.json"):
        steps.append(("native_categoricals", ["src/41_native_categoricals.py"]))
    if not json_ok(RES / "shap_null_reference.json"):
        steps.append(("shap_null", ["src/43_shap_null.py"]))
    if not json_ok(RES / "correlated_occlusion.json"):
        steps.append(("correlated_occlusion", ["src/44_correlated_occlusion.py"]))
    if not json_ok(RES / "slice_equivalence.json"):
        steps.append(("slice_check", ["src/45_slice_check.py"]))
    if not json_ok(RES / "dst_port_probe.json"):
        steps.append(("dst_port_probe", ["src/47_dst_port_probe.py"]))
    if not json_ok(RES / "tree_complexity.json"):
        steps.append(("tree_complexity", ["src/48_tree_complexity.py"]))
    if not json_ok(RES / "ranking_audit.json"):
        steps.append(("ranking_audit", ["src/51_ranking_audit.py"]))
    if not json_ok(RES / "model_complexity.json"):
        steps.append(("model_complexity", ["src/52_model_complexity.py"]))
    if not json_ok(RES / "three_objective_front.json"):
        steps.append(("three_objective", ["src/53_three_objective.py"]))
    if not json_ok(RES / "rf_stability_20splits.json"):
        steps.append(("rf_stability", ["src/54_rf_stability.py"]))
    if not json_ok(RES / "artefact_features.json"):
        steps.append(("artefact_feature_audit", ["src/58_artefact_feature_audit.py"]))
    if not json_ok(RES / "param_sensitivity_8seeds.json"):
        steps.append(("param_sensitivity", ["src/59_param_sensitivity.py"]))
    if not json_ok(RES / "single_output_rf.json"):
        steps.append(("single_output_rf", ["src/60_single_output_rf.py"]))
    if not json_ok(RES / "timing_control.json"):
        steps.append(("timing_control", ["src/61_timing_control.py"]))
    if not json_ok(RES / "artefact_split_control.json"):
        steps.append(("artefact_control", ["src/62_artefact_control.py"]))

    # 10. Downstream cost/figure/readme refresh at the very end.
    if not json_ok(RES / "flow_cost.json"):
        steps.append(("flow_cost", ["src/29_flow_cost.py"]))
    if not (FIG / "fig_faithfulness_8seed.png").exists():
        steps.append(("figure_faithfulness", ["src/08_faithfulness_figure.py"]))
    if not (FIG / "fig_detect_vs_explain_cost_v3.png").exists():
        steps.append(("figure_cost", ["src/21_cost_figure.py"]))
    if not (FIG / "fig1_three_plane_framework.png").exists():
        steps.append(("figures_manuscript", ["src/09_make_manuscript_figures.py"]))
    if not (FIG / "fig_ids_quality_vs_size_8seed.png").exists():
        steps.append(("refresh_report_assets", ["src/07_refresh_report_assets.py"]))
    if not (FIG / "fig_pqc_latency_all.png").exists():
        steps.append(("figure_pqc", ["src/23_pqc_latency_figure.py"]))
    # ARTIFACT_README.md already exists in the repo, so this final step has no
    # file-existence check; it is listed last and marked completed in-process.
    steps.append(("artifact_readme", ["src/13_build_artifact_readme.py"]))
    return steps


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget-minutes", type=float, default=0.0,
                    help="0 = unlimited; otherwise exit early before this budget is spent")
    ap.add_argument("--reserve-minutes", type=float, default=15.0)
    args = ap.parse_args()

    FIG.mkdir(parents=True, exist_ok=True)
    log(f"=== orchestrator start (budget {args.budget_minutes:.0f} min) ===")
    steps = build_steps()
    if not steps:
        log("NOTHING_TO_DO")
        return 0
    log(f"pending steps at start: {len(steps)}")

    unlimited = args.budget_minutes <= 0
    threshold = args.budget_minutes - args.reserve_minutes
    completed: set[str] = set()
    while True:
        steps = [(l, c) for l, c in build_steps() if l not in completed]
        if not steps:
            log("ORCHESTRATOR_DONE")
            return 0
        elapsed = (time.time() - START) / 60.0
        if not unlimited and elapsed > threshold:
            log(f"BUDGET_REACHED after {elapsed:.1f} min; {len(steps)} steps deferred")
            return 3
        label, cmd = steps[0]
        if label in PREP:
            PREP[label]()
        if not run(label, cmd):
            log(f"ORCHESTRATOR_STOPPED_ON_FAILURE: {label}")
            return 2
        completed.add(label)


if __name__ == "__main__":
    raise SystemExit(main())
