# num_leaves sensitivity (grouped split)

Frozen value is 63; 31 and 127 are provenance checks, not tuning. Eight-seed headline numbers stay at 63.

| Dataset | Task | 31 | 63 | 127 | max |Δ| vs 63 |
|---|---|---:|---:|---:|---:|
| ton_iot | binary | 0.9973 | 0.9977 | 0.9977 | 0.0005 |
| ton_iot | multiclass | 0.9509 | 0.9494 | 0.9480 | 0.0014 |
| unsw_nb15 | binary | 0.9529 | 0.9547 | 0.9562 | 0.0018 |
| unsw_nb15 | multiclass | 0.6234 | 0.6269 | 0.6216 | 0.0053 |
| edge_iiot | binary | 0.9649 | 0.9642 | 0.9675 | 0.0034 |
| edge_iiot | multiclass | 0.8199 | 0.8175 | 0.8149 | 0.0026 |

Three-seed means. A large delta would mean the headline depends on 63; a small one means the choice is not load-bearing.
