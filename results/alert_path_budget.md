# Corrected alert-path budget (detect + explain alerted class + sign/verify)

The protocol JSON also stores a detect_explain_sign_verify_ms field, but it adds the all-class SHAP timing; the budget below adds the alerted-class cost instead. Components come from separate measurement sessions, so this is a budget, not one clock.

| Dataset / task | Inference | Alerted-class SHAP | Crypto total | Full path | Crypto share |
|---|---:|---:|---:|---:|---:|
| edge_iiot / binary | 0.0167 | 3.62 | 13.09 | 16.73 | 78% |
| edge_iiot / multiclass | 0.4757 | 2.57 | 14.33 | 17.38 | 82% |
| ton_iot / binary | 0.0206 | 3.26 | 13.31 | 16.59 | 80% |
| ton_iot / multiclass | 0.2857 | 2.44 | 13.55 | 16.28 | 83% |
| unsw_nb15 / binary | 0.0148 | 4.39 | 14.23 | 18.64 | 76% |
| unsw_nb15 / multiclass | 0.2586 | 4.93 | 14.32 | 19.51 | 73% |

## Native crypto backend (OpenSSL 3.5.5 provider)

Native crypto term is the paired per-alert authentication path from results/pqc_backend_path.json applied to the same inference and alerted-class SHAP terms. At this envelope size the crypto cost is effectively constant.

| Dataset / task | Full path (ms) | Crypto share | Sign share |
|---|---:|---:|---:|
| edge_iiot / binary | 4.95 | 27% | 21% |
| edge_iiot / multiclass | 4.37 | 30% | 24% |
| ton_iot / binary | 4.60 | 29% | 23% |
| ton_iot / multiclass | 4.05 | 33% | 26% |
| unsw_nb15 / binary | 5.73 | 23% | 19% |
| unsw_nb15 / multiclass | 6.51 | 20% | 16% |
