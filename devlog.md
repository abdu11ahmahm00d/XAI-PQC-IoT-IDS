# Devlog

## 24 Nov 2026

Ran the three-dataset, three-seed batch: ToN-IoT, UNSW-NB15 and Edge-IIoTset at seeds 42, 123 and 2024. Each seed now fixes both the train/test split and the model seed, so the spread across seeds reflects the split choice as well as model initialisation.

The first attempt deduplicated after replacing `-` placeholders and removed 117k ToN-IoT rows. The original audit removes 20,569, so dedupe now happens on raw rows before cleaning. Seed 42 then reproduced the earlier multi-class LightGBM macro-F1 (0.9542 against 0.9539).

UNSW-NB15 and Edge-IIoTset were not in the repo. Their official download endpoints need an interactive login, so I used Hugging Face copies whose row counts and columns match the documented releases; hashes are in `datasets/registry.json`.

Numbers are in `results/runs.csv` and `results/*/findings.json`. Model binaries and raw CSVs stay outside git. Next step is the Results section from those findings, plus a decision on whether to keep the roughly 1 GB multiclass random-forest artifacts.

## 24 Nov 2026 (docs sync)

Updated human-facing docs to the multi-seed numbers so they no longer quote the old single-seed ToN-only snapshot (e.g. multi SHAP ~15.3 ms → **28.69±3.29** ms on ToN; binary SHAP ~2.0 → **3.35±0.44** ms). Touched `README.md`, `RESEARCH_PIPELINE.md`, `docs/Paper_Outline_Draft.md`, `results/joint_results_snapshot.txt`, `results/ids_summary.txt`, `results/ids_metrics.csv`, `results/xai_overhead.csv`, and `results/MULTISEED_SUMMARY.md`. Regenerated aggregate IDS/XAI CSVs from `findings_all.json`.

## 25 Nov 2026

Kept eight seeds per dataset (42, 123, 2024, 7, 13, 19, 2025, 2026). The five new seeds came after reading the three-seed results, so they are logged in writing/preanalysis_extension.json with a separate hash. The frozen plan is unchanged and every run is reported.

Random Forest binaries used 8.1 GB and are reproducible from the raw CSV and seed, so they are removed after their size is written to the ledger. LightGBM binaries are kept. Ledger hash was the same before and after cleanup.

## 25 Nov 2026 - eight seeds and folder move

Added seeds 7, 13, 19, 2025 and 2026. There are now 96 run rows, eight per dataset. Macro-F1 for multiclass LightGBM is 0.9543 +/- 0.0016 on ToN-IoT, 0.5927 +/- 0.0077 on UNSW-NB15 and 0.8312 +/- 0.0015 on Edge-IIoTset. The variance estimate is tighter than with three seeds.

The project now sits in C:\Users\YourName\Documents\Papers\paper 6\XAI-PQC-IoT-IDS. Random Forest binaries are not kept; their sizes and all metrics are in results/runs.csv.

## 29 Nov 2026 - TreeSHAP faithfulness checks

Ran model-randomisation, data-randomisation and top-5 occlusion tests on all 48 saved LightGBM models (three datasets, eight seeds, two tasks). Recorded the extension in writing/xai_faithfulness_plan.json; the frozen plan is unchanged.

Result to report honestly: global |SHAP| rankings are almost unchanged by leaf-value randomisation (Spearman 0.799-0.996 across settings), and data randomisation leaves ToN-IoT and Edge rankings high. Occlusion moves multiclass decisions substantially but binary ToN-IoT barely moves (drop 0.0075, flip 0). The XAI section must not present global importance as validated. See results/faithfulness_summary.md.

README and four figures were regenerated from the eight-seed findings with new _8seed filenames; the originals were left in place.

## 7 Dec 2026 - Manuscript revision

Rebuilt the Neurocomputing draft as a clean Word file with real tables, nine embedded figures, completed references and corrected discussion. UNSW weak classes are now backdoor, analysis and dos; Edge fingerprinting is named. Random Forest latency advantage over LightGBM is stated explicitly. Affiliation, email and funding placeholders remain highlighted because those facts are not in the repository.

## 7 Dec 2026 - T2 paired seed analysis

Computed paired LightGBM minus Random Forest differences from results/runs.csv (src/11_paired_differences.py). Multi-class macro-F1 diffs: UNSW-NB15 +0.0080 (95% CI +0.0028 to +0.0132, 8/8), Edge-IIoTset +0.0015 (+0.0004 to +0.0025, 7/8), ToN-IoT +0.0010 (-0.0007 to +0.0028, 4/8). Binary diffs favour Random Forest on Edge and UNSW. Manuscript wording updated to comparable multi-class quality, not broad superiority. Outputs: results/paired_differences.csv and .md. No new model runs.

## 7 Dec 2026 - T3 local-alert faithfulness

Ran per-alert top-5 occlusion on all 48 LightGBM models (src/12_local_faithfulness.py; plan in writing/xai_local_faithfulness_plan.json). Local occlusion exceeds global occlusion in all six settings: Edge multiclass drop 0.816 vs 0.625, ToN multiclass 0.932 vs 0.888, ToN binary still small 0.039 vs 0.008. Manuscript now claims local decision relevance only; global-ranking limitation unchanged. Outputs: results/local_faithfulness_findings.json and summary.md. No new model training.

## 7 Dec 2026 - T4 venue decision

Chose IEEE Access as primary venue in writing/venue_decision.json/.md. Scope explicitly welcomes applied measurement studies including negative results; binary review; publisher-stated 4-6 weeks; APC ,160 plus taxes (re-verify at submission). Neurocomputing held as fallback only: no neural model in this study, and Elsevier guide pages returned 403/bot checks, so its metrics/limits stay null rather than guessed.

