# Changelog: RX-IDS_highlights.docx

30 December 2026. New file with five highlights. Counts include spaces and punctuation, not the bullet sign. Limit: 85.

| No. | Highlight | Characters | Where it comes from in the paper |
|---|---|---|---|
| 1 | Alerts cost 3.4–6.3 milliseconds with LightGBM and 0.7–1.1 milliseconds with XGBoost | 84 | Abstract; Conclusion. Scoring and explanation batched, one server core, range over the six settings. |
| 2 | Post-quantum signed alerts take 3,030 bytes, against 682 with elliptic curves | 77 | Abstract; Table 11. One fixed test alert, ML-DSA-44 against ECDSA. Table 7 also shows 680 bytes for ECDSA, because the length of its signature varies. |
| 3 | At 25% of a core in 1-millisecond slices, tail latency rises 4.0–5.6-fold | 73 | Abstract. 95th-percentile latency; range over the settings measured. |
| 4 | Without 11 capture artefacts, Edge-IIoTset multi-class macro-F1 falls to 0.452 | 78 | Section on capture artefacts; Supplementary Table S14. LightGBM, identical splits, from 0.817. Random Forest falls to 0.460. |
| 5 | No multi-class lead stays significant under all three evaluation conditions | 75 | Abstract; Conclusion. LightGBM against Random Forest on reported splits, random placement and after tuning. The lead is significant under some of the three. |

- Units and signature schemes are written out: "milliseconds", "post-quantum" for ML-DSA-44, "elliptic curves" for ECDSA.
- LightGBM, XGBoost, Edge-IIoTset and macro-F1 stay as they are: they are names of tools, a dataset and a score.
- No citations. British spelling ("artefacts").
- Each number was matched by script to the text of main.docx, commit 38d0387.
