"""dst_port probe (T-020): can the retained features reconstruct the dropped port?

The adapter dedupes raw rows before dropping identifiers, so the deduped raw
frame aligns by position with the cleaned feature frame. A classifier is
trained on the retained features to predict the dropped destination port
(top ports grouped, rest as 'other') and its macro-F1 is reported.
Writes results/dst_port_probe.json.
"""
import json
import sys
from pathlib import Path

import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.metrics import f1_score

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness as H  # noqa: E402
from adapters import get_adapter  # noqa: E402

ROOT = H.ROOT
OUT = ROOT / "results" / "dst_port_probe.json"
RAW = ROOT / "datasets" / "ToN_IoT" / "train_test_network.csv"
TOP_PORTS = 20


def main() -> int:
    adapter = get_adapter("ton_iot")
    data = H.prepare_split(adapter, 42)
    raw = pd.read_csv(RAW, low_memory=False).drop_duplicates().reset_index(drop=True)
    port = pd.to_numeric(raw["dst_port"], errors="coerce")
    if len(port) != len(data["X_train"]) + len(data["X_test"]):
        raise SystemExit(f"alignment mismatch: {len(port)} raw vs "
                         f"{len(data['X_train']) + len(data['X_test'])} split rows")
    kept = port.value_counts().head(TOP_PORTS).index
    target = port.where(port.isin(kept), other=-1).fillna(-1).astype(int)

    # Rebuild the same positional split: the harness keeps rows and returns
    # indices implicitly, so use its own X index to align labels.
    idx_train = data["X_train"].index.to_numpy()
    idx_test = data["X_test"].index.to_numpy()
    y_train, y_test = target.iloc[idx_train], target.iloc[idx_test]

    probe = LGBMClassifier(n_estimators=200, n_jobs=H.THREADS, random_state=42,
                           verbose=-1)
    probe.fit(data["X_train"], y_train)
    pred = probe.predict(data["X_test"])
    out = {
        "dataset": "ton_iot", "seed": 42,
        "n_port_classes": int(target.nunique()),
        "top_ports": [int(p) for p in kept],
        "macro_f1": round(float(f1_score(y_test, pred, average="macro")), 4),
        "accuracy": round(float((pred == y_test).mean()), 4),
        "majority_accuracy": round(float(y_test.value_counts(normalize=True).iloc[0]), 4),
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