## 7 Dec 2026 - T5 reproducibility artifact

Added ARTIFACT_README.md generated by src/13_build_artifact_readme.py: table/figure-to-script map, measured environment and runtimes (24 runs, mean 5.8 min, total 138 min on i7-7700HQ), dataset SHA-256 hashes from datasets/registry.json, and a Zenodo deposit checklist. DOI minting still needs the user account; prepare-only step completed.

## 7 Dec 2026 - T6 cold read and PDF verification

Rebuilt DOCX and exported a 15-page PDF. Cold read from PDF text/renders plus number trace to ledgers: all headline values present, no stale single-seed values, 9 figures and 7 tables intact. Verdict FIX-THEN-SUBMIT (writing/cold_read.md): blockers are T1 metadata placeholders and IEEE template conversion, both outside T6 scope as planned. Hashes in writing/final_form.json.

## 7 Dec 2026 - Research strengthening R2-R4

Post-hoc analyses on saved models/ledgers (src/14_research_strengthening.py; plan writing/research_strengthening_plan.json). Binary operational: ToN-IoT ROC AUC 0.9999, TPR@FPR1% 1.000, ECE 0.0010; UNSW-NB15 AUC 0.9923, TPR@FPR0.1% 0.822, ECE 0.0179; Edge-IIoTset AUC 0.9923, TPR@FPR0.1% 0.860, ECE 0.0405. Confusions: UNSW backdoor/analysis/dos form a mutual triangle (recalls 0.18/0.15/0.34); Edge fingerprinting recall 0.772 but F1 0.209 (precision swamped by larger classes). Alert-path totals (detect+explain+sign): multi-class 37.5-51.6 ms, SHAP share 81-86%.

## 8 Dec 2026 - Deletion curves and manuscript research update

Ordered deletion (local SHAP vs random) on all 48 LightGBM models: local AUC drop exceeds random in five of six settings (gaps +0.154 to +0.434); ToN-IoT binary exception (gap -0.007, both near zero). Manuscript updated with R2 operational metrics, R3 confusion triangle, R4 alert-path totals and deletion-curve sentence. No retraining; saved models only.


## 9 Dec 2026 - Capacity-matched baselines and size-claim rewrite

Reviewer blocker: size and Pareto claim rested on an unconstrained Random Forest. Added src/16_fair_baselines.py (plan writing/fair_baselines_plan.json): pruned RF (depth 8, leaf 5), ExtraTrees (depth 12, leaf 2) and XGBoost (depth 6, 300/400 trees, lr 0.05) under the same eight seeds and splits, no test-set tuning; size measured from joblib bytes, binaries deleted. 48 combos, 240 fits.

Result: XGBoost is non-dominated in all six settings (0.7-12.3 MB) and matches LightGBM multi-class macro-F1 within 0.011; Edge multi-class XGBoost 0.8340 at 12.3 MB beats LightGBM 0.8312 at 35.9 MB, so LightGBM is dominated there. Pruned RF shrinks to 1.3-9.3 MB but loses 3.6-12.3 points macro-F1 in multi-class. First launch died at 10:07 to a power cut; runner now upserts each model row so an outage costs at most one fit.

Manuscript: new Table 4 (tables 4-7 renumbered), abstract clause, Fig. 2 paragraph and Section 6.1 rewritten to a competitive-trade-off claim; joblib serialization and RF non-retention disclosed; deep-detector replacement explicitly disclaimed. Rebuilt DOCX/PDF, 16 pages.

## 10 Dec 2026 - Alert protocol replaces the summed joint claim

Reviewer blocker: the joint contribution added three unrelated clocks, stated no signed payload, and left novelty against [5]/[6] thin. Added src/17_alert_protocol.py and writing/alert_protocol.md.

Protocol: canonical ids-alert/1 JSON envelope (schema, provenance, model-artifact SHA-256, alert id, UTC ms, class, confidence, float32 feature-vector SHA-256, top-5 local SHAP) signed with ML-DSA-44; ML-KEM-768 encapsulation + HKDF-SHA256 derives an AES-256-GCM session key; gateway decrypts, verifies and checks the model hash against an allow-list. A classical ECDSA-P256/ECDH-P256 comparator runs the same envelope. 48 models x 100 alerts across eight seeds.

Result: ML-DSA-44 sign 13.9-16.5 ms, verify 0.30-0.36 ms, authentication path 14.3-17.0 ms/alert at ~3.0 KB versus 0.35-0.50 ms at ~0.7 KB classical; full detect-explain-sign-verify 17.2-63.7 ms/alert. Crypto components re-baselined to pqcrypto 1.0.0 at 500 iterations (ML-DSA-44 sign 12.44 ms in isolation; the old 6.90 ms came from a removed build). Table 7 is now generated from the CSV so prose cannot drift; a session-variance note is added. R2-R4 budget refreshed.

Manuscript: title drops "joint cost study" for "detection, explanation and alert-signing cost study"; new Table 8; Section 4.7 specifies the protocol; Section 5.7 reports measured end-to-end; Section 3.1 states crypto is not part of f-theta but authenticates its alert record; Section 2 names the envelope as the novelty. 17 pages.

## 10 Dec 2026 - Explanation cost disambiguated, paired RF comparator, JBW copy

Reviewer blocker: the per-alert TreeSHAP cost was confounded. Timing one shap_values call on a K-class booster and dividing by the number of alerts prices K attributions, not one. Added src/19_explanation_cost.py, which measures inference, the all-class call and the alerted-class attribution for all 48 LightGBM models. The alerted-class cost uses a one-output slice of the same ensemble (every K-th tree, num_class=1); on a synthetic check the slice reproduced the full model's class-c SHAP values exactly (max abs difference 0.0).

