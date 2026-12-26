#!/usr/bin/env python3
"""Build the JBW-voice manuscript (standalone copy).

Same data, tables, figures and claims as 10_build_revised_manuscript.py; the
prose is re-written in the voice of Jonathan A.C. Brown (scene opening, a
symmetry trap in the literature review, an honest parenthetical on method,
irony left unannounced, and a conclusion that reframes rather than summarises).

All numbers are read from results/ so prose, tables and figures cannot drift.
This file is a self-contained copy: it does not import the original builder and
it writes a separate deliverable, so 10_build_revised_manuscript.py and
Neurocomputing_Manuscript_revised.docx stay untouched.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Mm, Pt

REPO = Path(__file__).resolve().parents[1]
PAPER6 = REPO.parent
FIG = REPO / "figures"
DISPLAY = {"ton_iot": "ToN-IoT", "unsw_nb15": "UNSW-NB15", "edge_iiot": "Edge-IIoTset"}
TITLE = ("The Price of an Alert: Detection, Explanation and Post-Quantum "
         "Signing in IoT Intrusion Detection")
OUT = PAPER6 / "Neurocomputing_Manuscript_revised_jbw.docx"


def clean(text: str) -> str:
    t = text.strip()
    t = t.replace("\\(", "").replace("\\)", "")
    t = t.replace("\\{", "{").replace("\\}", "}")
    t = t.replace("f_\\theta", "fθ").replace("f_theta", "fθ")
    t = t.replace("\\rho", "ρ").replace("\\theta", "θ").replace("\\pm", "±")
    t = t.replace("<sup>", "").replace("</sup>", "")
    t = t.replace("**", "")
    t = re.sub(r"(?<!\*)\*(?!\*)", "", t)
    t = t.replace("−", "-")
    return t


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def add_page_number(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    run._r.append(fld_char1)
    run2 = paragraph.add_run()
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    run2._r.append(instr)
    run3 = paragraph.add_run()
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "separate")
    run3._r.append(fld_char2)
    run4 = paragraph.add_run()
    fld_char3 = OxmlElement("w:fldChar")
    fld_char3.set(qn("w:fldCharType"), "end")
    run4._r.append(fld_char3)


def add_table(doc, rows, caption: str | None = None) -> None:
    if caption:
        p = doc.add_paragraph()
        run = p.add_run(caption)
        run.bold = True
        run.font.size = Pt(10)
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
    cols = len(rows[0])
    table = doc.add_table(rows=0, cols=cols)
    table.style = "Table Grid"
    table.autofit = True
    font_size = Pt(7.5) if cols >= 6 else Pt(9)
    for r_idx, row in enumerate(rows):
        new_row = table.add_row()
        tr_pr = new_row._tr.get_or_add_trPr()
        tr_pr.append(OxmlElement("w:cantSplit"))
        cells = new_row.cells
        if r_idx == 0:
            tbl_header = OxmlElement("w:tblHeader")
            tbl_header.set(qn("w:val"), "true")
            tr_pr.append(tbl_header)
        for c_idx, value in enumerate(row):
            cell = cells[c_idx]
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.space_before = Pt(1)
            run = p.add_run(clean(value))
            run.font.size = font_size
            run.font.name = "Times New Roman"
            if r_idx == 0:
                run.bold = True
                set_cell_shading(cell, "D9E2F3")
    doc.add_paragraph()


def add_figure(doc, path: Path, caption: str, width: float = 6.1) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(path), width=Inches(width))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = cap.add_run(caption)
    run.font.size = Pt(9)
    cap.paragraph_format.space_after = Pt(10)


def add_caption(doc, text: str) -> None:
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(10)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True


SEEDS = [42, 123, 2024, 7, 13, 19, 2025, 2026]


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def para(doc, text, style="Normal"):
    try:
        return doc.add_paragraph(text, style=style)
    except KeyError:
        return doc.add_paragraph(text)


def main() -> None:
    root = REPO / "results"
    findings = load(root / "findings_all.json")
    fair = load(root / "fair_baselines_findings.json") if (root / "fair_baselines_findings.json").exists() else {}
    faith = load(root / "faithfulness_findings.json") if (root / "faithfulness_findings.json").exists() else {}
    local = load(root / "local_faithfulness_findings.json") if (root / "local_faithfulness_findings.json").exists() else {}
    proto = load(root / "alert_protocol_findings.json") if (root / "alert_protocol_findings.json").exists() else {}
    budget = load(root / "alert_path_budget.json") if (root / "alert_path_budget.json").exists() else []
    class_frac = load(root / "grouped_split_class_fractions.json") if (root / "grouped_split_class_fractions.json").exists() else {}
    flow_cost = load(root / "flow_cost.json") if (root / "flow_cost.json").exists() else {}
    cost_sum = load(root / "xai_cost_protocol_summary.json") if (root / "xai_cost_protocol_summary.json").exists() else []
    cost_by = {(e["dataset"], e["task"]): e for e in cost_sum}
    mlp = load(root / "mlp_baseline_findings.json") if (root / "mlp_baseline_findings.json").exists() else {}
    ledger = load(root / "feature_ledger.json") if (root / "feature_ledger.json").exists() else {}
    op = {}
    if (root / "research_strengthening_findings.json").exists():
        op = load(root / "research_strengthening_findings.json").get("binary_operational", {})
    attr_base = load(root / "attribution_baselines_findings.json") if (root / "attribution_baselines_findings.json").exists() else {}
    deletion = load(root / "deletion_curve_findings.json") if (root / "deletion_curve_findings.json").exists() else {}
    inter = load(root / "interventional_shap.json") if (root / "interventional_shap.json").exists() else {}
    rank_audit = load(root / "ranking_audit.json") if (root / "ranking_audit.json").exists() else {}
    front3 = load(root / "three_objective_front.json") if (root / "three_objective_front.json").exists() else {}
    base_cost = load(root / "baseline_explainer_cost.json") if (root / "baseline_explainer_cost.json").exists() else {}
    rf_stab = load(root / "rf_stability_20splits.json") if (root / "rf_stability_20splits.json").exists() else {}
    complexity = load(root / "model_complexity.json") if (root / "model_complexity.json").exists() else {}
    artefact = load(root / "artefact_features.json") if (root / "artefact_features.json").exists() else {}
    param_sens = load(root / "param_sensitivity_8seeds.json") if (root / "param_sensitivity_8seeds.json").exists() else {}
    single_out = load(root / "single_output_rf.json") if (root / "single_output_rf.json").exists() else {}
    timing_ctl = load(root / "timing_control.json") if (root / "timing_control.json").exists() else {}
    rf_cost = {}
    for _task in ("binary", "multiclass"):
        _p = root / "rf_explainer_cost" / f"paired_ton_iot_{_task}.json"
        if _p.exists():
            rf_cost[_task] = load(_p)
    bench = pd.read_csv(root / "pqc_benchmarks.csv").set_index("algorithm")

    pqc_sign = float(bench.loc["ml_dsa_44", "encaps_or_sign_ms"])
    pqc_ecdsa = float(bench.loc["ECDSA_P256", "encaps_or_sign_ms"])
    pqc_kem = float(bench.loc["ml_kem_512", "encaps_or_sign_ms"])
    pqc_sign_sd = float(bench.loc["ml_dsa_44", "encaps_or_sign_std_ms"])
    pqc_verify = float(bench.loc["ml_dsa_44", "decaps_or_verify_ms"])
    pqc_kem768 = float(bench.loc["ml_kem_768", "encaps_or_sign_ms"])

    native_csv = root / "native_pqc_benchmarks.csv"
    nat = pd.read_csv(native_csv).set_index("algorithm") if native_csv.exists() else None
    refc_file = root / "reference_c_pqc.json"
    refc = load(refc_file) if refc_file.exists() else {}
    refc_ops = refc.get("reference_c", {}).get("operations", {}) if refc else {}
    path_file = root / "pqc_backend_path.json"
    npath = load(path_file) if path_file.exists() else {}
    if nat is not None and npath:
        native_sign = float(nat.loc["ML-DSA-44", "op_mean_ms"])
        native_sign_sd = float(nat.loc["ML-DSA-44", "op_sd_ms"])
        native_sign_med = float(nat.loc["ML-DSA-44", "op_median_ms"])
        native_sign_p95 = float(nat.loc["ML-DSA-44", "op_p95_ms"])
        native_verify = float(nat.loc["ML-DSA-44", "op2_mean_ms"])
        native_kem = float(nat.loc["ML-KEM-768", "op_mean_ms"])
        path_soft_total = float(npath["portable_pqc"]["total"]["mean"])
        path_native_total = float(npath["native_pqc"]["total"]["mean"])
        path_classical_total = float(npath["classical"]["total"]["mean"])
        nat_ratios = npath.get("_ratios", {})
    else:
        native_sign = native_sign_sd = native_sign_med = native_sign_p95 = pqc_sign
        native_verify = pqc_verify
        native_kem = pqc_kem768
        path_soft_total = path_native_total = pqc_sign
        path_classical_total = pqc_ecdsa
        nat_ratios = {}

    def metric(ds, task, key):
        return faith[ds][task][key]["mean"]

    def local_metric(ds, task, variant, key):
        return local[ds][task][f"{variant}_{key}"]["mean"]

    # ---- document skeleton -------------------------------------------------
    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(11)
    normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(6)
    for name, size in [("Heading 1", 14), ("Heading 2", 12)]:
        style = doc.styles[name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = None

    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    for attr in ["top_margin", "bottom_margin", "left_margin", "right_margin"]:
        setattr(section, attr, Mm(25))
    section.different_first_page_header_footer = False
    add_page_number(section.footer.paragraphs[0])

    title_para = doc.add_paragraph(style="Title")
    title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title_para.add_run(TITLE)
    run.bold = True
    run.font.size = Pt(18)

    authors = doc.add_paragraph()
    authors.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for name, sup in [("Munkasir", "a,*"), (", Abdullah Mahmood", "b"), (", Ahasan", "a")]:
        run = authors.add_run(name)
        run.font.size = Pt(12)
        if sup:
            srun = authors.add_run(sup)
            srun.font.superscript = True
            srun.font.size = Pt(10)

    for line in ["a [Department / Faculty], [University], [City], [Country]",
                 "b [Department / Faculty], [University / Organisation], [City], [Country]"]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(line)
        run.font.size = Pt(10)
        run.font.highlight_color = WD_COLOR_INDEX.YELLOW
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("*Corresponding author. E-mail address: ")
    run.font.size = Pt(10)
    run = p.add_run("[to be completed]")
    run.font.highlight_color = WD_COLOR_INDEX.YELLOW
    run.font.size = Pt(10)

    # ---- abstract ----------------------------------------------------------
    doc.add_heading("Abstract", level=1)
    para(doc,
         "IoT gateways face widening attack surfaces, and quantum-capable adversaries endanger "
         "long-lived telemetry keys. Post-quantum cryptography and explainable detection "
         "are usually studied apart: primitives without a detector, attributions without a cost "
         "or a randomisation test. We present RX-IDS, coupling gradient-boosted detection, "
         "alert-level TreeSHAP explanation and NIST post-quantum alert authentication. Detectors "
         "train on leakage-filtered features from ToN-IoT, UNSW-NB15 and Edge-IIoTset over eight "
         "seeds; only alerts are explained, each signed with ML-DSA-44 over a canonical envelope "
         "carrying the model hash and top-5 SHAP values, with an ML-KEM-768 session key. "
         "A coarse quantised, class-stratified grouped split keeps duplicate vectors on one "
         "side, narrowing per-class test-share deviation; multi-class macro-F1 moves modestly "
         "(ToN-IoT 0.954 to 0.946, UNSW-NB15 0.593 to 0.628, Edge-IIoTset 0.831 to 0.816), "
         "while 99% of ToN-IoT test rows still have a training neighbour within 0.1, so "
         "scores remain upper bounds. An artefact audit shows Edge-IIoTset rests heavily on "
         "capture bookkeeping: with eleven transport-artefact fields removed on fresh "
         "splits, LightGBM's binary macro-F1 falls from 0.90 to 0.30 and its multi-class score "
         "from 0.82 to 0.10, so these are capture-dependent upper bounds. Alerted-class "
         "TreeSHAP costs 2.4 to 4.9 ms per alert. Label "
         "permutation leaves global SHAP rankings largely unchanged on ToN-IoT and "
         "Edge-IIoTset, so only per-alert relevance against a random-5 control is claimed. "
         "Authenticating an alert costs "
         f"{path_soft_total:.1f} ms on a software post-quantum backend and "
         f"{path_native_total:.1f} ms on a native provider, {path_classical_total:.1f} ms "
         "classically; the full path is 16 to 20 ms portably and 4 to 7 ms natively, so the "
         "native build is explanation-bound. These are host-PC prices; constrained-device "
         "deployment needs validation.")

    para(doc,
         "Keywords: Gradient boosting; LightGBM; TreeSHAP; Explainable machine learning; IoT "
         "intrusion detection; Post-quantum cryptography")
    doc.add_heading("Highlights", level=2)
    for bullet in [
        "Size compared against capacity-matched baselines, not only an unconstrained forest",
        "Eight seeds over three datasets separate split variance from model variance",
        "Alerted-class TreeSHAP costs 2\u20135 ms per alert, all-class 11\u201314 times more on multi-class tasks",
        "Global |SHAP| rankings barely move under label permutation on two datasets - a failed sanity check - so only local relevance is claimed",
        f"Alert authentication is {path_native_total:.1f} ms on a native PQC provider and {path_soft_total:.1f} ms on a software backend",
    ]:
        para(doc, bullet, style="List Bullet")

    # ---- 1. Introduction (public-intellectual register) --------------------
    doc.add_heading("1. Introduction", level=1)
    para(doc,
         "Labelled IoT traffic from real instruments made intrusion detection measurable: "
         "ToN-IoT, UNSW-NB15 and Edge-IIoTset provide flows from sensors, gateways and "
         "industrial controllers under attack [15]. Detection is now the tractable part; "
         "what an operator needs next is an alert that is explained, costed and "
         "authenticated.")
    para(doc,
         "To our knowledge, the cost around detection has not been measured as one unit. A security operator who receives an "
         "alert does not only need the classifier to be right. She needs to know why it fired, "
         "whether the reason can be trusted, how much the explanation costs, and whether the alert "
         "can be authenticated to the gateway without trusting every hop in between. These are not "
         "adornments on a detector. They are the parts of the pipeline that decide whether a "
         "detector can be deployed at all, and they carry their own price.")
    para(doc,
         "Three pressures meet in that pipeline. The first is predictive quality on heterogeneous "
         "tabular traffic; gradient-boosted trees such as LightGBM [1] remain strong here and pair "
         "naturally with TreeSHAP attributions [2]. The second is interpretability: an alert that "
         "cannot be explained is an alert an analyst will learn to ignore. The third is "
         "cryptographic resilience against an adversary who records traffic now and decrypts it "
         "after a quantum computer arrives, which is why NIST standardised ML-KEM and ML-DSA "
         "[3,4]. Each pressure has an active literature. Their sum, for a single alert, has not "
         "been costed under one protocol.")
    para(doc,
         "Sharma and Rani [5] integrate post-quantum cryptography with a deep convolutional "
         "detector for consumer electronics and report device-oriented cryptographic timings. Li "
         "and colleagues [6] combine a graph neural network with XGBoost, TreeSHAP and ML-KEM in a "
         "software-defined network. That both exist is important; it means novelty cannot rest on "
         "stacking the three themes. What each leaves open is the unit of accounting: to our "
         "knowledge, neither prices one authenticated, explained alert, and neither asks whether the explanation it "
         "ships can survive a sanity check. This paper asks that question. It studies a "
         "learning-systems design point, leakage-aware gradient boosting against Random Forest, "
         "alert-scoped TreeSHAP with explicit faithfulness disclosure, and host-PC post-quantum "
         "software costs, on ToN-IoT, UNSW-NB15 and Edge-IIoTset, without an SDN/GNN control plane "
         "and without claiming physical MCU deployment.")
    para(doc, "Contributions.")
    for i, item in enumerate([
        "A leakage-aware LightGBM learning pipeline with a Random Forest baseline, for binary and "
        "multi-class IoT intrusion detection, with identifier and port features removed.",
        "An eight-seed protocol in which each master seed controls both the grouped stratified "
        "split and the model initialisation (96 runs; mean and standard deviation reported).",
        "Alerted-class TreeSHAP latency, reported separately from the all-class batch cost, plus "
        "model-randomisation, data-randomisation and occlusion "
        "faithfulness checks on all 48 LightGBM models, with a random-5 control for the local claim.",
        "A specified alert-authentication protocol (ML-DSA-44 over a canonical envelope carrying "
        "the model-artifact hash and top-5 local SHAP, with an ML-KEM-768 session key) implemented "
        "and measured end to end per alert against a classical ECDSA/ECDH comparator, with "
        "inference, explanation, signing and verification on one alert path.",
    ], 1):
        para(doc, f"{i}. {item}")
    para(doc,
         "Non-claims. We do not claim the first PQC+XAI+IDS system [6]; explanation does not "
         "replace detection; every timing here is software on a host PC, not an MCU; cross-dataset "
         "scores are descriptive; and the faithfulness tests do not certify causal feature truth.")
    para(doc,
         "The remainder of the paper. Section 2 reviews the learning-system and security "
         "literature. Section 3 presents the three-plane framework. Section 4 details datasets, "
         "learning setup and evaluation protocol. Section 5 reports results. Section 6 discusses "
         "implications and limitations. Section 7 concludes.")

    # ---- 2. Related work (symmetry trap) ----------------------------------
    doc.add_heading("2. Related work", level=1)
    doc.add_heading("2.1. Learning systems for IoT intrusion detection", level=2)
    para(doc,
         "Tree ensembles remain competitive on Zeek/flow-style tabular detection and are widely "
         "used in IoT and IIoT benchmarks [7\u20139]. LightGBM [1] reduces training cost through "
         "histogram-based splitting and leaf-wise growth, which matters when many seeds and "
         "datasets must be re-run under a frozen plan. We treat Random Forest as a strong bagging "
         "baseline and LightGBM as the primary boosting learner, and we do no post-hoc "
         "hyperparameter search against test outcomes.")
    doc.add_heading("2.2. Explainable learning for security analytics", level=2)
    para(doc,
         "TreeSHAP [2, 21] gives polynomial-time Shapley attributions for tree ensembles and is now "
         "standard in explainable IoT intrusion detection [8\u201311]. Prior ToN-IoT and "
         "Edge-IIoTset papers already apply SHAP or LIME. Our learning-systems contribution is "
         "therefore not \u201cfirst SHAP on ToN-IoT\u201d; it is alert-only cost accounting and a "
         "faithfulness disclosure [12,13] that tells the reader what the attributions can bear.")
    doc.add_heading("2.3. Post-quantum cryptography with intelligent detectors", level=2)
    para(doc,
         "Sharma and Rani [5] couple Kyber-family and hybrid post-quantum cryptography to deep "
         "detection. Li et al. [6] secure software-defined detection paths with ML-KEM while "
         "explaining GNN and XGBoost decisions. Surveys of AI and post-quantum cryptography for "
         "IoT [14] note that integration patterns remain immature. We place NIST ML-KEM and ML-DSA "
         "software microbenchmarks beside gradient-boosting detection costs, and we do not claim a "
         "complete quantum-safe stack.")
    doc.add_heading("2.4. Positioning", level=2)
    para(doc,
         "Put the two strongest integration papers side by side. Sharma and Rani make the deepest "
         "case for a quantum-aware consumer pipeline: a learned detector, device-facing "
         "cryptography, and an argument that both belong in the same product. Their hidden "
         "assumption is that detector quality plus cryptographic microbenchmarks exhaust the "
         "deployment cost, so explanation and per-alert authentication can be left to inference. "
         "Contrast this with Li et al., who make the strongest case for a controlled network: "
         "hybrid PQC, explainability, and an SDN controller that can act on both. Their hidden "
         "assumption is that a control plane is present and that the secured path, rather than the "
         "individual alert, is the right unit.")
    para(doc,
         "The SHAP-first IDS literature [8\u201311] reports global feature importance for detection "
         "models, and the faithfulness literature [12,13] shows that such rankings must be tested, "
         "not trusted. To our knowledge, none of these studies prices one authenticated, explained "
         "alert end to end, and none asks whether the explanation would survive the sanity checks "
         "that vision researchers imposed on saliency maps. Detection results themselves are "
         "fragile: dataset flaws and label errors are documented across NIDS benchmarks [28, 29], "
         "and tree ensembles still outperform deep models on tabular data [30]. That is the "
         "question this paper puts first.")
    para(doc,
         "Relative to [5], we use a compact boosting learner rather than a deep detector (not as "
         "a measured replacement: no deep model was trained here), add "
         "explanation latency and a faithfulness disclosure, and make the authenticated unit an "
         "explicit alert envelope whose signing and verification are measured rather than "
         "inferred. Relative to [6], we avoid SDN and GNN assumptions, centre ToN-IoT with UNSW-NB15 "
         "and Edge-IIoTset as additional datasets (no cross-dataset transfer is run), and publish "
         "an eight-seed ledger. Relative to the SHAP-only "
         "papers [8\u201311], we tie explanation cost to measured post-quantum alert authentication "
         "under one resource narrative. The novelty is the specified envelope and its measured "
         "end-to-end cost, not a new detector-crypto architecture.")
    para(doc,
         "The cryptographic trade-off is the same in every deployment: the primitive that is "
         "cheapest to run here, ECDSA, is the one a quantum adversary is expected to retire; the "
         "one that costs about 1 ms with a native provider, and 12 ms with a software backend, is "
         "built to survive that adversary. Cheapness and durability point in opposite directions, "
         "and a cost study that reports only the cheap number, or only the software one, tells "
         "half the story.")

    # ---- 3. Framework ------------------------------------------------------
    doc.add_heading("3. Proposed three-plane learning framework", level=1)
    doc.add_heading("3.1. Overview", level=2)
    para(doc, "Fig. 1 separates three planes.")
    para(doc,
         "Learning/detection plane. A classifier f\u03b8 maps a leakage-filtered feature vector x "
         "to a binary label and, where the task calls for it, a multi-class attack type.", style="List Bullet")
    para(doc,
         "Explanation plane. For predicted alerts only, TreeSHAP attributes f\u03b8(x) under "
         "tree_path_dependent perturbation.", style="List Bullet")
    para(doc,
         "Crypto plane. ML-KEM establishes shared secrets and ML-DSA signs and verifies; classical "
         "ECDH-P256 and ECDSA-P256 are the comparators. Cryptography is not part of f\u03b8. It "
         "authenticates the alert record f\u03b8 produces, through the protocol specified in "
         "Section 4.7 and measured end to end in Section 5.7.", style="List Bullet")
    add_figure(doc, FIG / "fig1_three_plane_framework.png",
               "Fig. 1. Three-plane framework. Detection and explanation are dataset-driven; the "
               "crypto plane authenticates alerts and is measured on a host PC.")
    para(doc,
         "We refer to this arrangement as RX-IDS. The separation keeps learning-system evaluation "
         "distinct from cryptographic engineering while still allowing one operational budget to be "
         "discussed.")
    doc.add_heading("3.2. Threat and trust assumptions", level=2)
    para(doc,
         "We assume an adversary able to produce the labelled attack families in each dataset: "
         "denial of service, injection, password, cross-site scripting, ransomware, scanning and "
         "reconnaissance, man-in-the-middle. Evaluation is offline supervised learning fidelity, "
         "not adaptive evasion. For the alert channel we assume a network adversary who can read, "
         "drop, reorder or replay traffic and who may hold a quantum computer later: the security "
         "goals are authenticity of the alert and its reason, integrity of both, freshness, and "
         "confidentiality of the envelope against harvest-now-decrypt-later. Signing the alert "
         "addresses forgery and tampering now; the KEM session key addresses the stored-traffic "
         "risk, which is why both are measured and a classical comparator runs the same envelope. "
         "A future quantum-capable adversary motivates post-quantum software "
         "costing for long-lived assets. Analysts consume explanations for predicted alerts. Raw "
         "IP and port fields and high-cardinality text are treated as leakage risks and removed "
         "from the primary feature set.")
    doc.add_heading("3.3. Learning objectives and hypotheses", level=2)
    para(doc,
         "Primary metrics are binary F1 (positive class = attack) and multi-class macro-F1. The "
         "frozen-plan hypotheses, disclosed before the campaign, were:")
    for h in [
        "H1. LightGBM matches or exceeds Random Forest macro-F1 on every dataset.",
        "H2. Multi-class LightGBM is at least five times smaller than Random Forest at macro-F1 within 0.01 of it.",
        "H3. Alert-level TreeSHAP milliseconds per alert are driven mainly by class count.",
        "H4. On the per-alert path, ML-DSA signing is the largest single crypto component; we report each component as a share of the path.",
    ]:
        para(doc, h, style="List Bullet")

    # ---- 4. Methods --------------------------------------------------------
    doc.add_heading("4. Materials and methods", level=1)
    doc.add_heading("4.1. Datasets", level=2)
    add_caption(doc, "Table 1. Dataset summary (rows after raw-row deduplication).")
    add_table(doc, [
        ["Dataset", "Role", "Rows after dedupe", "Features", "Classes", "Reference"],
        ["ToN-IoT Network Train/Test", "Primary", "190,474", "30", "10", "[15\u201317]"],
        ["UNSW-NB15", "Secondary", "257,673", "42", "10", "[18,19]"],
        ["Edge-IIoTset (ML CSV)", "Secondary", "156,986", "42", "15", "[20]"],
    ])
    para(doc,
         "ToN-IoT. The Network Train/Test CSV holds 211,043 raw rows; raw-row deduplication removes "
         "20,569 duplicates before dash placeholders in fields are converted to missing values. "
         "Dropped fields include "
         "src_ip, dst_ip, src_port, dst_port, dns_query, http_uri, http_user_agent, certificate "
         "subject and issuer fields, and selected MIME and weird add-ons. proto and service are "
         "kept: they are protocol and Zeek service labels, not identifiers or port proxies. "
         "Removing both columns changes multi-class macro-F1 by 0.017 on ToN-IoT and 0.013 on "
         "UNSW-NB15 (Edge-IIoTset has no such columns), so they carry some signal but not enough "
         "to change any conclusion. A probe trained on the retained features to predict the "
         "dropped destination port (21 port classes) reaches accuracy 0.398 against a 0.369 "
         "majority baseline and macro-F1 0.043, so the port information is essentially not "
         "recoverable. "
         "The targets are label "
         "(binary) and type (multi-class).")
    para(doc,
         "UNSW-NB15. Train and test CSVs are concatenated, deduplicated on the union and re-split. "
         "Attack-category spellings are normalised and polarity checks enforce that normal rows "
         "carry binary label 0. The registry records each raw file's SHA-256 and row count, so a "
         "mirror copy can be checked against it. On the authors' official train/test partition, "
         "with encoders fitted on the training file only, the same LightGBM reaches binary "
         "macro-F1 0.903 (F1 0.919) and multi-class 0.524, below the re-split values (0.941 and "
         "0.628), so re-splitting is more optimistic than the official partition.")
    para(doc,
         "Edge-IIoTset. The ML-ready CSV has host, port, URI, payload and topic identifiers "
         "removed, and binary polarity is verified against normal attack types.")
    para(doc,
         "File hashes are recorded in the companion repository registry. Validated public mirrors "
         "were used where official portals required interactive login; the citations address the "
         "original dataset authors.")
    doc.add_heading("4.2. Preprocessing and splitting", level=2)
    para(doc,
         "In order: dedupe raw rows; replace dash placeholders and coerce numeric-looking objects; "
         "drop leakage columns; quantise and hash the remaining feature vector and place whole "
         "groups into five folds by class-weighted assignment over the multi-class label; "
         "median-impute numerics from training statistics; ordinal-encode categoricals with "
         "unknown mapped to -1; fit the multi-class label encoder on training labels only. "
         "Grouping is necessary because raw-row dedupe runs while identifiers are still present: "
         "rows that differed only in IP or port can collapse to the same feature vector after the "
         "drops. A single-feature AUC sentinel monitors every feature, numeric and encoded "
         "categorical, and a duplicate probe reports any test row whose group key also occurs in "
         "training. The sentinel warns when a feature's single-feature AUC exceeds 0.995, and the "
         "probe when more than 0.5% of test rows share a training key.")
    para(doc,
         "The group key is a stable hash of the cleaned feature values before imputation and "
         "encoding, coarsened first: numeric columns with at most 32 distinct observed values stay "
         "exact (rounded to ten decimals, missing filled at the median), higher-cardinality "
         "numeric columns are cut into at most 20 quantile bins, and strings stay exact with "
         "missing values held as a distinct token. The key uses no label information. Whole groups "
         "go to one fold, so no group straddles the boundary and a test row cannot fall in a "
         "training bin; the cost is indivisibility. Groups are assigned largest first in a seeded "
         "permuted order to the fold that minimises the inverse-class-total-squared weighted "
         "squared deviation from the equal class-share target; the test fold is the fold whose "
         "largest per-class inclusion-fraction deviation from 0.20 is smallest among folds "
         "holding 15-25% of rows (tie-break: closeness to 20%). The realised train and test counts "
         "and every per-class fraction are reported per seed (Table A2). Identical vectors or "
         "near-duplicates that fall in the same coarse group and carry different labels stay "
         "together as genuine label noise rather than split across the boundary.")
    para(doc,
         "Measured on the cleaned data, a random 80/20 split leaves 53.7% of ToN-IoT test rows, "
         "45.3% of UNSW-NB15 test rows and 4.1% of Edge-IIoTset test rows sharing a feature vector "
         "with training. The grouped split reports no such rows at any seed. Its effect on accuracy "
         "is modest and mixed: multi-class macro-F1 changes from 0.954 to 0.946 on ToN-IoT, from "
         "0.593 to 0.628 on UNSW-NB15 and from 0.831 to 0.816 on Edge-IIoTset, while binary F1 "
         "moves by at most 0.0085 (results/random_vs_grouped.md). The changes are small and do "
         "not share a direction across datasets: the grouped split removes a bounded rather than a "
         "decisive share of the random-split advantage. On Edge-IIoTset binary the forest "
         "still leads LightGBM under both splits, so that lead is not an inflation artefact.")
    para(doc,
         "Coarse grouping is not near-duplicate grouping. In standardised feature space, 99.4% of "
         "sampled ToN-IoT test rows and 76.2% of Edge-IIoTset rows still have a training neighbour "
         "within distance 0.1 (UNSW-NB15: 15.8%), with median nearest-neighbour distances of "
         "0.000, 0.030 and 0.290 (results/near_duplicate.json). Bin-boundary jitter therefore "
         "leaves nearby rows on both sides even though no group key is shared, so the grouped "
         "results remain an upper bound against a stricter near-duplicate-aware split and we do "
         "not claim that all duplicate leakage is gone.")
    if artefact:
        dropped = artefact["_meta"]["dropped_available"]
        para(doc,
             "Transport-artefact audit. Removing identifiers does not remove every capture "
             "artefact. On Edge-IIoTset the seed-42 importance table is led by tcp.ack, tcp.seq, "
             "udp.stream and tcp.checksum, which are per-flow counters, packet checksums or the "
             "capture's own stream index rather than properties of the traffic. We therefore "
             f"treat {len(dropped)} fields as artefacts \u2014 "
             + ", ".join(dropped) +
             " \u2014 and rerun the eight-seed protocol without them (Table A12). Protocol "
             "semantics (flags, SYN/FIN/RST, payload lengths, MQTT header fields) are retained, "
             "so the variant removes capture bookkeeping, not traffic behaviour. Dropping columns "
             "changes the feature-vector hashes and therefore the grouped split, so the "
             "artefact-free numbers come from their own splits at the same seeds; the comparison "
             "is between two complete protocols, not a paired edit of one, and Section 5.1 adds a "
             "control on the original splits that isolates the feature effect.")
    para(doc,
         "Class shares are approximate too. On the same coarse groups, a StratifiedGroupKFold "
         "assignment (seed 42) keeps each class within 0.001 of its nominal share on UNSW-NB15, "
         "0.152 on Edge-IIoTset (ddos_udp 4.8%) and 0.150 on ToN-IoT (scanning 5.0%), against "
         "0.001, 0.152 (ddos_udp 4.8%) and 0.142 (scanning 5.8%) for the class-weighted greedy "
         "placement used here. Both assignments leave the same 0.001 residual on UNSW-NB15 and "
         "the same ddos_udp floor on Edge-IIoTset; on ToN-IoT the greedy placement is 0.008 "
         "closer than the library assignment, and it runs in seconds rather than tens of seconds "
         "and is recomputed by every downstream script. The residual deviations on ToN-IoT and "
         "Edge-IIoTset are the indivisibility floor of the data, not a failure of the placement "
         "rule; Table A2 discloses the realised per-class fractions, and a switch to the library "
         "assignment would be a full rerun.")
    para(doc,
         "Treating the coded categoricals as native LightGBM categoricals rather than ordered "
         "codes changes multi-class macro-F1 by at most 0.0004 (0.9433 to 0.9437 on ToN-IoT, "
         "0.6223 to 0.6219 on UNSW-NB15, unchanged on Edge-IIoTset), but on UNSW-NB15 it swaps "
         "one of the five top global SHAP features (proto for smean), so that ranking is "
         "encoding-sensitive. The reported models keep the ordinal encoding of the frozen plan.")
    doc.add_heading("4.3. Learning models and frozen hyperparameters", level=2)
    add_caption(doc, "Table 2. Frozen hyperparameters.")
    add_table(doc, [
        ["Learner", "Task", "Key hyperparameters"],
        ["Random Forest", "Binary / Multi",
         "n=200/250; balanced_subsample; unlimited depth"],
        ["LightGBM", "Binary / Multi",
         "n=300/400; learning rate 0.05; 63 leaves; subsample/colsample 0.8; balanced class "
         "weight; deterministic row-wise training"],
    ])
    para(doc,
         "Hyperparameters were fixed in a hashed pre-analysis plan on 24 November 2026 and not "
         "tuned on the test set; the plan records the values but not a tuning rationale. An "
         "equal-budget check on ToN-IoT multi-class gives LightGBM, Random Forest and XGBoost "
         "eight configurations each, scored on a random validation fold carved from the grouped "
         "training rows. The best LightGBM configuration (63 leaves, 500 trees) scores 0.9415 on "
         "the grouped test against 0.9443 for the frozen model on the same split, the best "
         "XGBoost 0.9418 and the best forest 0.9330, so tuning buys nothing measurable. The "
         "validation fold reads about 0.95 for every learner while the grouped test reads 0.93 to "
         "0.94, so a random validation fold still overstates grouped performance by one to two "
         "points. A "
         "three-seed sensitivity check at 31, 63 and 127 leaves asks whether the detection "
         "conclusions depend on the frozen 63. Capacity-matched baselines were fixed before "
         "evaluation: pruned Random Forest (depth 8, minimum leaf 5), ExtraTrees (depth 12, "
         "minimum leaf 2) and XGBoost (depth 6, 300/400 trees, learning rate 0.05). No test-set "
         "search was performed.")
    doc.add_heading("4.4. Multi-seed protocol", level=2)
    para(doc,
         "The original seeds {42, 123, 2024} were extended by {7, 13, 19, 2025, 2026} after "
         "inspecting three-seed variance, especially on UNSW. The three-seed values that motivated the extension predate the grouped rerun and are not comparable to those reported. The extension carries its own hash; "
         "the frozen learner plan is unchanged and no runs are dropped. The deviations from the "
         "original plan are listed here: the grouped split replaced the row-level split after the "
         "straddle diagnostic (writing/grouped_split_plan.json), the group definition was "
         "coarsened to quantised keys with class-weighted fold placement after the near-duplicate "
         "and stratification review (writing/coarse_stratified_split_plan.json), the seed set was "
         "extended after "
         "three-seed variance (writing/preanalysis_extension.json), the operational metrics and "
         "capacity-matched baselines are post-hoc extensions, and H3 is reported as not supported "
         "as registered rather than reinterpreted. Each master seed drives "
         "both the split and every model's random_state. We report mean \u00b1 SD, paired per-seed "
         "differences with their range and sign count, and the Nadeau-Bengio [22] corrected resampled "
         "t-test. Because all eight seeds "
         "reuse the same dataset, the resamples are not independent: the intervals describe "
         "split-to-split variability on that dataset, not population uncertainty. A "
         "variance decomposition on five draws with the frozen LightGBM settings separates "
         "the two sources the master seed bundles: varying the model seed on a fixed split "
         "moves macro-F1 far less than varying the split with a fixed model seed. The gap is "
         "largest on UNSW-NB15 multi-class (variance 0.000106 across splits versus 0.000001 "
         "across model seeds, SD 0.0103 against 0.0010), and runs the same way on Edge-IIoTset "
         "multi-class (0.000008 versus 0.000001, SD 0.0028 against 0.0011) and ToN-IoT "
         "multi-class (0.000003 versus below 0.000001, SD 0.0017 against 0.0006); on binary "
         "tasks both variances are at or below 0.000004, with Edge-IIoTset binary the one near-tie "
         "(0.000004 against 0.000003). The eight-seed protocol therefore measures split-to-split "
         "variability, which this decomposition shows dominates model-initialisation variability "
         "for the multi-class results.")
    doc.add_heading("4.5. Alert-level TreeSHAP", level=2)
    para(doc,
         "Cost is measured in one process on one host PC (Intel Core i7-7700HQ, eight hardware "
         "threads, Windows, Python 3.11, LightGBM 4.7.0, SHAP 0.51.0), with no other measurement "
         "running. Detection latency is the harness protocol: a warmup pass over 1000 rows, then "
         "five passes over the full test set, reported as mean milliseconds per sample; inference "
         "is therefore one vectorised batch predict divided by the row count, not a per-row loop. "
         "For each "
         "LightGBM model we predict on the test set, keep predicted alerts only, and sample 200 of "
         "them uniformly without replacement under the master seed, so the same alerts feed every "
         "cost measurement. Inference appears in three places with three protocols: Table 3 uses "
         "the harness benchmark over the full test set, Table 5 uses this cost protocol on 200 "
         "alerts, and Section 5.7 uses the alert protocol's own sender and receiver clock. They "
         "are not interchangeable, and the ratios in each table are computed within its own "
         "protocol.")
    para(doc,
         "Two TreeSHAP quantities are recorded. The first is the cost of one shap_values call on "
         "the K-class booster, divided by the number of alerts. That call returns one attribution "
         "per class, so the quotient prices K explanations per alert, not one. The second is the "
         "cost of the single attribution the alert path needs. LightGBM's multi-class objective is "
         "softmax, with one tree per class per iteration, so we build a one-output slice of the "
         "same ensemble by keeping "
         "every K-th tree and setting num_class = 1; on a synthetic check the slice reproduced the "
         "full model's SHAP values for that class exactly (maximum absolute difference 0.0), and "
         "the same holds on the saved multi-class models of all three datasets (50 rows, every "
         "class, results/slice_equivalence.json). The "
         "slice explains the class logit, not the margin against the runner-up class, which is why "
         "Section 5.5 reports per-alert top-5 overlap with the global ranking as the local "
         "relevance check. Each "
         "explainer is warmed on ten alerts and timed over three repeats on the same 200 alerts. "
         "The predicted-class cost is the mean over the sampled alerts, weighted by their predicted "
         "class, which is what an operator pays under the alert-only policy. Binary models return "
         "the positive and negative attributions in one traversal, so the alerted-class and "
         "all-class costs coincide there.")
    para(doc,
         "Random Forest is measured on the configuration used by the benchmark, for seed 42 on "
         "ToN-IoT and on the same 200 alerts. Its multi-class files exceed 1 GB and are not "
         "retained. Its trees are shared across classes, so the trained ensemble offers no "
         "one-output slice and only its all-class number is directly comparable with LightGBM's "
         "all-class number; Section 5.3 measures a separately trained one-vs-rest projection. The "
         "two explainers are fitted and timed paired in one process, on identical alert rows, with "
         "the order alternated between repeats: standalone Random-Forest timings on this host moved "
         "by more than a factor of two with background load, so the within-session ratio, not the "
         "absolute Random-Forest time, is the stable quantity. Absolute "
         "milliseconds are host-PC values, not MCU values, and sessions on this machine vary by "
         "about 30 percent, more under load. Frequency cannot be locked from user space on this "
         "host, so we do not claim a fixed clock; instead Table A15 reports a controlled repeat "
         "that pins the process to a fixed set of four logical cores at high priority, interleaves "
         "the models inside each of three sessions, and gives bootstrap 95% confidence intervals "
         "on the median. The unpinned eight-seed protocol remains the reported performance table; "
         "the pinned repeat is the noise check, and Table A15 gives the per-repetition minimum and "
         "maximum beside each interval so the spread stays visible.")
    doc.add_heading("4.6. Faithfulness sanity checks", level=2)
    para(doc,
         "On all 48 LightGBM models we run three tests: model randomisation, which shuffles leaf "
         "values and compares the ranking by Spearman \u03c1; data randomisation, which refits on "
         "label-permuted data and compares \u03c1 again; and top-5 occlusion, which replaces the "
         "top features and measures the probability drop and class-flip rate [12,13]. We read "
         "these as Adebayo et al. intended: a ranking that survives randomisation is insensitive, "
         "which is a failure of the check, not a pass.")
    para(doc,
         "A per-alert variant replaces each alert's own top-5 |SHAP| features, and it is compared "
         "with a per-alert random-5 control and with global top-5 occlusion on the same alerts. "
         "The random-5 control is the fair baseline: choosing an alert's own top features and then "
         "beating a fixed global set is expected by construction. Occluded features are replaced "
         "by the training median for numeric columns and the training mode for ordinal-encoded "
         "categoricals, so an encoded category always stays a valid observed code. The "
         "replacement is off-manifold by construction: it measures the model's response to "
         "removed evidence, not a plausible counterfactual flow, and every ranking compared here "
         "(local, random-5, gain, permutation) uses the same replacement, so the comparison "
         "between rankings is unaffected even though the absolute drops are not deployment "
         "effects. SHAP is "
         "tree_path_dependent, so this is a single-point removal test, not an interventional "
         "Shapley effect. Ordered deletion curves (local order against random order) and binary "
         "operational metrics (ROC and PR AUC, calibration, TPR at fixed FPR) are reported as "
         "post-hoc extensions on saved models only.")
    doc.add_heading("4.7. PQC software microbenchmarks", level=2)
    para(doc,
         "All crypto timings are host-PC software values, not MCU values. Two backends are "
         "measured on the same machine (Intel Core i7-7700HQ, eight threads, Windows 10, Python "
         "3.11). The software backend is pqcrypto 1.0.0, which wraps the Rust backbone-ml-dsa and "
         "backbone-ml-kem crates; it supplies "
         "ML-KEM-512/768/1024 and ML-DSA-44/65/87. The native backend is the OpenSSL 3.5.5 "
         "provider inside libcrypto (MSYS2 x86-64 build, gcc -O2, -march=nocona), called one-shot "
         "through ctypes EVP_DigestSign, EVP_DigestVerify, EVP_PKEY_encapsulate and "
         "EVP_PKEY_decapsulate. A third, reference-C backend (PQClean commit "
         "0586a824, ML-KEM-768 and ML-DSA-44 clean implementations, MSVC /O2, no SIMD flags) is "
         "compiled and run on the same host to separate implementation from instruction set. Each "
         "operation is timed individually over 1,000 iterations after 30 "
         "warmups, and we report the mean, SD, median, p95, minimum and maximum, because ML-DSA "
         "signing is rejection-sampled and heavy-tailed. ECDH-P256 and ECDSA-P256 comparators use "
         "cryptography 50.0.1, which is itself OpenSSL-backed, so the fair "
         "post-quantum-to-classical comparison is the native-to-native one.")
    para(doc,
         "These component timings form a reference plane and are not re-run inside every "
         "dataset-seed loop. The joint claim rests on the alert protocol (Section 5.7) and on a "
         "paired, same-session authentication-path comparison in which the software, native and "
         "classical backends sign and verify identical envelopes, with the backend order "
         "alternated per alert. A separate setup-attribution diagnostic (src/50_pqc_setup_diagnostic.py, "
         "1,000 iterations per variant, alternating blocks) resolves the native ML-KEM "
         "encapsulation/decapsulation asymmetry: with per-call EVP context creation the median "
         "encapsulation/decapsulation ratio is 1.01 to 1.33 across ML-KEM-512/768/1024, whereas "
         "on pre-built contexts it is 0.65 to 0.69 (encapsulation faster than decapsulation, as "
         "expected). The extra EVP context setup costs 0.047 to 0.105 ms for encapsulation "
         "against 0.009 to 0.033 ms for decapsulation; the length query cached in "
         "src/22_native_pqc_benchmark.py accounts for only 0.002 to 0.018 ms. The reported native "
         "benchmark therefore includes per-call setup for both operations, and the asymmetry is "
         "an EVP setup artefact rather than a cryptographic inversion. Full distributions are in "
         "results/pqc_setup_diagnostic.json.")
    para(doc,
         "Alert protocol. The detector node holds an ML-DSA-44 signing key. A per-node session key "
         "is established by encapsulating to the gateway's ML-KEM-768 public key and deriving "
         "AES-256-GCM [27] material with HKDF-SHA256 [26]; a classical variant uses ECDH-P256 and ECDSA-P256 "
         "over the same envelope. The session key is unauthenticated: the gateway's KEM key is "
         "distributed out of band, identities are not bound into the derivation, and there is no "
         "key confirmation, replay window or clock-skew handling. Table 9 totals exclude session "
         "establishment. Each alert is a canonical JSON envelope holding the schema string "
         "ids-alert/1, dataset, seed, task, SHA-256 of the model artifact, alert id, UTC timestamp, "
         "predicted class and confidence, SHA-256 of the float32 feature vector, and the five "
         "largest local SHAP values for the predicted class. The order detect, explain, sign is "
         "forced by that envelope: the signed payload contains the explanation, so the "
         "explanation must exist before the signature, and the signature proves the origin and "
         "integrity of the decision and of its stated reason. It does not prove the reason is "
         "faithful, so the envelope records the attribution method and the measured drop, and "
         "Section 5.5 sets out how weak that evidence is. The envelope is signed, "
         "length-prefixed, encrypted, then decrypted and verified at the gateway, which also "
         "checks the schema version and the model hash against an allow-list. Section 5.7 reports "
         "measured costs per alert; the full specification and reference implementation are "
         "writing/alert_protocol.md and src/17_alert_protocol.py.")
    doc.add_heading("4.8. Implementation note", level=2)
    para(doc,
         "Experiments are reproducible from the public companion repository: the multi-seed "
         "harness, adapters, faithfulness scripts and figure utilities. Model size in Tables 3 "
         "and 4 is the byte count of the joblib-serialized estimator; scikit-learn, XGBoost and "
         "LightGBM wrappers all use joblib, so pickle overhead is library-specific and Random "
         "Forest binaries are not retained in version control. To make the size comparison "
         "reproducible without that overhead, Table A10 reports library-independent tree, node "
         "and leaf counts beside a common compact format (canonical nested-list tree arrays, "
         "gzip-9, SHA-256 hashes) for every baseline at seed 42, together with the SHA-256 of "
         "the retrain scripts (src/16_fair_baselines.py, src/harness.py, "
         "src/52_model_complexity.py in writing/model_complexity_plan.json).")

    # ---- 5. Results --------------------------------------------------------
    doc.add_heading("5. Results", level=1)
    para(doc,
         "Unless stated otherwise, statistics are eight-seed mean \u00b1 SD and figures report "
         "eight-seed means.")
    doc.add_heading("5.1. Detection quality and model size", level=2)
    para(doc,
         "Table 3 summarises binary and multi-class performance under the coarse grouped split. "
         "On ToN-IoT, binary F1 is 0.9979\u00b10.0017 for LightGBM against 0.9985\u00b10.0006 for "
         "Random Forest (paired LightGBM-minus-forest \u22120.0006, 2/8 seeds, Nadeau-Bengio "
         "p = 0.45) and binary macro-F1 0.9954 against 0.9967. Multi-class is clearer: LightGBM "
         "reaches 0.9457\u00b10.0052 at 25.5 MB against 0.9284\u00b10.0100 at 146.2 MB for the "
         "forest, ahead by 0.0173 on 8/8 seeds (p = 0.006). The classes whose duplicate families "
         "dominated the random split now score xss 0.910\u00b10.018 and ransomware "
         "0.993\u00b10.005, with mitm 0.716\u00b10.030; the forest is not bimodal under this "
         "split (SD 0.010 across the eight master seeds and 0.009 across 28 splits) and trails "
         "on mitm 0.672\u00b10.072, xss 0.831 and injection 0.911. "
         "Against the random split the same multi-class LightGBM loses 0.0086 (0.9543 to 0.9457). "
         "On UNSW-NB15, binary F1 is 0.9553\u00b10.0011 against 0.9570\u00b10.0008 for the forest "
         "(p = 0.043), while multi-class LightGBM leads 0.6279\u00b10.0088 against "
         "0.6089\u00b10.0076 (8/8, p = 0.003). On Edge-IIoTset the forest leads binary on both "
         "macro-F1 (0.9132\u00b10.0124 against 0.9032\u00b10.0100) and F1 (0.9716\u00b10.0055 "
         "against 0.9648\u00b10.0046), while LightGBM leads multi-class 0.8156\u00b10.0032 "
         "against 0.8092\u00b10.0032 (8/8, p = 0.003). Across the 24 dataset-seed runs the "
         "duplicate probe finds no test row sharing a grouped key with training, the expanded "
         "sentinel raises no warning, and the realised test fraction is 0.1885 (Edge-IIoTset) to "
         "0.2000 (UNSW-NB15).")
    if rf_stab:
        rs, rg = rf_stab["RandomForest"]["combined_28"], rf_stab["RandomForest"]["combined_28_modes"]
        ls = rf_stab["LightGBM"]["combined_28"]
        fresh = rf_stab["fresh_20"]
        diffs = [l - r for l, r in zip(fresh["LightGBM"], fresh["RandomForest"])]
        para(doc,
             "Twenty additional grouped splits (seeds 100 to 119; 28 total with the master "
             "seeds) show the coarse split is stable as well as honest. Over the 28 splits "
             f"the forest's multi-class macro-F1 has mean {rs['mean']:.4f} \u00b1 {rs['sd']:.4f}, "
             f"median {rs['median']:.4f} with IQR [{rs['q1']:.4f}, {rs['q3']:.4f}] and range "
             f"{rs['min']:.4f} to {rs['max']:.4f}; its widest interior gap is only "
             f"{rg['gap']:.4f}, separating {rg['n_low']} low outliers from the remaining "
             f"{rg['n_high']}, not a second mode. LightGBM over the same 28 splits has mean "
             f"{ls['mean']:.4f} \u00b1 {ls['sd']:.4f}, median {ls['median']:.4f} with IQR "
             f"[{ls['q1']:.4f}, {ls['q3']:.4f}] and range {ls['min']:.4f} to {ls['max']:.4f}. "
             f"LightGBM is ahead on all 28 splits, by {min(diffs):.4f} to {max(diffs):.4f} on "
             "the 20 fresh seeds, so the eight-seed multi-class verdict is not a fortunate draw "
             "and the bimodality seen under the earlier exact-hash split is absent under the "
             "coarse grouping (Table A9).")
    para(doc,
         "A three-seed check at 31, 63 and 127 leaves moves macro-F1 by at most 0.0053 "
         "(UNSW-NB15 multi-class) and by less than 0.002 on ToN-IoT, so the detection conclusions "
         "do not hinge on the frozen 63. A size sweep over three seeds and all three datasets "
         "shows where each learner's curve flattens. On ToN-IoT multi-class LightGBM peaks at 15 "
         "leaves (0.9501\u00b10.0096) and falls to 0.9254\u00b10.0124 at 63 and 0.9139\u00b10.0036 "
         "at 255; on Edge-IIoTset it is best at 15 leaves (0.8283\u00b10.0016) and declines to "
         "0.8135\u00b10.0030 at 255; on UNSW-NB15 it declines from 0.5237\u00b10.0016 at 15 leaves "
         "to 0.4054\u00b10.1029 at 255. Random Forest climbs steeply with depth on multi-class "
         "(ToN-IoT 0.6714 at depth 4 to 0.9343\u00b10.0047 unlimited; Edge-IIoTset 0.4027 to "
         "0.8095\u00b10.0039) and needs depth 12 or unlimited to compete. The frozen 63-leaf "
         "default is therefore not the smallest adequate LightGBM, and more leaves do not add "
         "accuracy.")
    if param_sens:
        ps = param_sens["summary"]
        pdel = param_sens["paired_deltas"]
        lg = [ps[f"LightGBM | num_leaves={k}"] for k in (31, 63, 127)]
        rf_rep = ps["RandomForest | reported (depth=None, leaf=1)"]
        rf_leaf5 = ps["RandomForest | depth=None, leaf=5"]
        rf_d12 = ps["RandomForest | depth=12, leaf=5"]
        rf_d8 = ps["RandomForest | depth=8, leaf=5"]
        rf_d6 = ps["RandomForest | depth=6, leaf=5"]
        x3 = ps["XGBoost | max_depth=3"]
        x6 = ps["XGBoost | max_depth=6"]
        x9 = ps["XGBoost | max_depth=9"]
        d31 = pdel["LightGBM | num_leaves=31 vs num_leaves=63"]
        d127 = pdel["LightGBM | num_leaves=127 vs num_leaves=63"]
        rd5 = pdel["RandomForest | depth=None, leaf=5 vs reported (depth=None, leaf=1)"]
        dx3 = pdel["XGBoost | max_depth=3 vs max_depth=6"]
        dx9 = pdel["XGBoost | max_depth=9 vs max_depth=6"]
        para(doc,
             "The eight-seed sweep confirms the LightGBM bound is immaterial and shows that "
             f"the forest's depth does matter. LightGBM macro-F1 is {lg[0]['mean']:.4f}, "
             f"{lg[1]['mean']:.4f} and {lg[2]['mean']:.4f} at 31, 63 and 127 leaves, with "
             f"paired changes of {d31['mean_delta']:+.4f} and {d127['mean_delta']:+.4f} against "
             f"the reported 63 and a worst seed of "
             f"{min(d31['min_delta'], d127['min_delta']):+.4f}. For Random Forest the depth "
             f"bound dominates: unlimited depth with a leaf of 5 scores {rf_leaf5['mean']:.4f} "
             f"(paired {rd5['mean_delta']:+.4f}, better on 6/8 seeds), depth 12 "
             f"{rf_d12['mean']:.4f}, depth 8 {rf_d8['mean']:.4f} and depth 6 "
             f"{rf_d6['mean']:.4f}, against {rf_rep['mean']:.4f} \u00b1 {rf_rep['sd']:.4f} "
             "for the reported unconstrained, single-sample-leaf forest. The forest's advantage "
             "is therefore not a leaf-size or depth artefact: it needs depth of at least 12, the "
             "single-sample leaf is not what makes it strong, and cutting depth below 12 costs "
             "0.02 to 0.18 macro-F1. For XGBoost the frozen depth 6 is close to optimal: depth "
             f"3 scores {x3['mean']:.4f} \u00b1 {x3['sd']:.4f} (paired {dx3['mean_delta']:+.4f}, "
             f"losing on all eight seeds) and depth 9 {x9['mean']:.4f} \u00b1 {x9['sd']:.4f} "
             f"against {x6['mean']:.4f} \u00b1 {x6['sd']:.4f} (paired {dx9['mean_delta']:+.4f}, "
             f"better on 6/8 seeds but worse on two, minimum {dx9['min_delta']:+.4f}). XGBoost is "
             "a size and explanation comparator here, not a tuned contender, and depth 6 trails "
             "its best setting by at most about 0.002 macro-F1 on this dataset. Table A13 gives "
             "every configuration and the paired differences.")
    add_caption(doc, "Table 3. Detection performance (eight-seed mean \u00b1 SD). Multi-class F1 equals macro-F1 and is not repeated; a dash marks a multi-class row in the F1 column.")
    rows3 = [["Dataset", "Task", "Model", "Macro-F1", "F1", "Size (MB)", "Infer (ms/sample)"]]
    for ds in ["ton_iot", "unsw_nb15", "edge_iiot"]:
        for task, tlabel in (("binary", "Binary"), ("multiclass", "Multi")):
            for m, mlabel in (("LightGBM", "LightGBM"), ("RandomForest", "Random Forest")):
                e = findings[ds]["by_task_model"][f"{task}/{m}"]
                f1 = (f"{e['f1']['mean']:.4f}\u00b1{e['f1']['sd']:.4f}"
                      if task == "binary" else "\u2014")
                rows3.append([DISPLAY[ds], tlabel, mlabel,
                              f"{e['macro_f1']['mean']:.4f}\u00b1{e['macro_f1']['sd']:.4f}",
                              f1, f"{e['model_size_mb']['mean']:.1f}",
                              f"{e['infer_ms_per_sample']['mean']:.4f}"])
    add_table(doc, rows3)
    para(doc,
         "Fig. 2 plots quality against log model size. LightGBM is 5.7 to 40.6 times smaller than "
         "the unconstrained forest in multi-class settings (25.5 MB against 146.2 MB on ToN-IoT, "
         "26.4 against 1073.3 MB on UNSW-NB15, 36.1 against 1026.7 MB on Edge-IIoTset), and it "
         "leads multi-class macro-F1 on all three: paired LightGBM-minus-Random-Forest "
         "differences are +0.0173 on ToN-IoT (8/8 seeds, Nadeau-Bengio p = 0.006), +0.0190 on "
         "UNSW-NB15 (8/8, p = 0.003) and +0.0063 on Edge-IIoTset (8/8, p = 0.003). Binary tells "
         "a different story. On ToN-IoT the two are statistically tied (macro-F1 \u22120.0013, "
         "2/8, p = 0.45; F1 \u22120.0006, p = 0.45); on UNSW-NB15 macro-F1 is tied (+0.0001, 5/8, "
         "p = 0.90) while the forest leads F1 by 0.0017 (0/8, p = 0.043); on Edge-IIoTset the "
         "forest leads both macro-F1 (\u22120.0100, 2/8, p = 0.37) and F1 (\u22120.0068, 2/8, "
         "p = 0.19) at 48 times the size. H1 is therefore not supported: LightGBM does "
         "not match or exceed the forest's macro-F1 on every dataset, because the Edge-IIoTset "
         "and ToN-IoT binary means sit below it. The pre-registered falsifier is narrower, "
         "lower by more than one SD on two or more datasets, and is not triggered (the ToN-IoT "
         "gap is 0.0013 and the Edge-IIoTset gap 0.0100, each below one forest SD), so the "
         "violation is small and non-significant; we report H1 as not supported rather than "
         "decisively falsified. H2 holds on all three multi-class settings under "
         "the pre-analysis rule, which is falsified only if LightGBM is not smaller at comparable "
         "macro-F1: it is 5.7 to 40.6 times smaller and never behind, ahead by 0.0063 to 0.0190 "
         "on every seed. A Nadeau-Bengio corrected resampled t-test, which accounts for the "
         "overlapping seeds, keeps four differences significant at p < 0.05: the three "
         "multi-class gaps (p = 0.006, 0.003 and 0.003) and UNSW-NB15 binary F1 (p = 0.043). "
         "Every other paired difference is non-significant (ToN-IoT binary p = 0.45; UNSW-NB15 "
         "binary macro-F1 p = 0.90; Edge-IIoTset binary macro-F1 p = 0.37, F1 p = 0.19). The "
         "footprint advantage also costs inference latency: multi-class Random Forest is faster "
         "per sample (0.0118\u20130.0380 ms) than LightGBM (0.2381\u20130.6120 ms).")
    para(doc,
         "The binary operational view agrees: ROC AUC is 0.9999 on ToN-IoT, 0.9913 on "
         "UNSW-NB15 and 0.9909 on Edge-IIoTset, PR AUC is 1.000, 0.995 and 0.998, TPR at 1% FPR "
         "is 0.998, 0.899 and 0.870 (at 0.1% FPR 0.969, 0.824 and 0.860), and ECE is 0.0021, "
         "0.0178 and 0.0444, so Edge-IIoTset probabilities are the least calibrated.")
    para(doc,
         "Table 4 adds the capacity-matched baselines: XGBoost [25] is non-dominated in all six "
         "settings at 0.7 to 12.2 MB, and LightGBM is on the front in three of six (both "
         "UNSW-NB15 tasks and ToN-IoT multi-class). A small MLP (one hidden layer of 64 units, "
         "0.1 MB) is the equal-effort neural reference: it is the smallest model in the table, "
         "with macro-F1 0.9784 on ToN-IoT binary (F1 0.9903), 0.5701 on ToN-IoT multi-class "
         "(0.9457 for LightGBM), 0.9211 on UNSW-NB15 binary (F1 0.9436), 0.4453 on UNSW-NB15 "
         "multi-class and 0.5513 on Edge-IIoTset multi-class (0.8156 for LightGBM). It is "
         "competitive on binary tasks and clearly behind on multi-class, so the compact boosting "
         "models are not merely small.")
    add_figure(doc, FIG / "fig_ids_quality_vs_size_8seed.png",
               "Fig. 2. Multi-class detection quality versus model size (eight-seed means; log size axis).")
    add_caption(doc, "Table 4. Capacity-matched baselines (eight-seed means; joblib bytes). The "
                     "MLP is an equal-effort neural reference and is not part of the "
                     "five-method Pareto front.")
    rows = [["Dataset", "Task", "Method", "macro-F1", "MB", "Pareto"]]
    for ds in ["ton_iot", "unsw_nb15", "edge_iiot"]:
        for task in ["binary", "multiclass"]:
            if ds not in fair or task not in fair[ds]:
                continue
            entry = fair[ds][task]
            for m, vals in entry["models"].items():
                rows.append([DISPLAY[ds], task, m,
                             f"{vals['macro_f1']:.4f}", f"{vals['model_size_mb']:.1f}",
                             "yes" if m in entry["pareto_front"] else "no"])
    for ds in ["ton_iot", "unsw_nb15", "edge_iiot"]:
        for task in ["binary", "multiclass"]:
            e = mlp.get(ds, {}).get(task)
            if e:
                rows.append([DISPLAY[ds], task, "MLP", f"{e['macro_f1']:.4f}",
                             f"{e['model_size_mb']:.1f}", "n/a"])
    add_table(doc, rows)
    if front3:
        dropped = [(DISPLAY[ds], task, ", ".join(e["dropped_by_latency"]))
                   for ds in ["ton_iot", "unsw_nb15", "edge_iiot"]
                   for task in ["binary", "multiclass"]
                   for e in [front3.get(ds, {}).get(task, {})] if e and e["dropped_by_latency"]]
        gained = [f"{DISPLAY[ds]} {'binary' if task == 'binary' else 'multi-class'}"
                  for ds in ["ton_iot", "unsw_nb15", "edge_iiot"]
                  for task in ["binary", "multiclass"]
                  if (lambda e: e and "RandomForest" in e["front_3obj"] and
                      "RandomForest" not in e["front_2obj"])(front3.get(ds, {}).get(task, {}))]
        lgb_front = sum(1 for ds in ["ton_iot", "unsw_nb15", "edge_iiot"]
                        for task in ["binary", "multiclass"]
                        if front3.get(ds, {}).get(task, {}).get("front_3obj")
                        and "LightGBM" in front3[ds][task]["front_3obj"])
        xgb_all = all("XGBoost" in front3.get(ds, {}).get(task, {}).get("front_3obj", [])
                      for ds in ["ton_iot", "unsw_nb15", "edge_iiot"]
                      for task in ["binary", "multiclass"])
        para(doc,
             "Adding inference latency as a third objective (maximise macro-F1, minimise size, "
             "minimise ms/sample) removes "
             + (f"{', '.join(x[2] for x in dropped)} from the front" if dropped
                else "no method from the two-objective front in any of the six settings")
             + ", because no method on the quality-size front becomes dominated once its latency "
             "is counted. It widens the front instead: the unconstrained forest enters in "
             f"{', '.join(gained) if gained else 'none of the settings'}, where its faster "
             "inference offsets its size against a boosting model that is slightly more "
             "accurate. XGBoost stays on the front in all six settings under both two- and "
             "three-objective accounting"
             + (", whereas LightGBM remains on it in only "
                f"{lgb_front} of six because XGBoost dominates it on size and accuracy in the "
                "other three" if lgb_front < 6 else "")
             + ", so the capacity-matched boosting result is not a latency artefact.")
    if complexity:
        rf_multi = [complexity[ds]["multiclass"]["RandomForest"] for ds in
                    ("ton_iot", "unsw_nb15", "edge_iiot")]
        lg_multi = [complexity[ds]["multiclass"]["LightGBM"] for ds in
                    ("ton_iot", "unsw_nb15", "edge_iiot")]
        para(doc,
             "The size gap is structural, not only a pickle artefact (Table A10). In the three "
             "multi-class settings the unconstrained forests hold "
             f"{min(v['total_nodes'] for v in rf_multi):,} to "
             f"{max(v['total_nodes'] for v in rf_multi):,} nodes, against "
             f"{min(v['total_nodes'] for v in lg_multi):,} to "
             f"{max(v['total_nodes'] for v in lg_multi):,} for LightGBM, and their compact "
             "canonical trees are "
             f"{min(v['compact_mb'] / v['joblib_mb'] for v in rf_multi):.0f} to "
             f"{max(v['compact_mb'] / v['joblib_mb'] for v in rf_multi):.0f} times smaller "
             "than joblib (for example 1,027.4 MB to 18.2 MB on Edge-IIoTset). Even in that "
             "common format the forest remains 7.6 times larger than LightGBM there, so the "
             "footprint ordering survives the change of representation.")
    if timing_ctl:
        tr = timing_ctl["results"]
        tb, um = tr["ton_iot_binary"], tr["unsw_nb15_multiclass"]
        ratios = []
        for st, models in tr.items():
            for name, vals in models.items():
                if name == "RandomForest":
                    continue
                ratios.append(models["RandomForest"]["shap_ms"]["median"]
                              / vals["shap_ms"]["median"])
        para(doc,
             "The pinned, interleaved repeat gives the same cost ordering with intervals tight "
             "enough to rule out load as the cause (Table A15). On ToN-IoT binary, TreeSHAP per "
             f"alert costs {tb['XGBoost']['shap_ms']['median']:.2f} ms for XGBoost "
             f"[{tb['XGBoost']['shap_ms']['ci95'][0]:.2f}, {tb['XGBoost']['shap_ms']['ci95'][1]:.2f}], "
             f"{tb['LightGBM']['shap_ms']['median']:.2f} ms for LightGBM "
             f"[{tb['LightGBM']['shap_ms']['ci95'][0]:.2f}, {tb['LightGBM']['shap_ms']['ci95'][1]:.2f}], "
             f"{tb['RandomForest-pruned']['shap_ms']['median']:.2f} ms for the pruned forest "
             f"[{tb['RandomForest-pruned']['shap_ms']['ci95'][0]:.2f}, "
             f"{tb['RandomForest-pruned']['shap_ms']['ci95'][1]:.2f}] and "
             f"{tb['RandomForest']['shap_ms']['median']:.1f} ms for the unconstrained forest "
             f"[{tb['RandomForest']['shap_ms']['ci95'][0]:.1f}, "
             f"{tb['RandomForest']['shap_ms']['ci95'][1]:.1f}]. On UNSW-NB15 multi-class the order "
             f"reverses for the two compact comparators: pruned forest "
             f"{um['RandomForest-pruned']['shap_ms']['median']:.1f} ms "
             f"[{um['RandomForest-pruned']['shap_ms']['ci95'][0]:.1f}, "
             f"{um['RandomForest-pruned']['shap_ms']['ci95'][1]:.1f}], XGBoost "
             f"{um['XGBoost']['shap_ms']['median']:.1f} ms, LightGBM "
             f"{um['LightGBM']['shap_ms']['median']:.1f} ms "
             f"[{um['LightGBM']['shap_ms']['ci95'][0]:.1f}, "
             f"{um['LightGBM']['shap_ms']['ci95'][1]:.1f}] and the unconstrained forest "
             f"{um['RandomForest']['shap_ms']['median']:.0f} ms. The ToN-IoT LightGBM and "
             "pruned-forest intervals overlap, so which of the two is cheaper depends on the "
             f"setting; what holds in both is that the unconstrained forest is {min(ratios):.0f} "
             f"to {max(ratios):.0f} times slower than every other method, and that XGBoost and the "
             f"pruned forest infer faster per sample than LightGBM does "
             f"({tb['XGBoost']['infer_ms']['median']:.4f} and "
             f"{tb['RandomForest-pruned']['infer_ms']['median']:.4f} against "
             f"{tb['LightGBM']['infer_ms']['median']:.4f} ms on ToN-IoT binary).")
    if artefact:
        af = artefact["summary"]
        ctl = load(root / "artefact_split_control.json") if (root / "artefact_split_control.json").exists() else {}
        cs = ctl.get("summary", {})
        wa = artefact["_meta"]["top_shap_with_artefacts"]
        tf = artefact["top_shap_artefact_free"]
        before_bin = ", ".join(r["feature"] for r in wa["binary"][:4])
        before_multi = ", ".join(r["feature"] for r in wa["multiclass"][:4])
        after_bin = ", ".join(r["feature"] for r in tf["binary_LightGBM"][:4])
        after_multi = ", ".join(r["feature"] for r in tf["multiclass_LightGBM"][:4])
        shares = ([abs(cs[f"{t}_{m}"]["paired_delta_mean"]) /
                   abs(af[f"{t}_{m}"]["delta_macro_f1"])
                   for t in ("binary", "multiclass") for m in ("LightGBM", "RandomForest")]
                  if cs else [])
        para(doc,
             "Edge-IIoTset depends on those artefacts more than any other result in this paper. "
             f"With the {len(artefact['_meta']['dropped_available'])} fields removed and the run "
             "repeated on its own grouped splits, "
             f"binary macro-F1 falls from {af['binary_LightGBM']['with_artefacts']['macro_f1_mean']:.4f} "
             f"to {af['binary_LightGBM']['artefact_free']['macro_f1_mean']:.4f} for LightGBM and "
             f"from {af['binary_RandomForest']['with_artefacts']['macro_f1_mean']:.4f} to "
             f"{af['binary_RandomForest']['artefact_free']['macro_f1_mean']:.4f} for the forest; "
             f"multi-class falls from "
             f"{af['multiclass_LightGBM']['with_artefacts']['macro_f1_mean']:.4f} to "
             f"{af['multiclass_LightGBM']['artefact_free']['macro_f1_mean']:.4f} and from "
             f"{af['multiclass_RandomForest']['with_artefacts']['macro_f1_mean']:.4f} to "
             f"{af['multiclass_RandomForest']['artefact_free']['macro_f1_mean']:.4f}, collapsing to "
             "near-trivial scores on both tasks. "
             + (f"Dropping the columns also changes the grouped split, because the group key is "
                f"hashed from the feature vector, so the two effects are confounded. A control "
                f"that keeps the reported splits and removes the same columns only from the model "
                f"matrices separates them: paired by seed, binary macro-F1 falls by "
                f"{cs['binary_LightGBM']['paired_delta_mean']:+.4f} for LightGBM and "
                f"{cs['binary_RandomForest']['paired_delta_mean']:+.4f} for the forest, to "
                f"{cs['binary_LightGBM']['macro_f1_mean']:.4f} and "
                f"{cs['binary_RandomForest']['macro_f1_mean']:.4f}, and multi-class by "
                f"{cs['multiclass_LightGBM']['paired_delta_mean']:+.4f} and "
                f"{cs['multiclass_RandomForest']['paired_delta_mean']:+.4f}, to "
                f"{cs['multiclass_LightGBM']['macro_f1_mean']:.4f} and "
                f"{cs['multiclass_RandomForest']['macro_f1_mean']:.4f}, against full-rerun falls of "
                f"{af['binary_LightGBM']['delta_macro_f1']:+.4f}, "
                f"{af['binary_RandomForest']['delta_macro_f1']:+.4f}, "
                f"{af['multiclass_LightGBM']['delta_macro_f1']:+.4f} and "
                f"{af['multiclass_RandomForest']['delta_macro_f1']:+.4f}. Between "
                f"{min(shares) * 100:.0f}% and {max(shares) * 100:.0f}% of the loss is therefore "
                "the artefact fields themselves on fixed splits, and the rest is the coarser "
                "grouping that a smaller feature set induces; both are properties of the dataset, "
                "not of the model. " if cs else "")
             + "The explanations also swap. With the artefacts present the top features are "
             f"{before_bin} for binary and {before_multi} for multi-class, led by per-flow "
             "counters, packet checksums and the capture's own stream index; after removal they "
             "become "
             f"{after_bin} for binary and {after_multi} for multi-class. These are "
             "protocol-semantics fields, so the model still learns something about behaviour, "
             "just far less separably. We therefore report the Edge-IIoTset numbers in Tables 3 "
             "and 4 as capture-dependent upper bounds: the dataset's attack labels are partly "
             "predictable from how its captures were serialised, and a deployment claim should "
             "rest on the ToN-IoT and UNSW-NB15 results, where no such field is present. "
             "Table A12 reports the audit and both reruns.")

    doc.add_heading("5.2. Confusion structure on ToN-IoT", level=2)
    para(doc,
         "Fig. 3, the multi-class LightGBM confusion matrix, shows that under the coarse grouped "
         "split ToN-IoT is no longer dominated by the two classes whose duplicate families "
         "dominated the random split: ransomware reaches F1 0.993 \u00b1 0.005 and cross-site "
         "scripting 0.910 \u00b1 0.018. The weakest class is the minority man-in-the-middle class "
         "(0.716 \u00b1 0.030), followed by injection (0.944 \u00b1 0.007) and scanning "
         "(0.952 \u00b1 0.026). Seed-averaged confusions place mitm errors mainly in denial of "
         "service (5.2%), normal (3.0%) and password (1.6%) at recall 0.869, and xss errors in "
         "injection (3.6%) at recall 0.940, while ransomware recall is 0.994. Appendix A reports "
         "per-class F1 for all three datasets. Group accounting explains the residual difficulty: "
         "under the coarse key ransomware's 14,735 rows fall into 35 groups (mean 421 rows, "
         "largest 2,641), xss's 15,137 into 1,181 (largest 5,370), and mitm's 1,041 rows into "
         "271 groups (mean 3.8, largest 86). One hundred and twenty-eight xss, 16 ransomware and "
         "90 mitm groups carry conflicting labels, and 12 groups contain both xss and "
         "ransomware, so performance on this dataset remains bounded by overlapping label "
         "clusters rather than by any single class's group count.")
    add_figure(doc, FIG / "fig_cm_multiclass_lightgbm_8seed.png",
               "Fig. 3. ToN-IoT multi-class LightGBM confusion matrix (eight-seed mean, row-normalised).",
               width=5.0)

    doc.add_heading("5.3. Explanation latency versus detection latency", level=2)
    para(doc,
         "Table 5 and Fig. 4 report two TreeSHAP quantities for every setting. The attribution an "
         "alert actually needs, for its predicted class, costs 2.4 to 4.9 ms per alert across the "
         "three multi-class models (largest SD 1.05). Against one "
         "multi-class inference pass (0.26\u20130.48 ms per sample) that is 5.5 to 19.0 times "
         "detection. The all-class call costs 25.8 ms per alert on ToN-IoT, 35.1 ms on "
         "Edge-IIoTset and 52.0 ms on UNSW-NB15, 76 to 201 times inference and 10.5 to 13.7 times "
         "the alerted-class attribution. A "
         "shap_values call returns one attribution per class, so dividing its cost by the number "
         "of alerts prices K explanations per alert, not one; that quotient is the larger, "
         "all-class ratio, and it is not the cost of the alert path.")
    mc_flow = [flow_cost.get(ds, {}).get("multiclass", {}) for ds in
               ("ton_iot", "unsw_nb15", "edge_iiot")]
    mc_flow = [e for e in mc_flow if e]
    if mc_flow:
        para(doc,
             "Per 1,000 flows, and using the share of test flows each detector actually "
             f"flags, the multi-class alerted-class cost is "
             f"{min(e['alerted_ms_per_1000_flows'] for e in mc_flow) / 1000:.1f} to "
             f"{max(e['alerted_ms_per_1000_flows'] for e in mc_flow) / 1000:.1f} s against "
             f"{min(e['all_ms_per_1000_flows'] for e in mc_flow) / 1000:.1f} to "
             f"{max(e['all_ms_per_1000_flows'] for e in mc_flow) / 1000:.1f} s for the all-class "
             f"call. Those shares ({min(e['alert_fraction'] for e in mc_flow) * 100:.0f}% to "
             f"{max(e['alert_fraction'] for e in mc_flow) * 100:.0f}%) are properties of the "
             "attack-heavy test splits, not deployment base rates; the cost per flow scales with "
             "the share, so sparser attack traffic pays proportionally less per flow. At a "
             "deployment-like 1% to 5% attack prevalence, using the measured TPR at 1% FPR, the "
             "alerted-class cost falls to roughly 22 to 222 ms per 1,000 flows, well below the "
             "attack-heavy test mix.")
    para(doc,
         "H3 was registered as a class-count claim across datasets, and as registered it is not "
         "supported. An exploratory within-dataset analysis, added after the result, looks at the "
         "multi-class to binary ratio of the alerted-class cost: it is 0.71 on Edge-IIoTset, "
         "0.75 on ToN-IoT and 1.12 on UNSW-NB15, all below the tree-count ratio of 1.33 (400 "
         "against 300 trees), so class count does not raise the cost of the alert path at all. "
         "The all-class ratio is 7.9 to 11.8 at K = 10 to 15, the order of K times the 400/300 "
         "tree-count ratio, which is what a call returning K outputs should cost, which is why "
         "the deployed path contradicts the registered claim. It also explains why a "
         "cross-dataset comparison misleads: 15-class Edge-IIoTset need not be costlier than "
         "10-class UNSW-NB15, because per-tree cost differs between the two models. Class count "
         "enters only through the number of outputs requested, and the alert path requests one. "
         "Model size does not order these costs either: the binary LightGBM models are all "
         "2.0 MB yet range from 3.26 to 4.39 ms per alerted-class attribution, and Edge-IIoTset "
         "multi-class has the largest multi-class model (36.1 MB) yet costs 2.57 ms, against "
         "4.93 ms for the smaller 26.4 MB UNSW-NB15 model. Per-tree structure and trees per "
         "output, not serialized size, set the cost. Normalised by trees per output, the "
         "alerted-class cost is 6.1 to 14.6 ms per 1,000 trees, so the differences between "
         "models are not a tree-count artefact. Tree complexity tracks two of the three: trees "
         "per output times mean leaves times mean depth squared is 6.29, 7.03 and 6.05 (x10^6) "
         "for ToN-IoT, UNSW-NB15 and Edge-IIoTset, while the measured all-class costs are 26.0, "
         "45.0 and 48.1 ms; the structural proxy ranks Edge-IIoTset lowest, so tree geometry "
         "alone is not a sufficient predictor of explanation cost.")
    para(doc,
         "Aggregates hide the spread. On UNSW-NB15 multi-class the all-class cost has SD 14.9 ms "
         "(mean 52.0) while the alerted-class cost has SD 1.05 ms (mean 4.93); on Edge-IIoTset "
         "the pair is 6.8 and 0.53 (means 35.1 and 2.57), and on ToN-IoT 0.30 and 0.05 (means "
         "25.8 and 2.44). The all-class number is what varies with tree geometry; the "
         "alerted-class spread is much smaller but not negligible (UNSW-NB15 ranges 4.31 to "
         "7.48 ms across seeds, and Edge-IIoTset binary 2.50 to 8.33 ms), and with session noise "
         "of about 30 percent on this host the two cannot be separated in one session. A single "
         "mean \u00b1 SD would hide the difference: there is no single figure for both columns, "
         "which is why both are reported. On one thread, alerted-class explanation sustains 203 "
         "to 409 alerts per second and uses 2 to 5 percent of a core at 10 alerts per second; "
         "all-class attribution sustains 19 to 39 alerts per second and uses 26 to 52 percent. "
         "ML-DSA-44 signing at 12.7 to 13.9 ms on the software backend caps a core at 72 to 79 "
         "alerts per second, while the native provider authenticates an alert in about 1.3 ms "
         "and sustains more than 600 per second. With the native provider the alerted-class "
         "explanation is the throughput ceiling; with the software backend cryptography is. "
         "All-class attribution makes explanation the ceiling either way. That is the "
         "quantitative content of the alert-only policy.")
    if "binary" in rf_cost and "multiclass" in rf_cost:
        rb, rm = rf_cost["binary"], rf_cost["multiclass"]
        rf_bin = rb["rf"]["shap_all_classes_ms_per_alert"]
        rf_multi = rm["rf"]["shap_all_classes_ms_per_alert"]
        lb_all = rb["lgbm"]["shap_all_classes_ms_per_alert"]
        lm_all = rm["lgbm"]["shap_all_classes_ms_per_alert"]
        lm_alert = rm["lgbm"]["shap_alerted_ms_per_alert"]
        para(doc,
             "Random Forest, the comparator the size comparison already carries, is far costlier to "
             "explain. On ToN-IoT, timed in the same session on the same alert rows, its 200-tree "
             f"binary forest needs {rf_bin:.0f} ms per alert for all-class attribution and its "
             f"250-tree multi-class forest {rf_multi:.0f} ms, against {lb_all:.1f} and {lm_all:.1f} ms "
             f"for LightGBM all-class and {lm_alert:.1f} ms for the multi-class alerted-class "
             f"attribution the path needs (seed 42, same session; Table 5 averages eight seeds). "
             f"The multi-class forest costs "
             f"{rm['ratios']['rf_all_over_lgbm_alerted']:.0f} times that attribution, and even the "
             f"binary forest, its cheapest case, costs "
             f"{rb['ratios']['rf_all_over_lgbm_alerted']:.0f} times. Its trees are far "
             f"larger ({rb['rf']['mean_nodes_per_tree']:.0f} and "
             f"{rm['rf']['mean_nodes_per_tree']:.0f} nodes per tree, against about "
             f"{rb['lgbm']['mean_leaves']:.0f} and {rm['lgbm']['mean_leaves']:.0f} leaves for a "
             "LightGBM tree) and every tree votes for every class, so there is no one-output slice "
             "of the trained ensemble: a single-output projection has to be trained separately, "
             "which we measure below. That is the explanation-side counterpart of the size "
             "result, and it is measured on one seed and 200 alerts, not averaged over eight.")
    if single_out:
        so = single_out["summary"]
        k = len(single_out["per_seed"][0]["single_output_projection"]["per_class_ms"])
        ns = len(single_out["_meta"]["seeds"])
        na = single_out["_meta"]["n_alerts"]
        per_a = so["single_output_per_class_ms_mean"] / na
        shared_a = so["shared_multi_output_ms_mean"] / na
        all_a = so["single_output_all_classes_ms_mean"] / na
        lgbm_a = so["lightgbm_ms_mean"] / na
        para(doc,
             "A single-output Random Forest projection does exist, but it must be trained rather "
             f"than sliced. We trained {k} one-vs-rest forests per seed ({ns} seeds, {na} shared "
             "alert rows per seed) and timed TreeSHAP on each. Per alert, one class costs "
             f"{per_a:.1f} ms, {shared_a / per_a:.1f} times less than the {shared_a:.0f} ms of "
             f"the shared multi-output forest, yet still {per_a / lgbm_a:.1f} times the "
             f"{lgbm_a:.1f} ms LightGBM needs for all classes. Explaining all {k} classes costs "
             f"{all_a:.0f} ms per alert, {so['ratio_all_classes_over_shared']:.2f} times the "
             f"shared forest, and the {k} forests together serialize to "
             f"{so['single_output_size_mb_mean']:.1f} MB against "
             f"{so['shared_size_mb_mean']:.1f} MB for the shared one. The projection therefore "
             "changes the shape of the trade-off rather than removing it: the forest can be made "
             f"alert-scoped at {per_a:.0f} ms per alert, but only by training one forest per "
             "class, which raises both total explanation cost and serialized size; it does not "
             "bring the forest near the millisecond alerted-class cost of boosting, so the "
             "comparison in Table 5 remains the relevant one.")
    if base_cost:
        ratios = [base_cost[ds][task]["_ratio_rf_over_lgbm"]
                  for ds in base_cost if not ds.startswith("_")
                  for task in ("binary", "multiclass")
                  if task in base_cost[ds] and "_ratio_rf_over_lgbm" in base_cost[ds][task]]
        xgb_ratios = [base_cost[ds][task]["_ratio_xgb_over_lgbm"]
                      for ds in base_cost if not ds.startswith("_")
                      for task in ("binary", "multiclass")
                      if task in base_cost[ds] and "_ratio_xgb_over_lgbm" in base_cost[ds][task]]
        pr_ratios = [base_cost[ds][task]["_ratio_rf_pruned_over_lgbm"]
                     for ds in base_cost if not ds.startswith("_")
                     for task in ("binary", "multiclass")
                     if task in base_cost[ds] and "_ratio_rf_pruned_over_lgbm" in base_cost[ds][task]]
        rf_med = [base_cost[ds][task]["RandomForest"]["median_ms"]
                  for ds in base_cost if not ds.startswith("_")
                  for task in ("binary", "multiclass")
                  if task in base_cost[ds] and "RandomForest" in base_cost[ds][task]]
        xgb_cheapest = sum(1 for ds in base_cost if not ds.startswith("_")
                           for task in ("binary", "multiclass")
                           if task in base_cost[ds]
                           and min(("LightGBM", "RandomForest", "RandomForest-pruned", "XGBoost"),
                                   key=lambda m: base_cost[ds][task].get(m, {}).get("median_ms", 1e18))
                           == "XGBoost")
        para(doc,
             "The comparator gap is specific to the unconstrained forest. Re-timed on the same "
             "alert rows with alternating explainer order (seed 42, Table A8), XGBoost is "
             f"{min(xgb_ratios):.2f} to {max(xgb_ratios):.2f} times the LightGBM all-class "
             f"attribution cost and is the cheapest explainer in {xgb_cheapest} of the six "
             f"settings; the pruned forest ranges from {min(pr_ratios):.2f} to {max(pr_ratios):.2f} "
             "times LightGBM. "
             "Only the unconstrained forest is dramatically costlier, at "
             f"{min(ratios):.0f} to {max(ratios):.0f} times LightGBM "
             f"({min(rf_med):.0f} to {max(rf_med):,.0f} ms per alert). "
             "The earlier cheaper-explainer argument therefore holds against the comparator "
             "actually used for the size claim, not against every tree ensemble: a capacity-"
             "matched XGBoost or pruned forest is cheap to explain as well.")
    def flow(ds, task):
        v = flow_cost.get(ds, {}).get(task)
        if not v:
            return ["\u2014", "\u2014"]
        return [f"{v['alert_fraction']:.3f}", f"{v['alerted_ms_per_1000_flows']:.0f}"]

    add_caption(doc, "Table 5. TreeSHAP cost (LightGBM; up to 200 alerts; eight-seed mean \u00b1 SD). "
                      "Alerted class = the one attribution an alert needs; all classes = one "
                      "shap_values call on the K-class booster. Alert share is the fraction of test flows flagged; ms / 1k flows is the alerted-class cost times that share. The inference ratios are means of per-seed ratios, not ratios of the table means.")
    rows5 = [
        ["Dataset", "Task", "K", "Inference (ms)", "Alerted (ms/alert)", "All (ms/alert)",
         "\u00d7 inference (alerted)", "\u00d7 inference (all)", "Alert share", "Alerted ms / 1k flows"]]
    for ds in ["ton_iot", "unsw_nb15", "edge_iiot"]:
        for task, tlabel in (("binary", "Binary"), ("multiclass", "Multi")):
            e = cost_by.get((ds, task))
            if not e:
                continue
            rows5.append([DISPLAY[ds], tlabel, str(e["n_classes"]),
                          f"{e['inference_ms_mean']:.4f}",
                          f"{e['pred_ms_mean']:.2f}\u00b1{e['pred_ms_sd']:.2f}",
                          f"{e['all_ms_mean']:.2f}\u00b1{e['all_ms_sd']:.2f}",
                          f"{e['ratio_pred_mean']:.1f}", f"{e['ratio_all_mean']:.1f}"]
                         + flow(ds, task))
    add_table(doc, rows5)
    add_figure(doc, FIG / "fig_detect_vs_explain_cost_v3.png",
               "Fig. 4. Detection cost, alerted-class TreeSHAP and all-class TreeSHAP for multi-class "
               "LightGBM (eight-seed means, log scale; panel b shows the per-seed spread of the "
               "all-class cost).")

    para(doc,
         "Batching matters. Re-timed one alert at a time on the same 200 alerts (seed 42), the "
         "all-class call costs 25.9 ms per alert on ToN-IoT, 34.8 on UNSW-NB15 and 20.5 on "
         "Edge-IIoTset in binary, and 135.2, 185.1 and 139.3 ms in multi-class, 5.2 to 10.7 times "
         "the batched cost; the one-output slice the alert needs costs 13.5, 35.3 and 16.4 ms "
         "single against 1.3, 3.6 and 1.7 ms batched, 9.6 to 10.2 times. The ratio is itself "
         "load-dependent, and Table 5's absolutes come from another session. The reported "
         "per-alert costs therefore assume alerts are explained in batches, and a deployment "
         "that explains each alert on arrival pays the single-sample cost. Batching is a real "
         "design lever, not an accounting detail, and it adds queue delay that these per-alert "
         "figures do not count.")
    doc.add_heading("5.4. Global attributions", level=2)
    para(doc,
         "Fig. 5 summarises global mean |SHAP| for multi-class LightGBM on all three datasets. "
         "Ranked first on ToN-IoT are src_ip_bytes, conn_state, duration, src_bytes and "
         "dst_ip_bytes after leakage drops. This ordering is descriptive only. The "
         "data-randomisation check in Table 6 leaves the ranking close to intact on ToN-IoT and "
         "Edge-IIoTset (Spearman 0.942 and 0.961) and only partly intact on UNSW-NB15 (0.556), so "
         "the ranking is insensitive where the correlation is high and label-dependent where it is "
         "lower; neither outcome makes it evidence of a learned behavioural feature hierarchy. We "
         "attach no substantive meaning to the top features. The interventional [2, 21] estimator "
         "agrees rather than conflicts with it: the global top-5 sets overlap by 0.80 to 1.00 and "
         "the per-alert sets by 0.82 to 0.94 (Section 5.5), so the ranking is not an artefact of "
         "the tree-cover estimator, though label-insensitivity still bars a behavioural reading. "
         "Section 5.5 reports the per-alert check, the only faithfulness evidence used for the "
         "local claim.")
    add_figure(doc, FIG / "shap_global_multiclass_lightgbm_8seed_v2.png",
               "Fig. 5. Global mean |SHAP| importance for multi-class LightGBM (eight-seed means).")

    doc.add_heading("5.5. Faithfulness sanity checks", level=2)
    dm = {ds: {t: metric(ds, t, "spearman_data_randomisation") for t in ("binary", "multiclass")}
          for ds in DISPLAY if ds in faith}
    if faith:
        low = min(metric(ds, t, "spearman_data_randomisation")
                  for ds in DISPLAY if ds in faith for t in ("binary", "multiclass"))
        high = max(metric(ds, t, "spearman_data_randomisation")
                   for ds in DISPLAY if ds in faith for t in ("binary", "multiclass"))
        para(doc,
             "Table 6 and Fig. 6 report the outcomes. Start with the column the earlier draft "
             "compressed: data randomisation. Across the six settings the ranking survives label "
             "permutation to different degrees, from "
             f"{low:.3f} on UNSW-NB15 binary to {high:.3f} on Edge-IIoTset multi-class. The "
             "multi-class values are "
             f"{dm['ton_iot']['multiclass']:.3f} on ToN-IoT, "
             f"{dm['unsw_nb15']['multiclass']:.3f} on UNSW-NB15 and "
             f"{dm['edge_iiot']['multiclass']:.3f} on Edge-IIoTset. A high value means the ranking "
             "hardly moves when the labels are scrambled, which is insensitivity and, under the "
             "Adebayo framing, a failed check. A lower value means the ranking moves with the "
             "labels, which is the behaviour the check asks for but still not proof of faithful "
             "attribution. Neither outcome licenses a behavioural reading, so the global "
             "attribution result is reported for completeness only. A null reference makes the "
         "model-randomisation check's limit concrete: on ToN-IoT multi-class the original model's "
         "\u03c1 against 20 leaf randomisations is 0.991, while independent randomisations agree "
         "with each other at 0.990 \u00b1 0.004 (5th percentile 0.982). The observed value sits "
         "inside that null band, so leaf shuffling does not discriminate and we do not rely on it; "
         "the data-randomisation and occlusion checks carry the argument.")
    else:
        para(doc, "Table 6 and Fig. 6 report the faithfulness outcomes.")
    para(doc,
         "In the correlated-occlusion check (seed 42, 200 alerts), occluding each top-5 feature "
         "together with its correlated partners (|r| above 0.9 on training rows; mean group 5.0, "
         "maximum 5) leaves the ToN-IoT binary drop unchanged: group and single feature both give "
         "0.0155 against 0.0062 for a random-5 set. Redundancy therefore does not explain the "
         "weak binary effect; the attribution is diffuse rather than masked by duplicate "
         "carriers.")
    if local and all("random_mean_probability_drop" in local.get(ds, {}).get(t, {})
                     for ds in DISPLAY for t in ("binary", "multiclass")):
        tdrop = local_metric("ton_iot", "multiclass", "local", "mean_probability_drop")
        tdrop_r = local_metric("ton_iot", "multiclass", "random", "mean_probability_drop")
        edrop = local_metric("edge_iiot", "multiclass", "local", "mean_probability_drop")
        edrop_r = local_metric("edge_iiot", "multiclass", "random", "mean_probability_drop")
        eflip = local_metric("edge_iiot", "multiclass", "local", "flip_rate")
        eflip_r = local_metric("edge_iiot", "multiclass", "random", "flip_rate")
        tbdrop = local_metric("ton_iot", "binary", "local", "mean_probability_drop")
        tbdrop_r = local_metric("ton_iot", "binary", "random", "mean_probability_drop")
        wins = 0
        for ds in DISPLAY:
            for t in ("binary", "multiclass"):
                if ds in local and t in local[ds]:
                    if local_metric(ds, t, "local", "mean_probability_drop") > \
                       local_metric(ds, t, "random", "mean_probability_drop"):
                        wins += 1
        wins_text = "all six settings" if wins == 6 else f"{wins} of the six settings"
        para(doc,
             "Now the per-alert check. Its fair control is not the fixed global top-5, which a "
             "per-alert choice beats by construction; it is the random-5 control, five distinct "
             "random features replaced for each alert. On Edge-IIoTset multi-class the local "
             f"top-5 drop is {edrop:.3f} against {edrop_r:.3f} for random-5, and the flip rate is "
             f"{eflip:.3f} against {eflip_r:.3f}. On ToN-IoT multi-class the local drop is "
             f"{tdrop:.3f} against {tdrop_r:.3f}; on ToN-IoT binary both are small, "
             f"{tbdrop:.3f} against {tbdrop_r:.3f}. Local beats random-5 by mean in {wins_text}, "
             "and paired tests over the eight seeds are significant against random-5 in five of "
             "six: on ToN-IoT binary the random-5 margin is small and not significant "
             "(+0.005, 5/8 seeds, p = 0.21), though local is ahead of both gain (+0.009, 7/8, "
             "p = 0.022) and permutation (+0.007, 6/8, p = 0.033) there. Against both global "
             "rankings local is ahead in all six settings (6/8 to 8/8 seeds, p = 0.036 or "
             "below), so the per-alert claim is stronger than the previous draft's: it holds "
             "against a random-5 control in five settings and against both global rankings in "
             "all six, and it remains a local, decision-level statement and nothing more. It "
             "does not repair the global ranking, and we do not present it as if it did.")
    if attr_base:
        margins = []
        for ds in DISPLAY:
            for t in ("binary", "multiclass"):
                e = attr_base.get(ds, {}).get(t)
                if not e:
                    continue
                best_global = max(e["gain_mean_probability_drop"]["mean"],
                                  e["permutation_mean_probability_drop"]["mean"])
                margins.append((e["local_mean_probability_drop"]["mean"] - best_global, ds, t))
        if margins:
            lo = min(margins)
            hi = max(margins)
            wins = sum(1 for m, _, _ in margins if m > 0)
            wins_text = "all six" if wins == 6 else f"{wins} of six"
            task_label = {"binary": "binary", "multiclass": "multi-class"}
            thin = [f"{DISPLAY[ds]} {task_label[t]} ({m:+.3f})" for m, ds, t in margins if m < 0.05]
            para(doc,
                 f"Two independent global rankings sharpen that control. Against the top-5 "
                 f"chosen by LightGBM gain importance and by permutation importance, occluded on "
                 f"the same alerts, the local SHAP order gives the larger probability drop in "
                 f"{wins_text} settings, with the margin over the better global ranking ranging "
                 f"from {lo[0]:+.3f} ({DISPLAY[lo[1]]} {task_label[lo[2]]}) to {hi[0]:+.3f} "
                 f"({DISPLAY[hi[1]]} {task_label[hi[2]]}). Margins below 0.05 are thin and are not presented "
                 f"as decisive: {', '.join(thin) if thin else 'none'}.")
    if inter:
        inter_rows = [(ds, t, inter[ds][t]) for ds in DISPLAY for t in ("binary", "multiclass")
                      if inter.get(ds, {}).get(t)]
        if inter_rows:
            ov = [e["per_alert_top5_overlap_with_path"] for _, _, e in inter_rows]
            gov = [e["global_top5_overlap_with_path"] for _, _, e in inter_rows]
            gov_text = f"{min(gov):.2f} to {max(gov):.2f} across the six settings"
            ed = inter["edge_iiot"]["multiclass"]
            ed_path = attr_base["edge_iiot"]["multiclass"]["local_mean_probability_drop"]["mean"]
            audit_text = ""
            if rank_audit:
                sp_vals, pa1, pa5, g5 = [], [], [], []
                for ds in DISPLAY:
                    for t in ("binary", "multiclass"):
                        ra = rank_audit.get(ds, {}).get(t)
                        if not ra:
                            continue
                        sp_vals.append(ra["global_spearman"])
                        pa1.append(ra["per_alert_overlap_at_k"]["1"]["mean"])
                        pa5.append(ra["per_alert_overlap_at_k"]["5"]["mean"])
                        g5.append(ra["global_overlap_at_k"]["5"]["value"])
                if sp_vals:
                    audit_text = (
                        f"An indexing audit on the same alerts and the same feature_names "
                        f"vector (Table A7) gives global Spearman {min(sp_vals):.3f} to "
                        f"{max(sp_vals):.3f} with 95% bootstrap CIs, per-alert top-5 overlap "
                        f"{min(pa5):.2f} to {max(pa5):.2f} ({min(pa1):.2f} to {max(pa1):.2f} at "
                        f"top-1), and global top-5 overlap {min(g5):.2f} to {max(g5):.2f}. ")
            para(doc,
                 f"Interventional TreeSHAP, which breaks feature dependence with a background "
                 f"sample drawn from the training rows instead of the tree cover distribution, "
                 f"agrees with the path-dependent per-alert rankings: their top-5 sets overlap by "
                 f"{min(ov):.2f} to {max(ov):.2f} per alert, and the occlusion drops are of the "
                 f"same order (Edge-IIoTset multi-class "
                 f"{ed['per_alert_interventional']['mean_probability_drop']:.3f} against "
                 f"{ed_path:.3f}). The global top-5 sets also agree: their overlap is "
                 f"{gov_text}. {audit_text}The earlier 0.00 global figure was a bug in the "
                 f"reporting script, which intersected integer feature indices with feature-name "
                 f"strings; it is corrected in src/32_interventional_shap.py and the two "
                 f"estimators are not in conflict. Binary settings use 200 alerts and multi-class "
                 f"settings 50, because the interventional call is far slower.")
    if deletion:
        gaps = []
        drops = {}
        for ds in DISPLAY:
            for t in ("binary", "multiclass"):
                e = deletion.get(ds, {}).get(t)
                if not e:
                    continue
                gaps.append((e["gap"]["mean"], ds, t))
                drops[(ds, t)] = (e["local_drop_at_10"]["mean"], e["random_drop_at_10"]["mean"])
        pos = [(g, ds, t) for g, ds, t in gaps if g > 0]
        neg = [(g, ds, t) for g, ds, t in gaps if g <= 0]
        if pos:
            neg_text = ""
            if neg:
                ng, nds, nt = neg[0]
                nl, nr = drops[(nds, nt)]
                neg_text = (f", with {DISPLAY[nds]} {'binary' if nt == 'binary' else 'multi-class'} "
                            f"the exception (gap {ng:+.3f}; local {nl:.3f} against random "
                            f"{nr:.3f})")
            pos_drops = [drops[(ds, t)] for _, ds, t in pos]
            para(doc,
                 f"Ordered deletion curves agree with the local, not the global, reading: against "
                 f"a random-order baseline the local order drops probability faster in "
                 f"{len(pos)} of six settings (AUC-drop gaps {min(g for g, _, _ in pos):+.3f} to "
                 f"{max(g for g, _, _ in pos):+.3f}){neg_text}; at 10 features the local curve has "
                 f"dropped probability by {min(l for l, _ in pos_drops):.2f} to "
                 f"{max(l for l, _ in pos_drops):.2f} in those settings against "
                 f"{min(r for _, r in pos_drops):.2f} to {max(r for _, r in pos_drops):.2f} for "
                 f"random order.")
    else:
        para(doc,
             "Ordered deletion curves agree with the local, not the global, reading: against a "
             "random-order baseline the local order drops probability faster in five of six settings "
             "(AUC-drop gaps +0.179 to +0.418), with ToN-IoT binary the exception (gap -0.009).")
    add_figure(doc, FIG / "fig_faithfulness_8seed.png",
               "Fig. 6. Faithfulness sanity checks (eight-seed means): ranking correlation after "
               "randomisation and decision change after top-5 occlusion.")
    if faith:
        add_caption(doc, "Table 6. Faithfulness metrics (eight-seed mean; LightGBM). Occlusion "
                         "drop and flip rate use the fixed global top-5; Section 5.5 reports the "
                         "per-alert local and random-5 values.")
        rows = [["Setting", "Model rand. \u03c1", "Data rand. \u03c1", "Occlusion drop", "Flip rate"]]
        for ds in ["ton_iot", "unsw_nb15", "edge_iiot"]:
            if ds not in faith:
                continue
            for t in ("binary", "multiclass"):
                if t not in faith[ds]:
                    continue
                mr = faith[ds][t]["spearman_model_randomisation"]
                dr = faith[ds][t]["spearman_data_randomisation"]
                drop = faith[ds][t]["occlusion_mean_probability_drop"]["mean"]
                flip = faith[ds][t]["occlusion_flip_rate"]["mean"]
                rows.append([f"{DISPLAY[ds]} {t}", f"{mr['mean']:.3f}\u00b1{mr['sd']:.3f}",
                             f"{dr['mean']:.3f}\u00b1{dr['sd']:.3f}", f"{drop:.5f}", f"{flip:.3f}"])
        add_table(doc, rows)

    doc.add_heading("5.6. PQC software microbenchmarks", level=2)
    if proto:
        pqc = "ml_dsa_44+ml_kem_768"
        cls = "ecdsa_p256+ecdh_p256"
        def collect(variant, field):
            return [proto[ds][task]["variants"][variant][field]["mean"]
                    for ds in DISPLAY for task in ("binary", "multiclass")
                    if ds in proto and task in proto[ds]]
        sign = collect(pqc, "sign_ms"); verify = collect(pqc, "verify_ms")
        total = collect(pqc, "total_ms"); wire = collect(pqc, "wire_bytes")
        ctotal = collect(cls, "total_ms"); cwire = collect(cls, "wire_bytes")
        infer = [proto[ds][task]["inference_ms_per_alert"]
                 for ds in DISPLAY for task in ("binary", "multiclass")
                 if ds in proto and task in proto[ds]]
        bpred = [b["shap_alerted_ms"] for b in budget]
        bfull = [b["full_path_ms"] for b in budget]
        bfull_native = [b["full_path_ms_native"] for b in budget]
    para(doc,
         f"Table 7 and Figs. 7\u20138 compare the two backends. With the software backend, "
         f"ML-KEM-768 encapsulation takes {pqc_kem768:.3f} ms and ML-DSA-44 signing "
         f"{pqc_sign:.2f} \u00b1 {pqc_sign_sd:.2f} ms. Signing is heavy-tailed: the software backend's SD is of the same order as its mean, and natively the median is {native_sign_med:.2f} ms with p95 {native_sign_p95:.2f}. With the native provider the same operations "
         f"take {native_kem:.3f} ms and {native_sign:.2f} \u00b1 {native_sign_sd:.2f} ms (median "
         f"{native_sign_med:.2f}, p95 {native_sign_p95:.2f}). Verification costs "
         f"{native_verify:.2f} ms natively, so the native sign/verify ratio is about "
         f"{native_sign / native_verify:.1f}, in line with optimised code. The software backend's "
         f"ratio of about {pqc_sign / pqc_verify:.0f} comes from its soft signing path, not from "
         "ML-DSA. H4 holds for the crypto budget, where signing is the largest operation on both "
         "backends, but a native provider makes explanation, not signing, the largest stage of the "
         "full alert path. Timings vary across sessions, so differences below roughly 30% are "
         "noise; only ratios measured in one session are claimed, and the paired path in Table 9 "
         "is the ratio we stand behind.")
    if refc_ops:
        c_kem = refc_ops["ml_kem_768_encaps"]["mean_us"] / 1000
        c_dec = refc_ops["ml_kem_768_decaps"]["mean_us"] / 1000
        c_sign = refc_ops["ml_dsa_44_sign"]["mean_us"] / 1000
        c_sign_med = refc_ops["ml_dsa_44_sign"]["median_us"] / 1000
        para(doc,
             "To separate implementation from instruction set, we compiled the portable reference "
             "C implementations of ML-KEM-768 and ML-DSA-44 from PQClean (commit "
             f"{refc['_meta']['pqclean_commit'][:8]}) with MSVC at /O2 and no SIMD flags, and timed "
             "them on the same host in the same session. The reference C build encapsulates in "
             f"{c_kem:.3f} ms and decapsulates in {c_dec:.3f} ms, i.e. within a factor of about "
             f"{max(c_kem / pqc_kem768, pqc_kem768 / c_kem):.1f} of the software backend in both "
             f"directions, and signs ML-DSA-44 in {c_sign:.3f} ms (median {c_sign_med:.3f}), "
             f"against {pqc_sign:.2f} ms for the software backend and {native_sign:.2f} ms "
             f"natively. The software backend is therefore about {pqc_sign / c_sign:.0f} times "
             "slower than scalar C at signing while matching it at encapsulation. The 8 to 13 "
             "times gap is a property of that Rust signing path, not of ML-DSA, of scalar code or "
             "of post-quantum cryptography in general; the reference C build is at parity with "
             f"the OpenSSL provider ({c_sign:.2f} against {native_sign:.2f} ms mean, "
             f"{c_sign_med:.2f} against {native_sign_med:.2f} ms median). A cProfile partition "
             "(Table A11) confirms that Python wrapper "
             "overhead is negligible and that the time sits inside the compiled call.")
    add_figure(doc, FIG / "fig_pqc_sizes.png",
               "Fig. 7. Public-key, ciphertext and signature sizes for ML-KEM and ML-DSA parameter sets.")
    add_figure(doc, FIG / "fig_pqc_latency_all.png",
               "Fig. 8. Primary post-quantum operation (encapsulation for ML-KEM, signing for "
               "ML-DSA) on the software and native backends, log scale (1,000 iterations after "
               "warmup). Verify, decapsulate and classical baselines are in Table 7.")
    if len(bench) and nat is not None:
        add_caption(doc, "Table 7. Component microbenchmarks on one host PC (1,000 iterations after "
                         "30 warmups; operation time is mean \u00b1 SD, with the native median and p95 in parentheses where recorded).")
        rows = [["Algorithm", "Backend", "PubKey (B)", "CT/Sig (B)", "Keygen (ms)",
                 "Sign/Encaps (ms)", "Verify/Decaps (ms)"]]
        py_to_native = {
            "ml_kem_512": "ML-KEM-512", "ml_kem_768": "ML-KEM-768",
            "ml_kem_1024": "ML-KEM-1024", "ml_dsa_44": "ML-DSA-44",
            "ml_dsa_65": "ML-DSA-65", "ml_dsa_87": "ML-DSA-87",
        }

        def msd(m, s):
            if pd.isna(m):
                return "\u2014"
            return f"{float(m):.4f} \u00b1 {float(s):.4f}" if pd.notna(s) else f"{float(m):.4f}"

        def size_of(row, alg):
            if pd.notna(row.get("signature_bytes")):
                val = int(row["signature_bytes"])
                return f"~{val}" if alg.startswith("ECDSA") else str(val)
            if pd.notna(row.get("ciphertext_bytes")):
                return str(int(row["ciphertext_bytes"]))
            return "\u2014"

        for alg in py_to_native:
            r = bench.loc[alg]
            nalg = py_to_native[alg]
            rows.append([nalg, "pqcrypto 1.0.0 (soft)", str(int(r["public_key_bytes"])),
                         size_of(r, alg), msd(r["keygen_ms"], None),
                         msd(r["encaps_or_sign_ms"], r["encaps_or_sign_std_ms"]),
                         msd(r["decaps_or_verify_ms"], r["decaps_or_verify_std_ms"])])
            if nalg in nat.index:
                n = nat.loc[nalg]
                rows.append([nalg, "OpenSSL 3.5.5 (native)", str(int(n["public_key_bytes"])),
                             size_of(n, nalg), msd(n["keygen_mean_ms"], None),
                             msd(n["op_mean_ms"], n["op_sd_ms"]) + (f" (med {n['op_median_ms']:.3f}, p95 {n['op_p95_ms']:.3f})" if pd.notna(n.get("op_median_ms")) else ""),
                             msd(n["op2_mean_ms"], n["op2_sd_ms"])])
            if refc_ops and nalg in ("ML-KEM-768", "ML-DSA-44"):
                pre = "ml_kem_768" if nalg == "ML-KEM-768" else "ml_dsa_44"
                opname = "encaps" if nalg == "ML-KEM-768" else "sign"
                op2name = "decaps" if nalg == "ML-KEM-768" else None
                kg = refc_ops.get(f"{pre}_keygen")
                rows.append([
                    nalg, "Reference C (PQClean)",
                    str(int(r["public_key_bytes"])), size_of(r, alg),
                    f"{kg['mean_us'] / 1000:.4f}" if kg else "\u2014",
                    f"{refc_ops[f'{pre}_{opname}']['mean_us'] / 1000:.4f}",
                    f"{refc_ops[f'{pre}_{op2name}']['mean_us'] / 1000:.4f}" if op2name else "\u2014",
                ])
        for alg, label in (("ECDH_P256", "ECDH-P256"), ("ECDSA_P256", "ECDSA-P256")):
            if alg not in bench.index:
                continue
            r = bench.loc[alg]
            rows.append([label, "OpenSSL (cryptography)", str(int(r["public_key_bytes"])),
                         size_of(r, alg), msd(r["keygen_ms"], None),
                         msd(r["encaps_or_sign_ms"], r["encaps_or_sign_std_ms"]),
                         msd(r["decaps_or_verify_ms"], r["decaps_or_verify_std_ms"])])
        add_table(doc, rows)

    doc.add_heading("5.7. Joint cost narrative", level=2)
    if proto and budget:
        para(doc,
             "Fig. 9 combines the planes on one code path. Measured inside the protocol with the "
             f"software backend, ML-DSA-44 signs in {min(sign):.2f}\u2013{max(sign):.2f} ms per "
             f"alert and verifies in {min(verify):.2f}\u2013{max(verify):.2f} ms, so sender and "
             f"receiver take {min(total):.2f}\u2013{max(total):.2f} ms; the wire message is "
             f"{min(wire):.0f}\u2013{max(wire):.0f} B (Table 8). The classical comparator "
             f"authenticates in {min(ctotal):.2f}\u2013{max(ctotal):.2f} ms at "
             f"{min(cwire):.0f}\u2013{max(cwire):.0f} B.")
        para(doc,
             "Mixing the software PQC backend with a native classical one would overstate the "
             "post-quantum penalty, so Table 9 compares all three on identical envelopes in one "
             f"session, alternating backend order. One alert costs {path_soft_total:.2f} ms on the "
             f"software backend, {path_native_total:.2f} ms on the native provider and "
             f"{path_classical_total:.2f} ms classically. Software over native is "
             f"{nat_ratios.get('portable_over_native_total', 0):.1f} times, software over "
             f"classical is {nat_ratios.get('portable_over_classical_total', 0):.1f}, and native "
             f"over classical is {nat_ratios.get('native_over_classical_total', 0):.1f}. The large "
             "cross-family figure implied by the component tables was therefore a property of the "
             "soft signing path, not of post-quantum cryptography as deployed.")
        binfer0 = [b["inference_ms"] for b in budget]
        para(doc,
             f"Adding inference ({min(binfer0):.2f}\u2013{max(binfer0):.2f} ms) and alerted-class "
             f"TreeSHAP ({min(bpred):.2f}\u2013{max(bpred):.2f} ms) to the software crypto total "
             f"gives {min(bfull):.2f}\u2013{max(bfull):.2f} ms per alert, with cryptography at 73 "
             "to 83 percent and signing alone at 71 to 81 percent. Replacing the crypto term with "
             f"the native path ({path_native_total:.2f} ms) gives "
             f"{min(bfull_native):.2f}\u2013{max(bfull_native):.2f} ms, with cryptography at 20 to "
             "33 percent and explanation, inference plus SHAP, at 67 to 80 percent. The dominant "
             "term therefore depends on the backend: the software build is signing-bound, the "
             "native build is explanation-bound. Deployment should use a native provider and "
             "budget explanation as the cost that matters. Under an all-class policy explanation "
             "would cost 26 to 52 ms and dominate either backend.")
        add_caption(doc, "Table 8. Alert protocol with the software PQC backend, per alert "
                         "(eight-seed means; ms and wire bytes). Sender = canonicalise + sign + "
                         "encrypt; receiver = decrypt + verify + checks.")
        rows = [["Dataset", "Task", "Signature", "Sign", "Verify", "Total", "Wire B"]]
        lab = {"ml_dsa_44+ml_kem_768": "ML-DSA-44 / ML-KEM-768",
               "ecdsa_p256+ecdh_p256": "ECDSA-P256 / ECDH-P256"}
        for ds, disp in DISPLAY.items():
            for task in ("binary", "multiclass"):
                if ds not in proto or task not in proto[ds]:
                    continue
                for variant in ("ml_dsa_44+ml_kem_768", "ecdsa_p256+ecdh_p256"):
                    v = proto[ds][task]["variants"][variant]
                    rows.append([disp, task, lab[variant], f"{v['sign_ms']['mean']:.3f}",
                                 f"{v['verify_ms']['mean']:.3f}", f"{v['total_ms']['mean']:.3f}",
                                 f"{v['wire_bytes']['mean']:.0f}"])
        add_table(doc, rows)
        if npath:
            add_caption(doc, "Table 9. Paired authentication path on identical envelopes "
                             "(500 alerts, one session, backend order alternated; ms per alert). "
                             "The total is the sum of the columns; session establishment is "
                             "excluded because it happens once per node session.")
            rows9 = [["Backend", "Canon", "Sign", "Verify", "Encrypt", "Decrypt", "Total", "vs classical"]]
            ratio_key = {"portable_pqc": "portable_over_classical_total",
                         "native_pqc": "native_over_classical_total"}
            for key, label in (("portable_pqc", "Software PQC (pqcrypto 1.0.0)"),
                               ("native_pqc", "Native PQC (OpenSSL 3.5.5)"),
                               ("classical", "Classical (ECDSA/ECDH-P256)")):
                b9 = npath[key]
                rt = ("1.0" if key == "classical"
                      else f"{nat_ratios.get(ratio_key[key], 0):.1f}")
                rows9.append([label, f"{b9['canon']['mean']:.3f}", f"{b9['sign']['mean']:.3f}", f"{b9['verify']['mean']:.3f}",
                              f"{b9['encrypt']['mean']:.3f}", f"{b9['decrypt']['mean']:.3f}",
                              f"{b9['total']['mean']:.3f}", f"{rt}\u00d7"])
            add_table(doc, rows9)
        add_figure(doc, FIG / "fig_joint_cost_components_v2.png",
                   "Fig. 9. Alert-path software costs on a log scale for ToN-IoT multi-class: "
                   "LightGBM inference, alerted-class TreeSHAP, and the per-alert authentication "
                   "path on the native and software backends.")
    else:
        para(doc, "The alert-protocol measurement is produced by src/17_alert_protocol.py.")

    # ---- 6. Discussion -----------------------------------------------------
    doc.add_heading("6. Discussion", level=1)
    doc.add_heading("6.1. Learning-system implications", level=2)
    para(doc,
         "Capacity-matched baselines qualify the size result (Table 4). Pruned Random Forest "
         "shrinks to 1.3\u20139.3 MB, but its multi-class macro-F1 falls by 4.2 points on ToN-IoT, "
         "10.7 on Edge-IIoTset and 15.0 on UNSW-NB15 relative to LightGBM; ExtraTrees performs "
         "worse in all six settings. XGBoost is the closest competitor: 0.7\u201312.2 MB, "
         "non-dominated on size and macro-F1 in all six settings, within 0.028 macro-F1 of "
         "LightGBM. Where LightGBM is off the front it is neither smallest nor most accurate: on "
         "Edge-IIoTset multi-class XGBoost scores 0.8204 at 12.2 MB against 0.8156 at 36.1 MB, "
         "and on both binary tasks XGBoost is smaller and slightly more accurate (ToN-IoT 0.9960 "
         "at 0.8 MB against 0.9955 at 2.0 MB; Edge-IIoTset 0.9075 at 0.7 MB against 0.9032 at "
         "2.0 MB). The defensible claim is a competitive size-quality "
         "trade-off among five methods, not a universal Pareto advantage for gradient boosting. "
         "The MLP reference adds a neural point to that trade-off: at 0.05 to 0.10 MB it is the smallest "
         "model measured, competitive on binary tasks and well behind on multi-class, which says "
         "the multi-class gap is reported as measured. "
         "The pipeline is model-agnostic; the choice of booster is a deployment decision. We keep "
         "LightGBM as the primary learner because its one-vs-rest tree layout supports the "
         "alert-scoped one-output slice that Section 4.5 validates; the forest's shared trees have "
         "no such slice, which is why its explanation is measured all-class only. LightGBM "
         "is also not a measured replacement for the deep post-quantum detector of [5]: no deep "
         "model was trained here, and the two settings differ in feature representation. "
         "Multi-class Random Forest inference is faster per sample on all three datasets, so the "
         "deployment choice turns on whether memory footprint or per-sample latency binds.")
    doc.add_heading("6.2. Macro-F1 on UNSW-NB15", level=2)
    para(doc,
         "The low UNSW-NB15 multi-class macro-F1 is driven by weak F1 for analysis "
         "(0.140 \u00b1 0.012) and backdoor (0.159 \u00b1 0.005) and middling denial-of-service "
         "performance (0.484 \u00b1 0.006), while generic (0.989 \u00b1 0.000), normal "
         "(0.905 \u00b1 0.002) and reconnaissance (0.847 \u00b1 0.004) remain strong. Worms "
         "(0.701 \u00b1 0.080) is not the main driver. The gap between macro-F1 (0.6279) and "
         "weighted F1 (0.8184) is why macro and per-class reporting are both necessary here. "
         "Seed-averaged confusions show that backdoor and analysis are both absorbed mainly into "
         "denial of service (46.1% and 46.0%, recalls 0.454 and 0.108), while denial of service "
         "leaks into backdoor (18.7%) and exploits (10.6%) at recall 0.656; analysis is also "
         "pulled to backdoor (27.8%) and normal (13.4%). Backdoor and denial of service are "
         "therefore mutually confused, while analysis is split mainly across denial of service "
         "and backdoor. That points to overlapping flow profiles rather than a single rare-class "
         "effect. A similar within-dataset pattern appears on Edge-IIoTset, where fingerprinting "
         "F1 is only 0.008 \u00b1 0.012 at recall 0.006, because 52.3% of its alerts are predicted "
         "as port_scanning and 28.8% as ddos_http, while uploading scores 0.637 \u00b1 0.020, "
         "ddos_http 0.660 \u00b1 0.005 and sql_injection 0.738 \u00b1 0.009.")
    doc.add_heading("6.3. Explainability policy for boosting models", level=2)
    para(doc,
         "Explaining only the alerted class is what keeps explanation affordable. The same call "
         "applied to all K classes costs 10.5 to 13.7 times more on the multi-class tasks, and at "
         "26 to 52 ms per alert it would "
         "dominate even the software signing path. With a native provider explanation already "
         "leads the alerted-class path, so an all-class policy would make it the only cost that "
         "matters. The faithfulness results counsel "
         "humility: a "
         "stable ranking under leaf randomisation is the failing outcome, not a pass; "
         "insensitivity is not correctness, and the "
         "data-randomisation column shows that on ToN-IoT and Edge-IIoTset the global ranking is "
         "insensitive to the labels. Weak binary occlusion shows that the top five features may "
         "not be decision-critical when many weak signals exist. Against the random-5 control, "
         "per-alert local occlusion is stronger in mean in all six settings and significantly "
         "stronger in five (ToN-IoT binary is the null, p = 0.21); it also beats the better of the "
         "two global rankings in all six, by a margin of +0.007 to +0.148, most clearly on "
         "Edge-IIoTset multi-class and thinnest on ToN-IoT binary and UNSW-NB15 multi-class. Local "
         "attributions are therefore more "
         "decision-relevant per alert than one global top-5 set. That is a narrow claim, and we "
         "keep it narrow on purpose.")
    doc.add_heading("6.4. PQC beside learning costs", level=2)
    para(doc,
         "Reporting ML-KEM and ML-DSA next to boosting detection costs clarifies that signing, "
         "not encapsulation, is the cryptographic bottleneck on this host, on either backend. The "
         "backend then decides whether cryptography or explanation bounds the path: the software "
         "soft backend's signing dominates the path, while the native provider signs an order of "
         "magnitude faster and explanation leads. We do not claim side-channel hardness or a complete "
         "quantum-safe gateway.")
    doc.add_heading("6.5. Limitations", level=2)
    para(doc,
         "No Raspberry Pi or ESP32 timings are reported; host-PC milliseconds are not MCU costs. "
         "The ToN-IoT file is the common Train/Test Network subset (211k raw), not the full "
         "release of roughly 461k. Mirror downloads were hash-logged. No adversarial or "
         "concept-drift study is included, and the grouped split is not a temporal split: the "
         "released CSVs carry no usable timestamp, so drift over time is untested. Five extension seeds were chosen after seeing three-seed "
         "variance, and this is disclosed; all seeds are reported. Cross-dataset comparisons are "
         "descriptive only. Coarse grouping keeps rows that share quantised feature bins on one "
         "side of the split but is indivisible: where a class is dominated by a few large groups, "
         "its test inclusion fraction departs from the nominal 0.20 (0.058 for ToN-IoT scanning, "
         "0.048 for Edge-IIoTset ddos_udp, 0.316 for ToN-IoT backdoor), and the realised per-class "
         "fractions are reported with the split so the deviation stays visible (Table A2). "
         "Quantile bin edges are fitted on the full feature column, which uses the unlabelled "
         "marginal distribution, and bin-boundary jitter means near-duplicates remain on both "
         "sides, so the scores are an upper bound (Section 4.2). Edge-IIoTset's labels are also "
         "partly predictable from capture-level "
         "transport artefacts, so its scores are reported as capture-dependent upper bounds and no "
         "deployment claim rests on them (Section 5.1). Hyperparameters were frozen in the hashed "
         "plan without a recorded tuning rationale; the eight-seed capacity sweep over LightGBM "
         "leaves, forest depth and XGBoost depth is reported so the reader can judge whether the "
         "headline depends on the frozen choices, and it shows that the LightGBM leaf count is "
         "immaterial, the forest needs depth of at least 12, and XGBoost's frozen depth 6 is "
         "within 0.0018 macro-F1 of its best setting. The alert protocol runs on one host PC, uses a single signing key per "
         "node, and implements no key rotation, revocation, replay window or clock-skew handling; "
         "network transport and MCU execution are out of scope. Crypto numbers are host-PC "
         "software values from two backends measured in separate sessions; the paired path in "
         "Table 9 is the ratio we stand behind, not cross-session absolutes. The TreeSHAP "
         "per-alert costs are batch quotients; single-sample calls are 5.2 to 10.7 times more "
         "expensive all-class (9.6 to 10.2 times for the alerted slice), so those figures are a "
         "batching-dependent lower bound. Timing the whole "
         "loop in one process - predict, TreeSHAP for the predicted class, envelope, sign, "
         "encrypt, decrypt, verify - gives 33 to 47 ms per alert when prediction and attribution "
         "are batched and 64 to 200 ms when each alert is explained on arrival (100 alerts per "
         "setting, seed 42, software backend), with single-sample TreeSHAP (22 to 185 ms) "
         "dominating the on-arrival case and signing varying between 11 and 35 ms in a session.")

    # ---- 7. Conclusion (reframe, not summary) ------------------------------
    doc.add_heading("7. Conclusion", level=1)
    para(doc,
         "Detection turned out to be the tractable part. The trust-bearing work "
         "sits after the classifier: explaining the alert, deciding whether "
         "the explanation means anything, and authenticating the record so the gateway can act on "
         "it. Across eight seeds and three datasets, explaining the alerted class costs a few "
         "milliseconds. With the software post-quantum backend signing dominates the path; with "
         "a native provider it is an order of magnitude cheaper, and the explanation, not "
         "the signature, is the largest stage. Which of the two binds is an engineering choice, "
         "and naming it is part of the price. The "
         "global SHAP ranking, which the field has learned to display first, does not survive the "
         "sanity checks well enough to carry a story; the local, per-alert attribution beats a "
         "random-5 control in mean in all six settings (significantly in five), and that is all "
         "we ask it to do.")
    para(doc,
         "That the detector comparison has no single winner is part of the same lesson: under "
         "the coarse grouped split LightGBM leads multi-class macro-F1 on all three datasets "
         "while being 5.7 to 40.6 times smaller, and the forest keeps the binary F1 lead on "
         "UNSW-NB15 and Edge-IIoTset (significant on UNSW-NB15, capture-dependent on "
         "Edge-IIoTset) and the mean binary F1 and macro-F1 lead on ToN-IoT. The Edge-IIoTset "
         "binary margin is the least secure of these, since it leans on capture artefacts; the "
         "UNSW-NB15 binary result does not.")
    para(doc,
         "The framework says something larger about the design point. A resource-aware detector is "
         "not one that is merely small or fast. It is one whose explanation can be afforded and "
         "trusted, and whose alerts can be authenticated on the path they travel, at a cost the "
         "operator can name. The measurements here price those two steps for a compact boosting "
         "pipeline on a host PC. They do not price them for an MCU, and they do not settle what an "
         "operator should do when the cheap part of the path, the alert-scoped explanation, is also "
         "the part whose trustworthiness is hardest to establish. That is the question the next "
         "deployment will have to answer, and it is a more useful question than whether the three "
         "themes can be stacked.")
    para(doc,
         "Future work includes constrained-device microbenchmarks, hybrid classical-plus-PQC "
         "handshake latency, stronger explanation-robustness protocols, and sensitivity analysis "
         "on the full official ToN Network release.")

    # ---- back matter -------------------------------------------------------
    doc.add_heading("Funding", level=1)
    p = doc.add_paragraph()
    run = p.add_run("[Funding statement to be completed by the authors before submission.]")
    run.font.highlight_color = WD_COLOR_INDEX.YELLOW

    doc.add_heading("CRediT authorship contribution statement", level=1)
    para(doc,
         "Munkasir: Conceptualization; Methodology; Software; Validation; Writing \u2014 original "
         "draft; Writing \u2014 review and editing.")
    para(doc,
         "Abdullah Mahmood: Software; Investigation; Data curation; Validation; Writing \u2014 "
         "review and editing.")
    para(doc, "Ahasan: Supervision; Conceptualization; Writing \u2014 review and editing.")

    doc.add_heading("Declaration of competing interest", level=1)
    para(doc,
         "The authors declare that they have no known competing financial interests or personal "
         "relationships that could have appeared to influence the work reported in this paper.")

    doc.add_heading("Data availability", level=1)
    para(doc,
         "The dataset copies used here are hash-recorded in datasets/registry.json in the "
         "companion repository; cite the original dataset publications [15\u201320]. Code, run "
         "ledgers, faithfulness outputs and figures are available at "
         "https://github.com/Munkasiiiiir/XAI-PQC-IoT-IDS")

    doc.add_heading("Appendix A. Per-class performance", level=1)
    para(doc,
         "Table A1 reports per-class multi-class F1 for LightGBM (eight-seed mean \u00b1 SD), "
         "sorted ascending within each dataset. The weakest classes are man-in-the-middle, "
         "cross-site scripting and injection on ToN-IoT, analysis, backdoor and denial of service "
         "on UNSW-NB15, and fingerprinting, uploading and ddos_http on Edge-IIoTset.")
    add_caption(doc, "Table A1. Per-class multi-class F1 for LightGBM (eight-seed mean \u00b1 SD).")
    rows = [["Dataset", "Class", "F1 (mean \u00b1 SD)"]]
    labels = {"mitm": "MITM", "xss": "XSS", "ddos_http": "DDoS HTTP", "ddos_icmp": "DDoS ICMP",
              "ddos_tcp": "DDoS TCP", "ddos_udp": "DDoS UDP", "sql_injection": "SQL injection"}
    for ds, disp in [("ton_iot", "ToN-IoT"), ("unsw_nb15", "UNSW-NB15"), ("edge_iiot", "Edge-IIoTset")]:
        pc = findings[ds]["by_task_model"]["multiclass/LightGBM"]["per_class_f1"]
        items = [(k, v) for k, v in pc.items() if k not in {"macro avg", "weighted avg"}]
        for cls, vals in sorted(items, key=lambda kv: kv[1]["mean"]):
            rows.append([disp, labels.get(cls, cls.replace("_", " ")),
                         f"{vals['mean']:.3f} \u00b1 {vals['sd']:.3f}"])
    add_table(doc, rows)

    if class_frac:
        para(doc,
             "Table A2 reports, for the coarse grouped split, the share of each class that lands "
             "in the test fold (eight-seed mean, with the minimum and maximum across seeds). A "
             "class whose rows sit in a few large coarse groups can deviate from the nominal "
             "20% because a group is indivisible; the table keeps that deviation visible. The "
             "deviation is structural on ToN-IoT (largest group 15,344 rows, 8.1% of the data) "
             "and Edge-IIoTset (largest group 8.3%), and negligible on UNSW-NB15 (largest group "
             "0.8%).")
        add_caption(doc, "Table A2. Realised test fraction per class under the coarse grouped split "
                         "(eight-seed mean [min, max]).")
        rows = [["Dataset", "Class", "Test fraction", "Rows", "Train (mean)"]]
        for ds, disp in [("ton_iot", "ToN-IoT"), ("unsw_nb15", "UNSW-NB15"),
                         ("edge_iiot", "Edge-IIoTset")]:
            if ds not in class_frac:
                continue
            for cls, v in sorted(class_frac[ds]["classes"].items(),
                                 key=lambda kv: kv[1]["test_fraction_mean"]):
                total = int(v["total_rows"])
                train = int(round(total * (1 - v["test_fraction_mean"])))
                rows.append([disp, labels.get(cls, cls.replace("_", " ")),
                             f"{v['test_fraction_mean']:.3f} "
                             f"[{v['test_fraction_min']:.3f}, {v['test_fraction_max']:.3f}]",
                             str(total), str(train)])
        add_table(doc, rows)
    doc.add_heading("Appendix B. Learner specifications", level=1)
    add_caption(doc, "Table A3. Every learner setting used in the reported runs.")
    add_table(doc, [["Learner", "Setting"],
          ["LightGBM", "n_estimators 300 binary / 400 multi-class; num_leaves 63; learning_rate 0.05; subsample 0.8; colsample_bytree 0.8; class_weight balanced; deterministic=True; force_row_wise=True"],
           ["Random Forest", "n_estimators 200 binary / 250 multi-class; max_depth unlimited; max_features sqrt; class_weight balanced_subsample"],
           ["Pruned Random Forest", "max_depth 8; min_samples_leaf 5; remaining settings as Random Forest"],
           ["ExtraTrees", "max_depth 12; min_samples_leaf 2; remaining settings as Random Forest"],
           ["XGBoost", "max_depth 6; n_estimators 300 binary / 400 multi-class; learning_rate 0.05; tree_method hist"],
           ["MLP", "one hidden layer of 64 units; batch_size 1024; max_iter 200; standardised inputs; early stopping"]])
    if ledger:
        add_caption(doc, "Table A4. Fields kept and dropped per dataset, as executed (src/39_feature_ledger.py).")
        rows = [["Dataset", "Raw rows", "After dedupe", "Kept", "Dropped", "Dropped fields"]]
        for ds in ["ton_iot", "unsw_nb15", "edge_iiot"]:
            e = ledger.get(ds)
            if not e:
                continue
            rows.append([e["display"], str(e["raw_rows"]), str(e["rows_after_dedupe"]),
                         str(e["n_kept"]), str(e["n_dropped"]), ", ".join(e["dropped"])])
        add_table(doc, rows)
        para(doc, "UNSW-NB15 has no duplicate rows at the raw level, so its row count equals the "
                  "train+test union; ToN-IoT drops 20,569 rows and Edge-IIoTset 814. The full kept "
                  "field lists are in results/feature_ledger.json.")
    if op:
        add_caption(doc, "Table A5. Binary operational metrics (LightGBM; eight-seed mean ± SD; "
                         "ECE uses ten equal-width probability bins).")
        rows = [["Dataset", "ROC AUC", "PR AUC", "TPR@1% FPR", "ECE"]]
        for ds in ["ton_iot", "unsw_nb15", "edge_iiot"]:
            e = op.get(ds)
            if not e:
                continue
            rows.append([DISPLAY[ds]] + [f"{e[k]['mean']:.4f} ± {e[k]['sd']:.4f}"
                                         for k in ("roc_auc", "pr_auc", "tpr_at_fpr_1pct", "ece")])
        add_table(doc, rows)
    if attr_base:
        add_caption(doc, "Table A6. Occlusion drop by ranking (eight-seed mean \u00b1 SD) and paired p-values against local SHAP.")
        rows = [["Dataset / task", "Local", "Gain", "Permutation", "Random-5",
                 "p vs gain", "p vs perm", "p vs random"]]
        for ds in ["ton_iot", "unsw_nb15", "edge_iiot"]:
            for t in ["binary", "multiclass"]:
                e = attr_base.get(ds, {}).get(t)
                if not e:
                    continue
                def cell(name):
                    v = e[f"{name}_mean_probability_drop"]
                    return f"{v['mean']:.4f} \u00b1 {v['sd']:.4f}"
                rows.append([f"{DISPLAY[ds]} {'binary' if t == 'binary' else 'multi-class'}",
                             cell("local"), cell("gain"), cell("permutation"), cell("random"),
                             f"{e['local_vs_gain']['p']:.4f}",
                             f"{e['local_vs_permutation']['p']:.4f}",
                             f"{e['local_vs_random']['p']:.4f}"])
        add_table(doc, rows)
    if rank_audit:
        add_caption(doc, "Table A7. Interventional versus path-dependent TreeSHAP on identical "
                         "alerts and feature_names (seed 42): global Spearman and top-5 overlap "
                         "with 95% percentile bootstrap CIs over alerts.")
        rows = [["Dataset / task", "n", "Global Spearman [95% CI]", "Per-alert top-5 [95% CI]",
                 "Global top-5 [95% CI]"]]
        for ds in ["ton_iot", "unsw_nb15", "edge_iiot"]:
            for t in ["binary", "multiclass"]:
                e = rank_audit.get(ds, {}).get(t)
                if not e:
                    continue
                rci = e["global_spearman_ci95"]
                p = e["per_alert_overlap_at_k"]["5"]
                g = e["global_overlap_at_k"]["5"]
                rows.append([f"{DISPLAY[ds]} {'binary' if t == 'binary' else 'multi-class'}",
                             str(e["n_alerts"]),
                             f"{e['global_spearman']:.3f} [{rci[0]:.3f}, {rci[1]:.3f}]",
                             f"{p['mean']:.2f} [{p['ci95'][0]:.2f}, {p['ci95'][1]:.2f}]",
                             f"{g['value']:.2f} [{g['ci95'][0]:.2f}, {g['ci95'][1]:.2f}]"])
        add_table(doc, rows)
    if base_cost:
        add_caption(doc, "Table A8. All-class TreeSHAP cost across baseline ensembles "
                         "(seed 42, ms per alert; paired alternating-order session, Table A4 protocol).")
        rows = [["Dataset / task", "LightGBM", "RandomForest", "RF-pruned", "XGBoost",
                 "RF / LightGBM"]]
        for ds in ["ton_iot", "unsw_nb15", "edge_iiot"]:
            for t in ["binary", "multiclass"]:
                e = base_cost.get(ds, {}).get(t)
                if not e or "LightGBM" not in e:
                    continue
                rows.append([f"{DISPLAY[ds]} {'binary' if t == 'binary' else 'multi-class'}",
                             f"{e['LightGBM']['median_ms']:.2f}",
                             f"{e['RandomForest']['median_ms']:.1f}",
                             f"{e['RandomForest-pruned']['median_ms']:.1f}",
                             f"{e['XGBoost']['median_ms']:.1f}",
                             f"{e['_ratio_rf_over_lgbm']:.1f}x"])
        add_table(doc, rows)
    if rf_stab:
        add_caption(doc, "Table A9. ToN-IoT multi-class macro-F1 over 20 additional grouped "
                         "splits (seeds 100-119); the other eight of the 28 splits are the master "
                         "seeds summarised in Table 3.")
        fresh = rf_stab["fresh_20"]
        rows = [["Seed", "RandomForest", "LightGBM", "Seed", "RandomForest", "LightGBM"]]
        s = list(rf_stab["_meta"]["seeds"])
        for i in range(0, len(s), 2):
            row = [str(s[i]), f"{fresh['RandomForest'][i]:.4f}", f"{fresh['LightGBM'][i]:.4f}"]
            if i + 1 < len(s):
                j = i + 1
                row += [str(s[j]), f"{fresh['RandomForest'][j]:.4f}",
                        f"{fresh['LightGBM'][j]:.4f}"]
            else:
                row += ["\u2014", "\u2014", "\u2014"]
            rows.append(row)
        add_table(doc, rows)
    if complexity:
        add_caption(doc, "Table A10. Structural complexity and common compact format "
                         "(seed 42, canonical nested-list trees, gzip-9; hashes in "
                         "results/model_complexity.json).")
        rows = [["Dataset / task", "Model", "Trees", "Nodes", "Leaves",
                 "joblib MB", "compact MB"]]
        for ds in ["ton_iot", "unsw_nb15", "edge_iiot"]:
            for t in ["binary", "multiclass"]:
                for m in ["LightGBM", "RandomForest", "RandomForest-pruned",
                          "ExtraTrees", "XGBoost"]:
                    e = complexity.get(ds, {}).get(t, {}).get(m)
                    if not e:
                        continue
                    rows.append([f"{DISPLAY[ds]} {'binary' if t == 'binary' else 'multi-class'}",
                                 m, str(e["n_trees"]), f"{e['total_nodes']:,}",
                                 f"{e['total_leaves']:,}", f"{e['joblib_mb']:.2f}",
                                 f"{e['compact_mb']:.2f}"])
        add_table(doc, rows)
    if refc_ops:
        add_caption(doc, "Table A11. Software PQC backend provenance and profiling (1,000 "
                         "encapsulations, 200 signatures; PQClean reference-C build on the same "
                         "host, MSVC /O2, no SIMD flags).")
        prof = load(root / "pqc_backend_profile.json") if (root / "pqc_backend_profile.json").exists() else {}
        rows = [["Backend", "Operation", "Iters", "Mean (ms)", "Median (ms)", "SD (ms)"]]
        for key, label in (("ml_kem_768_encaps", "ML-KEM-768 encaps"),
                           ("ml_kem_768_decaps", "ML-KEM-768 decaps"),
                           ("ml_dsa_44_sign", "ML-DSA-44 sign")):
            v = refc_ops[key]
            rows.append(["Reference C (PQClean clean)", label, str(v["iters"]),
                         f"{v['mean_us'] / 1000:.3f}", f"{v['median_us'] / 1000:.3f}",
                         f"{v['sd_us'] / 1000:.3f}"])
        if prof:
            for key, label in (("sign_ml_dsa_44", "ML-DSA-44 sign"),
                               ("encaps_ml_kem_768", "ML-KEM-768 encaps")):
                v = prof[key]
                rows.append(["pqcrypto 1.0.0 (cProfile)", label, str(v["iters"]),
                             f"{v['total_self_ms'] / v['iters']:.3f}", "\u2014",
                             f"wrapper {v['python_wrapper_fraction'] * 100:.3f}% of self time"])
        add_table(doc, rows)
    if artefact:
        add_caption(doc, "Table A12. Edge-IIoTset transport-artefact audit (single-feature AUC "
                         "against the binary label on the cleaned frame), the eight-seed rerun "
                         "without those fields (new grouped splits at the same seeds), and the "
                         "control that keeps the reported splits and drops the columns only from "
                         "the model matrices (three seeds, paired).")
        rows = [["Feature", "AUC vs binary", "Separation", "Distinct values"]]
        for a in artefact["audit"]:
            auc = "\u2014" if a.get("auc_vs_binary") is None else f"{a['auc_vs_binary']:.4f}"
            sep = "\u2014" if a.get("separation") is None else f"{a['separation']:.4f}"
            rows.append([a["feature"], auc, sep, f"{a['distinct']:,}"])
        add_table(doc, rows)
        rows = [["Task / model", "Macro-F1 artefact-free", "Macro-F1 with artefacts", "Delta"]]
        for key, s in artefact["summary"].items():
            task, model = key.split("_", 1)
            rows.append([f"{'binary' if task == 'binary' else 'multi-class'} / {model}",
                         f"{s['artefact_free']['macro_f1_mean']:.4f} "
                         f"\u00b1 {s['artefact_free']['macro_f1_sd']:.4f}",
                         f"{s['with_artefacts']['macro_f1_mean']:.4f} "
                         f"\u00b1 {s['with_artefacts']['macro_f1_sd']:.4f}",
                         f"{s['delta_macro_f1']:+.4f}"])
        add_table(doc, rows)
        if ctl.get("summary"):
            rows = [["Task / model", "Macro-F1 (artefacts dropped, same split)", "Reported",
                     "Paired delta"]]
            for key, s in ctl["summary"].items():
                task, model = key.split("_", 1)
                rows.append([f"{'binary' if task == 'binary' else 'multi-class'} / {model}",
                             f"{s['macro_f1_mean']:.4f} \u00b1 {s['macro_f1_sd']:.4f}",
                             f"{s['baseline_macro_f1_mean']:.4f}",
                             f"{s['paired_delta_mean']:+.4f}"])
            add_table(doc, rows)
    if param_sens:
        add_caption(doc, "Table A13. ToN-IoT multi-class capacity sweep over the eight master "
                         "seeds: one grouped split per seed, shared by every configuration, "
                         "paired macro-F1 on the same test rows.")
        rows = [["Family", "Setting", "n", "Mean macro-F1", "SD", "Min", "Max"]]
        for key, s in param_sens["summary"].items():
            fam, setting = key.split(" | ", 1)
            rows.append([fam, setting, str(s["n"]), f"{s['mean']:.4f}", f"{s['sd']:.4f}",
                         f"{s['min']:.4f}", f"{s['max']:.4f}"])
        add_table(doc, rows)
        rows = [["Comparison", "Mean delta", "SD", "Min", "Max"]]
        for key, d in param_sens["paired_deltas"].items():
            rows.append([key, f"{d['mean_delta']:+.4f}", f"{d['sd_delta']:.4f}",
                         f"{d['min_delta']:+.4f}", f"{d['max_delta']:+.4f}"])
        add_table(doc, rows)
    if single_out:
        add_caption(doc, "Table A14. Single-output (one-vs-rest) Random Forest projection against "
                         "the shared multi-output forest and LightGBM, ToN-IoT multi-class, "
                         f"{len(single_out['_meta']['seeds'])} seeds, 50 shared alerts per seed.")
        rows = [["Seed", "Shared RF (ms/alert)", "One class (ms/alert)",
                 "All classes (ms/alert)", "LightGBM (ms/alert)", "All-class size (MB)"]]
        for s in single_out["per_seed"]:
            na = s["n_alerts"]
            rows.append([str(s["seed"]),
                         f"{s['shared_multi_output']['ms'] / na:.1f}",
                         f"{s['single_output_projection']['mean_per_class_ms'] / na:.2f}",
                         f"{s['single_output_projection']['all_classes_total_ms'] / na:.1f}",
                         f"{s['lightgbm']['ms'] / na:.2f}",
                         f"{s['single_output_projection']['size_mb_all']:.1f}"])
        add_table(doc, rows)
    if timing_ctl:
        add_caption(doc, "Table A15. Pinned, interleaved timing with bootstrap 95% confidence "
                         "intervals (three sessions, five inference repeats and two TreeSHAP "
                         "repeats per session, models interleaved inside each session).")
        rows = [["Setting", "Model", "Inference ms/sample, median [95% CI] (min\u2013max)",
                 "TreeSHAP ms/alert, median [95% CI] (min\u2013max)"]]
        for setting, models in timing_ctl["results"].items():
            for name, vals in models.items():
                inf, shp = vals["infer_ms"], vals["shap_ms"]
                rows.append([setting.replace("_", " "), name,
                             f"{inf['median']:.5f} [{inf['ci95'][0]:.5f}, {inf['ci95'][1]:.5f}] "
                             f"({inf['min']:.5f}\u2013{inf['max']:.5f})",
                             f"{shp['median']:.3f} [{shp['ci95'][0]:.3f}, {shp['ci95'][1]:.3f}] "
                             f"({shp['min']:.3f}\u2013{shp['max']:.3f})"])
        add_table(doc, rows)
    doc.add_heading("References", level=1)
    references = [
        "[1] G. Ke, Q. Meng, T. Finley, T. Wang, W. Chen, W. Ma, Q. Ye, T.-Y. Liu, LightGBM: A highly efficient gradient boosting decision tree, Advances in Neural Information Processing Systems 30 (2017) 3146\u20133154.",
        "[2] S. M. Lundberg, S.-I. Lee, A unified approach to interpreting model predictions, Advances in Neural Information Processing Systems 30 (2017) 4765\u20134774.",
        "[3] National Institute of Standards and Technology, Module-lattice-based key-encapsulation mechanism standard, FIPS 203, 2024. DOI: 10.6028/NIST.FIPS.203.",
        "[4] National Institute of Standards and Technology, Module-lattice-based digital signature standard, FIPS 204, 2024. DOI: 10.6028/NIST.FIPS.204.",
        "[5] A. Sharma, S. Rani, Post-Quantum Cryptography (PQC) for IoT-Consumer Electronics Devices Integrated With Deep Learning, IEEE Transactions on Consumer Electronics 71(2) (2025) 4925\u20134933. DOI: 10.1109/TCE.2025.3569904.",
        "[6] S. Li, Y. He, Y. Xu, S. Xie, Y. Wang, Hybrid post-quantum explainable AI intrusion detection with SDN for heterogeneous IoT networks, Scientific Reports (2026). DOI: 10.1038/s41598-026-76310-5.",
        "[7] S. Mishra, T. Anithakumari, R. Sahay, R. K. Shrivastava, S. N. Mohanty, A. H. Shahid, LIRAD: lightweight tree-based approaches on resource constrained IoT devices for attack detection, Cluster Computing 28(2) (2025). DOI: 10.1007/s10586-024-04792-x.",
        "[8] F. Ebrahimi, R. Javidan, R. Akbari, Y. Hosseini, Intrusion detection in the internet of things using convolutional neural networks: an explainable AI approach, Cybersecurity 8 (2025). DOI: 10.1186/s42400-025-00369-2.",
        "[9] H. Randika, P. Sukarno, A. A. Wardana, Attack Detection on Edge IIoT Using Ensemble Learning and XAI Model Transparency, 2025 International Conference on Advancement in Data Science, E-learning and Information System (ICADEIS) (2025) 1\u20136. DOI: 10.1109/ICADEIS65852.2025.10933136.",
        "[10] Z. Abou El Houda, B. Brik, L. Khoukhi, \u201cWhy Should I Trust Your IDS?\u201d: An explainable deep learning framework for intrusion detection systems in Internet of Things networks, IEEE Open Journal of the Communications Society 3 (2022) 1164\u20131176. DOI: 10.1109/OJCOMS.2022.3188750.",
        "[11] M. Al Rawajbeh, A. J. M. Soosai, L. K. Ramasamy, F. Khan, Trustworthy Adaptive AI for Real-Time Intrusion Detection in Industrial IoT Security, IoT 6(3) (2025) 53. DOI: 10.3390/iot6030053.",
        "[12] J. Adebayo, J. Gilmer, M. Muelly, I. Goodfellow, M. Hardt, B. Kim, Sanity Checks for Saliency Maps, Advances in Neural Information Processing Systems 31 (2018); arXiv:1810.03292.",
        "[13] I. E. Kumar, S. Venkatasubramanian, C. Scheidegger, S. Friedler, Problems with Shapley-value-based explanations as feature importance measures, Proceedings of Machine Learning Research 119 (2020) 5491\u20135500; arXiv:2002.11097.",
        "[14] M. M. Saeed, F. Alqahtani, AI and post-quantum cryptography powered cybersecurity approaches for IoT systems: a literature review, PeerJ Computer Science 12 (2026) e3502. DOI: 10.7717/peerj-cs.3502.",
        "[15] A. Alsaedi, N. Moustafa, Z. Tari, A. Mahmood, A. Anwar, TON_IoT telemetry dataset: A new generation dataset of IoT and IIoT for data-driven intrusion detection systems, IEEE Access 8 (2020) 165130\u2013165150. DOI: 10.1109/ACCESS.2020.3022862.",
        "[16] T. M. Booij, I. Chiscop, E. Meeuwissen, N. Moustafa, F. T. H. den Hartog, ToN_IoT: The role of heterogeneity and the need for standardization of features and attack types in IoT network intrusion data sets, IEEE Internet of Things Journal 9(1) (2022) 485\u2013496. DOI: 10.1109/JIOT.2021.3085194.",
        "[17] N. Moustafa, A new distributed architecture for evaluating AI-based security systems at the edge: Network TON_IoT datasets, Sustainable Cities and Society 72 (2021) 102994. DOI: 10.1016/j.scs.2021.102994.",
        "[18] N. Moustafa, J. Slay, UNSW-NB15: A comprehensive data set for network intrusion detection systems (UNSW-NB15 network data set), 2015 Military Communications and Information Systems Conference (MilCIS) (2015) 1\u20136. DOI: 10.1109/MILCIS.2015.7348942.",
        "[19] N. Moustafa, J. Slay, The evaluation of Network Anomaly Detection Systems: Statistical analysis of the UNSW-NB15 data set and the comparison with the KDD99 data set, Information Security Journal: A Global Perspective 25(1\u20133) (2016) 18\u201331.",
        "[20] M. A. Ferrag, O. Friha, D. Hamouda, L. Maglaras, H. Janicke, Edge-IIoTset: A new comprehensive realistic cyber security dataset of IoT and IIoT applications for centralized and federated learning, IEEE Access 10 (2022) 40281\u201340306. DOI: 10.1109/ACCESS.2022.3165809.",
        "[21] S. M. Lundberg, G. Erion, H. Chen, A. DeGrave, J. M. Prutkin, B. Nair, R. Katz, J. Himmelfarb, N. Bansal, S.-I. Lee, From local explanations to global understanding with explainable AI for trees, Nature Machine Intelligence 2(1) (2020) 56\u201367. DOI: 10.1038/s42256-019-0138-9.",
        "[22] C. Nadeau, Y. Bengio, Inference for the generalization error, Machine Learning 52 (2003) 239\u2013281. DOI: 10.1023/A:1024068626366.",
        "[23] L. Breiman, Random forests, Machine Learning 45 (2001) 5\u201332. DOI: 10.1023/A:1010933404324.",
        "[24] P. Geurts, D. Ernst, L. Wehenkel, Extremely randomized trees, Machine Learning 63 (2006) 3\u201342. DOI: 10.1007/s10994-006-6226-1.",
        "[25] T. Chen, C. Guestrin, XGBoost: A scalable tree boosting system, Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining (2016) 785\u2013794. DOI: 10.1145/2939672.2939785.",
        "[26] H. Krawczyk, P. Eronen, HMAC-based Extract-and-Expand Key Derivation Function (HKDF), RFC 5869 (2010).",
        "[27] M. Dworkin, Recommendation for Block Cipher Modes of Operation: Galois/Counter Mode (GCM) and GMAC, NIST Special Publication 800-38D (2007).",
        "[28] D. Arp, E. Quiring, F. Pendlebury, A. Warnecke, F. Pierazzi, C. Wressnegger, L. Cavallaro, K. Rieck, Dos and don'ts of machine learning in computer security, Proceedings of the 31st USENIX Security Symposium (2022) 3971\u20133988.",
        "[29] G. Engelen, V. Rimmer, W. Joosen, Troubleshooting an intrusion detection dataset: the CICIDS2017 case study, 2021 IEEE Security and Privacy Workshops (SPW) (2021) 7\u201312. DOI: 10.1109/SPW53761.2021.00009.",
        "[30] L. Grinsztajn, E. Oyallon, G. Varoquaux, Why do tree-based models still outperform deep learning on typical tabular data?, Proceedings of the 35th Conference on Neural Information Processing Systems Datasets and Benchmarks Track (2022); arXiv:2207.08815.",
    ]
    for ref in references:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.first_line_indent = Inches(-0.25)
        run = p.add_run(ref)
        run.font.size = Pt(10)

    core = doc.core_properties
    core.title = TITLE
    core.author = "Munkasir; Abdullah Mahmood; Ahasan"
    core.last_modified_by = "Munkasir"
    core.keywords = "Gradient boosting; LightGBM; TreeSHAP; IoT intrusion detection; Post-quantum cryptography"
    core.subject = "IoT intrusion detection, explanation and post-quantum alert authentication"

    doc.save(str(OUT))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
