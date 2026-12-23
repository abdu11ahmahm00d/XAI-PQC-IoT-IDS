"""Evaluate on the official UNSW-NB15 train/test partition (T-021).

The main pipeline concatenates the two CSVs, dedupes and re-splits, so it
abandons the partition the dataset authors shipped. This script keeps the
official partition: clean each file the adapter's way, fit imputation,
ordinal encoding and the label encoder on the official training file only,
train the same LightGBM configuration, and score the official test file.
Writes results/official_unsw_split.json.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import f1_score
from sklearn.preprocessing import LabelEncoder, OrdinalEncoder

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness as H  # noqa: E402
from adapters import unsw_nb15 as A  # noqa: E402

ROOT = H.ROOT
OUT = ROOT / "results" / "official_unsw_split.json"


def clean(raw: pd.DataFrame):
    df = raw.replace("-", pd.NA)
    y_bin = df[A.TARGET_BINARY].astype(int)
    raw_multi = df[A.TARGET_MULTI].astype(str).str.strip().str.lower()
    y_multi = raw_multi.map(lambda v: A._MULTI_MAP.get(v, v))
    drop = [c for c in A.DROP_EXACT if c in df.columns]
    X = df.drop(columns=drop + [A.TARGET_BINARY, A.TARGET_MULTI], errors="ignore").copy()
    return X, y_bin, y_multi


def main() -> int:
    raw_train = pd.read_csv(A.RAW_FILES[0], low_memory=False)
    raw_test = pd.read_csv(A.RAW_FILES[1], low_memory=False)
    X_train, yb_train, ym_train = clean(raw_train)
    X_test, yb_test, ym_test = clean(raw_test)
    X_test = X_test.reindex(columns=X_train.columns)

    cat_cols = [c for c in X_train.columns if X_train[c].dtype == object]
    num_cols = [c for c in X_train.columns if c not in cat_cols]
    imp = SimpleImputer(strategy="median").fit(X_train[num_cols])
    X_train[num_cols] = imp.transform(X_train[num_cols])
    X_test[num_cols] = imp.transform(X_test[num_cols])
    enc = OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1)
    X_train[cat_cols] = X_train[cat_cols].fillna("missing").astype(str)
    X_test[cat_cols] = X_test[cat_cols].fillna("missing").astype(str)
    enc = enc.fit(X_train[cat_cols])
    X_train[cat_cols] = enc.transform(X_train[cat_cols])
    X_test[cat_cols] = enc.transform(X_test[cat_cols])

    out = {"n_train": int(len(X_train)), "n_test": int(len(X_test)),
           "note": "official UNSW-NB15 partition; encoders fitted on its training file"}
    for task, y_train, y_test in (("binary", yb_train, yb_test), ("multiclass", ym_train, ym_test)):
        le = LabelEncoder().fit(y_train)
        yt = le.transform(y_train)
        yte = le.transform(y_test)
        n = 300 if task == "binary" else 400
        m = LGBMClassifier(n_estimators=n, n_jobs=H.THREADS, random_state=42, **H.LGBM_COMMON)
        m.fit(X_train, yt)
        pred = m.predict(X_test)
        avg = "binary" if task == "binary" else "macro"
        out[task] = {"macro_f1": round(float(f1_score(yte, pred, average="macro")), 4),
                     "primary_f1": round(float(f1_score(yte, pred, average=avg)), 4)}
        print(f"{task}: macro-F1 {out[task]['macro_f1']:.4f} F1 {out[task]['primary_f1']:.4f}", flush=True)
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
