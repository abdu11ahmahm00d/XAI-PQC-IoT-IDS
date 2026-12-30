# Final audit, 30 December 2026

Audited: branch `iot-submission`, commit 7af3c4a0661435d8a22e6eee4d7f46a5ecde361f, cloned fresh and rebuilt with `bash revision/cite_commit.sh`.
"Recomputed" means calculated again from the raw files with separate code, not with the paper's scripts.

## 1. Cross-references

| Check | Result | Evidence |
|---|---|---|
| Tables S1–S53, Figs. S1–S5, Notes 1–4 present and cited | Pass | 53 + 5 + 4 = 62 items, all cited (`verify.py` and a separate script) |
| Each item matches the sentence that cites it | Pass after 1 fix | All citing sentences read against captions; their numbers searched in the cited item. Table S11 did not hold the group interval quoted from it; now added to its note |
| Sections 1–7 and subsections exist | Pass | 53 numbered headings; every section reference resolves |
| Tables 1–14 numbered in order and cited in order | Pass after 1 fix | Tables 7, 8, 10, 11 and 14 were mentioned too early; those mentions now name the section |
| Figs. 1–6 numbered and cited in order | Pass | First mentions run 1 to 6 |
| References 1–68 first cited in order | Pass | Script |

## 2. Numbers and their files (folder `revision/` of the commit)

| Item | Raw files | Result |
|---|---|---|
| Table 4 | `pred/A_*`, `pred/D_*`, `pred/idx_*`, `pred/idxr_*`, `manifests/*_rows.csv.gz`, `res/A_*`, `res/D_*` | Pass: 30 of 30 scores (`table4_check.py`) |
| Table 5 | `res/A_*`, `res/Z_*` (sizes also `tim/base_*`) | Pass: 36 of 36 scores recomputed |
| Table 6 | `tim/ses_*` | Pass: 36 of 36 medians recomputed |
| Table 7 | `tim/pqc_*`, `tim/sauth_*` | Pass: 25 of 25 recomputed (session-only set-up time is the median of ten session medians) |
| Table 8 | `tim/ses_*`, `tim/af_*` | Pass: 80 of 80 medians recomputed |
| Table 9 | `res/L1_*`, `res/L2_*`, `tim/kenv_*` | Pass: 48 of 48 effect, share and overlap cells recomputed; retraining overlap and bytes read by script |
| Table 10 | `tim/capmem.json` | Pass: 24 of 24 recomputed |
| Table 11 | sizes from `tim/pqc_*`, `tim/sauth_*` | Pass: frames, airtime and budgets recalculated from the formulas in Section 4.5.5 |
| Table 12 | files of the tables it cites: `res/A_*`, `res/D_*`, `res/C_*`, `res/W_*`, `res/R?_*`, `res/P_*`, `res/O_*`, `res/G_*`, `res/F_*`, `tim/ses_*` | Pass: read by script; not recomputed separately |
| Table 14 | `tim/ses_*`, `tim/capmem.json` | Pass: 40 of 40 time and rate values recomputed |
| Abstract | Tables 4, 8, 11; `res/C_*`, `res/R?_*`, `res/W_*`; `res/A_*`; `tim/capp_*` | Pass: read by script; macro-F1 values, latency and throughput ranges recomputed |
| Conclusion | Table 8 (`tim/ses_*`) | Pass: contains only the two time ranges, which match Table 8 |
| Results typed by hand | Three found, all correct | One p value (Table S44), 680/682 bytes (Table 7 note), feature and class counts (Section 4.1). All are now read from files |

## 3. Front and back matter

| Check | Result | Evidence |
|---|---|---|
| Real commit | Pass | 7af3c4a0 is public and is the commit used for this build |
| Resolving DOI | **Open** | No Zenodo record exists; the author placeholder stays |
| No bracketed package note | Pass | Not in main.docx |
| Placeholders filled or the authors' | Pass | Seven author notes and the affiliation line; listed below |
| AI declaration against Section 4.6 | Pass after 1 fix | Section 4.6 says the assistant also ran experiments; the declaration did not mention this. It now points to Section 4.6. It stays in the back matter |

## 4. Language and units

| Check | Result | Evidence |
|---|---|---|
| British spelling | Pass | Word scan of both files; only "Conceptualization" remains, the official CRediT term |
| "resource-capped host" | Pass | One form in both files |
| "upper bounds" | Pass | Used only for grouped scores; "lower bound" for purged scores and frame counts |
| "frozen feature policy" | Pass | Defined in Section 4.1, used in the abstract |
| Abstract at most 250 words | Pass | 244 |
| Space between number and unit | Pass | Script |
| Method agrees with results | Pass after 1 fix | Section 4.5.1 said the queue simulation used a linear explanation time; it uses measured batch times (Section 5.11) |
| Other wording | 1 fix | Section 5.1: the small models "trailed the best score in every setting" (one of them beats LightGBM on Edge-IIoTset binary) |

## 5. Rebuild and arithmetic

| Check | Result | Evidence |
|---|---|---|
| Rebuild | Pass | "all agree"; 28 and 29 pages; the 14 main tables are unchanged |
| 563 + 2,420 + 32 = 3,015 | Pass | Table 2 |
| 3,030 bytes = 43 IEEE 802.15.4 frames | Pass | 3,030 / 72 = 42.1, rounded up |
| 3,030 bytes at 100 alerts per second = 1,091 MB per hour | Pass | 1,090.8 |
| LoRaWAN SF12: 2,828 s airtime gives 4.6 h | **Brief is wrong, paper is right** | 60 frames take 166.6 s (2.8 min); × 100 = 4.63 h. An airtime of 2,828 s would need 78.6 h |

## Open items

| No. | Item | Owner |
|---|---|---|
| 1 | Affiliations, addresses, corresponding e-mail | Authors |
| 2 | Confirm tool version and description in Section 4.6 | Authors |
| 3 | Confirm author roles | Authors |
| 4 | Confirm competing interests and upload Elsevier's form | Authors |
| 5 | Funding statement | Authors |
| 6 | Acknowledgements: complete or delete | Authors |
| 7 | Check text, numbers and references personally, then remove the note in the AI declaration | Authors |
| 8 | Licence for the repository; decide whether the raw ToN-IoT file may be republished | Authors |
| 9 | Reserve the Zenodo DOI, later upload and publish | Authors (Zenodo login) |
| 10 | Put the DOI in the paper and README, tag v1.0, rebuild | Claude, after 8 and 9 |
| 11 | Remove `PQC_paper.txt` (full text of an IEEE paper) from the public repository | Authors decide, Claude does it |
| 12 | Fast-forward `main` to 7af3c4a0; it is one commit behind | Authors approve, Claude does it |
| 13 | Ask the editor whether a graphical abstract drawn by AI-written code is allowed | Authors |
| 14 | Upload `RX-IDS_highlights.docx` and `RX-IDS_graphical_abstract.tiff`, not the older versions the repository builds | Authors |
