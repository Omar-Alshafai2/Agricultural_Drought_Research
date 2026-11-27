"""
generate_revised_docx.py
------------------------
Generates REVISED_MANUSCRIPT.docx formatted for Earth Science Informatics (Springer Nature),
synchronized 100% with paper/springer_manuscript.tex, references.bib ([1]-[28]), and verified CSVs.
"""

from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

FIGS = Path(__file__).parent / "results" / "figures"

def set_cell_margins(cell, top=60, bottom=60, left=45, right=45):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_cell_shading(cell, color_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color_hex)
    tcPr.append(shd)

def add_styled_table(doc, headers, rows, font_pt=7.5):
    t = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(headers):
        cell = t.cell(0, j)
        cell.text = h
        set_cell_margins(cell)
        set_cell_shading(cell, "0F2850")
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p.runs:
            r.font.name = 'Times New Roman'
            r.font.size = Pt(font_pt)
            r.font.bold = True
            r.font.color.rgb = RGBColor(255, 255, 255)
    for i, row in enumerate(rows):
        bg = "EBF0FC" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row):
            cell = t.cell(i + 1, j)
            cell.text = str(val)
            set_cell_margins(cell)
            set_cell_shading(cell, bg)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j > 0 else WD_ALIGN_PARAGRAPH.LEFT
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(font_pt)
                if j == 0:
                    r.font.bold = True
    return t

def add_figure(doc, filename, caption):
    fpath = FIGS / filename
    if fpath.exists():
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.add_run().add_picture(str(fpath), width=Inches(6.2))
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(6)
        r = p_cap.add_run(caption)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(8.5)
        r.font.italic = True