Result: multi-class alerted-class cost 2.2-4.7 ms/alert; all-class 30.2 ms ToN-IoT, 38.0 ms Edge-IIoTset, 49.9 ms UNSW-NB15 (10.5-17.4x the alerted-class attribution, 92-205x inference). Capacity on one thread: 211-460 alerts/s alerted-class versus 20-33 alerts/s all-class. Edge-IIoTset all-class ranges 26.6-76.2 ms across seeds, so the per-seed range is disclosed; Fig. 4 panel (b) shows it. Corrected alert-path budget 17.3-21.7 ms, cryptography 77-85%, signing alone 75-82%. H3 restated within dataset: alerted-class cost is flat in class count (multi/binary 0.76, 0.79, 1.01); class count affects only all-class attribution. Table 5 is now eight columns, Fig. 4 and Fig. 9 regenerated by src/21_cost_figure.py.

Random-Forest comparator: sklearn RF artifacts are not retained (multi-class files exceed 1 GB), so src/20_rf_explainer_cost.py refits the benchmark configuration. Standalone RF timings proved unreproducible (82.8, 178.3, 229.5 ms/alert for the same binary forest in three sessions; a scaling probe reproduced 82 ms at n = 20/50/200, pointing at host load, not batch size). The final protocol is paired (plan v4): both models fitted and timed in one process on identical alert rows, order alternated between repeats. Paired result: RF 67 ms binary and 474 ms multi-class, against LightGBM 2.3 and 21.9 ms all-class (29.2x and 21.3x), and 215x the alerted-class path. RF trees are shared across classes, so only its all-class number exists. Scope is ToN-IoT, seed 42.

Manuscript: src/18_build_jbw_manuscript.py now reads the RF result JSON, so no placeholder can ship. DOCX/PDF rebuilt: 20 pages, 219-word abstract, 9 figures, Tables 1-8 plus A1. Fig. 4 first rendered with ~4-5 pt labels at print size; regenerated at true print size (6.5 in) so labels sit near 7 pt. Cold read re-run: all must-have numbers present, stale strings absent (30.34, 44.45, 30.27, 82-184, "explanation rather than cryptography"); remaining blockers are T1 metadata and IEEE template conversion. writing/final_form.json and writing/cold_read.md now record the v2 copy; v1 hashes kept for provenance. Machine note: the disk filled to 0 bytes during the first paired attempt (Temp cleared), and a TypeScript build was consuming ~2.4 cores during the discarded v3 RF session.

## 11 Dec 2026 - PQC benchmark provenance, two-backend comparison

Reviewer blocker: Section 4.7 and Table 7 named no library, version, build or CPU; ML-DSA-44 sign 6.90 ms against verify 0.13 ms (about 54x) is implausible for optimised native code; only means over 100 iterations were reported although rejection-sampled signing is high-variance; the abstract, H4 and Section 6.4 leaned on it.

Root cause, confirmed by measurement: pqcrypto 1.0.0 is a Rust/pyo3 extension wrapping backbone-ml-dsa 0.2.0 and backbone-ml-kem 0.2.0 with their soft (portable, no-SIMD) backend — the unoptimised path the reviewer suspected. The classical comparator already used native OpenSSL via cryptography, so the PQC-vs-classical ratio was inflated by an unfair comparison.

Fix: added src/22_native_pqc_benchmark.py, a ctypes harness over the OpenSSL 3.5.5 libcrypto provider (MSYS2 x86-64, gcc -O2 -march=nocona), one-shot EVP_DigestSign/Verify and EVP_PKEY_encapsulate/decapsulate, fresh context per op, 500 iterations after 30 warmups, reporting mean, SD, median, p95, min and max. Native ML-DSA-44 sign 1.05 +/- 0.67 ms (median 0.82, p95 2.38), verify 0.20 ms; ML-KEM-768 encaps 0.089 ms, decaps 0.070 ms. Portable signing is about 12x slower than native; the native sign/verify ratio is about 5x, not 52x. openssl speed corroborates the native order of magnitude.

Paired same-session path (src/22): 500 identical envelopes, backend order alternated, portable vs native vs classical. Portable 12.91 ms, native 1.56 ms, classical 0.29 ms per alert; portable/native 8.3x, portable/classical 44.7x, native/classical 5.4x.

Manuscript: Table 7 now lists both backends per parameter set with SD; new Table 9 gives the paired path; Section 4.7 names libraries, versions, build flags, CPU and protocol; Section 5.7 restates the corrected ratios; H4 restated (signing largest on both backends, but native makes explanation the largest stage); Section 6.4, Section 2.3 irony, highlights, Section 5.3 capacity, abstract (249 words) and conclusion updated. src/19 now emits a native alert-path budget beside the portable one; Fig. 8 rebuilt by src/23_pqc_latency_figure.py (primary op, both backends, log scale); Fig. 9 rebuilt by src/21_cost_figure.py (native vs portable auth path). DOCX/PDF rebuilt: 21 pages, 9 figures, Tables 1-9 plus A1. Cold read clean; stale scan all False; Table 9 present.

## 13 Dec 2026 - Grouped split: evaluation validity (blocker 6)

Reviewer blocker: the random 80/20 split let rows that become feature-identical after identifier/leakage-column drops straddle train and test, so test scores could ride on memorised duplicates; the leakage sentinel covered numeric features only; the eight seeds were extended after three-seed variance; hyperparameters were frozen without a rationale.

