#!/usr/bin/env python3
"""T-054: audit and remove transport-artefact features on Edge-IIoTset.

The reviewer noted that the top Edge-IIoTset features are tcp.checksum, tcp.seq,
udp.stream and icmp.checksum, which contradicts the claim that identifiers were
removed. This script does three things:

1. quantifies each suspect column (single-feature AUC against the binary label,
   distinct-value count, and its rank in the seed-42 SHAP importance table);
2. re-runs the master protocol (eight seeds, binary and multi-class, LightGBM
   and Random Forest) with the artefact columns dropped;
3. recomputes global TreeSHAP importance on the artefact-free feature set.

Dropping columns changes the feature-vector hashes and therefore the grouped
split, so the artefact-free numbers come from their own splits; that is stated
with the results. Extension experiment: hashed plan in
writing/artefact_feature_plan.json. Writes results/artefact_features.json/.md;
no committed result file is overwritten.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

sys.path.insert(0, str(Path(__file__).resolve().parent))

import harness as H  # noqa: E402
from adapters import edge_iiot  # noqa: E402
from artefact_list import DROP_ARTEFACT  # noqa: E402

ROOT = H.ROOT
OUT = ROOT / "results" / "artefact_features.json"
OUT_MD = ROOT / "results" / "artefact_features.md"
PLAN = ROOT / "writing" / "artefact_feature_plan.json"
SEEDS = [42, 123, 2024, 7, 13, 19, 2025, 2026]
TASKS = ["binary", "multiclass"]


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ensure_plan() -> dict:
    spec = {
        "added_after_frozen_plan": True,
        "reason": "T-054: Edge-IIoTset top SHAP features are transport artefacts",
        "dropped_features": DROP_ARTEFACT,
        "rationale": "per-flow sequence/ack counters, packet checksums, stream index, "
                     "inter-packet delta and Modbus transaction identifiers are capture "
                     "artefacts; protocol semantics (flags, SYN/FIN/RST, lengths, MQTT "
                     "headers) are retained",
        "seeds": SEEDS,
        "models": ["LightGBM", "RandomForest"],
        "split_note": "dropping columns changes the feature-vector hashes, so the "
                      "artefact-free run uses its own grouped splits at the same seeds",
        "committed_outputs_overwritten": False,
    }
    text = json.dumps(spec, indent=2, sort_keys=True)
    if not PLAN.exists():
        PLAN.parent.mkdir(parents=True, exist_ok=True)
        PLAN.write_text(json.dumps({**spec, "created_utc": utc_now(),
                                    "plan_sha256": hashlib.sha256(text.encode()).hexdigest()},
                                   indent=2, sort_keys=True), encoding="utf-8")
    return spec


def audit_columns(frame: pd.DataFrame) -> list[dict]:
    """Single-feature AUC for each suspect column on the whole cleaned frame."""
    y = frame["_y_bin"].to_numpy(dtype=int)
    rows = []
    for c in DROP_ARTEFACT:
        if c not in frame.columns:
            continue
        col = pd.to_numeric(frame[c], errors="coerce")
        m = col.notna().to_numpy()
        if m.sum() < 10 or col[m].nunique() < 2:
            rows.append({"feature": c, "auc_vs_binary": None, "distinct": int(col[m].nunique()),
                         "constant": True})
            continue
        auc = float(roc_auc_score(y[m], col[m].to_numpy(dtype=float)))
        rows.append({"feature": c, "auc_vs_binary": round(auc, 4),
                     "separation": round(max(auc, 1.0 - auc), 4),
                     "distinct": int(col[m].nunique()), "constant": False})
    return rows


def global_shap(model, data: dict, seed: int) -> list[dict]:
    import shap

    rng = np.random.default_rng(seed)
    n = min(H.N_ALERTS, len(data["X_test"]))
    idx = rng.choice(len(data["X_test"]), size=n, replace=False)
    X = data["X_test"].iloc[idx]
    explainer = shap.TreeExplainer(model, feature_perturbation="tree_path_dependent")
    sv = explainer.shap_values(X)
    arr = np.asarray(sv)
    if arr.ndim == 3:
        arr = np.abs(arr).mean(axis=(0, 1))
    else:
        arr = np.abs(arr).mean(axis=0)
    order = np.argsort(arr)[::-1][:10]
    return [{"feature": data["feature_names"][i], "mean_abs_shap": round(float(arr[i]), 6)}
            for i in order]


def main() -> int:
    spec = ensure_plan()
    raw = edge_iiot.build_frame()
    frame = raw.copy()
    audit = audit_columns(frame)
    available = [c for c in DROP_ARTEFACT if c in frame.columns]
    n_features_before = int(frame.shape[1] - 2)
    kept = frame.drop(columns=available)
    n_features_after = int(kept.shape[1] - 2)

    # One read, one dedupe; each seed gets a fresh copy because prepare_split pops
    # the label columns.
    def build_artefact_free():
        return kept.copy()

    edge_iiot.build_frame = build_artefact_free

    baseline = pd.read_csv(ROOT / "results" / "runs.csv")
    baseline = baseline[baseline["dataset"] == "edge_iiot"]

    runs = []
    shap_tables: dict = {}
    for seed in SEEDS:
        data = H.prepare_split(edge_iiot, seed)
        for task in TASKS:
            ytr = data["y_bin_train"] if task == "binary" else data["y_multi_train"]
            yte = data["y_bin_test"] if task == "binary" else data["y_multi_test"]
            for kind in ("lgbm", "rf"):
                model = H.build_model(kind, task, seed)
                t0 = time.perf_counter()
                model.fit(data["X_train"], ytr)
                train_s = time.perf_counter() - t0
                y_pred, infer_mean, _ = H.timed_predict(model, data["X_test"])
                metrics = H.evaluate(yte, y_pred, binary=(task == "binary"))
                rec = {
                    "seed": seed, "task": task,
                    "model": "RandomForest" if kind == "rf" else "LightGBM",
                    "train_seconds": round(train_s, 3),
                    "infer_ms_per_sample": round(infer_mean / max(1, len(data["X_test"])) * 1000, 6),
                    **{k: round(v, 6) for k, v in metrics.items()},
                    "n_features": len(data["feature_names"]),
                    "realized_test_fraction": data["realized_test_fraction"],
                    "test_train_twin_fraction": data["test_train_twin_fraction"],
                }
                runs.append(rec)
                if seed == 42:
                    shap_tables[f"{task}_{rec['model']}"] = global_shap(model, data, seed)
        print(f"seed {seed} done", flush=True)

    summary = {}
    for task in TASKS:
        for model in ("LightGBM", "RandomForest"):
            af = [r for r in runs if r["task"] == task and r["model"] == model]
            bl = baseline[(baseline["task"] == task) & (baseline["model"] == model)]
            key = f"{task}_{model}"
            summary[key] = {
                "artefact_free": {
                    "macro_f1_mean": round(float(np.mean([r["macro_f1"] for r in af])), 6),
                    "macro_f1_sd": round(float(np.std([r["macro_f1"] for r in af], ddof=1)), 6),
                    "macro_f1_min": round(float(np.min([r["macro_f1"] for r in af])), 6),
                    "macro_f1_max": round(float(np.max([r["macro_f1"] for r in af])), 6),
                    "f1_mean": round(float(np.mean([r["f1"] for r in af])), 6),
                    "train_seconds_mean": round(float(np.mean([r["train_seconds"] for r in af])), 3),
                },
                "with_artefacts": {
                    "macro_f1_mean": round(float(bl["macro_f1"].mean()), 6),
                    "macro_f1_sd": round(float(bl["macro_f1"].std(ddof=1)), 6),
                    "macro_f1_min": round(float(bl["macro_f1"].min()), 6),
                    "macro_f1_max": round(float(bl["macro_f1"].max()), 6),
                    "f1_mean": round(float(bl["f1"].mean()), 6),
                },
            }
            summary[key]["delta_macro_f1"] = round(
                summary[key]["artefact_free"]["macro_f1_mean"]
                - summary[key]["with_artefacts"]["macro_f1_mean"], 6)

    out = {
        "_meta": {**spec, "measured_utc": utc_now(),
                  "n_features_before": n_features_before,
                  "n_features_after": n_features_after,
                  "n_rows": int(len(kept)),
                  "dropped_available": available,
                  "top_shap_with_artefacts": {
                      "binary": pd.read_csv(
                          ROOT / "results" / "edge_iiot" / "seed_42" /
                          "xai_global_importance_binary.csv").head(10).to_dict(orient="records"),
                      "multiclass": pd.read_csv(
                          ROOT / "results" / "edge_iiot" / "seed_42" /
                          "xai_global_importance_multiclass.csv").head(10).to_dict(orient="records"),
                  }},
        "audit": audit,
        "summary": summary,
        "runs": runs,
        "top_shap_artefact_free": shap_tables,
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    md = ["# Edge-IIoTset transport-artefact audit and artefact-free rerun", "",
          f"Dropped {len(available)} of {n_features_before} features "
          f"({n_features_after} remain): {', '.join(f'`{c}`' for c in available)}.", "",
          "## Single-feature separation", "",
          "| Feature | AUC vs binary | Separation | Distinct values |", "|---|---:|---:|---:|"]
    for a in audit:
        auc = "\u2014" if a.get("auc_vs_binary") is None else f"{a['auc_vs_binary']:.4f}"
        sep = "\u2014" if a.get("separation") is None else f"{a['separation']:.4f}"
        md.append(f"| `{a['feature']}` | {auc} | {sep} | {a['distinct']} |")
    md += ["", "## Eight-seed rerun (same seeds, new grouped splits)", "",
           "| Task / model | Macro-F1 artefact-free | Macro-F1 with artefacts | Delta |",
           "|---|---:|---:|---:|"]
    for key, s in summary.items():
        md.append(f"| {key} | {s['artefact_free']['macro_f1_mean']:.4f} "
                  f"\u00b1 {s['artefact_free']['macro_f1_sd']:.4f} | "
                  f"{s['with_artefacts']['macro_f1_mean']:.4f} "
                  f"\u00b1 {s['with_artefacts']['macro_f1_sd']:.4f} | "
                  f"{s['delta_macro_f1']:+.4f} |")
    md += ["", "## Top TreeSHAP features after removal (LightGBM, seed 42)", ""]
    for key, table in shap_tables.items():
        md.append(f"**{key}**: " + ", ".join(
            f"`{t['feature']}` ({t['mean_abs_shap']:.3f})" for t in table))
        md.append("")
    OUT_MD.write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md[:24]))
    print(f"wrote {OUT} and {OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
