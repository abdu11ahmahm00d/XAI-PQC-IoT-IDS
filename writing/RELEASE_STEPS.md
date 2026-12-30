# Zenodo release v1.0: what remains

State on 30 December 2026: no deposit, no tag, no DOI. The paper keeps its placeholder. It cites commit 38d0387cc8c573e3ded8143fb6f33f3c5fb40351.

## Decide first (authors only)

1. **Remove `PQC_paper.txt` from the repository.** It is the full text of an IEEE Transactions paper, stamped as downloaded under a university licence. It is public on GitHub now. A published Zenodo file cannot simply be deleted. Removing it from the branch leaves it in the Git history.
2. **Decide on the working files** `Novelty_Memo_Ahasan_Sir.*`, `Research_Planning_XAI_PQC_IoT_IDS.md`, `devlog.md` and `docs/`. They would be archived too. Keep `writing/`: Table S2 cites the plan files in it.
3. **Choose a licence.** The repository has none, and Zenodo needs one for an open record. All three authors should agree. Add it as `LICENSE`.
4. **Check the raw ToN-IoT file** (`datasets/ToN_IoT/train_test_network.csv`). Its source note allows academic use with citation. It does not clearly allow others to republish the file. Your licence cannot cover it.
5. **Confirm the author names.** The metadata follows the manuscript: Munkasir; Mahmood, Abdullah; Ahasan. Zenodo expects "Family name, Given names". Add affiliations and ORCID iDs if wanted.

## Order of work

The DOI must be known before the last commit, because the README in that commit shows it. So reserve it by a manual upload. With the automatic GitHub link, the DOI would arrive only after the release.

1. Authors: sign in at zenodo.org, choose New upload, answer "No" to having a DOI, click "Get a DOI now!", and save the draft. Fill the fields from `zenodo_metadata.json`. Do not publish or delete the draft.
2. One commit on `iot-submission`: the clean-up, `LICENSE`, `revision/doi.txt` with the DOI, and the README text below. Push, then fast-forward `main`.
3. Tag that commit `v1.0`, push the tag, and run `bash revision/cite_commit.sh`. The paper then reads: "... rebuilt from commit HASH of this repository, archived at DOI 10.5281/zenodo.NUMBER (release v1.0)."
4. Make the zip: `git archive --format=zip --prefix=XAI-PQC-IoT-IDS-v1.0/ -o XAI-PQC-IoT-IDS-v1.0.zip v1.0` (about 34 MB).
5. Authors: upload the zip to the draft, check the fields and publish. This cannot be undone.
6. Check it: `bash verify_release.sh 10.5281/zenodo.NUMBER HASH`. It tests that the DOI resolves, that the tag is the cited commit, and that the zip is exactly that commit.

The commit cited in the paper will change once, at step 2.

## Text for ARTIFACT_README.md (step 2)

```markdown
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.NUMBER.svg)](https://doi.org/10.5281/zenodo.NUMBER)

## Cite this artefact

Munkasir, Mahmood, A., & Ahasan. (YEAR). *The Price of an Alert: Detection, Explanation and Post-Quantum Signing in IoT Intrusion Detection – reproducibility package* (v1.0) [Software]. Zenodo. https://doi.org/10.5281/zenodo.NUMBER

@software{price_of_an_alert_v1,
  author    = {{Munkasir} and Mahmood, Abdullah and {Ahasan}},
  title     = {The Price of an Alert: Detection, Explanation and Post-Quantum Signing in {IoT} Intrusion Detection -- reproducibility package},
  year      = {YEAR},
  version   = {v1.0},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.NUMBER}
}
```