Diagnosis (src/24_split_validity.py, plan writing/split_validity_plan.json): mean test-row straddle over eight seeds is 53.7% on ToN-IoT, 45.3% on UNSW-NB15 and 4.1% on Edge-IIoTset. After the leakage drops ToN-IoT has 6,945 duplicate groups (54.6% of rows, largest 15,344) and 169 with conflicting multi-class labels; UNSW-NB15 has 15,712 groups and 2,445 conflicts.

Fix (writing/grouped_split_plan.json): group on a stable hash of the cleaned feature vector before imputation/encoding (NaN preserved), keep every row, assign whole groups greedily largest-first to the fold with the fewest rows of the group's majority class, and take the fold closest to 20% of rows as test. The library StratifiedGroupKFold gave the same guarantee at ~45 s per split and is recomputed by every downstream script, so the greedy version (~5 s) replaced it. The sentinel now covers ordinal-encoded categoricals and a duplicate probe reports any test row whose vector occurs in training. Verified: test fractions 0.1987-0.2000 over 24 runs, zero twins, deterministic per seed and seed-sensitive. ToN-IoT class shares deviate (scanning 5.8%, xss 35.7% of rows in test) because a class can sit in a few huge duplicate groups; Table A2 discloses every realised per-class fraction.

Rerun (src/26_rerun_grouped.py, resumable and self-budgeting): all 24 benchmark runs plus paired differences, operational analysis, cost protocol, alert protocol, faithfulness, local faithfulness, deletion curves, capacity-matched baselines, leaf sensitivity and figures. Results: ToN-IoT multi-class LightGBM 0.9543 -> 0.8192 +/- 0.0016 (xss 0.929 -> 0.004, ransomware 0.948 -> 0.558); Random Forest is bimodal there (0.818 on three seeds, 0.953 on five) and is reported as instability. Edge-IIoTset multi-class Random Forest now leads (0.8704 vs 0.8488); UNSW-NB15 multi-class LightGBM leads (0.6238 vs 0.6099). H1 is falsified as stated; H2 holds only on UNSW-NB15. Paired differences are labelled split-to-split variability, not population confidence. XGBoost is non-dominated in all six settings at 0.7-12.2 MB and beats LightGBM on both multi-class tasks where LightGBM is off the front. Alerted-class TreeSHAP 1.9-5.1 ms, all-class 27.5-54.5 ms; alert-path budget portable 16.1-18.9 ms (crypto 69-89%), native 3.7-7.0 ms (crypto 22-42%). The 31/63/127-leaf check moves F1 by at most 0.0048.

Rerun infrastructure fixes: steps are recomputed each cycle instead of once; aggregate cannot loop; done-checks require valid JSON (a full disk left a 0-byte result); model size in src/16_fair_baselines.py is measured with an in-memory joblib buffer because a >1 GB forest could not be written to the nearly full disk. The pre-grouped results and artifacts are archived at `_pre_grouped_archive/`; the frozen preanalysis is untouched.

Manuscript: Table 3 and 5, Sections 4.2-4.4, 5.1-5.7, 6.1-6.3, the abstract (248 words) and highlights updated; new Table A2. DOCX/PDF rebuilt: 23 pages, 9 figures, Tables 1-9 plus A1-A2. Cold read v3 recorded in writing/cold_read.md and writing/final_form.json; stale scan all False.

## 15 Dec 2026 - Reporting and scope hygiene (minor review item 7)

Reviewer item: "cross-evaluation" wording with no train-A/test-B, a leaked venue note, unfilled author metadata, PR AUC listed but never reported, identical ROC AUC for two datasets, Table 3 repeating macro-F1 as F1, a "-0.0000" interval bound, and an incomplete highlight/abstract framing.

Fixed: Table 1 roles are Primary/Secondary; the DOCX metadata subject no longer names a journal; Section 4.1 says dash placeholders in fields become missing values; PR AUC (1.000, 0.995, 0.999) is reported in Section 5.1; Table 3 shows a dash for multi-class F1 with a caption note instead of repeating macro-F1; src/11_paired_differences.py formats zero without a sign; the abstract (246 words) and conclusion now name Random Forest's binary F1 lead on Edge-IIoTset and the no-single-winner detector result. The ROC AUC concern was already resolved by the grouped rerun (UNSW 0.9916, Edge 0.9925), and the "6-42x" highlight no longer exists. Author metadata (affiliations a/b, email, funding) remains open and needs the authors; the recorded venue decision is IEEE Access.

## 15 Dec 2026 - Equal-effort MLP baseline and flow-cost columns

Gap list: the size-quality comparison had no neural point, and the explainer protocol lacked alert share and cost per flow. Added src/28_mlp_baseline.py (one hidden layer of 64 units, standardised features, early stopping, same grouped split and eight seeds; rows upserted so an interrupted run resumes) and src/29_flow_cost.py (alert share from the seed confusion matrices times the cost-protocol ms/alert).

Result: the MLP is 0.1 MB, macro-F1 0.9783/0.5611 on ToN-IoT, 0.9231/0.4544 on UNSW-NB15 and 0.7835/0.6122 on Edge-IIoTset (binary/multi-class). It is the smallest model measured, competitive on binary and well behind on multi-class. Alert shares are 0.777/0.777 (ToN), 0.606/0.678 (UNSW) and 0.815/0.860 (Edge); the multi-class alerted-class cost is therefore 1.6-3.4 s per 1,000 flows against 23.7-37.0 s all-class. The shares are properties of the attack-heavy test splits, not deployment base rates, and the text says so.

