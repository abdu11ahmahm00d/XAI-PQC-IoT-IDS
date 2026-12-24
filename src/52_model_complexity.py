#!/usr/bin/env python3
"""T-039: library-independent model complexity and a common compact format.

Pickle byte counts reflect library internals, so this script reports structural
complexity (tree, node and leaf counts, mean depth) plus a common compact
serialisation for every baseline at seed 42: a canonical nested-list tree
representation (``compact-tree-v1``) shared across scikit-learn, LightGBM and
XGBoost, gzip-9 compressed, with SHA-256 hashes. Retrain scripts are identified
by their SHA-256.

Extension experiment: hashed plan in writing/model_complexity_plan.json.
Writes results/model_complexity.json and results/model_complexity.md.
"""
from __future__ import annotations

import gzip
import hashlib
import io
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from adapters import get_adapter  # noqa: E402
import harness as H  # noqa: E402
import importlib.util

_fb_spec = importlib.util.spec_from_file_location(
    "fair_baselines_helpers", Path(__file__).resolve().parent / "16_fair_baselines.py")
_fb = importlib.util.module_from_spec(_fb_spec)
_fb_spec.loader.exec_module(_fb)

SEED = 42
MODELS = ["LightGBM", "RandomForest", "RandomForest-pruned", "ExtraTrees", "XGBoost"]
OUT = H.ROOT / "results" / "model_complexity.json"
OUT_MD = H.ROOT / "results" / "model_complexity.md"
PLAN = H.ROOT / "writing" / "model_complexity_plan.json"


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def rnd(v: float):
    return round(float(v), 7)


def sklearn_tree(t) -> list:
    tr = t.tree_
    left, right, feat, thr = tr.children_left, tr.children_right, tr.feature, tr.threshold
    val = tr.value

    def leaf_at(i):
        if val.ndim == 3:
            return [rnd(x) for x in val[i, 0, :]]
        return [rnd(x) for x in val[i, 0]]

    def emit(i):
        if left[i] < 0:
            return [leaf_at(i)]
        return [int(feat[i]), rnd(thr[i]), emit(int(left[i])), emit(int(right[i]))]
    return emit(0)


def lgbm_tree(node) -> list:
    if "leaf_value" in node:
        return [[rnd(node["leaf_value"])]]
    return [int(node["split_feature"]), rnd(node["threshold"]),
            lgbm_tree(node["left_child"]), lgbm_tree(node["right_child"])]


def xgb_tree(node, fmap: dict[str, int]) -> list:
    if "leaf" in node:
        return [[rnd(node["leaf"])]]
    return [int(fmap[node["split"]]), rnd(node["split_condition"]),
            xgb_tree(node["children"][0], fmap), xgb_tree(node["children"][1], fmap)]


def canonical_trees(name: str, model, feature_names=None) -> tuple[list, int]:
    if isinstance(model, _fb.XGBClassifier):
        fmap = {str(f): i for i, f in enumerate(feature_names)}
        dumps = model.get_booster().get_dump(dump_format="json")
        if isinstance(dumps, (str, bytes)):
            dumps = json.loads(dumps)
        trees = [xgb_tree(json.loads(d) if isinstance(d, (str, bytes)) else d, fmap)
                 for d in dumps]
        return trees, len(trees)
    if hasattr(model, "booster_"):
        info = model.booster_.dump_model()["tree_info"]
        return [lgbm_tree(t["tree_structure"]) for t in info], len(info)
    dumps = [sklearn_tree(t) for t in model.estimators_]
    return dumps, len(dumps)


def tree_stats(trees: list) -> dict:
    nodes = leaves = 0
    depths = []

    def walk(node, d):
        nonlocal nodes, leaves
        nodes += 1
        if len(node) == 1:
            leaves += 1
            depths.append(d)
            return
        walk(node[2], d + 1)
        walk(node[3], d + 1)
    for t in trees:
        walk(t, 0)
    return {"n_trees": len(trees), "total_nodes": nodes, "total_leaves": leaves,
            "mean_leaves": round(leaves / max(1, len(trees)), 2),
            "mean_depth": round(float(np.mean(depths)), 2),
            "mean_nodes_per_tree": round(nodes / max(1, len(trees)), 2)}