def create_revised_manuscript():
    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(0.85)
        section.bottom_margin = Inches(0.85)
        section.left_margin = Inches(0.85)
        section.right_margin = Inches(0.85)

    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Times New Roman'
    normal_style.font.size = Pt(10.5)
    normal_style.font.color.rgb = RGBColor(0, 0, 0)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_after = Pt(8)
    r_title = p_title.add_run("Reliable Seasonal Prediction of Agricultural Drought Precursors Under Geographic Shift: A Multi-Location Benchmark Across Six African Basins")
    r_title.font.name = 'Times New Roman'
    r_title.font.size = Pt(16)
    r_title.font.bold = True

    p_auth = doc.add_paragraph()
    p_auth.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_auth.paragraph_format.space_after = Pt(4)
    r_auth = p_auth.add_run("Omar Abdelfattah Rashad Ismail Alshafai")
    r_auth.font.name = 'Times New Roman'
    r_auth.font.size = Pt(12)
    r_auth.font.bold = True

    p_aff = doc.add_paragraph()
    p_aff.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_aff.paragraph_format.space_after = Pt(12)
    r_aff = p_aff.add_run(
        "Independent Researcher, Cairo, Egypt\n"
        "Email: omar0alshafai@gmail.com | ORCID: 0009-0008-1905-7628\n"
        "Submitted to: Earth Science Informatics (Springer Nature) | Prior Preprint DOI: 10.22541/essoar.15011075/v1"
    )
    r_aff.font.name = 'Times New Roman'
    r_aff.font.size = Pt(9)
    r_aff.font.italic = True

    p_abs = doc.add_paragraph()
    p_abs.paragraph_format.space_after = Pt(6)
    p_abs.add_run("Abstract\n").bold = True
    r_abt = p_abs.add_run(
        "Machine learning (ML) models often report high correlation in regional drought forecasting, yet most benchmarks evaluate skill "
        "within a single domain, leaving geographic distribution shift under-characterized. We present a reproducible, single-CPU framework "
        "benchmarking ten architectures at six representative agricultural coordinates across contrasting African hydroclimates (Congo Transition, "
        "Horn of Africa, Maghreb, Nile, Sahel, and Zambezi–Limpopo) over 44 years (1981–2024) of Copernicus ERA5 reanalysis via Open-Meteo. "
        "Evaluating 3-month Standardized Precipitation Index (SPI-3) forecasts across four lead horizons (1, 2, 3, and 6 months) over "
        "January 2015–June 2024 (N = 114 months/site) establishes six findings: (1) Leave-One-Basin-Out zero-shot transfer with controlled "
        "Ridge regression degrades 1-month Mean Absolute Error (MAE) by +0.7% to +28.6% across five semi-arid/monsoonal sites and +57.8% in "
        "equatorial Congo; (2) continuous regression shrinks tail extremes, yielding lower F1-scores (0.27–0.43) than persistence (0.44–0.60) in "
        "four dryland sites, whereas Platt calibration lowers Expected Calibration Error from 0.065–0.262 to 0.054–0.113; (3) 25% pre-2015 "
        "local calibration (N = 99) recovers 48.1% (Zambezi) and 31.0% (Maghreb) of lost skill while Congo (-7.4%) and Nile (+0.4%) resist "
        "adaptation; (4) Bartlett-adjusted Bonferroni tests confirm Ridge beats persistence in Maghreb (p_adj = 0.0016) and Sahel "
        "(p_adj = 0.0063), while persistence leads in Congo (p_adj = 0.042); (5) skill decays to noise by Lead 6 (r <= 0.34); and (6) Split "
        "Conformal Prediction yields 93.0% empirical coverage in Horn of Africa, with Platt probabilities delivering positive economic value "
        "(peak V = 0.526)."
    )
    r_abt.font.size = Pt(9.5)

    p_kw = doc.add_paragraph()
    p_kw.paragraph_format.space_after = Pt(10)
    p_kw.add_run("Keywords: ").bold = True
    p_kw.add_run("Agricultural drought; Geographic domain shift; ERA5 reanalysis; Probability calibration; Conformal prediction; Africa.").font.size = Pt(9.5)

    def add_h1(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(text)
        r.font.size = Pt(11.5)
        r.font.bold = True
        return p

    def add_h2(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(7)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(text)
        r.font.size = Pt(10.5)
        r.font.bold = True
        r.font.italic = True
        return p

    def add_body(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.08
        r = p.add_run(text)
        r.font.size = Pt(10)
        return p

    add_h1("1. Introduction")
    add_body(
        "Agricultural drought inflicts severe crop failures, livestock losses, and humanitarian emergencies across Africa [1]–[3]. "
        "While machine learning (ML) models widely predict meteorological indices such as SPI and SPEI [4]–[7], three methodological pitfalls limit "
        "operational reliability: (1) In-Domain Spatial Evaluation Bias within sparse observation networks [8]–[11]; (2) Continuous Error vs. "
        "Operational Warning Reliability under thresholded alerts (SPI <= -1.0) and probability calibration [12]–[14]; and (3) Compute Barriers "
        "for resource-constrained agencies relative to parsimonious linear and tree ensembles [15], [16]."
    )

    add_h1("2. Study Locations and Earth Observation Data")
    add_h2("2.1 Explicit Scope Clarification & Representative Coordinates")
    add_body(
        "Scope Boundary: This study benchmarks forecasting behavior strictly at six single-coordinate ERA5 grid cells situated within major "
        "African agricultural zones (NB: 12.0N, 32.5E; SH: 14.5N, 0.5E; ZL: 16.5S, 28.5E [17]; MG: 34.0N, 5.0W; CG: 0.5N, 22.0E; "
        "HA: 4.5N, 42.0E [18]). No multi-pixel basin polygon aggregation or spatial area-mean correlation validation was performed."
    )
    add_h2("2.2 Copernicus ERA5 Reanalysis via Open-Meteo & Surrogate PET")
    add_body(
        "Daily precipitation (P) and 2-m air temperature (T2m) for 1981–2024 (3,168 raw monthly rows) were extracted from Copernicus ECMWF ERA5 [19] "
        "via the Open-Meteo Historical Weather API [20] (CC BY 4.0). A simplified temperature-scaled Thornthwaite-type PET surrogate with solar "
        "declination adjustment, PET = max(15.0, 16.0*(10*max(0,T)/15.0)^1.2 * ((omega/pi)*30/12)), is standardized per calendar month prior to SMDA-3. "
        "After 12 warmup months (1981) and 6 terminal horizon months (Jul–Dec 2024), 510 aligned samples remain per coordinate (396 train/calibration, "
        "1982–2014; 114 test origins, Jan 2015–Jun 2024)."
    )

    add_h1("3. Mathematical Formulation and Anti-Leakage Protocol")
    add_body(
        "SPI-3 [4], [21] fits a 2-parameter Gamma distribution per calendar month to 1981–2010 via Thom's MLE [22], zero-rain adjustment H(A) = q+(1-q)G(A), "
        "and Abramowitz-Stegun normal quantile mapping [23] clipped to [-4, +4]. Events follow Y = I(SPI-3 <= -1.0) [13], [21]. SPI-3 measures meteorological "
        "deficits (precursors to agricultural drought); SMDA-3 (spei3_current) computes calendar-month Gaussian z-scores of 3-month P - PET (distinct from log-logistic SPEI [5]). "
        "All 16 predictors in FEATURE_COLS lie at <= t0: P, T2m, PET, (P - PET), 5 precip lags (t-1,2,3,6,12), T2m lags (t-1,2), PET lag (t-1), sin/cos(2*pi*m/12), "
        "SPI-3(t0), and SMDA-3(t0). Reference fits lock at 1981–2010; StandardScaler fits strictly on training partitions."
    )

    add_h1("4. Benchmark Suite & Experimental Results")
    add_body(
        "Ten architectures [28] (with 5-fold chronological OOF Ridge stacking + Platt calibration [24]) are specified in Table 1 and evaluated in Tables 2–5."
    )

    add_body("Table 1: Hyperparameter specification for all 10 benchmark architectures")
    add_styled_table(doc,
        ["Architecture", "Key Hyperparameters", "Notes"],
        [
            ["Climatology / Persistence", "N/A (0.0 / y_hat = SPI-3_t)", "Zero-skill & AR(1) baselines"],
            ["Ridge / Lasso / ENet", "alpha=10.0 / 0.01 / 0.01(0.5)", "StandardScaler; solver=auto; max_iter=2000"],
            ["SVR (RBF Kernel)", "C=1.0, eps=0.1, gamma=scale", "StandardScaler"],
            ["RF / ExtraTrees / GBDT", "n_est=60; d=7(4); min_leaf=4; lr=0.08", "random_state=42; n_jobs=1"],
            ["Stacking Ensemble", "Ridge meta (pos=True, alpha=1); Platt LR", "5-fold chronological OOF + Platt [24]"],
        ], font_pt=7.5)

    add_figure(doc, "ieee_fig1_model_comparison.png", "Fig. 1. In-basin Lead-1 MAE across six African coordinates (Jan 2015–Jun 2024, N = 114).")

    add_body("Table 2: Verified in-basin benchmark performance (Lead L=1, Jan 2015–Jun 2024, N=114)")
    add_styled_table(doc,
        ["Target Site", "Best ML", "Clim MAE", "Pers MAE", "ML MAE", "Pearson r", "Prec", "Rec", "F1", "Brier"],
        [
            ["Congo (CG)", "Pers* / Lasso", "2.429", "0.568", "0.662", "0.801", "0.926", "0.897", "0.911", "0.109"],
            ["Horn (HA)", "GBDT", "0.879", "0.639", "0.536", "0.758", "0.571", "0.250", "0.348", "0.091"],
            ["Maghreb (MG)", "Stacking", "0.860", "0.709", "0.540", "0.732", "0.625", "0.333", "0.435", "0.134"],
            ["Nile (NB)", "ElasticNet", "1.558", "0.940", "0.769", "0.853", "0.959", "0.702", "0.810", "0.122"],
            ["Sahel (SH)", "Stacking", "0.875", "0.684", "0.498", "0.779", "0.750", "0.200", "0.316", "0.076"],
            ["Zambezi (ZL)", "RandomForest", "0.863", "0.740", "0.602", "0.664", "0.600", "0.200", "0.300", "0.184"],
        ], font_pt=7.2)

    add_body("Table 3: Controlled Ridge LORO zero-shot degradation and few-shot contiguous recovery (Lead L=1)")
    add_styled_table(doc,
        ["Target Site", "In-Basin", "0% ZS", "5% Budg", "10% Budg", "25% Budg", "ZS Penalty", "Rec@25%"],
        [
            ["Horn (HA)", "0.5953", "0.5996", "0.5991", "0.5985", "0.5987", "+0.72%", "+20.9%"],
            ["Sahel (SH)", "0.5297", "0.5634", "0.5636", "0.5630", "0.5599", "+6.36%", "+10.4%"],
            ["Zambezi (ZL)", "0.6714", "0.7240", "0.7210", "0.7097", "0.6987", "+7.83%", "+48.1%"],
            ["Maghreb (MG)", "0.5618", "0.6395", "0.6331", "0.6265", "0.6154", "+13.83%", "+31.0%"],
            ["Nile (NB)", "0.7780", "1.0002", "0.9993", "0.9984", "0.9993", "+28.56%", "+0.4%"],
            ["Congo (CG)", "0.7015", "1.1066", "1.1177", "1.1104", "1.1367", "+57.75%", "-7.4%"],
        ], font_pt=7.5)

    add_figure(doc, "ieee_fig3_adaptation_curves.png", "Fig. 3. Few-shot Ridge adaptation curves across all six coordinates (0% to 25%).")

    add_body("Table 4: Multi-lead temporal skill decay (In-Basin Ridge MAE / Pearson r, N=114)")
    add_styled_table(doc,
        ["Site", "L=1 Month", "L=2 Months", "L=3 Months", "L=6 Months"],
        [
            ["Maghreb (MG)", "0.562 / 0.726", "0.814 / 0.412", "1.005 / -0.146", "1.004 / 0.058"],
            ["Sahel (SH)", "0.530 / 0.751", "0.671 / 0.594", "0.799 / 0.293", "0.876 / 0.201"],
            ["Horn (HA)", "0.595 / 0.697", "0.734 / 0.468", "0.851 / 0.222", "0.867 / 0.130"],
            ["Zambezi (ZL)", "0.671 / 0.564", "0.805 / 0.306", "0.861 / -0.079", "0.895 / -0.226"],
            ["Nile (NB)", "0.778 / 0.845", "1.062 / 0.722", "1.338 / 0.467", "1.353 / 0.335"],
            ["Congo (CG)", "0.702 / 0.799", "1.094 / 0.543", "1.371 / 0.217", "1.423 / 0.212"],
        ], font_pt=7.5)

    add_figure(doc, "ieee_fig2_horizon_decay.png", "Fig. 2. Multi-lead error growth (In-Basin Ridge). By L=6, correlation drops to r <= 0.34.")

    add_h1("5. Explainability and Statistical Hypothesis Testing")
    add_body(
        "Permutation Feature Importance (Fig. 4) ranks spi3_current (+0.401) and spei3_current (+0.394) highest, followed by pet_lag1 (+0.150), "
        "cos_month (+0.144), sin_month (+0.139), temp_lag2 (+0.130), and precip_lag12 (+0.123). Forward Lead-1 predictability (Fig. 5) is comparable "
        "between SPI-3 (0.514–1.408) and SMDA-3 (0.520–0.937)."
    )
    add_figure(doc, "ieee_fig4_feature_importance.png", "Fig. 4. Mean permutation feature importance across all six coordinates.")
    add_figure(doc, "ieee_fig5_spei_vs_spi.png", "Fig. 5. Forward Lead-1 predictability: SPI-3 vs. SMDA-3 (Gaussian SPEI-3).")

    add_body("Table 5: Statistical hypothesis testing (controlled Ridge vs. persistence, two-sided paired tests, Bartlett N_eff, Bonferroni alpha*=0.00833, BH-FDR)")
    add_styled_table(doc,
        ["Site", "Ridge", "Pers", "rho1_raw", "N_eff", "t_adj", "p_adj", "BH-FDR q", "Verdict (on p_adj)"],
        [
            ["MG", "0.5618", "0.7085", "-0.083", "114.0", "-3.237", "1.59e-03", "9.52e-03", "Ridge Better (Bonf/FDR)"],
            ["SH", "0.5297", "0.6844", "0.149", "84.4", "-2.802", "6.32e-03", "1.90e-02", "Ridge Better (Bonf/FDR)"],
            ["NB", "0.7780", "0.9397", "-0.005", "114.0", "-2.296", "2.35e-02", "4.70e-02", "Nominal p<0.05 (FDR)"],
            ["CG", "0.7015", "0.5680", "0.309", "60.2", "+2.074", "4.24e-02", "6.36e-02", "Pers Better (nom. only)"],
            ["ZL", "0.6714", "0.7399", "-0.215", "114.0", "-1.601", "1.12e-01", "1.35e-01", "Not Significant"],
            ["HA", "0.5953", "0.6391", "0.033", "106.7", "-0.951", "3.44e-01", "3.44e-01", "Not Significant"],
        ], font_pt=7.2)

    add_h1("6. Pairwise Transfer, Conformal Prediction, and Cost-Loss Economic Value")
    add_figure(doc, "ieee_fig6_pairwise_heatmap.png", "Fig. 6. Pairwise 6x6 cross-location Ridge transfer MAE matrix (Lead 1).")
    add_body(
        "Split Conformal Prediction [25] in Horn of Africa (70/30 chronological split, n_cal = 119) yields q_hat = 1.459 and 93.0% empirical test "
        "coverage (106/114 months; nominal 90% target, empirical validation under non-exchangeability, Fig. 7). Out-of-sample Richardson-Thompson cost-loss evaluation [26], [27] "
        "on Platt-calibrated Horn of Africa Ridge predictions (observed base rate s = 16/114 = 0.1404; Table 6, Fig. 8) achieves positive economic value across C/L in [0.05, 0.40], "
        "peaking at V = +0.5257 at C/L = 0.15, whereas uncalibrated sigmoid drops to V = -0.1094 at C/L = 0.20."
    )
    add_figure(doc, "ieee_fig7_conformal_series.png", "Fig. 7. Split Conformal Prediction band on Horn of Africa (93.0% empirical coverage).")

    add_body("Table 6: Out-of-sample Horn of Africa cost-loss economic value (s = 16/114 = 0.1404)")
    add_styled_table(doc,
        ["C/L Ratio", "Exp. Clim", "Exp. Platt", "V (Platt)", "V (Sigmoid)"],
        [
            ["0.05", "0.0500", "0.0421", "+0.1837", "+0.0102"],
            ["0.10", "0.1000", "0.0649", "+0.4082", "+0.0714"],
            ["0.15", "0.1404", "0.0776", "+0.5257", "+0.0331"],
            ["0.20", "0.1404", "0.0877", "+0.4688", "-0.1094"],
            ["0.30", "0.1404", "0.1132", "+0.2768", "-0.0089"],
            ["0.40", "0.1404", "0.1298", "+0.1250", "+0.2083"],
            ["0.50 / 0.60", "0.1404", "0.1491 / 0.1421", "-0.1250 / -0.0313", "0.0000"],
        ], font_pt=7.5)

    add_figure(doc, "ieee_fig8_cost_loss_curve.png", "Fig. 8. Out-of-sample Richardson-Thompson cost-loss economic value on Horn of Africa.")

    add_h1("7. Discussion, Conclusion, and Declarations")
    add_body(
        "Funding: No funds, grants, or financial support were received for this research.\n"
        "Competing Interests: The author declares no relevant financial or non-financial interests.\n"
        "Ethics Approval and Consent to Participate: Not applicable.\n"
        "Author Contributions: O. A. R. I. Alshafai independently performed all conceptualization, methodology, software, validation, visualization, and writing.\n"
        "Data Availability: Datasets and reconciled CSVs are open at https://github.com/Omar-Alshafai2/Agricultural_Drought_Research. "
        "Contains modified Copernicus Climate Change Service (C3S) ERA5 information (1981–2024) [19] accessed via Open-Meteo [20] (CC BY 4.0). "
        "Neither the European Commission nor ECMWF is responsible for any use made of Copernicus information.\n"
        "Code Availability: MIT-licensed code (Python 3.8/3.13, scikit-learn, NumPy, pandas, SciPy, Matplotlib; random_state=42, n_jobs=1; <350 MB RAM, <5 min CPU) "
        "at https://github.com/Omar-Alshafai2/Agricultural_Drought_Research.\n"
        "Generative AI Disclosure: Per Springer Nature policy, automated Python auditing pipelines and Google Antigravity / Gemini language models "
        "were used for code verification, target-leakage removal, document formatting, and English editing under sole author verification and accountability.\n"
        "Prior Preprint Disclosure: Supersedes ESS Open Archive v1 working draft (DOI: 10.22541/essoar.15011075/v1)."
    )

    add_h1("References")
    refs = [
        "[1] R. S. Pulwarty and M. V. K. Sivakumar, Weather and Climate Extremes, vol. 3, pp. 14–21, 2014, doi:10.1016/j.wace.2014.03.005.",
        "[2] J. Sheffield et al., Bull. Amer. Meteorol. Soc., vol. 95, no. 6, pp. 861–882, 2014, doi:10.1175/BAMS-D-12-00124.1.",
        "[3] C. Funk et al., Sci. Data, vol. 2, p. 150066, 2015, doi:10.1038/sdata.2015.66.",
        "[4] T. B. McKee et al., Proc. 8th Conf. Appl. Climatol., pp. 179–183, 1993.",
        "[5] S. M. Vicente-Serrano et al., J. Climate, vol. 23, no. 7, pp. 1696–1718, 2010, doi:10.1175/2009JCLI2909.1.",
        "[6] A. I. Ahmed Osman et al., Climate Risk Management, vol. 50, p. 100758, 2025, doi:10.1016/j.crm.2025.100758.",
        "[7] G. Ascenso et al., Water Resour. Res., vol. 62, no. 4, p. e2025WR041828, 2026, doi:10.1029/2025WR041828.",
        "[8] R. Guria et al., J. Hydrol.: Reg. Stud., vol. 66, p. 103650, 2026, doi:10.1016/j.ejrh.2026.103650.",
        "[9] WMO, State of the Climate in Africa 2023, WMO-No. 1360, Geneva, 2024.",
        "[10] S. J. Pan and Q. Yang, IEEE Trans. Knowl. Data Eng., vol. 22, no. 10, pp. 1345–1359, 2010, doi:10.1109/TKDE.2009.191.",
        "[11] G. Blöschl et al., Eds., Runoff Prediction in Ungauged Basins, Cambridge Univ. Press, 2013, doi:10.1017/CBO9781139235761.",
        "[12] A. E. de Oliveira Luz et al., Appl. Soft Comput., vol. 197, p. 115196, 2026, doi:10.1016/j.asoc.2026.115196.",
        "[13] M. Svoboda et al., Bull. Amer. Meteorol. Soc., vol. 83, no. 8, pp. 1181–1190, 2002, doi:10.1175/1520-0477(2002)083<1181:TDM>2.3.CO;2.",
        "[14] C. Guo et al., Proc. 34th ICML, PMLR vol. 70, pp. 1321–1330, 2017.",
        "[15] E. Strubell et al., Proc. 57th ACL, pp. 3645–3650, 2019, doi:10.18653/v1/P19-1355.",
        "[16] L. Breiman, Machine Learning, vol. 45, no. 1, pp. 5–32, 2001, doi:10.1023/A:1010933404324.",
        "[17] C. J. C. Reason et al., Int. J. Climatol., vol. 20, no. 11, pp. 1285–1327, 2000.",
        "[18] D. P. Rowell et al., J. Climate, vol. 28, no. 24, pp. 9768–9788, 2015, doi:10.1175/JCLI-D-15-0140.1.",
        "[19] H. Hersbach et al., Q. J. R. Meteorol. Soc., vol. 146, no. 730, pp. 1999–2049, 2020, doi:10.1002/qj.3803.",
        "[20] P. Zippenfenig, Open-Meteo.com Weather API, Zenodo, 2023, doi:10.5281/zenodo.7970649 (CC BY 4.0).",
        "[21] M. Svoboda, M. Hayes, and D. A. Wood, Standardized Precipitation Index User Guide, WMO-No. 1090, 2012.",
        "[22] H. C. S. Thom, Mon. Weather Rev., vol. 86, no. 4, pp. 117–122, 1958, doi:10.1175/1520-0493(1958)086<0117:ANOTGD>2.0.CO;2.",
        "[23] M. Abramowitz and I. A. Stegun, Handbook of Mathematical Functions, NBS, 1964.",
        "[24] J. C. Platt, Advances in Large Margin Classifiers, MIT Press, pp. 61–74, 1999.",
        "[25] A. N. Angelopoulos and S. Bates, Found. Trends Mach. Learn., vol. 16, no. 4, pp. 494–591, 2023, doi:10.1561/2200000101.",
        "[26] J. C. Thompson, Bull. Amer. Meteorol. Soc., vol. 33, no. 6, pp. 223–226, 1952.",
        "[27] D. S. Richardson, Q. J. R. Meteorol. Soc., vol. 126, no. 563, pp. 649–667, 2000, doi:10.1002/qj.49712656313.",
        "[28] F. Pedregosa et al., J. Mach. Learn. Res., vol. 12, pp. 2825–2830, 2011.",
    ]
    for r in refs:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(r)
        run.font.size = Pt(8.2)

    out_path = "REVISED_MANUSCRIPT.docx"
    doc.save(out_path)
    print(f"=== Successfully Created {out_path} ===")

if __name__ == "__main__":
    create_revised_manuscript()