Manuscript: Table 4 gains the MLP rows (marked outside the five-method Pareto front), Fig. 2 gains its points, Section 5.1 and 6.1 describe it, and Table 5 gains alert-share and ms/1k-flows columns. DOCX/PDF rebuilt: 23 pages; cold read updated.

## 15 Dec 2026 - Attribution baselines for the local-occlusion claim

Gap list: local > fixed-global occlusion is not diagnostic without independent global rankings. Added src/30_attribution_baselines.py (plan writing/attribution_baselines_plan.json): for every dataset/seed/task it occludes the top-5 by local SHAP, LightGBM gain importance, permutation importance (1,000 rows, two repeats, macro-F1) and the random-5 control on the same 200 alerts. Output in results/xai_attribution_baselines/, findings in results/attribution_baselines_findings.json.

Result: local SHAP gives the larger probability drop than both gain and permutation top-5 in all six settings, but the margin over the better global ranking is +0.008 on ToN-IoT binary and +0.040 on UNSW-NB15 multi-class, against +0.15 on ToN-IoT multi-class and +0.14 on Edge-IIoTset multi-class. On UNSW-NB15 multi-class local (0.5723) is only just above permutation (0.5325) and gain (0.5239), so the local claim there is thin and is labelled thin. Section 5.5 states this; the random-5 control is still far below every global ranking.

DOCX/PDF rebuilt: 23 pages; cold read updated.

## 15 Dec 2026 - Batch versus single-sample TreeSHAP timing

Gap list: the cost protocol times one shap_values call on 200 alerts and divides by their number, so the per-alert cost is a batch quotient. Added src/31_batch_vs_single.py, which re-times the same all-class call and the same one-output slices one alert at a time (seed 42, all datasets and tasks; no training).

Result: single-sample calls cost about ten times the batch quotient. The alerted-class call is 13.4 ms/alert on ToN-IoT, 33.8 on UNSW-NB15 and 17.2 on Edge-IIoTset (10.6 to 10.7x); the all-class call is 5.4 to 11.2x. The reported per-alert figures therefore assume alerts are explained in batches; a deployment that explains each alert as it arrives pays the single-sample cost. Section 5.3 states this, and the limitations call the figures a batching-dependent lower bound.

DOCX/PDF rebuilt: 24 pages; cold read updated.

## 15 Dec 2026 - Interventional SHAP comparison

Gap list: interventional SHAP was the last missing attribution baseline. Added src/32_interventional_shap.py (plan writing/interventional_shap_plan.json): for seed 42 it attributes with a background sample of 100 training rows, occludes the per-alert and global top-5, and measures the top-5 overlap with path-dependent SHAP. Binary settings use 200 alerts, multi-class 50, because the interventional call is one to two orders of magnitude slower. The additivity assertion is disabled: the interventional estimator is not additive to LightGBM's predict output and SHAP raises on it.

Result: the per-alert top-5 sets overlap 0.81 to 0.93 between the two estimators and the occlusion drops are of the same order (Edge-IIoTset multi-class 0.804 against 0.843), but the global top-5 sets overlap 0.00 in all six settings. The two estimators therefore agree per alert and disagree entirely on global importance, which supports the paper's choice to claim only the local result. Section 5.5 states it.

DOCX/PDF rebuilt: 24 pages; cold read updated.

## 15 Dec 2026 - Assumptions and fragility pass

Reviewer list of nine assumptions. Seven were already stated where they arise: the grouped split and the dedup step order (Sections 4.2 and 5.1), seed non-independence (4.4), joblib serialization (4.8), host-PC scope (4.5, 4.7, 6.5), hyperparameter provenance (4.3) and the refusal to read the global |SHAP| ranking as meaningful (5.4, 6.3).

Three additions: Section 4.6 now says occlusion is off-manifold by construction but that every compared ranking uses the same replacement, so ranking comparisons are unaffected while absolute drops are not deployment effects; Section 4.7 argues the detect-explain-sign order from the envelope itself (the signed payload contains the explanation, so it must precede the signature, and the signature covers both decision and reason); and Section 6.5 states that the grouped split is not a temporal split because the released CSVs carry no usable timestamp. Section 5.4 also cites the interventional result (global top-5 overlap 0.00) as estimator dependence.

DOCX/PDF rebuilt: 24 pages; cold read updated.

## 15 Dec 2026 - Internal-contradiction pass

Reviewer list of four contradictions. Two quoted text that no longer exists in the current build: there is no "locked multi-seed protocol" sentence (Section 4.4 discloses the seed extension and Section 2.1 says only that no post-hoc hyperparameter search was run), and the occlusion numbers 0.48465/0.589 and 0.816/0.625 predate the grouped rerun.

Fixed: the fourth highlight now says the global ranking barely moves under label permutation, which is a failed sanity check, instead of framing it as survival; Section 6.3 says a stable ranking is the failing outcome, not a pass; Table 6's caption states that its occlusion figures are the fixed global top-5 while Section 5.5 reports the per-alert local and random-5 values; and Section 5.3 adds that model size does not order the costs either (all binary LightGBM models are 2.0 MB but range 2.15-4.78 ms, and Edge-IIoTset multi-class is both the largest model and the cheapest at 1.87 ms).

DOCX/PDF rebuilt: 24 pages; cold read updated.

## 15 Dec 2026 - Author-question pass

Reviewer questions answered from the current artifacts, and two clarifications added where the paper left a question open. Section 4.5 now says inference is one vectorised batch predict over the test set divided by its row count, not a per-row loop. Section 4.2 now says proto and service are kept because they are protocol and Zeek service labels, not identifiers or port proxies.

