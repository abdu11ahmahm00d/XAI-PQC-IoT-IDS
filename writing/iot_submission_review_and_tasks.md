# RX-IDS v3 → *Internet of Things* (Elsevier): problems, journal study, paper study, task plan

**Date:** 29 December 2026
**Scope:** review of `RX-IDS_manuscript_final_v3.pdf` against the committed paper-6 repo, plus what Elsevier's *Internet of Things* journal asks for, what five recent *Internet of Things* papers did, and a prioritised task list to make the paper submission-ready for that journal.

**Inputs used**
- `writing/RX-IDS_manuscript_final_v3.pdf` — 13 pages, 7,205 words, 5 figures, 3 tables, 30 references, 191-word abstract; SHA-256 `09615300…`; built 29 Dec 2026 13:16; **not** a build of the committed repo.
- Repo [XAI-PQC-IoT-IDS](https://github.com/Munkasiiiiir/XAI-PQC-IoT-IDS) (fork [abdu11ahmahm00d/XAI-PQC-IoT-IDS](https://github.com/abdu11ahmahm00d/XAI-PQC-IoT-IDS)): branch `seed-extension` at `23eb2c2` (26 Dec 2026) — 37-page Neurocomputing build recorded in `writing/final_form.json` (9 figures, 9 tables, 15 appendix tables, 257-word abstract), `results/*.json|md`, `writing/preanalysis.json`, `writing/cold_read.md`, `writing/final_form.json`. `origin/main` is at `e87da663` (the commit v3 cites).
- Elsevier *Internet of Things* Guide for Authors (journal homepage + `elsevier.com/journals/internet-of-things/2542-6605/guide-for-authors`, accessed 29 Dec 2026; reference-style wording from the archived guide).
- Five *Internet of Things* papers read in full (plus two extra): DOIs in §3.
- Other-agent suggestions (10 items) — extracted from the other agent's attached suggestion list; mapped into the task list as `(other-agent #n)`. Note: its page numbers refer to its copy; our v3 is 13 pages, so verify against the current PDF.

---

## 1. Problems in v3 — detail + short fix

### 1A. Hard submission blockers

- **The entire supplement is missing.** v3 cites 44 Supplementary Tables (S1–S44), 5 Supplementary Figures (S1–S5) and 4 Supplementary Notes (N1–N4) — 57 "Supplementary" mentions — but the PDF ends at the declarations. Much of the supporting method (split details, baselines, tuned results, raw timing tables, queue simulation, port recovery, faithfulness checks) lives only there.
  - **Fix:** generate the supplement (S1–S44, S1–S5, N1–N4) from the same frozen results, add a caption for every item, check every in-text cross-reference, and submit it with the manuscript (Elsevier: supplementary material must be submitted at the same time and is published as received).

- **The cited code commit is on `origin/main`, but the reviewed results are from `seed-extension`.** v3 cites `https://github.com/Munkasiiiiir/XAI-PQC-IoT-IDS` at commit `e87da663ec1443f133089c41c9fca010fbe36b8a`; that commit is the tip of `origin/main` (merge of PR #4) and includes `ARTIFACT_README.md`, `results/`, `src/` and `writing/`. The branch this review compared against (`seed-extension`, `23eb2c2`) is behind it, and v3's numbers match neither branch's `results/findings_all.json`. v3's code sentence also still carries an editorial note to add the package and replace the hash.
  - **Fix:** identify the exact commit that produced the v3 numbers, cite that commit (or drop the editorial note), tag a release/Zenodo DOI, and verify `ARTIFACT_README.md` against a clean checkout.

- **Required/expected front matter is absent.** No Keywords (journal requires 1–7), no Highlights (3–5 bullets, each ≤85 characters including spaces, separate editable file), no graphical abstract (encouraged; ≥1328 px wide, longest side horizontal, readable at 13 cm, separate file).
  - **Fix:** add 5–7 keywords (avoid "and"/"of" phrases); write 3–5 highlights ≤85 chars each; build a graphical abstract from Fig. 5 or the deployment figure; submit highlights/graphical abstract as separate files.

- **Citation style is Nature-style superscript, not Elsevier numeric.** v3 uses superscript numbers (`measurable1–3`, `authors1–3`) and a Vancouver-like numbered list; the journal's reference style is bracketed `[n]` in citation order (confirmed in the guide and used by every sampled IoT paper). Also only 30 references — the sampled IoT papers carry far more (see §3).
  - **Fix:** convert to `[n]` in-text citations in order of appearance; keep DOIs; expand the reference list with IoT-specific related work (see §4).

### 1B. Numbers and results that do not match the committed repo

- **Table 1 does not reproduce `results/findings_all.json` (8 seeds) and `results/fair_baselines_summary.md`.** v3's caption says "Macro-F1", but the ToN-IoT binary row is the positive-class F1, while the UNSW-NB15 and Edge-IIoTset binary rows are macro-F1 — a metric-label mix inside one table.

  | v3 Table 1 cell | v3 value | Committed repo (8 seeds) | Status |
  |---|---|---|---|
  | ToN-IoT binary LGBM / RF | 0.997 / 0.997 | F1 0.9979 / 0.9985; macro-F1 0.9954 / 0.9967 | **Metric mix** (row is F1, caption says macro-F1) |
  | ToN-IoT multi LGBM | 0.949 ± 0.007 | 0.9457 ± 0.0052 | **Mismatch** |
  | ToN-IoT multi RF | 0.935 ± 0.006 | 0.9284 ± 0.0100 | **Mismatch** |
  | ToN-IoT multi XGBoost | 0.947 ± 0.006 | 0.9450 | **Mismatch** |
  | ToN-IoT multi diff / p | +0.014, p = 0.013 | +0.0173, raw NB p = 0.0060 | **Mismatch** |
  | UNSW-NB15 binary LGBM / RF | 0.941 / 0.941 | 0.9407 / 0.9406 | OK (rounding) |
  | UNSW-NB15 multi LGBM | 0.623 ± 0.007 | 0.6279 ± 0.0088 | **Mismatch** |
  | UNSW-NB15 multi RF | 0.609 ± 0.010 | 0.6089 ± 0.0076 | OK |
  | UNSW-NB15 multi XGBoost | 0.606 ± 0.008 | 0.5997 | **Mismatch** |
  | UNSW-NB15 multi diff / p | +0.015, p = 0.078 | +0.0190, raw NB p = 0.0032 | **Mismatch** |
  | Edge-IIoTset binary LGBM / RF / XGB | 0.902 / 0.915 / 0.909 | 0.9032 / 0.9132 / 0.9075 | **Small mismatch** |
  | Edge-IIoTset multi LGBM / RF / XGB | 0.817 / 0.810 / 0.823 | 0.8156 / 0.8092 / 0.8204 | LGBM/XGB mismatch, RF OK |
  | Edge-IIoTset multi diff / p | +0.006, p = 0.002 | +0.0063, raw NB p = 0.0034 | **Mismatch** |

  - **Fix:** regenerate Table 1 from one frozen source (`results/findings_all.json` + `fair_baselines_summary.md` + `paired_differences.md`), label the metric per row, and state the multiplicity family for every p-value. If the v3 numbers come from a newer run, commit that run and make it the single source of truth.

- **The "Random" column is an unreported new experiment.** v3 reports 20 splits with "groups placed at random" (Methods: seeds from 100 multiply group sizes by log-normal noise, σ = 0.5) and ToN multi-class 0.911/0.901. The repo has no log-normal/σ code, no 20-split placement results, and its own random-vs-grouped comparison is different: ToN multi 0.9543→0.9457, UNSW multi 0.5927→0.6279, Edge multi 0.8312→0.8156 (`results/random_vs_grouped.md`); seeds 100–119 give LightGBM 0.9464 / RF 0.9277 (`results/rf_stability_20splits.md`).
  - **Fix:** commit the log-normal placement code, split plan/hash and per-seed results, or remove the "Random" column and use the committed random-vs-grouped analysis. Do not leave the column unsupported.

- **Timings come from a different host and run.** v3 Methods describe an Ubuntu 24.04 two-core Xeon VM (Python 3.13.18, OpenSSL 3.5.5; 27 Dec 2026, plus 10 later sessions on 28 Dec). The committed repo timings are Windows 10 / i7-7700HQ / Python 3.11.9. Examples: OpenSSL ML-DSA-44 sign 0.35 ms (v3) vs 0.941 ms (repo); pqcrypto 5.31 vs 12.679 ms; PQClean scalar C 0.26 vs 0.590 ms; alerted-class explain 2.1–5.4 vs 2.4–4.9 ms; whole path 3.4–6.3 ms LightGBM / 0.7–1.1 ms XGBoost (v3) vs 16–20 ms portable / 4–7 ms native (repo).
  - **Fix:** pick one host for the headline, commit the raw timing logs and environment table (CPU, OS, Python, OpenSSL, pqcrypto, PQClean commit, thread affinity), or report both hosts with explicit labels. Never compare across hosts without saying so.

- **New analyses in v3 are absent from `results/`** (last touched 26 Dec): near-duplicate row-removal curve (0.28 vs 0.85 at r = 0.1), port-recovery probe (0.85 vs 0.36 baseline; −0.282 multi-class without five port-predictive features), tuned-by-grouped-CV results, queue simulation (204/205; 61 ms batch wait), 10 extra timing sessions, one-vs-two threads, S19 size sweeps, 73% Jaccard etc.
  - **Fix:** commit scripts, plans, per-seed results and logs for every new analysis, or remove the claims. The manuscript must be reproducible from the cited commit.

- **The Edge-IIoTset artefact result was softened.** v3's headline and Table 3 use the **same-split control** (0.902→0.655 binary; 0.817→0.452 multi-class; "−0.36"; abstract "cut Edge-IIoTset to 0.45"). The committed headline is the **fresh-split collapse**: 0.9032→0.3010 binary and 0.8156→0.0982 multi-class (forest 0.9132→0.3166 / 0.8092→0.1895), plus the 41–57% decomposition — v3 relegates that to the unreceived Table S14.
  - **Fix:** decide which is the headline; report both with explicit labels ("fresh split" vs "same-split control"); include the collapse and decomposition in the main text; make abstract, Table 3 and Discussion agree.

- **H1 verdict changed.** v3 says "H1 (LightGBM not worse than the forest) and H2 (smaller) held under the reported splits". The committed audit (`writing/cold_read.md`) says H1 is **not supported as registered** (ToN-IoT gap 0.0013, Edge-IIoTset gap 0.0100, each below one forest SD; not decisively falsified), while H2 holds on all three multi-class settings (5.7–40.6× smaller).
  - **Fix:** align wording with `writing/preanalysis.json` and `cold_read.md`; state the registered falsifier; label the changed split/baselines/tests as exploratory (v3 itself says "this is not a confirmatory test"); report H3 (not supported) and H4 (failed for LightGBM multi-class with OpenSSL) the same way.

- **Abstract is 191 words** (allowed ≤250) but omits the port-recovery finding and the tuned-vs-frozen distinction; "cut Edge-IIoTset to 0.45" refers to the same-split control, not the fresh-split collapse.
  - **Fix:** expand to ~250 words with the port finding, the tuning clause, and the correct Edge result; keep "all scores are upper bounds" and the host-only caveat.

### 1C. Structure and content gaps relative to what *Internet of Things* publishes

- **Structure is Scientific Reports style:** Abstract → Introduction → Results → Discussion → Methods → Data/Code availability → References. No Related work section (folded into Introduction), no Conclusion, no separate Limitations heading (a limits paragraph sits in Discussion).
  - **Fix:** reorder to Introduction → Related work → Methods → Results → Discussion → Conclusion; use numbered sections (1, 1.1, …); give Limitations its own subsection; keep declarations before references.

- **Committed main-text content was dropped:** capacity-matched baselines (ExtraTrees, MLP, depth-limited forest), confusion/global-SHAP figures, RF explainer / single-output RF results, 28-split RF stability and variance decomposition. v3 has 5 figures and 3 tables vs 9 figures / 9 tables / 15 appendix tables in the committed 37-page version. The protocol/envelope specification, explanation-cost table, signing/hybrid table and stage breakdown are now only in the supplement.
  - **Fix:** move the material an IoT reader needs into the main text (protocol/envelope, explanation-cost and signing tables, stage breakdown, capacity-matched baselines, stability/variance decomposition); keep the rest in the supplement.

- **No resource-constrained or device evidence.** v3 explicitly says "We ran nothing on a Raspberry Pi or a microcontroller"; all times are from one host core. For an IoT journal this is the biggest credibility gap.
  - **Fix:** see IOT-14 (resource-capped host runs + instruction counts); label every result "resource-capped host" or "instruction counts", never "device timing".

- **Message size is reported in bytes only** (680→3,030 bytes; 160-byte Merkle proof), with no frame/packet or bytes-per-hour accounting for constrained links.
  - **Fix:** see IOT-15.

- **No deployment view.** Fig. 1 shows the protocol but not where each stage runs (sensor / gateway / server) or the message sizes.
  - **Fix:** see IOT-16.

- **Top-k SHAP is fixed at 5.** No sensitivity to the number of features carried in the signed envelope.
  - **Fix:** see IOT-17.

- **No practitioner guidance.** The "Pricing the alert as one unit changes which numbers matter" takeaway is not packaged as a decision table.
  - **Fix:** see IOT-18.

- **Scoring uses the training libraries' `predict` routine.** No compiled tree inference.
  - **Fix:** see IOT-19.

- **Venue docs are stale.** `writing/venue_decision.md/json` still say IEEE Access (APC $2,160). *Internet of Things* is going fully open access: an APC applies to articles submitted and accepted after peer review from 15 Sep 2026, and the journal is fully OA from 1 Jan 2027. Budget/APC amount was not verified (OA page blocked); confirm before submitting.
  - **Fix:** update venue docs to *Internet of Things*; record the APC and check institutional/funder coverage.

---

## 2. What *Internet of Things* (Elsevier) wants — verified from the Guide for Authors

**Journal identity and scope**
- *Internet of Things; Engineering Cyber Physical Human Systems* (Elsevier; ISSN 2542-6605). Metrics shown on the journal page: Impact Factor 7.1, CiteScore 16.3. It is now open access (fully OA from 1 Jan 2027; APC applies from 15 Sep 2026 to submissions accepted after peer review).
- Comprehensive journal encouraging cross-collaboration between researchers, engineers and practitioners in IoT and cyber-physical-human systems. Article types include Full Research papers, Survey Papers, Open Software and Data, Tutorials and best practices, Case studies, Whitepapers.
- The paper must read as an IoT/cyber-physical systems contribution, not a generic ML benchmark. Frame the alert path, the constrained gateway, PQC migration and operator workload as the IoT problem.

**Peer review and submission**
- Single-anonymized review; editor triage, then typically at least two reviewers.
- Submit editable source: `.doc`/`.docx` or `.tex` (plus PDF if LaTeX). **A PDF alone is not acceptable.** Word files must be single-column (v3's single-column layout is fine); double-column only for LaTeX. Remove strikethrough/underline unless scientifically relevant.
- Use the Elsevier LaTeX template if submitting LaTeX; all editable source files at submission.

**Front matter**
- **Title page:** concise title; full author names in submission order; affiliations with lowercase superscript letters and full postal address + country; corresponding author clearly marked with email (published).
- **Abstract:** ≤250 words; state purpose, basic procedures, main findings (with statistical significance where applicable), principal conclusions, novel/important aspects; stand-alone; avoid references (if essential, author–year); define uncommon abbreviations.
- **Keywords:** 1–7, English; avoid multi-word phrases with "and"/"of"; abbreviations only if established.
- **Highlights:** encouraged; 3–5 bullet points, each ≤85 characters including spaces; submit as a separate editable file with "highlights" in the file name.
- **Graphical abstract:** encouraged; separate file; ≥1328 px wide, longest side horizontal, readable at 13 cm; TIFF/EPS/PDF/MS Office.

**Structure**
- Numbered sections (1, 1.1, 1.1.1, …); use the numbering for cross-references; headings on separate lines; do not number the abstract.
- Theory/calculation sections as needed; footnotes sparingly and numbered.
- **Acknowledgements:** separate section directly before the reference list; not on the title page or as a footnote.
- **CRediT author contributions:** required (Conceptualization, Data curation, Formal analysis, Funding acquisition, Investigation, Methodology, Project administration, Resources, Software, Supervision, Validation, Visualization, Writing – original draft, Writing – review & editing).
- **Appendices:** A, B, …; separate numbering (Eq. (A.1), Table A.1, Fig. A.1).
- **References:** Elsevier numeric style — cite as `[n]` in line with the text; number the list in citation order; examples use author initials, title, journal, volume, pages/article number, year, DOI. Reference formatting is flexible at submission (consistent style + all metadata + DOI encouraged), but bracketed numeric citations are the journal style and what readers/reviewers expect.

**Data, code, supplementary, declarations**
- **Research data — Option C (required):** deposit research data in a relevant repository, provide the link at submission, or make a statement explaining why sharing is not possible (the statement appears in the article). Cite datasets in the manuscript and reference list.
- **Supplementary material:** encouraged; must be accurate/relevant; cite every file in the text; submit at the same time as the manuscript; include a concise caption per file; published online as received (not typeset) — clean the formatting.
- **Declaration of competing interest:** required for all authors (via Elsevier declarations tool); use "I have nothing to declare" if none; upload the resulting Word document.
- **Funding sources:** must disclose funding and sponsor roles; if none, use the standard no-specific-grant sentence.
- **Declaration of generative AI and AI-assisted technologies:** required at submission if such tools were used in manuscript preparation; new section before the reference list; authors remain accountable for accuracy and references; AI tools cannot be authors.
- **Submission checklist:** corresponding author + full contact details; all files uploaded (artwork, videos, supplementary, captions); spelling/grammar checked; every reference cited and vice versa; permissions for third-party material; all authors understand APC responsibility for open access.

**What this means for v3, in one line:** v3's scientific caution is good, but the package is not yet an Elsevier *Internet of Things* submission: no supplement, missing keywords/highlights/graphical abstract, superscript citations, no Related work/Conclusion, and no resource-constrained evidence.

---

## 3. What five *Internet of Things* papers did (and what to copy)

Read in full from the journal (DOI links below):

1. **Reed, Dooley, Kouadri Mostéfaoui (2025), "SA-IDS: A single attribute intrusion detection system for Slow DoS attacks in IoT networks", *Internet of Things* 30, 101512. doi:10.1016/j.iot.2025.101512**
   - Live IoT testbed: Raspberry Pi 4 nodes (legitimate, slow, malicious), Apache web server; real high-latency traffic, stealthy Slow DoS variants.
   - Single-attribute (`Δt`) variable-threshold detector; explicit comparison against static thresholds; statistical significance of differences; detection accuracy/precision vs lightweight ML (J48, REPTree, Random Forest).
   - Clear practical framing: distinguish malicious slow nodes from genuinely slow legitimate nodes in stochastic IoT traffic.
   - Data: "available on request"; future work: resource analysis and comparison with existing Slow DoS detectors.
   - **Copy:** a concrete operational problem, a real (or realistic) testbed, statistical significance, and a clear "what an operator gets" framing. **Avoid:** leaving resource analysis to future work — IoT reviewers will ask.

2. **Rodríguez, Mehavilla, Alesanco, García (2026), "A rule-based label harmonization framework for cross-dataset IoT intrusion detection", *Internet of Things*, 102030. doi:10.1016/j.iot.2026.102030**
   - Three public datasets (CIC-IoT-2023, IoT-23, IoTID20); systematic within-dataset vs cross-dataset evaluation; shows F1 > 0.99 within dataset but < 0.50 across datasets; unified training corpus restores performance.
   - Contribution is a reproducible framework (Zeek flow features + MITRE ATT&CK/CAPEC rule-based labels), not just a model; proof of concept on three smart-home environments.
   - Public GitHub repository (`maria-rodriguez-garcia/Rule-based-Labeling-with-Zeek`); limitations and future work explicit.
   - **Copy:** cross-dataset honesty and a reproducible artefact; turning a negative finding (models do not generalise) into a framework contribution. This is the closest methodological cousin to our "scores are upper bounds" story.

3. **García, Entrena, Alesanco (2024), "Empirical evaluation of feature selection methods for machine learning based intrusion detection in IoT scenarios", *Internet of Things*, 101367. doi:10.1016/j.iot.2024.101367**
   - Four datasets (LATAM-DoS-IoT, LATAM-DDoS-IoT, BoT-IoT, ToN-IoT — includes our ToN-IoT), binary and multiclass, eight ML techniques, three families of feature selection (filter ranking, filter subset, wrapper).
   - Reports F1 > 0.99 with > 60% attribute reduction and weighs execution time/complexity for resource-constrained devices; explicit dataset descriptions and attribute tables in an appendix.
   - Data on request.
   - **Copy:** systematic multi-dataset, binary+multiclass design; reporting feature counts and runtime/complexity as first-class results; a large appendix of dataset/attribute detail. **Avoid:** "data on request" if a repository is possible.

4. **Lara, Estepa, Estepa, Díaz-Verdejo, Mayor (2024), "Anomaly-based Intrusion Detection System for smart lighting", *Internet of Things* 28, 101427. doi:10.1016/j.iot.2024.101427**
   - Real-world operational deployment: ~70 smart controllers managing ~1,500 streetlights; data from an operational smart-lighting system.
   - Modular architecture (network anomaly + data-level anomaly + correlator) with seven low-complexity detectors; explicitly designed for explainability and low complexity; correlation module reduces alerts/false positives for industrial adoption.
   - Public datasets; validation with real data and simulated attacks; separate Discussion/Limitations section; explicit complexity analysis.
   - **Copy:** deployment realism, alert-correlation/false-positive reduction, low-complexity and explainability as design goals, public datasets. **Avoid:** overclaiming generalisation from one deployment — they scope it explicitly.

5. **Tekin, Acar, Aris, Uluagac, Gungor (2023), "Energy consumption of on-device machine learning models for IoT intrusion detection", *Internet of Things*. doi:10.1016/j.iot.2022.100670**
   - Compares training on cloud (Azure), edge (laptop), and IoT device (Raspberry Pi), and inference via TinyML on MCUs; measures energy, training time, inference time, and power separately.
   - Multiple algorithms (LR, k-NN, DT, RF, NB, ANN) across dataset sizes; finds Decision Tree best on-device; open-source TinyML tooling (MicroMLGen); motivation is privacy/latency/real-time.
   - **Copy:** hardware-level resource measurement (energy/time/power) and the training-vs-inference split. This is the benchmark for how *Internet of Things* treats "resource-aware": device numbers, not host numbers. If we cannot run on a device, we must emulate resource caps and instruction counts and say so loudly.

**Extra papers read (bonus):**
- **Al-Fawa'reh & Kaosar (2026), "Enhancing healthcare security: Manifold-aware machine learning for robust adversarial attack detection in IoMT networks", *Internet of Things*, 101905.** TinyML adversarial defence (white/black-box: DF, PGD, BIM, DT, CW), comparison table of prior work, teacher-student manifold regularisation, training/testing time. **Copy:** a clear threat model and robustness evaluation; a comparison table that makes the gap visible.
- **Dwivedi & Srivastava (2023), "Security analysis of lightweight IoT encryption algorithms: SIMON and SIMECK", *Internet of Things* 21, 100677.** Differential cryptanalysis, heuristic path search, reproducible code on GitHub. **Copy:** crypto claims come with a reproducible implementation and a clear algorithmic contribution.

**Common patterns in what got published in *Internet of Things***
- A clearly IoT-scoped problem with operational motivation (live network, real deployment, constrained devices, cross-dataset fragility, energy).
- Systematic evaluation: 3–4 public datasets, multiple algorithms, binary + multiclass, baselines, and practical metrics (time, memory, energy, alert volume, false positives).
- A named artefact/framework or a measurement contribution — not "another model".
- Reproducibility: public datasets, GitHub/Zenodo where possible, explicit data-availability statements.
- Explicit limitations/future work and a scoped threat model.
- Elsevier form: keywords, numbered sections, CRediT, competing interests, data availability, ~6–10k words, 40–70 references.

---

## 4. Task list to make the paper ironclad for *Internet of Things*

Priorities: **P0** = must fix before submission; **P1** = needed for a credible IoT paper; **P2** = strengthens; **P3** = optional/if time. "Writing" = no new runs; "New run" = needs compute/software.

### P0 — blockers (no new science, mostly reconciliation + packaging)

- **IOT-01 (Writing) Single source of truth for every number.** Regenerate Table 1/2/3, abstract, Results and Supplement from committed results; fix the mismatches in §1B; label metric per row (F1 vs macro-F1); state the multiplicity family (Holm within 9 detection / 6 random / 24 faithfulness); make sure every table/figure can be traced to a script and a result file.
- **IOT-02 (Writing) Build and attach the supplement.** S1–S44 tables, S1–S5 figures, N1–N4 notes; captions; cross-reference check; submit with the manuscript. Do not cite anything that does not exist.
- **IOT-04 (Writing/Code) Align code availability and reproducibility package.** Point to the exact commit that produced the reported numbers (`origin/main` is `e87da663`; the reviewed branch is `23eb2c2`), public repo, Zenodo DOI, `ARTIFACT_README.md`, pinned environment (Python 3.13.18, OpenSSL 3.5.5, pqcrypto 1.0.0, PQClean commit, LightGBM/XGBoost/scikit-learn versions), split plans/hashes, per-seed results, timing logs, scripts for every table/figure. Test from a clean checkout.
- **IOT-05 (Writing) Restructure to the journal's expected shape.** Introduction → Related work → Methods → Results → Discussion → Conclusion; numbered sections (1, 1.1, …); separate Limitations subsection; move key supplement items to main text: protocol/envelope specification, explanation-cost table (S25/S26), signing/hybrid table (S31/S32), stage breakdown (S30), plus capacity-matched baselines and stability/variance decomposition.
- **IOT-06 (Writing) Add Related work and expand references.** Build Related work from existing 30 refs plus verified IoT work (the five papers above; Li et al. 2026; Sharma & Rani 2025; MARD 2026; SIMON/SIMECK 2023); target ~40–70 refs; convert to bracketed `[n]` numeric style with DOIs; keep the explicit non-claim ("not the first system").
- **IOT-07 (Writing) Add Keywords, Highlights, Graphical abstract.** 5–7 keywords; 3–5 highlights ≤85 characters each (separate file); graphical abstract ≥1328 px wide, readable at 13 cm (separate file, from Fig. 5 or the new deployment figure).
- **IOT-08 (Writing) Rewrite the abstract to ~250 words.** Add the port-recovery result (0.85 vs 0.36; −0.282 multi-class) and the tuning clause (frozen vs tuned; only Edge-IIoTset survives tuning); use the correct Edge number; keep "upper bounds" and "host-computer times, not device times".
- **IOT-09 (Writing) Settle the Edge-IIoTset headline.** Choose fresh-split collapse (0.9032→0.3010 binary; 0.8156→0.0982 multi-class + 41–57% decomposition) or same-split control (0.902→0.655; 0.817→0.452); report both with explicit labels; make abstract, Table 3 and Discussion consistent.
- **IOT-10 (Writing) Align H1–H4 with `writing/preanalysis.json` and `cold_read.md`.** H1 "not supported as registered" (not decisively falsified; gaps 0.0013/0.0100 below one forest SD); H2 holds (5.7–40.6× smaller); H3 not supported; H4 failed for LightGBM multi-class with OpenSSL; state that split, baselines and tests changed after registration, so this is exploratory.
- **IOT-11 (Writing/Code) Commit or remove the new analyses.** Log-normal σ=0.5 random-placement splits, row-removal curve, port recovery, queue simulation, tuned CV, 10 extra sessions, 1-vs-2 threads, size sweeps — each needs a plan/hash, script, per-seed results and a results file under `results/`; otherwise drop the claim.
- **IOT-12 (Writing) Timing environment.** One host for the headline; commit raw logs and an environment table; or report both hosts side by side with labels; never mix.
- **IOT-13 (Writing) Update venue docs and cover letter.** `writing/venue_decision.md/json` → *Internet of Things*; note APC from 15 Sep 2026 and full OA from 1 Jan 2027; confirm APC budget/institutional agreement; draft cover letter mapping to the journal scope and the non-claim.

### P1 — new work to close the IoT credibility gap

- **IOT-14 (New run) Resource-capped host experiments (other-agent #5).** Run the Table 2 loop under cgroup CPU quotas (100%, 50%, 25% of a core) and memory caps (512 MB, 1 GB, 2 GB); report which models fit, what slows, and how stage shares move. Add per-stage instruction counts (valgrind callgrind or `perf stat` if counters are visible; the VM may hide them). Optionally cross-compile PQClean for aarch64 and count instructions under QEMU. Label everything "resource-capped host" or "instruction counts", never "device timings". Rename "IoT gateway" performance claims to "gateway-class host".
- **IOT-15 (New run/analysis) Message and frame accounting (other-agent #6).** Table of frames/packets for 680 B, 3,030 B and Merkle-batched messages (160-byte proof) under stated payload assumptions (e.g., 802.15.4 127-byte frames, LoRaWAN small payloads — label as assumptions); bytes per hour at 1, 10 and 100 alerts/s. This turns "3 KB" into an IoT-visible cost.
- **IOT-16 (Writing/Figure) Deployment figure or table (other-agent #7).** What runs on sensor, gateway and server; message sizes; where the detector sits; key distribution (gateway encapsulation key out of band); state the assumption explicitly.
- **IOT-17 (New run) Top-k SHAP sensitivity (other-agent #8).** Vary the number of SHAP values carried in the signed envelope (k = 1, 3, 5, 10); report envelope size, signing/verification time, and top-k stability. This directly ties explanation to message cost.
- **IOT-18 (Writing/Table) Practitioner decision table (other-agent #9).** Rows: learner × signature library × batching regime × memory cap → outcome (latency, bytes, feasibility). Add a sentence on the Open Software and Data angle (the journal accepts that article type and values artefacts).
- **IOT-19 (New run, P3) Compiled tree inference (other-agent #10).** Treelite (or equivalent) for scoring only; report whether stage shares change. Keep as P3 unless reviewers ask.
- **IOT-20 (Writing) Restore the committed analyses that matter.** Capacity-matched baselines (ExtraTrees, MLP, depth-limited forest), confusion/global-SHAP figures, RF explainer/single-output RF, 28-split RF stability and variance decomposition — decide main text vs supplement; the main text should show the trade-off, not only the two learners.
- **IOT-21 (Writing) Data provenance and limits.** Official vs mirror datasets, licences, SHA-256 registry, ToN subset vs full release, UNSW official partition vs re-split, drift (no timestamps), adaptive attacker, replay/key rotation/revocation/clock skew, port leakage after dropping port columns. Most are in v3's limits paragraph — give them a proper Limitations subsection and a provenance table.
- **IOT-22 (Analysis) Operational false-alert evaluation.** Put the queue simulation in the main text; add an alert-volume / operator-load view (alerts per 1,000 flows at 1% prevalence, bytes/hour, per-alert cost); discuss alert correlation (cf. smart-lighting paper) as a way to cut alert volume.
- **IOT-23 (Code) Reproducibility artefact.** Zenodo DOI, README, lockfile, seeds, split plans, per-table/figure scripts, run ledger; test a clean run of the headline table and timing loop.

### P2 — reorientation and framing for the IoT readership

- **IOT-24 (Writing) Lead with the IoT story.** "The price of an alert": one flow → detection → alerted-class explanation → signed/encrypted envelope → gateway verification, under one frozen feature policy. Keep the non-claim vs Li et al. (2026) and Sharma & Rani (2025); position the contribution as joint resource accounting + practical guidance, not a new model.
- **IOT-25 (Writing) Threat model and deployment assumptions box.** Sensor/gateway/server split, key distribution, attacker capabilities (no adaptive attacker), trust boundaries, what the envelope protects and what it does not.
- **IOT-26 (Writing) Cover letter and reviewer suggestions.** Map to *Internet of Things* scope; name the five related IoT papers; suggest 3–5 reviewers from the journal's recent authors.
- **IOT-27 (Writing) Language and consistency pass.** British spelling throughout; define abbreviations at first use; "gateway-class host"; "upper bounds"; table/figure numbering; units; check the title and all cross-references.
- **IOT-28 (Admin) APC and open-access planning.** Confirm the APC amount and whether the institution/funder covers it; note the journal's APC start date and OA status in the venue decision file.

---

## 5. Suggested order of work

1. **Freeze the evidence** (IOT-01, IOT-11, IOT-12): one source of truth, commit the new runs, fix the Edge headline and H1–H4 wording.
2. **Build the package** (IOT-02, IOT-04, IOT-07): supplement, code/Zenodo, keywords/highlights/graphical abstract.
3. **Rewrite for the journal** (IOT-05, IOT-06, IOT-08, IOT-09, IOT-10, IOT-13, IOT-24–IOT-27): structure, Related work, abstract, references, cover letter.
4. **Close the IoT gap** (IOT-14–IOT-22): resource caps/instruction counts, message/frame accounting, deployment figure, top-k SHAP, decision table, restore baselines, operational evaluation.
5. **Optional** (IOT-19): compiled inference.
6. **Final gate:** run the §2 checklist item by item; every cited supplement item exists; every number traces to a committed result.

## 6. Open items / what I could not verify

- APC amount for *Internet of Things* (the OA page was blocked; the guide only states that an APC applies from 15 Sep 2026 and the journal is fully OA from 1 Jan 2027).
- Verbatim current reference-style wording (the live guide was intermittently blocked; the archived guide gives bracketed `[n]` in citation order, and all sampled IoT papers use it).
- The contents of the other agent's copy: page numbers in its list do not match our 13-page v3 (e.g., it cites p. 14 for statements); treat its page references as approximate and check against the current PDF.
- Whether v3's new numbers come from an uncommitted run; if so, that run is the missing artefact behind IOT-01/IOT-11/IOT-12.

---

## 7. Revision log

### 7.1 `RX-IDS_IoT_manuscript (4).pdf` - 29 Dec 2026 22:46

28 pages, 16,177 words, 248-word abstract, 68 references, 14 tables, 6 figures; SHA-256 `038B6A58A92644872B90D2B803898303DB88B4E8A0B890A051D282E7C1F7844A`; stored as `writing/RX-IDS_IoT_manuscript (4).pdf`.

**Closed against section 4**

- IOT-05, IOT-06, IOT-24, IOT-25: structure, Related work (Table 1), threat model, IoT framing, numbered sections and Conclusion are in place.
- IOT-08: the abstract now carries the port-recovery result, the near-duplicate control, the artefact result and the tuning clause. The significance sentence reads "on no dataset did LightGBM's multi-class advantage over Random Forest stay statistically significant under all three conditions (reported splits, random placement, tuning)" and agrees with Table 4 and Table 12.
- IOT-09: the Edge-IIoTset headline is the same-split control; the regrouped fresh split is rejected with its reason (17,824 groups collapse to 44, one seed returns the same fold, two of the 15 classes absent). The earlier scores from that split (0.301 binary / 0.098 multi-class) are no longer reported anywhere.
- IOT-10: H1-H4 are restated with the registered rejection criteria (Table 13) and labelled exploratory.
- IOT-14, IOT-15, IOT-16, IOT-17, IOT-18, IOT-19, IOT-20, IOT-22: processor quotas at 100/10/1 ms (4.5.2, 5.8), memory ceilings (Table 10), x86-64 and Arm instruction counts (5.9), frames/airtime/MB per hour (Table 11), deployment figure (Fig. 1), top-k SHAP (Table 9), practitioner table (Table 14), Treelite scoring, capacity-matched baselines, queue-model test and operator load.
- New in this build: session-only signing (3.3, 5.5, S52) with its Table 7 and Table 11 rows; a Merkle batch signature (5.5, S33); measured batch-size curve for the queue model (5.11, S53); duplicate counts and file hashes in Table 3; 4.2 and 4.5 broken into subsections; 3,015 against 3,030 reconciled in the Table 2 and Table 9 captions (typical alerts 3,009-3,029, one fixed test alert 3,030). Table 6 and Table 8 agree on the explanation times and shares of the batched OpenSSL path.

**Open - blocking**

- IOT-04, IOT-11, IOT-23: Data and code availability now cites "commit `fce34c4bc1c81c981b09d96a389d38a4431f536a`" and a folder `revision`. Neither exists. The SHA is unreachable on `Munkasiiiiir/XAI-PQC-IoT-IDS` (main still `e87da663`, last pushed 19 Dec 2026) and on `abdu11ahmahm00d/XAI-PQC-IoT-IDS`; `git fetch` refuses it, `gh api .../commits/<sha>` returns 422, and no `revision` folder exists in any branch. Push the real commit and cite it, or restore an explicit placeholder.
- IOT-02: the supplement is still not supplied. The text now cites Tables S1-S53, Figs S1-S5 and Notes N1-N4 (62 items); none is in the PDF or the repository.
- IOT-01, IOT-12: Table 4 values (0.949 / 0.623 / 0.817 and the random rows) match neither the `23eb2c2` snapshot nor `e87da663` `results/findings_all.json`, and the build claims an unpushed commit, so no number in the paper resolves to a stored result today.
- IOT-07: Highlights (3-5 bullets, at most 85 characters each) and the graphical abstract are separate files; the PDF carries neither and no such files are in the repository.

**Open - minor**

- The abstract is 248 of 250 words, with no room for the correction it may still need, and no explicit novel-or-important-aspect sentence.
- The regrouped fresh-split collapse is now unreported; readers may ask for it with the artefact caveat in one supplement table.
- 4.6 (use of AI tools) sits inside Methods; the journal expects the AI declaration beside the competing-interest statement.
- The Zenodo DOI is still a placeholder (IOT-23).

### 7.2 `RX-IDS_IoT_manuscript (5).pdf` - 29 Dec 2026 23:33

28 pages, 16,238 words, 246-word abstract, 68 references, 14 tables, 6 figures; SHA-256 `B9FF2F9578A65DE3FCD651A85E66FF856EF99B8570083648836D7FD95206AE44`; stored as `writing/RX-IDS_IoT_manuscript (5).pdf`. A small, targeted edit of 7.1: five changes, no number or table altered.

**Closed against 7.1**

- Provenance honesty: the unreachable commit is gone. Data and code availability now reads "produced by the code in the reproducibility package, the folder revision of that repository", followed by an explicit note: "the package is not public yet. Push the branch `iot-submission`, then replace this note with: Every table and figure can be rebuilt from commit `6272e9624979ff2b3d764423f29c59b45072258e`." This states the blocker instead of asserting a false fact, and names the branch and the intended commit.
- IOT-08 remainder: abstract is 246 words and gains the missing novelty sentence ("the novel aspect is the joint measurement of time, instructions, memory and radio cost under a frozen feature policy"); "statistically significant" became "significant", which is still consistent with Table 4 and Table 12.
- 4.1 now defines the frozen feature policy and says which runs depart from it, which makes the abstract claim and the starred Edge-IIoTset rows of Table 8 consistent.
- 4.6 names the package folder, so one name is used in both places.
- 5.2.4 now says the regrouped fresh-split scores are given in the supplement rather than omitted, which answers the 7.1 minor item but adds an obligation to the missing supplement.

**Still open - unchanged**

- IOT-02: no supplement. Branch `iot-submission` and commit `6272e96` do not exist on `Munkasiiiiir/XAI-PQC-IoT-IDS` or `abdu11ahmahm00d/XAI-PQC-IoT-IDS` (`gh api` returns 422), no `revision` folder exists locally or remotely, and `origin/main` is still `e87da663` (last push 19 Dec 2026). The supplement must now also carry the fresh-split scores and their baseline.
- IOT-04, IOT-23: the package, the commit and the Zenodo DOI are all still to be created.
- IOT-01, IOT-12: Table 4 (0.949 / 0.623 / 0.817 and the random rows) still matches no stored result file.
- IOT-07: Highlights and the graphical abstract are still absent.

**Assessment**

The text has now reached the limit of what editing can fix. Every remaining blocker is an artefact (push the branch, generate the supplement, deposit the release, build the two front-matter files), not a sentence. Further manuscript revisions without those artefacts will reproduce this review.

### 7.3 Package pushed - 30 Dec 2026, 00:39 (branch `iot-submission`)

Verified against `https://github.com/Munkasiiiiir/XAI-PQC-IoT-IDS`:

- Branch `iot-submission` is public at `510a03861f905d0cf6977c02fd7f2d0908c24a57` ("Add the reproducibility package for the Internet of Things paper"), merged to `main` by PR #5 at `9e17823771908111c0650041ffcdf144b76b7f4f`. A blobless fetch of `510a038` from the public URL succeeds, which is the test `revision/cite_commit.sh` performs.
- `revision/` holds 503 per-seed result files (`res/`), 508 prediction files (`pred/`), 131 timing files (`tim/`), 10 session logs, row and fold manifests, `environment.txt`, `requirements.txt`, `SHA256SUMS` and `TABLE_SOURCES.md`, which maps every table and figure of the paper and the supplement to its raw files and script.
- **Table 4 now traces.** Recomputing all 30 dataset-task-split-learner means from `revision/TABLE4_TRACE.csv` (384 fits: 8 reported and 20 random splits) reproduces every cell of the published table to three decimals, e.g. ToN-IoT multi-class 0.949 / 0.935 / 0.947, UNSW-NB15 0.623 / 0.609 / 0.606, Edge-IIoTset 0.817 / 0.810 / 0.823, and the random-placement rows. `revision/absent.json` also reproduces the Table 4 caption's leave-out values (0.834 LightGBM, 0.831 Random Forest).
- The manuscript source (`revision/iot_decl.py`) cites the commit only when `RXIDS_PUBLISHED=1`, which `cite_commit.sh` sets after confirming the commit is public; otherwise it emits the note. `build.sh` also builds the supplement (`si.docx`), the graphical abstract (`gabs.py`) and the submission sub-files, and `verify.py` checks that S1-S53, Figs S1-S5 and Notes N1-N4 exist, are cited and resolve.

**Still open for P1**

1. The delivered PDF is the pre-push build: it still carries the note and names commit `6272e96...`, which does not exist. Run `bash revision/cite_commit.sh` and send `out/main.pdf`, which will cite `510a038...`.
2. Wording contradiction to fix before submission: Data and code availability says "the prepared copies of the data and the stored timing models contain rows of those datasets, and the other trained models are large", but `revision/README.md` says "Trained models are not stored; every script retrains them from the fixed seeds", and no model file is in the tree. Say that the prepared data copies and all trained models are withheld and rebuilt by the scripts.

**Consequence for P2, P4, P5:** the supplement, the highlights file and the graphical abstract are now generated by one command (`bash revision/run_all.sh tables`), so they are one build away; none has been delivered for review yet.

PR #6 (`abdu11ahmahm00d:fix/withheld-models` into `main`, commit `761364d`) fixes item 2: the withheld-files sentence now says the data copies contain dataset rows and that every model is retrained by the scripts, matching `revision/README.md`, and the unpublished note no longer claims the branch is not on GitHub and points at `cite_commit.sh`. Item 1 stays a build step: `bash revision/cite_commit.sh` on the merged `main`, then `out/main.pdf`.

### 7.4 `RX-IDS_IoT_supplement.pdf` - 30 Dec 2026 01:47

29 pages, 23,500 words, 53 tables (S1-S53), 5 figures (S1-S5), 4 notes (N1-N4); SHA-256 `A017B282226E9FC55D8A1C03BAA7CAFAF08CCBA13F9D734D5A0D919A3DA79132`; stored as `writing/RX-IDS_IoT_supplement.pdf`. Built from `revision/si.py`; the same `run_all.sh tables` call that produced it also writes `highlights.docx` and `out/fig/`. Produced with the author block shortened to "Munkasir, Abdullah Mahmood & Ahasan", no affiliations.

**Verified**

- Completeness: 53 of 53 tables, 5 of 5 figures, 4 of 4 notes are present, each captioned once, and all 63 table references, 6 figure references and 4 note references in the text resolve. Two apparent duplicates are running-text cross-references to S1 and S12, not repeated items. No `[pending]`, `TBD`, `TODO` or `@@` strings remain.
- Agreement with the manuscript: S7 and S9 reproduce Table 4 to the printed precision in all six settings and both split families (reported 0.997 / 0.949, 0.941 / 0.623, 0.902 / 0.817; random 0.970 / 0.911, 0.942 / 0.622, 0.910 / 0.817), and S6's intervals and adjusted p values match Table 4's paired differences.
- The three obligations 7.2 added are met: S14 carries the regrouped fresh split (LightGBM 0.3010 binary, 0.0982 multi-class; Random Forest 0.3166 and 0.1768), both baselines (0.455 and 0.019), the 17,824-to-44 group collapse, the two classes missing from the single fold, seed overlap 1.00, and an explicit warning that the column is not detection performance and not the size of the leakage. It also carries the separate-code scores (0.9032 down to 0.3010 and so on), their three-seed note and the location `revision/earlier`.
- Internal arithmetic holds where it can be recomputed: the mean of S22's per-class F1 values equals the S7/S19 macro-F1 exactly in all three multi-class settings (ToN-IoT 0.9488, UNSW-NB15 0.6234, Edge-IIoTset 0.8168); S6's Holm and BH columns follow from the raw p values within the stated blocks of nine (ToN-IoT multi-class p 0.00163 gives Holm 0.013 and BH 0.007 as printed).
- Traceable to the package: S4's per-class time windows equal `revision/stamps.json` row for row, and S1 and S2 name the plan files, hashes and dates that are in `revision/`. S32 (3,030 bytes against 682), S50 (43 frames against 10, 166.6 s of SF12 airtime, 4.63 h at 1%) and S52 (610 bytes for session-only signing, 3,524-byte set-up) agree with the manuscript's abstract, Table 2, Table 9 and Table 11, so the 3,015 and 3,030 accounting stays clean.
- All five figures render and match their captions: S4's two panels are labelled with the R-squared values that Note 2 quotes (0.01 and 0.65), and S5's two distributions show the pqcrypto cluster at 5.2-5.4 ms against 0.2 ms for the portable C code, as S32 reports. S3 is drawn with `imshow` and matching `set_xticks`/`set_yticks` in `revision/figs.py`, so its rows and columns are correctly labelled.

**Open - blocking**

1. One manuscript number has no home in the supplement: Table 4's caption says "in 6 of the 20 random Edge-IIoTset splits the test fold lacks one of the 15 classes... Leaving it out gives 0.834 for LightGBM and 0.831 for Random Forest", but S9 gives neither the six splits nor the recomputation. The values are real (`revision/absent.json`: seeds 100, 104, 107, 112, 114, 115, 0.8342 and 0.8306), so this is a missing sentence rather than a wrong one. Add it to S9's caption.
2. The front matter's absolute claim "every caption states the number of training seeds" is contradicted by two items: S8 ("eight reported and twenty randomised splits") and S44 ("seeds as in the tables cited in each row"). Add "no training seeds" to S8 and either soften the sentence or add S44's exception.
3. Unchanged from 7.3: the delivered `main.pdf` is still the pre-push build, naming `6272e96...` and carrying the bracket note, and PR #6 is unmerged. Both fixes above will be regenerated by the same `bash revision/cite_commit.sh` build, so land them first and the supplement's hash will change once.
4. IOT-07: `highlights.docx` and the graphical abstract now exist in `out/` but have not been sent for review. `revision/gabs.py` still calls its output a draft.
5. IOT-23: the Zenodo DOI is still a placeholder, and the APC amount is still unverified.

**Open - minor**

- S2 says "five seeds added" without naming them; the manuscript gives 42, 123, 2024, 7, 13, 19, 2025, 2026. Name the five in S2 so the supplement stands alone.
- S24 is the one table where isotonic regression raises the calibration error on ToN-IoT LightGBM at 0.1% (0.0037 to 0.0042) while every other row falls. Say "unchanged" or give the reason.
- S14 says the separate-code implementation makes only the first two columns differ slightly; the regrouped column differs too (Random Forest multi-class 0.1895 against 0.1768). One clause covers it.
- Typo with a template visible in it: S9's note ends "averaged over the splits used (8 to 8)".
- Typesetting: S9's header wraps mid-word as "LightGB / M ahead"; S23's percentage cell abuts the neighbour list, so rows read "87% exploits 32%"; Figure S4's left panel has no colour key, which is only in the right panel; the five figures are capped at about 60% of the text width, so pages 1 to 4 are more than half blank and labels stay at 5.8 to 7 pt. Full width fixes both.
- The byline has no affiliations while the manuscript still has `[Department / Faculty]` placeholders; mirror the superscripts when the author block is filled.

**Assessment**

The supplement is the strongest artefact in the package: it closes IOT-02, makes Table 4 traceable inside the submission itself, and states the fresh-split collapse with the warnings that keep it from being read as detection performance. It introduces exactly one number the supplement does not itself carry (the 0.834 against 0.831 leave-out pair) and one claim about its own captions that two items break. Both are single sentences in `si.py`; with them, plus the S2 seed names, nothing in the supplement is unsupported by its own tables or by `revision/`.

### 7.5 Manuscript (6), supplement (1), DOCX builds and Table 4 check - 30 Dec 2026 02:18

Six files sent 02:21-02:33: `RX-IDS_IoT_manuscript (6).pdf` (28 pages, 16,423 words, 246-word abstract, 68 references, 14 tables, 6 figures; SHA-256 `D661C4F27FB154D45E3D19BE8499FADB931B870E39055702EBF8DE9566E88708`), `RX-IDS_IoT_supplement (1).pdf` (29 pages, 23,500 words; SHA-256 `DC268540947BFA0DF53BB563BC97A818A7F8FCEAFFE7F9AB13C4F5B57BC0E7F9`), `RX-IDS_IoT_manuscript.docx` (`41A853234A640560E4EDDD8E1D0D133582B49D0F026D1AD52EED973A399CB870`), `RX-IDS_IoT_supplement.docx` (`DCEA8ED443287FF3D8DAD0D652849D49AEEABFCA021AACCD4B6F3ADE3F255003`), `TABLE4_CELLS.csv` (`E39CF46EDB5FFE2AE0D6E4B765AD8AF937AD739553648815B5B434648AD07427`) and `table4_check.txt` (`DF93E5D92FF775C2C3175BBFF66BA0DD48BB5D94AA1277A5F28B9A380FB39219`); all six stored as `writing/<name>`. Manuscript (6) has five changes from (5); the supplement is a timestamp-only rebuild of the 01:49 file, with all 436 sentences identical. The DOCX builds match the PDFs on every changed passage and contain no tracked changes or comments (6 and 5 images). The manuscript cites commit `07a268ba0b8b9ed7828a034af8a2bdc77da29cc3` of `Munkasiiiiir/XAI-PQC-IoT-IDS`.

**Verified**

- Table 4 now names its sources and the check reproduces the table. The caption matches commit `07a268b`: `revision/pred` holds 144 `A_` and 240 `D_` prediction files, `revision/res` 24 `A_` and 60 `D_` score files; `revision/jobs.py` writes them (`D_` covers LightGBM and Random Forest only, matching the XGBoost dash); `revision/agg_m.py` computes reported and random differences, intervals, Holm and BH; `revision/table4_check.py` recomputes the scores, Nadeau-Bengio test and Holm independently of those scripts. Running it against the delivered manuscript DOCX reproduces all 12 rows, all 10 text checks and all 10 fact checks ("all agree"); its output equals the sent `table4_check.txt` and its CSV equals both the sent `TABLE4_CELLS.csv` and `revision/TABLE4_CELLS.csv` at `07a268b`. `revision/build.sh` runs this check on every build and fails on disagreement.
- Data and code availability now names paths that exist in `07a268b`: `datasets/registry.json`, `src/adapters/`, `revision/environment.txt`, `requirements.txt`, the split and prediction trees, `res/` and `tim/`. The stale `[AUTHORS: the package is not public yet ... 6272e96 ...]` placeholder is gone. Commit `07a268b` is publicly fetchable by blobless fetch and raw URLs.
- The four-seed matched-control sentence matches S13's caption ("four for the other three removals"), and the rewritten results-by-script sentence agrees with the build scripts (`paper.py`, `si.py`, `facts.py`, `verify.py`). No number changed between (5) and (6).
- Supplement (1) still has 53 of 53 tables, 5 of 5 figures and 4 of 4 notes; the DOCX captions parse as 53 unique tables. Because the text is identical to the 01:49 build, the 7.4 findings stand as written.

**Open - blocking**

1. The new withheld-files paragraph contradicts the repository: `datasets/ToN_IoT/train_test_network.csv` (29,902,775 bytes, SHA-256 `26ddc513552de36de6428b2e578efaed2b57504c716dfba847cc0109a64e1974`, the file named in `datasets/registry.json`) is committed in the same repository at `07a268b` and on `main` (raw URL returns 200). The paragraph says "The following files are withheld. The raw datasets belong to their authors and have to be downloaded from them." Edge-IIoTset and UNSW-NB15 raw files are absent, but ToN-IoT is not. Either remove the ToN-IoT CSV from the public repository (after checking whether its "academic research use" licence allows redistribution) and keep the withheld wording, or state that the ToN-IoT raw file is included under its licence and only the other two must be downloaded.
2. The new seed paragraph's absolute claim "The caption of every supplementary item gives the number" is false for three tables, and the supplement front matter's "Every caption states the number of training seeds" has the same three exceptions: S8 ("Eight reported and twenty randomised splits") gives no training-seed count (it trains nothing; the other no-training captions say "No training seeds"); S44 ("Seeds as in the tables cited in each row") gives no number; S14 says "Eight training seeds" although each "separate code" row has a three-seed column (marked "(3 seeds)" in the cells and covered by the note, not the caption). Fix the caption strings in `revision/seedcap.py` (`fracs`, `fresh`, `claims`) and rebuild, or soften both absolute claims.
3. The new main-text seed list omits S14's three-seed rows: it is generated from `UNDER` in `revision/seedcap.py`, which excludes `fresh`. S9's twenty training seeds are also not mentioned (its caption gives the number, so this is minor, but the "not every result rests on eight training seeds" examples are incomplete without it).
4. Commit `07a268b` is the head of branch `iot-submission` and one commit ahead of `main` (`1e9f67f`). `revision/cite_commit.sh`'s fetch test passes while the branch exists, but the cited commit is not on the default branch. Fast-forward or merge `iot-submission` into `main`; if a merge commit is created and the manuscript is rebuilt, cite the new head through `bash revision/cite_commit.sh`.
5. Unchanged from 7.4: the 0.834/0.831 leave-out pair in Table 4's caption (six of the 20 random Edge-IIoTset splits, seeds 100, 104, 107, 112, 114, 115; 0.8342 and 0.8306 in `revision/absent.json`) still has no sentence in S9, and the supplement text is unchanged.
6. Unchanged from 7.4: IOT-07 (`highlights.docx` and the graphical abstract have not been sent for review) and IOT-23 (the Zenodo DOI is still a placeholder in Data and code availability; the APC amount is unverified).

**Open - minor**

- All 7.4 supplement minors remain verbatim because the text is unchanged: S2 does not name the five added seeds; S24's isotonic calibration rises from 0.0037 to 0.0042 on ToN-IoT LightGBM at 0.1%; S14's note still says only the first two columns differ slightly although the regrouped column also differs (Random Forest multi-class 0.1895 against 0.1768); S9 still has "(8 to 8)" and the "LightGB / M ahead" header; S23's percentage cell still abuts the neighbour list; Fig. S4's key is in the right panel only; the figures remain at about 60% of text width.
- `table4_check.txt` is a build product (`out/table4_check.txt`), not a committed file; it is reproducible from the delivered DOCX with `python3 revision/table4_check.py out/main.docx out/TABLE4_CELLS.csv`.

**Assessment**

Table 4 is now fully traceable inside the submission, and Data and code availability names a commit that exists and is fetchable. Two defects remain material: the withheld-files paragraph contradicts the committed ToN-IoT CSV, and the new caption-seed claim has three exceptions while the auto-generated list misses S14. Fix the data statement (remove the CSV or disclose it), fix the caption strings and `UNDER` in `revision/seedcap.py`, add the S9 leave-out sentence, move `main` to the cited commit, and rebuild once; after that only the author-side artefacts and the outstanding review files block submission.

### 7.6 Builds from `ad4e6f8`, highlights, graphical abstract and release kit - 30 Dec 2026 15:10

Thirteen files sent 12:05-15:08, stored as `writing/<name>`: `main.pdf` (28 pages, 16,448 words, created 07:51:50 +06:00; SHA-256 `65084CB3D5E4D56AAACF5329662617DD59F379554380CB3CCBD711C5338BC5DC`), `main.docx` (1,080,435 B, 6 images, no tracked changes or comments; `7563DA90A0BDB8AA469A70A2091F68D72FECBC704EA6D3924CAD61C4115FFD84`), `si.pdf` (29 pages, 23,500 words, created 07:51:52; `D249DC86C3F912301099CB91905547AE0B042A5D760B13FAA8BDBD511404B9E7`), `si.docx` (872,577 B, 5 images, no tracked changes; `49EE9725A25DD773E6CA4CD4FC39803D88B692A4A34EE1A28C2A7D106146570B`), `TABLE4_CELLS (1).csv` (`E39CF46EDB5FFE2AE0D6E4B765AD8AF937AD739553648815B5B434648AD07427`) and `table4_check (1).txt` (`DF93E5D92FF775C2C3175BBFF66BA0DD48BB5D94AA1277A5F28B9A380FB39219`), both byte-identical to the 02:18 copies; `RX-IDS_highlights.docx` (36,747 B; `1343751AC539CE2ED343F3E1DC6D689C2F06F51CB39EEF5FE95F8CA958F8B6A6`) with `RX-IDS_highlights_changelog.md` (1,682 B; `6B563EF2D6EE31B2F93A0292CABB3E4EDFA004B901C07362255CC0B60FA6CD53`); `RX-IDS_graphical_abstract.tiff` (252,757 B; `0A1D1D2FB64A4C2792961B9B710DDEB1FFB88746F1DE24F7B9D63E23AB47E2C7`) and `RX-IDS_graphical_abstract.pdf` (23,989 B; `9254566BB1DF98E3C6E52F3AA38FE70CEE2709092D52F91B32E102160F1EAC86`); and `RELEASE_STEPS.md` (3,274 B; `A59A5E4F50FDD05A1E70792C9C585A27EA34D2BDFBCBBB6AB4E073D991DB5CD6`), `zenodo_metadata.json` (1,953 B; `3FF3D7A11185CD73B0869C01CFCEE0A7E8FDA5EF01959F79ABCB78E3DDCE3AC0`), `verify_release.sh` (1,610 B; `59FC2B5417D8FE73B882349C5A45172A2771F294BBA9187C171AF0227DC83B48`).

The four submission files are a build from `ad4e6f8da5d4ce6049766dece10cac5a5a931447` (07:51). Upstream `main` and `iot-submission` are both at `38d0387cc8c573e3ded8143fb6f33f3c5fb40351`, three commits further (`6c21d1e` seed captions, `0934cbc` S9 leave-out scores, `38d0387` supplement polish). Delivered `main.pdf`/`main.docx` contain only `ad4e6f8`; delivered `si.pdf`/`si.docx` are word- and sentence-identical to the previous supplement, so none of the later fixes is in the delivered PDFs or DOCX.

**Verified**

- `main.pdf` (and the matching `main.docx`) differs from manuscript (6) only in the cited commit (`07a268ba…` → `ad4e6f8…`) and in Data and code availability: "The raw ToN-IoT file is included in the repository (datasets/ToN_IoT/train_test_network.csv); its source note requires academic users to cite the ToN-IoT papers [1,58,59]." and "The raw Edge-IIoTset and UNSW-NB15 files belong to their authors and have to be downloaded from them." References [1], [58], [59] are the ToN-IoT papers. This closes 7.5's blocking item 1 (ToN-IoT data statement).
- The repo fixes are in `38d0387` and check out against the code and data: `6c21d1e` sets S8 to "No training seeds: eight reported and twenty randomised splits", S14 to "…separate-code rows use three in the second column; in the last column all give the same split" and S44 to "Eight training seeds, except for Supplementary Table S31, which uses none"; `UNDER` now includes `fresh`, the Limitations list adds S14 and the sentence "In the other direction, Supplementary Table S9 uses twenty training seeds, one for each randomised split."; `revision/si_caps.json` has 53/53 captions with an explicit count and `verify.py` checks all 58 table/figure captions plus the `claims_extra.json` evidence.
- `0934cbc` adds the S9 leave-out sentence: six of the 20 random Edge-IIoTset splits (seeds 100, 104, 107, 112, 114, 115) lack one of the 15 classes; leaving it out gives 0.834 for LightGBM and 0.831 for Random Forest. It reads `revision/absent.json` (0.8342, 0.8306), matches Table 4's caption, and `verify.py` compares the two sentences after stripping the seed list.
- `38d0387`: S2 names the five added seeds (7, 13, 19, 2025, 2026); S9 says the bootstrap averages over the splits used (`8`, was `8 to 8`) with wider columns so `LightGBM ahead` no longer wraps mid-word; S23 indents the neighbour labels; S14's note names the one separate-code row (Random Forest, multi-class) whose last-column value differs; S24's note reports the single calibration-error rise (ToN-IoT LightGBM, mean 0.0037 to 0.0042; rises in 5 of 8 seeds, most in seed 19, 0.0015 to 0.0058; without seed 19, 0.0041 to 0.0040), recomputed from `revision/res/V_*.json` and confirmed; Figs. S1-S5 are redrawn at 6.6 in (full text width) with larger labels, Fig. S4 has a colour key in both panels, and no data changed (layout, fonts and labels only in the diff). All 7.5 supplement minor items are addressed in this commit.
- `revision/SHA256SUMS` at `38d0387` matches all 1,277 listed blobs (verification run from git blobs, every entry OK). `.gitattributes` has no `export-ignore` (only `revision/** -text` and LFS rules for the absent `artifacts/` paths), so `git archive` of the tag yields the commit tree that `verify_release.sh` compares. Both `main` and `iot-submission` equal `38d0387`, closing 7.5's branch-freshness item.
- Highlights: `RX-IDS_highlights.docx` has a `Highlights` title and five `List Bullet` paragraphs of 84, 77, 73, 78 and 75 characters (limit 85; en dashes in the document). Every value matches `main.docx` at `38d0387`: 3.4-6.3 ms LightGBM and 0.7-1.1 ms XGBoost (abstract, Conclusion), 3,030 against 682 bytes (abstract, Table 11; Table 7 also shows 680 for ECDSA because its signature length varies), 4.0-5.6-fold 95th-percentile latency rise at 25% of a core in 1 ms slices (abstract), 0.452 multi-class macro-F1 after removing the 11 capture artefacts (text and Tables S13/S14; LightGBM on identical splits from 0.817, Random Forest 0.460), and no multi-class lead significant under all three conditions (abstract). British spelling ("artefacts"), no citations, "milliseconds", "post-quantum" and "elliptic curves" written out; the changelog gives counts, sources and says the numbers were matched by script at `38d0387`.
- Graphical abstract: TIFF 3,070 × 1,228 px (2.5:1), RGB, LZW, 600 dpi, one frame; PDF one page, 368.5 × 147.4 pt (13.0 × 5.2 cm), vector with embedded LiberationSans at 7.5-8 pt; above Elsevier's 1,328 × 531 px minimum and readable at 13 cm. Flow is Flow → Score → Explain → Sign → Verify. Every number matches Supplementary Table S30 (ToN-IoT multi-class, OpenSSL, batched): scoring 0.552/0.059 → 0.55/0.06, explaining 2.678/0.341 → 2.68/0.34, signing 0.344/0.337 → 0.34/0.34, verifying 0.101/0.101 → 0.10/0.10; 682 against 3,030 bytes.
- Release kit: `RELEASE_STEPS.md` states the 30 Dec 2026 position (no deposit, tag or DOI; paper cites `38d0387`), gives the five author decisions (remove `PQC_paper.txt` — confirmed 62,405 B, full text of an IEEE Transactions on Consumer Electronics paper; decide on the working files, keeping `writing/`; choose a licence — no `LICENSE` in the repo; check the raw ToN-IoT CSV, 29,902,775 B, included in the repo; confirm author names and add affiliations/ORCID iDs), and a six-step order (reserve DOI draft; one commit with cleanup, `LICENSE`, `revision/doi.txt` and README DOI text; tag `v1.0` and run `revision/cite_commit.sh`; `git archive` zip ~34 MB; upload and publish; run `verify_release.sh`). `zenodo_metadata.json` is valid JSON shaped for the Zenodo API: title matches the manuscript, creators `Munkasir; Mahmood, Abdullah; Ahasan`, 7 keywords, English, description accurate, related identifier `https://github.com/Munkasiiiiir/XAI-PQC-IoT-IDS/tree/v1.0` as `isSupplementTo`, `prereserve_doi: true`, licence placeholder `AUTHORS-CHOOSE-A-LICENCE`. `verify_release.sh` checks the DOI resolves, the record has one zip, tag `v1.0` is the cited commit, and the unzipped archive's `git write-tree` equals the commit tree (offline via `ZIP=`, repo override via `REPO=`); no path or quoting defect found.

**Open - blocking**

1. Rebuild and resend `main.pdf`/`main.docx` and `si.pdf`/`si.docx` from `38d0387` (or later), using `bash revision/cite_commit.sh` so the cited commit matches the file (and `RELEASE_STEPS.md`); the delivered files are the `ad4e6f8` build and the delivered supplement is identical to the old one. The 15:10 checklist message already asks for this rebuild; verify the next batch against `38d0387`.
2. Zenodo DOI and author-side items remain: `[AUTHORS: deposit a release on Zenodo and give its DOI here.]` stays in Data and code availability; `revision/doi.txt` does not exist; there is no tag `v1.0`; the manuscript still has 7 `[AUTHORS…]` brackets (CRediT roles, declaration form, funding, Zenodo DOI, own-check statement, tool version, "complete or delete"), 2 `[Department / Faculty]` lines (plus university/address placeholders), 1 `[to be completed]` (corresponding author e-mail), and the APC/affiliation/ORCID details are unconfirmed.
3. The five `RELEASE_STEPS.md` author decisions must be settled before the release commit (PQC paper removal, working files, licence, ToN-IoT CSV redistribution, author names). Note that step 2 changes the cited commit, so the paper needs one more rebuild at step 3.

**Open - minor**

- The delivered graphical abstract is not the repo's `revision/gabs.py` output (that script still makes an earlier 3-panel 2,656 × 1,062 draft); store the generator or note the final graphic's source. The four drawn stages omit the small envelope/encrypt/decrypt steps (~0.03 ms), so the bars sum to 3.67/0.84 while Table S30 totals are 3.76/0.87; optional to add those stages or label them selected. The "alerted class" caption floats above the Explain bar; consider "Explain (alerted class)".
- Highlights bullet 4 quotes LightGBM's 0.452; Random Forest is 0.460 (the changelog already records this). Optional to add "LightGBM" to the bullet.

**Assessment**

The data statement, caption seeds, S9 leave-out sentence, S9/S23/S24 polish, figures and branch state are all fixed and verified in the repo at `38d0387`; the only material submission gap in this batch is that the delivered main/si files are stale builds from `ad4e6f8` (rebuild pending, already requested). Highlights, graphical abstract and release kit are usable; the remaining blockers are the author-side placeholders and the five release decisions (licence, PQC paper, working files, ToN-IoT CSV, author names/ORCID), after which the DOI commit and tag can be made and `verify_release.sh` run.

### 7.7 Rebuild from `7af3c4a` and final audit - 30 Dec 2026 15:40

Seven files sent 15:40:04-15:40:27 in response to the 15:10 checklist, stored as `writing/<name>`: `AUDIT.md` (6,106 B; SHA-256 `8FFEBA794162CBE4E646080B0737FCD3AD176E1E586E431002CB82E2D8DCCD19`), `main (1).pdf` (28 pages, 16,496 words, created 15:37:08 +06:00; `59BAC8B31D5CDB754A5666597959ACBBA4A6F4E56EA67CAC2794F5210646FEF6`), `main (1).docx` (1,080,543 B, 6 images, no tracked changes; `32A80B69AFE99D1E63712388D47D5EDD2AC49523680435B7FBDE79A3D5FB9C40`), `si (1).pdf` (29 pages, 23,652 words, created 15:37:10; `93D57CB8003601FC273D4CA7ABE6BBE87346CD21F8E6AD4297B15DCB2099BE16`), `si (1).docx` (1,000,947 B, 5 images, no tracked changes, 53 tables; `3ED05B88056078F5B829534DA26FF9CABBD90F6473F3E75E272D190FA290E959`), and `TABLE4_CELLS (2).csv` (`E39CF46EDB5FFE2AE0D6E4B765AD8AF937AD739553648815B5B434648AD07427`) with `table4_check (2).txt` (`DF93E5D92FF775C2C3175BBFF66BA0DD48BB5D94AA1277A5F28B9A380FB39219`), both byte-identical to the previous copies.

Upstream `iot-submission` is at `7af3c4a0661435d8a22e6eee4d7f46a5ecde361f` ("Correct the queue method, add group intervals to Table S11, tidy references", 15:23:58), one commit ahead of `main` at `38d0387cc8c573e3ded8143fb6f33f3c5fb40351`. The four submission files are the 15:37 build from `7af3c4a`; both `main` files cite `7af3c4a…` and carry no package note. This closes §7.6's blocking item 1 (rebuild).

**Verified**

- `revision/SHA256SUMS` at `7af3c4a` matches 1,277 of 1,277 files.
- Delivered `main` (PDF and DOCX) has all changes since `ad4e6f8`: cited commit; section references in place of early table mentions (Sections 5.5, 5.6, 5.8, 5.10 and 6.5, all present); queue simulation now uses measured batch times with a straight-line comparison; "trailed the best score in every setting"; Limitations adds S9's twenty training seeds and lists S13 and S14; AI declaration points to Section 4.6 and stays in the back matter; abstract 244 words (≤250); first mentions of Tables 1-14, Figs 1-6 and references 1-68 in order; placeholders unchanged (7 `[AUTHORS…]`, 2 `[Department / Faculty]`, plus `[University]`, `[University / Organisation]`, `[full postal address]`, `[Country]`, and 1 `[to be completed]` e-mail).
- Delivered `si` (PDF and DOCX) has 53 tables, 5 figures, 4 notes; all five figure images changed from the previous build (Figs S1-S5 redrawn); includes S2's five seeds, S8/S14/S44 caption seed counts, the S9 leave-out sentence, S9/S23/S24 updates and the new S11 group-level intervals.
- S11 intervals match `revision/pc_boot.json`: ToN-IoT 0.8293-0.9677 → 0.83-0.97; UNSW-NB15 0.6004-0.6425 → 0.60-0.64; Edge-IIoTset 0.6017-0.8462 → 0.60-0.85 (main cites ToN-IoT and Edge-IIoTset; the S11 note gives all three).
- Table 4 in `main (1).docx` matches `TABLE4_CELLS (2).csv` on all 12 rows; `table4_check (2).txt` reports all 30 scores pass. Arithmetic spot checks: 563 + 2,420 + 32 = 3,015; 3,030 / 72 = 42.1 → 43 IEEE 802.15.4 frames; 3,030 bytes at 100 alerts per second = 1,090.8 MB/h; LoRaWAN SF12 60 frames = 2.8 min airtime → 4.6 h at 1% duty cycle. The 15:10 checklist's "2,828 s airtime" was wrong; the paper's Table 11 row is right (166.6 s in the supplement).
- `AUDIT.md`'s checks agree with the delivered files: cross-references pass after the S11 and table-order fixes; tables and abstract traced to raw files (AUDIT reports cell counts 30/30, 36/36, 36/36, 25/25, 80/80, 48/48, 24/24 and 40/40 for Tables 4-10 and 14; Table 11 formulas, Table 12 read by script); the three hand-typed values (Table S44 p, 680/682 bytes, Section 4.1 counts) are now read from files.

**Open - blocking**

1. Author-side placeholders and confirmations remain: the 7 `[AUTHORS…]` notes (tool version and description, CRediT roles, competing-interest form upload, funding, Zenodo DOI, own-check statement, acknowledgements "complete or delete"), affiliations/addresses/e-mail, and APC/ORCID details; these are AUDIT items 1-7 and 9.
2. Zenodo DOI and release decisions remain: no deposit, no tag `v1.0`, no `revision/doi.txt`; the `RELEASE_STEPS.md` decisions (remove `PQC_paper.txt`, working files, licence, raw ToN-IoT CSV redistribution, author names) are still author-side. `RELEASE_STEPS.md` says the paper cites `38d0387`; it now cites `7af3c4a`, and release step 2 changes the cited commit again, so update that line and rebuild at step 3 (AUDIT items 8-10).

**Open - minor / repo**

- Fast-forward `main` to `7af3c4a` (one commit behind; AUDIT item 12, needs approval).
- AUDIT item 13: ask the editor whether a graphical abstract drawn by AI-written code is allowed.
- AUDIT item 14: upload the delivered `RX-IDS_highlights.docx` and `RX-IDS_graphical_abstract.*`; confirmed that repo `revision/subfiles.py` generates a different 5-bullet highlights set (76/79/72/78/77 chars) and `revision/gabs.py` is the older 3-panel draft.
- Earlier optional polish remains: GA stages sum 3.67/0.84 against table totals 3.76/0.87, with a floating "alerted class" label; highlight 4 quotes LightGBM 0.452 (Random Forest 0.460).

**Assessment**

The manuscript and supplement now match the pushed commit `7af3c4a`, and every QA item in the 15:10 checklist is closed except author-side placeholders and decisions. All 14 open items in `AUDIT.md` are author decisions or release mechanics; once the authors fill the front/back matter and settle the five release decisions, only the DOI commit, one final rebuild, the tag and `verify_release.sh` remain.

### 7.8 Final framing pass and rebuild from `3f8f775` - 30 Dec 2026 16:23

Seven files sent 16:23:45-49, stored as `writing/<name>`: `FRAMING_DECISIONS.md` (19,120 B; SHA-256 `2D9D0EA6E1F588FCE85BF11A330381BF69021E670807FDEB693DD804B52733C3`), `main (3).pdf` (28 pages, 16,568 words, created 16:22:06 +06:00; `987909BC8066C1F00FB312E09E269C28B7ACBDF64B7D18E9417BAEFF65F0D996`), `main (3).docx` (1,080,699 B, 6 images, no tracked changes; `27069C782E78736342524AABE6517087D61157CB6E23B627DD4704EAB644CFF1`), `si (3).pdf` (29 pages, 23,652 words, created 16:22:08; `D02E015E3A11E28F0AD6BB1E8029FDC7EABD5760C212B26FD68680B5052ED77D`), `si (3).docx` (1,000,947 B, 5 images, no tracked changes, 53 tables; `7F03DDF6C0087C012667C19F3A34C67199ECBADFB6D4D1BD0BCA466281DD741A`), and `TABLE4_CELLS (3).csv` (`E39CF46EDB5FFE2AE0D6E4B765AD8AF937AD739553648815B5B434648AD07427`) with `table4_check (3).txt` (`DF93E5D92FF775C2C3175BBFF66BA0DD48BB5D94AA1277A5F28B9A380FB39219`), both byte-identical to prior copies. The 15:58 re-sent `main (2)`/`si (2)` files are byte-identical to the `(1)` files.

Upstream `iot-submission` is at `3f8f77545c2debdeaeadf73fea681ac164549234` ("Reword passages for a more neutral tone", 16:13:32; parent `7af3c4a`); `main` remains at `38d0387`, now two commits behind. `revision/SHA256SUMS` matches 1,277 of 1,277 files at `3f8f775`. Delivered main files cite `3f8f775…` and carry no package note; `si (3)` ordered text is identical to the 15:40 build (same 53 tables, 5 figures, 4 notes, same 5 media hashes).

**Verified**

- `FRAMING_DECISIONS.md` reports 92 suggestions: 53 used, 39 kept. Delivered `main` has 42 changed wording blocks; all 59 new sentences are in both PDF and DOCX and all 62 old sentences are gone. All 14 main tables, 61 headings, reference list and 143 citation tokens are identical to the 15:40 build. Numeric results are unchanged; the only numeric-token differences are the cited commit hash and the added wording "95th-percentile" in Section 5.11.
- Abstract is 244 words; the two changed abstract sentences keep the values: "With training rows near test rows removed, ToN-IoT scored 0.28 (0.85 for equally small random subsets)." and "With 11 capture artefacts removed, Edge-IIoTset scored 0.45 on the same splits."
- British spelling scan is clean (only CRediT "Conceptualization" and unchanged reference titles); key terms "resource-capped host", "upper bounds" and "frozen feature policy" remain; Tables 1-14 and Figs 1-6 first mentions remain in order; Table 4 matches `TABLE4_CELLS (3).csv` on all 12 rows; `table4_check (3).txt` passes all 30 scores.
- Placeholders are unchanged: 7 `[AUTHORS…]`, 2 `[Department / Faculty]`, plus `[University]`, `[University / Organisation]`, `[full postal address]`, `[Country]`, and 1 `[to be completed]` e-mail.

**One wording glitch**

- Section 6.5, bullet "Send five SHAP values by default." now reads: "Additional values increase only the message size, and beyond five they added little effect on two of the three datasets." Recommendation #66 proposed "provided limited additional attribution coverage"; the shortened "added little effect" is ungrammatical and ambiguous. Fix to "had little effect" (or the fuller phrasing) before sending to the professor if a rebuild is cheap. This is the only wording defect found in the pass.

**Still open before journal submission (unchanged)**

- Author placeholders and confirmations (AUDIT items 1-7, 9); no Zenodo deposit, tag `v1.0` or `revision/doi.txt`; five release decisions pending. `RELEASE_STEPS.md` still says the paper cites `38d0387`; it now cites `3f8f775`, and release step 2 changes the cited commit again.
- Fast-forward `main` to `3f8f775` (two commits behind); ask the editor about the AI-written-code graphical abstract; upload the delivered highlights and graphical abstract, not the repository builds.

**Assessment**

The final build is internally consistent and matches `3f8f775`; every table, heading, citation and number holds across the 42 wording blocks. It is suitable to send to the professor for review after fixing the one Section 6.5 phrase (if a rebuild is made) and with the author placeholders clearly flagged as author-side before journal submission.