def main() -> int:
    scripts = {p.name: sha(p.read_bytes()) for p in
               (H.ROOT / "src").glob("*.py")}
    spec = {
        "added_after_frozen_plan": True,
        "reason": "T-039: library-independent node/leaf counts and a common compact format",
        "seed": SEED, "format": "compact-tree-v1 (canonical nested-list JSON, gzip-9)",
        "models": MODELS, "committed_outputs_overwritten": False,
    }
    spec_text = json.dumps(spec, indent=2, sort_keys=True)
    if not PLAN.exists():
        PLAN.parent.mkdir(parents=True, exist_ok=True)
        PLAN.write_text(json.dumps({**spec, "created_utc": utc_now(),
                                    "plan_sha256": hashlib.sha256(spec_text.encode()).hexdigest()},
                                   indent=2, sort_keys=True), encoding="utf-8")

    out: dict = {"_meta": {**spec, "measured_utc": utc_now(),
                           "retrain_scripts": {
                               "src/16_fair_baselines.py": scripts["16_fair_baselines.py"],
                               "src/harness.py": scripts["harness.py"],
                               "src/52_model_complexity.py": scripts["52_model_complexity.py"],
                           }}}
    md = ["# Model complexity and common compact format (seed 42)",
          "",
          "`compact-tree-v1`: canonical nested-list trees `[feature, threshold, left, right]` "
          "or `[[leaf_values]]` (floats rounded to 7 decimals), gzip-9 compressed. "
          "Structural counts are library-independent; joblib bytes are library-specific.",
          "",
          "| Dataset / task | Model | Trees | Nodes | Leaves | Mean depth | joblib MB | compact MB | compact SHA-256 (12) |",
          "|---|---|---:|---:|---:|---:|---:|---:|---|"]

    for ds in ("ton_iot", "unsw_nb15", "edge_iiot"):
        data = H.prepare_split(get_adapter(ds), SEED)
        binary_task = False
        for task in ("binary", "multiclass"):
            binary_task = task == "binary"
            y_train = data["y_bin_train"] if binary_task else data["y_multi_train"]
            y_test = data["y_bin_test"] if binary_task else data["y_multi_test"]
            out.setdefault(ds, {})[task] = {}
            for name in MODELS:
                if name == "LightGBM":
                    model_path = H.ROOT / "artifacts" / "models" / ds / f"seed_{SEED}" / f"{task}_lgbm.joblib"
                    model = joblib.load(model_path)
                    model_sha = sha(model_path.read_bytes())
                else:
                    model = _fb.build_model(name, task, SEED, y_train)
                    _fb.fit_eval(model, data["X_train"], y_train, data["X_test"], y_test, binary_task)
                    buf = io.BytesIO()
                    joblib.dump(model, buf)
                    model_sha = sha(buf.getvalue())
                raw = _fb.measure_size_bytes(model)
                trees, n_trees = canonical_trees(name, model, data["feature_names"])
                st = tree_stats(trees)
                payload = {
                    "schema": "compact-tree-v1", "dataset": ds, "task": task,
                    "model": name, "seed": SEED, "n_classes": int(model.n_classes_),
                    "trees": trees,
                }
                blob = gzip.compress(json.dumps(payload, separators=(",", ":"),
                                                allow_nan=False).encode("utf-8"), compresslevel=9)
                entry = {**st, "joblib_bytes": int(raw),
                         "joblib_mb": round(raw / (1024 ** 2), 3),
                         "compact_bytes": len(blob),
                         "compact_mb": round(len(blob) / (1024 ** 2), 3),
                         "compact_sha256": sha(blob),
                         "joblib_sha256": model_sha}
                out[ds][task][name] = entry
                md.append(f"| {ds} {'binary' if binary_task else 'multi-class'} | {name} | "
                          f"{st['n_trees']} | {st['total_nodes']:,} | {st['total_leaves']:,} | "
                          f"{st['mean_depth']:.2f} | {entry['joblib_mb']:.2f} | "
                          f"{entry['compact_mb']:.2f} | {entry['compact_sha256'][:12]} |")
                print(f"{ds} {task} {name}: trees {st['n_trees']} nodes {st['total_nodes']:,} "
                      f"joblib {entry['joblib_mb']:.2f} MB compact {entry['compact_mb']:.2f} MB",
                      flush=True)
                del model
    (H.ROOT / "results" / "model_complexity.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