The remaining questions are answered by existing text or data: no re-dedupe is done because identical post-drop vectors are grouped (§4.2); no timestamp or port field remains in the 30 ToN-IoT features; the all-class cost does cover K outputs (Table 5 separates it from the alerted class); the 6.9 ms ML-DSA figure came from a removed build and both current backends are named in Table 7; pruned RF at 8.0 MB is 0.042 macro-F1 behind LightGBM on ToN-IoT multi-class, so no; hyperparameters were frozen before the campaign with no test tuning (§4.3); and Table 6's global and Section 5.5's local occlusion do use the same 200 alerts per model (same sampling code and seed), differing only in ranking.

DOCX/PDF rebuilt: 24 pages; cold read updated.

## 15 Dec 2026 - Nadeau-Bengio corrected paired test

Fix list (statistics): the paired intervals were naive t intervals over eight overlapping resamples of one dataset. src/11_paired_differences.py now applies the Nadeau-Bengio correction (variance scaled by 1/k + n_test/n_train, df = k-1) and writes the corrected interval and p-value beside the mean difference and sign count; the naive interval is kept in the CSV for comparison. Section 4.4 names the test and Section 5.1 reports the outcome.

Result: every paired difference is significant at p < 0.05 under the correction except UNSW-NB15 binary macro-F1 (+0.0003, p = 0.084). Edge binary p < 0.001, ToN multi-class p = 0.0009 (despite the bimodal forest), UNSW multi-class p < 0.001.

DOCX/PDF rebuilt: 24 pages; cold read updated.

## 15 Dec 2026 - PQC benchmark at 1,000 iterations

Fix list item 2: the component benchmark used 500 iterations. The 500-iteration outputs were archived at `_pqc_500_archive/` and a hashed plan (writing/pqc_benchmark_iters1000_plan.json) records the change; src/05_pqc_benchmark.py now defaults to 1,000 iterations and src/22_native_pqc_benchmark.py was run with --iters 1000.

Result: portable ML-DSA-44 sign 12.44 ms unchanged in order, native ML-DSA-44 sign 0.94 +/- 0.65 ms (median 0.72, p95 2.23), verify 0.17 ms; ML-KEM-768 encaps 0.11 ms, decaps 0.06 ms. The paired path is now portable 10.89 ms, native 1.32 ms, classical 0.24 ms per alert (portable/native 8.25x, portable/classical 45.8x, native/classical 5.55x). Because the absolute values move between sessions, Sections 6.4 and 7 now state the sign ordering and the ratio rather than a specific portable signing millisecond value. Section 5.3 also now says the alerted-class multi/binary ratios (0.64-1.06) sit below the tree-count ratio (1.33), and gives the per-1,000-trees cost (4.7-15.9 ms).

DOCX/PDF rebuilt: 24 pages; cold read updated.


## 23 Dec 2026 - Reference check completed

Follow-up: references 5, 6 and 14 were then verified through their DOI landing pages (IEEE 10.1109/TCE.2025.3569904, Nature 10.1038/s41598-026-76310-5, PeerJ 10.7717/peerj-cs.3502); all three match the manuscript as supplied. Reference 13 was corrected to PMLR 119:5491-5500 in the previous commit. T-065 is closed.

## 24 Dec 2026 - PQC setup attribution and ranking-index bug (T-058, T-055)

src/50_pqc_setup_diagnostic.py (hashed plan writing/pqc_setup_diagnostic_plan.json) separates per-call EVP setup from the operation on alternating blocks of 1,000 iterations: native ML-KEM encaps/decaps median ratio 1.01-1.33 with per-call context creation but 0.65-0.69 on pre-built contexts, because encapsulation's context setup costs 0.047-0.105 ms against 0.009-0.033 ms for decapsulation; the cached length query accounts for only 0.002-0.018 ms. The encapsulated asymmetry is therefore an EVP setup artefact. Committed native benchmark outputs were restored from `_pqc_pre_encaps_fix_archive/` after a noisy full rerun; the diagnostic never overwrites them. All remaining prose mentions of the software PQC backend were renamed from "portable" so they cannot be read as MCU/device evidence.

src/51_ranking_audit.py (hashed plan writing/ranking_audit_plan.json) recomputes interventional and path-dependent rankings on identical alerts and feature_names, with 2,000 bootstrap resamples: global Spearman 0.914-0.969, per-alert top-5 overlap 0.81-0.93, global top-5 overlap 0.80-1.00. This exposed a bug in src/32_interventional_shap.py, which intersected integer indices with feature-name strings and therefore reported 0.00 global overlap in all six settings. The bug is fixed and 32 is being rerun; Section 5.5 and Table A7 now report the corrected agreement.

## 24 Dec 2026 - Five more review fixes (T-039, T-041, T-047, T-055, T-058)

Hashed extension plans in `writing/` record every new experiment; no committed result file was
overwritten except `results/interventional_shap.json`, regenerated after fixing the global-overlap
indexing bug in `src/32_interventional_shap.py`.

- T-039: `src/52_model_complexity.py` reports tree, node and leaf counts plus a common compact
  format (`compact-tree-v1`, canonical nested-list trees, gzip-9, SHA-256) for all five baselines
  at seed 42, with retrain-script hashes. Section 4.8, 5.1 and Table A10 show that the forest's
  size advantage holds structurally (1.19-7.86M nodes vs 0.47-0.67M for LightGBM) and in the
  common format (1,020.1 MB to 18.1 MB on Edge-IIoTset).
- T-041: `src/54_rf_stability.py` adds 20 grouped splits (seeds 100-119) to the 8 master seeds.
  Over 28 splits Random Forest is bimodal (median 0.9504, IQR 0.8211-0.9528, 8 low / 20 high,
  widest gap 0.1263) while LightGBM has median 0.8185 +/- 0.0023. Section 5.1 and Table A9
  report per-seed values and base the verdict on the median.
