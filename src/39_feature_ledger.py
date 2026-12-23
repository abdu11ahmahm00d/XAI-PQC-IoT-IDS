"""Per-dataset feature ledger (T-021): kept and dropped fields, row counts.

Calls each adapter once and records what it actually kept and dropped, so
Table 1's numbers are traceable instead of asserted. Writes
results/feature_ledger.json.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness as H  # noqa: E402
from adapters import get_adapter  # noqa: E402

ROOT = H.ROOT
OUT = ROOT / "results" / "feature_ledger.json"


def main() -> int:
    ledger = {}
    for ds in ("ton_iot", "unsw_nb15", "edge_iiot"):
        adapter = get_adapter(ds)
        frame = adapter.build_frame()
        dropped = list(getattr(adapter, "LAST_DROPPED", []))
        kept = [c for c in frame.columns if not c.startswith("_y_")]
        ledger[ds] = {
            "display": getattr(adapter, "DISPLAY", ds),
            "raw_rows": int(getattr(adapter, "LAST_RAW_ROWS", 0)),
            "rows_after_dedupe": int(getattr(adapter, "LAST_DEDUP_ROWS", 0)),
            "n_kept": len(kept),
            "kept": kept,
            "n_dropped": len(dropped),
            "dropped": dropped,
        }
        print(f"{ds}: raw {ledger[ds]['raw_rows']}, dedup {ledger[ds]['rows_after_dedupe']}, "
              f"kept {len(kept)}, dropped {len(dropped)}", flush=True)
    OUT.write_text(json.dumps(ledger, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
