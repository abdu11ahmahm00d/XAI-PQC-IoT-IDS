"""Size sweep, multi-seed (T-003 completion).

Same fits as src/34_size_sweep.py but with a seed dimension and rows keyed by
(dataset, seed, task, learner, setting) so restarts never duplicate work.
Writes results/size_sweep_multiseed.csv incrementally.
"""
import csv
import io
import sys
import time
from pathlib import Path

import joblib
from lightgbm import LGBMClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness as H  # noqa: E402
from adapters import get_adapter  # noqa: E402

ROOT = H.ROOT
OUT = ROOT / "results" / "size_sweep_multiseed.csv"
SEEDS = [42, 123, 2024]
LGBM_SIZES = [15, 31, 63, 127, 255]
RF_SIZES = [4, 6, 8, 12, None]


def size_mb(model) -> float:
    buf = io.BytesIO()
    joblib.dump(model, buf)
    return buf.tell() / 1e6


def main() -> int:
    datasets = sys.argv[1:] or ["ton_iot", "unsw_nb15", "edge_iiot"]
    fields = ["dataset", "seed", "task", "learner", "setting", "macro_f1", "size_mb", "fit_s"]
    done = set()
    if OUT.exists():
        for r in csv.DictReader(open(OUT, encoding="utf-8")):
            done.add((r["dataset"], r["seed"], r["task"], r["learner"], r["setting"]))
    f = open(OUT, "a", newline="", encoding="utf-8")
    w = csv.DictWriter(f, fieldnames=fields)
    if not done:
        w.writeheader()

    for ds in datasets:
        adapter = get_adapter(ds)
        for seed in SEEDS:
            data = H.prepare_split(adapter, seed)
            for task in ("multiclass", "binary"):
                y = data["y_multi_train"] if task == "multiclass" else data["y_bin_train"]
                yte = data["y_multi_test"] if task == "multiclass" else data["y_bin_test"]
                avg = "macro" if task == "multiclass" else "binary"
                jobs = ([("LightGBM", f"leaves={lv}", lambda lv=lv: LGBMClassifier(
                    n_estimators=300, num_leaves=lv, learning_rate=0.05, n_jobs=H.THREADS,
                    random_state=seed, verbose=-1)) for lv in LGBM_SIZES]
                        + [("RandomForest", f"depth={dp}", lambda dp=dp: RandomForestClassifier(
                            n_estimators=300, max_depth=dp, n_jobs=H.THREADS,
                            random_state=seed)) for dp in RF_SIZES])
                for learner, setting, factory in jobs:
                    key = (ds, str(seed), task, learner, setting)
                    if key in done:
                        continue
                    t0 = time.time()
                    m = factory()
                    m.fit(data["X_train"], y)
                    smb = size_mb(m)
                    f1 = f1_score(yte, m.predict(data["X_test"]), average=avg)
                    w.writerow({"dataset": ds, "seed": seed, "task": task, "learner": learner,
                                "setting": setting, "macro_f1": round(f1, 4),
                                "size_mb": round(smb, 3), "fit_s": round(time.time() - t0, 1)})
                    f.flush()
                    print(f"{ds} s{seed} {task} {learner} {setting}: F1 {f1:.4f} {smb:.2f} MB", flush=True)
    f.close()
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