- T-047: `src/53_three_objective.py` computes the three-objective (macro-F1, size, latency) front
  from all eight seeds and measures paired TreeSHAP cost for XGBoost and pruned RF. Adding latency
  removes nothing but widens the front (unconstrained RF enters in three settings; XGBoost stays
  in all six). XGBoost is the cheapest explainer in four of six settings (0.22-0.50x LightGBM),
  pruned RF is 0.25-2.24x, and unconstrained RF is 18-806x. Section 5.1, 5.3 and Table A8.
- T-055: `src/51_ranking_audit.py` recomputes both rankings on identical alerts and feature_names
  with 2,000 bootstrap resamples (global Spearman 0.914-0.969, per-alert top-5 0.81-0.93,
  global top-5 0.80-1.00), exposing the indexing bug in `32_interventional_shap.py`. Section 5.5
  and Table A7 correct the earlier 0.00 claim.
- T-058: `src/50_pqc_setup_diagnostic.py` separates EVP setup from the operation with pre-built
  contexts (ML-KEM encaps/decaps median ratio 1.01-1.33 per-call vs 0.65-0.69 pre-built),
  attributing the asymmetry to context setup rather than a cryptographic inversion.

DOCX/PDF rebuilt: 31 pages; cold-read audit clean (0 missing must-haves, 0 stale strings).

## 24 Dec 2026 - T-035 reference-C PQC build and backend profiling

- `src/57_reference_c_pqc.py` clones PQClean at commit `0586a824`, compiles the portable
  reference C implementations of ML-KEM-768 and ML-DSA-44 with MSVC `/O2` and no SIMD flags
  (sources in `src/reference_c/`, Windows CSPRNG shim included), and times them on the same host.
  Reference C: ML-KEM-768 encaps 0.154 ms, decaps 0.163 ms, ML-DSA-44 sign 0.710 ms.
  The software backend matches it at encapsulation (0.122/0.161 ms) but is 17.8x slower at
  signing (12.68 ms); OpenSSL signs in 0.94 ms. The 8-13x gap is therefore specific to the
  pqcrypto Rust signing path, not to scalar code, ML-DSA or post-quantum cryptography.
- `src/55_pqc_profile.py` cProfiles the software backend: Python wrapper self-time is 0.00% of
  the total, so the cost sits inside the compiled call. It also records pqcrypto 1.0.0 metadata
  and the OpenSSL compiler line (`-march=nocona`, no AVX2), which rules out a SIMD explanation.
- Manuscript: Section 4.7 now describes three backends, the paragraph after Table 7 reports the
  reference-C comparison, Table 7 gains reference-C rows and Table A11 records the profiling.
  All "non-SIMD backend" prose removed.

## 25 Dec 2026 - T-028 capacity sweep, T-054 Edge-IIoTset artefacts

- T-028: `src/59_param_sensitivity.py` sweeps LightGBM leaves (31/63/127), Random Forest
  depth with leaf=5 (6/8/12/unlimited) and XGBoost depth (3/6/9) over eight seeds on ToN-IoT
  multi-class, paired by seed against the reported configuration. LightGBM is flat
  (0.8197/0.8192/0.8193, paired +0.0001 at 127 leaves, worst seed -0.0012). Random Forest's
  advantage is single-sample leaves, not depth: leaf=5 costs about 0.10 macro-F1 at every
  depth (0.8075 at unlimited depth vs 0.9023 reported). XGBoost depth 3 scores 0.9190 +/- 0.0466
  against 0.8333 +/- 0.0472 at the frozen depth 6 (+0.0857 paired, losing on one seed), so the
  reported XGBoost score is conservative by about 0.09 macro-F1. Section 5.1 and Table A13.
- T-054: `src/58_artefact_feature_audit.py` audits the eleven Edge-IIoTset transport-artefact
  columns (per-flow ack/seq counters, packet checksums, the capture stream index, inter-packet
  delta, Modbus transaction ids) with single-feature AUC and an eight-seed artefact-free rerun.
  Removing them drops binary macro-F1 from 0.9106 to 0.4476 and multi-class from 0.8488 to 0.1939.
  `src/62_artefact_control.py` separates the two causes: on the reported splits with the same
  columns removed only at fit time the paired loss is -0.2561 (binary LightGBM) and -0.3756
  (multi-class), so about half is the fields and half the coarser grouping they induce. The top
  features move from tcp.ack/tcp.seq/udp.stream to dns.qry.name.len, tcp.connection.syn and
  tcp.connection.synack. Edge-IIoTset is now reported as a capture-dependent upper bound.
  Section 5.1, Table A12, `src/artefact_list.py` holds the shared drop list.
- T-051: `src/60_single_output_rf.py` trains and times the one-vs-rest projection the reviewer
  asked for: ten binary 250-tree forests per seed, three seeds, 50 shared alert rows, TreeSHAP
  repeated three times. One class costs 3,704 ms per alert against 18,960 ms for the shared
  multi-output forest, but explaining all ten classes costs 37,042 ms (1.95x the shared forest,
  30.6x LightGBM at 1,212 ms), and the ten forests serialize to 217.2 MB against 163.6 MB.
  Section 5.3 and Table A14; the "no one-output slice" wording now distinguishes the trained
  ensemble from the separately trained projection.
