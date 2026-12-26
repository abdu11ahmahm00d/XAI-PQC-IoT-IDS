"""Near-duplicate analysis (T-023/T-024).

The duplicate probe checks exact group-key overlap, which is zero by
construction under grouped splitting; so this measures how close test rows
still are to their nearest training row in standardised feature space.
Distances are Euclidean over the model-ready matrix (imputed, ordinal-encoded);
a distance of 0 is an exact twin in that encoded space. Writes
results/near_duplicate.json.
"""
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness as H  # noqa: E402
from adapters import get_adapter  # noqa: E402

ROOT = H.ROOT
OUT = ROOT / "results" / "near_duplicate.json"
N_QUERY = 2000


def main() -> int:
    out = {}
    for ds in ("ton_iot", "unsw_nb15", "edge_iiot"):
        data = H.prepare_split(get_adapter(ds), 42)
        X_tr = np.asarray(data["X_train"], dtype=float)
        X_te = np.asarray(data["X_test"], dtype=float)
        scaler = StandardScaler().fit(X_tr)
        X_tr_s = scaler.transform(X_tr)
        rng = np.random.default_rng(42)
        q = rng.choice(len(X_te), size=min(N_QUERY, len(X_te)), replace=False)
        X_q = scaler.transform(X_te[q])
        nn = NearestNeighbors(n_neighbors=1, n_jobs=H.THREADS).fit(X_tr_s)
        dist, _ = nn.kneighbors(X_q)
        d = dist[:, 0]
        out[ds] = {
            "n_query": int(len(d)),
            "mean_distance": round(float(d.mean()), 4),
            "median_distance": round(float(np.median(d)), 4),
            "p05_distance": round(float(np.percentile(d, 5)), 4),
            "min_distance": round(float(d.min()), 4),
            "fraction_below_0.1": round(float((d < 0.1).mean()), 4),
            "fraction_below_0.5": round(float((d < 0.5).mean()), 4),
            "fraction_exact": round(float((d == 0).mean()), 4),
        }
        print(f"{ds}: median NN distance {out[ds]['median_distance']:.3f}, "
              f"5th pct {out[ds]['p05_distance']:.3f}, <0.1 {out[ds]['fraction_below_0.1']:.3f}",
              flush=True)
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