- T-032: `src/61_timing_control.py` pins the process to cores 2-5 at high priority on the High
  performance power plan, interleaves four models inside each of three sessions (five inference
  repeats, two TreeSHAP repeats), and bootstraps 95% median intervals (2,000 resamples) for ToN-IoT
  binary and UNSW-NB15 multi-class. TreeSHAP medians: ToN-IoT binary 1.36 ms (XGBoost), 4.12
  (LightGBM), 5.63 (pruned forest), 70.8 (unconstrained forest); UNSW-NB15 multi-class 16.3
  (pruned forest), 20.9 (XGBoost), 59.2 (LightGBM), 7,322 (unconstrained forest). Frequency
  cannot be locked from user space; the power scheme and measured 2.8 GHz state are recorded.
  Section 4.5 and 5.1 add the controlled repeat and Table A15 reports medians, intervals and
  min-max.

## 26 Dec 2026 - coarse stratified split (T-024, T-025)

Replaced the exact-hash grouped split with a coarse quantised, class-stratified grouped split
(`src/harness.py`; plan `writing/coarse_stratified_split_plan.json`, SHA-256
`52eacb09be749b35d9ee30425fd8bbfa6eb5334d8b3aa6d135024b673b95959a`). Numeric columns with at
most 32 distinct values stay exact, higher-cardinality numeric columns are cut into at most 20
quantile bins, strings stay exact; whole groups go into five folds by class-weighted greedy
assignment and the test fold minimises max per-class inclusion deviation among folds holding
15-25% of rows. Diagnostics added: `src/42_split_stratification.py` (Table A2 and per-class
fractions), `src/46_class_group_stats.py` (Table A11), `src/40_near_duplicate.py` and
`results/random_vs_grouped.md`.

All split-dependent stages were rerun through `src/63_rerun_coarse.py`: 24 benchmark runs,
aggregate/paired differences, operational analysis, cost protocol, alert path, alert protocol,
faithfulness and local faithfulness, deletion curves, capacity-matched baselines, MLP, leaf and
capacity sweeps, RF stability, parameter sensitivity, single-output RF, pinned timing, Edge
artefact audit plus the fixed-split control (`src/62_artefact_control.py`; fixed a namedtuple
indexing bug at line 72), flow cost, and figures. The manuscript `src/18_build_jbw_manuscript.py`
was rewritten from the new results: abstract, Sections 4.2, 5.1-5.7, 6.1-6.5, conclusion,
appendix text and Tables 3, 5, A1-A15; abstract stays at 257 words.

Headlines under the new split (eight-seed mean +/- SD): ToN-IoT binary LightGBM 0.9954/0.9979,
multi-class 0.9457 +/- 0.0052 at 25.5 MB against forest 0.9284 +/- 0.0100 at 146.2 MB (xss
0.910, ransomware 0.993, mitm 0.716); UNSW-NB15 binary 0.9553 F1, multi-class 0.6279; Edge-IIoTset
binary 0.9032 macro, multi-class 0.8156. Random-to-grouped change is modest and mixed: ToN 0.954
to 0.946, UNSW 0.593 to 0.628, Edge 0.831 to 0.816, binary F1 at most 0.0085. H1 is not supported
as registered (narrower falsifier not triggered; not called decisively falsified); H2 holds on
all three multi-class settings. The forest is not bimodal (SD 0.010 across eight seeds, 0.009
across 28 splits; 20 fresh seeds 100-119 added in `results/rf_stability_20splits.json`), and
LightGBM leads multi-class macro-F1 on all 28 splits. Near-duplicates remain under coarse
grouping (99.4% of ToN-IoT, 76.2% of Edge-IIoTset, 15.8% of UNSW-NB15 test rows have a training
neighbour within 0.1), so scores are still reported as upper bounds.

Edge-IIoTset artefact audit under the new split: removing eleven transport fields drops binary
macro-F1 0.9032 to 0.3010 (forest 0.9132 to 0.3166) and multi-class 0.8156 to 0.0982 (forest
0.8092 to 0.1895). The fixed-split control gives paired losses -0.2473/-0.3653 (LightGBM)
against full falls -0.6022/-0.7174, so 41-57% of the loss is the fields and the rest the coarser
grouping. Cost and latency under the new split: alerted-class TreeSHAP 2.4-4.9 ms per alert,
all-class 25.8-52.0 ms (10.5-13.7x), per 1,000 flows 1.9-3.4 s against 19.9-35.3 s; paired RF
explainer cost 15-860x LightGBM; single-output RF projection 65.8 ms per class vs 339 ms shared
(all ten classes 658 ms, 1.94x, 194.6 MB vs 144.5 MB). Parameter sweep: LightGBM 31/63/127
leaves 0.9465/0.9457/0.9441, forest leaf 5 at unlimited depth 0.9352 (+0.0068, 6/8), depth 8
0.9042, depth 6 0.7461, XGBoost depth 3 0.9306 (-0.0145, 0/8), depth 9 0.9468 (+0.0018, 6/8);
the old "leaf bound costs 0.10 at every depth" and "XGBoost conservative by 0.09" claims are
withdrawn. Pinned timing repeat: ToN-IoT binary TreeSHAP 1.46/5.71/5.81/76.69 ms
(XGBoost/LightGBM/pruned forest/forest), UNSW-NB15 multi-class 16.17/20.96/56.93/7,117.6 ms;
forest 13-440x slower. Three-objective front: nothing dropped by latency; XGBoost on the front
in all six, forest in four, LightGBM in three.

Old split-dependent results and artefacts are archived at `_exact_split_archive` (outside the
repo); `writing/final_form.json` and `writing/cold_read.md` were refreshed. Rebuilt DOCX/PDF:
37 pages, 19,855 PDF words; audit 43/43 must-have strings, 0 stale, T1 placeholders unchanged.
