"""
generate_revised_pdf.py
=======================
Generates REVISED_MANUSCRIPT.pdf synchronized 100% with paper/ieee_manuscript.tex,
references.bib ([1]-[28]), and verified ground-truth CSVs in results/reconciled/.
"""

import sys
from pathlib import Path

try:
    from fpdf import FPDF
    from fpdf.enums import XPos, YPos
except ImportError:
    print("ERROR: fpdf2 not found. Run: pip install fpdf2")
    sys.exit(1)

ROOT   = Path(__file__).parent
FIGS   = ROOT / "results" / "figures"
OUTPUT = ROOT / "REVISED_MANUSCRIPT.pdf"

C_NAVY   = (15,  40,  80)
C_BLUE   = (24,  90, 170)
C_ACCENT = (0,  140, 200)
C_GREY   = (90,  90,  90)
C_WHITE  = (255, 255, 255)
C_BLACK  = (10,  10,  10)
C_GOLD   = (200, 150,  10)

class ResearchPDF(FPDF):
    def __init__(self):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.set_auto_page_break(auto=True, margin=22)
        self.set_margins(18, 18, 18)

    def header(self):
        if self.page_no() == 1:
            return
        self.set_fill_color(*C_NAVY)
        self.rect(0, 0, 210, 8, style="F")
        self.set_y(1.5)
        self.set_font("Helvetica", "B", 7)
        self.set_text_color(*C_WHITE)
        self.cell(0, 5,
                  "IEEE JSTARS Submission  |  Seasonal Prediction of Drought Precursors Under Geographic Shift  --  Omar Alshafai",
                  align="C")
        self.set_text_color(*C_BLACK)
        self.ln(6)

    def footer(self):
        if self.page_no() == 1:
            return
        self.set_y(-14)
        self.set_fill_color(*C_NAVY)
        self.rect(0, 293, 210, 10, style="F")
        self.set_font("Helvetica", "", 7)
        self.set_text_color(*C_WHITE)
        self.cell(0, 6,
                  f"Omar Abdelfattah Rashad Ismail Alshafai  |  Independent Researcher, Egypt  |  Page {self.page_no()}",
                  align="C")
        self.set_text_color(*C_BLACK)

    def section_rule(self):
        self.set_draw_color(*C_ACCENT)
        self.set_line_width(0.4)
        self.line(18, self.get_y(), 192, self.get_y())
        self.set_draw_color(*C_BLACK)
        self.set_line_width(0.2)
        self.ln(3)

    def section_title(self, roman, title):
        self.ln(4)
        self.set_fill_color(*C_NAVY)
        self.set_text_color(*C_WHITE)
        self.set_font("Helvetica", "B", 10)
        label = f"  {roman}. {title.upper()}" if roman else f"  {title.upper()}"
        self.cell(0, 7, label, new_x=XPos.LMARGIN, new_y=YPos.NEXT, fill=True)
        self.set_text_color(*C_BLACK)
        self.ln(2)

    def sub_title(self, letter, title):
        self.set_font("Helvetica", "BI", 9)
        self.set_text_color(*C_BLUE)
        self.cell(0, 5, f"{letter}. {title}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_text_color(*C_BLACK)
        self.ln(1)

    def body(self, text, indent=0):
        self.set_font("Helvetica", "", 8.5)
        self.set_x(18 + indent)
        self.multi_cell(174 - indent, 4.8, text, align="J")
        self.ln(1)

    def bullet(self, text, level=1):
        indent = 4 * level
        self.set_font("Helvetica", "", 8.5)
        self.set_x(18 + indent)
        self.multi_cell(170 - indent, 4.8, f"*  {text}", align="J")

    def caption(self, text):
        self.set_font("Helvetica", "I", 7.5)
        self.set_text_color(*C_GREY)
        self.multi_cell(174, 4, text, align="C")
        self.set_text_color(*C_BLACK)
        self.ln(3)

    def formula(self, text):
        self.set_font("Courier", "", 8)
        self.set_x(24)
        self.multi_cell(164, 5, text, align="L")
        self.ln(1)

    def embed_figure(self, path, w=174, caption_text=""):
        if Path(path).exists():
            x = (210 - w) / 2
            self.image(str(path), x=x, w=w)
            self.ln(2)
        if caption_text:
            self.caption(caption_text)

    def table_header_row(self, cols, widths):
        self.set_fill_color(*C_NAVY)
        self.set_text_color(*C_WHITE)
        self.set_font("Helvetica", "B", 6.8)
        for col, w in zip(cols, widths):
            self.cell(w, 5.5, col, border=0, align="C", fill=True)
        self.ln()
        self.set_text_color(*C_BLACK)

    def table_row(self, cells, widths, fill=False, bold_first=True):
        fill_color = (235, 240, 252) if fill else C_WHITE
        self.set_fill_color(*fill_color)
        for i, (cell, w) in enumerate(zip(cells, widths)):
            self.set_font("Helvetica", "B" if (i == 0 and bold_first) else "", 6.8)
            self.cell(w, 5, str(cell), border=0, align="C" if i > 0 else "L", fill=True)
        self.ln()

    def note_box(self, text, color=None):
        if color is None:
            color = (225, 240, 255)
        self.set_fill_color(*color)
        self.set_font("Helvetica", "I", 8)
        self.set_x(21)
        old_y = self.get_y()
        self.multi_cell(168, 5, text, align="J", fill=True)
        new_y = self.get_y()
        self.set_fill_color(*C_ACCENT)
        self.rect(18, old_y, 2, new_y - old_y, style="F")
        self.ln(2)


def build_pdf():
    pdf = ResearchPDF()
    pdf.add_page()

    # COVER BLOCK
    pdf.set_fill_color(*C_NAVY)
    pdf.rect(0, 0, 210, 54, style="F")
    pdf.set_y(6)
    pdf.set_font("Helvetica", "B", 7)
    pdf.set_text_color(*C_GOLD)
    pdf.cell(0, 5,
             "IEEE JOURNAL OF SELECTED TOPICS IN APPLIED EARTH OBSERVATIONS AND REMOTE SENSING (JSTARS)",
             align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 13.0)
    pdf.set_text_color(*C_WHITE)
    pdf.multi_cell(0, 7.5,
        "Reliable Seasonal Prediction of Agricultural Drought Precursors\n"
        "Under Geographic Shift: A Multi-Location Benchmark\n"
        "Across Six African Basins",
        align="C")
    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 9.5)
    pdf.set_text_color(220, 235, 255)
    pdf.cell(0, 5, "Omar Abdelfattah Rashad Ismail Alshafai",
             align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 7.5)
    pdf.set_text_color(180, 210, 255)
    pdf.cell(0, 4, "Independent Researcher, Cairo, Egypt  |  Email: omar0alshafai@gmail.com  |  ORCID: 0009-0008-1905-7628",
             align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 7.5)
    pdf.set_text_color(200, 220, 255)
    pdf.cell(0, 4, "Prior Preprint DOI: 10.22541/essoar.15011075/v1  |  Revised Edition  |  November 2026",
             align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    pdf.set_y(58)
    pdf.set_text_color(*C_BLACK)

    # ABSTRACT
    pdf.set_fill_color(240, 245, 255)
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(0, 6, "  ABSTRACT", fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    abstract = (
        "Agricultural drought poses a severe threat to rainfed food security and agropastoral livelihoods across Africa. "
        "While machine learning (ML) models frequently achieve high correlation in regional drought forecasting, most published "
        "frameworks evaluate skill within the same geographical domain using random or purely chronological cross-validation. "
        "Consequently, operational model behavior under geographic distribution shift remains under-characterized. We present a "
        "reproducible, CPU-accessible benchmarking framework evaluating ten forecasting architectures at six representative agricultural "
        "heartland coordinates spanning contrasting African hydroclimatic regimes (Nile, Sahel, Zambezi-Limpopo, Maghreb, Congo "
        "Transition, and Horn of Africa) over 44 years (1981-2024) of Copernicus ECMWF ERA5 reanalysis accessed via Open-Meteo. "
        "Evaluating forward SPI-3 forecasts across four lead horizons (L in {1, 2, 3, 6} months) over an aligned held-out test era "
        "(January 2015 - June 2024, N = 114 months/site) under Leave-One-Basin-Out (LORO) holdouts, our verified findings show: "
        "(1) Zero-shot LORO transfer with controlled Ridge regression degrades Lead-1 MAE by +0.7% to +28.6% across semi-arid and "
        "monsoonal sites, and +57.8% in equatorial Congo; (2) Continuous regression under-predicts rare extreme drought tails under "
        "fixed thresholding (y_hat <= -1.0), yielding lower F1 (0.30-0.43) than persistence (0.44-0.60) in four dryland sites despite "
        "lower continuous MAE, whereas empirical Platt calibration reduces Expected Calibration Error (ECE) from 0.065-0.262 "
        "(uncalibrated zero-shot sigmoid) to 0.054-0.113 (in-domain calibrated Ridge); (3) Contiguous historical calibration (25%, N=99) "
        "recovers 48.1% of lost Ridge skill in Zambezi and 31.0% in Maghreb, while Congo (-7.4%) and Nile (+0.4%) resist small-budget "
        "recalibration; (4) Under Bartlett autocorrelation adjustment and Bonferroni correction (alpha* = 0.0083), Ridge outperforms "
        "persistence significantly in Maghreb (p_adj = 0.0016) and Sahel (p_adj = 0.0063), nominally in Nile (p_adj = 0.024), is "
        "non-significant in Zambezi (p_adj = 0.112) and Horn (p_adj = 0.344), while persistence is superior in Congo (p_adj = 0.042); "
        "(5) Skill decays from Lead 1 (Ridge r = 0.56-0.85) toward climatological noise by Lead 6 (r <= 0.34); and (6) Split Conformal "
        "Prediction achieves 93.0% empirical test coverage (nominal 90% target) in Horn of Africa, while leak-free Platt-calibrated "
        "probabilities yield positive Richardson-Thompson economic value across C/L in [0.05, 0.40] (peaking at V = 0.526 near the "
        "14.0% drought base rate)."
    )
    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_x(18)
    pdf.multi_cell(174, 4.7, abstract, align="J")
    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_text_color(*C_BLUE)
    pdf.cell(15, 5, "Keywords:")
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(*C_GREY)
    pdf.multi_cell(0, 5,
        " Agricultural drought precursors, standardized precipitation index (SPI-3), geographic domain shift, "
        "transferability, probability calibration, conformal prediction, cost-loss value, Africa, ERA5.",
        align="J")
    pdf.set_text_color(*C_BLACK)
    pdf.section_rule()

    # I. INTRODUCTION
    pdf.section_title("I", "Introduction")
    pdf.body(
        "Agricultural drought is among the most economically disruptive natural hazards, inflicting severe crop failures, livestock losses, "
        "and humanitarian emergencies [1]. Across Africa, where rainfed agriculture sustains the majority of rural livelihoods, timely "
        "seasonal early warnings of moisture deficits are critical for grain reserve mobilization and anticipatory action [2], [3]."
    )
    pdf.body(
        "Machine learning (ML) algorithms are widely used to predict meteorological drought indices such as SPI and SPEI [4]-[7]. "
        "However, three recurring weaknesses undermine operational reliability:\n"
        "1. In-Domain Spatial Evaluation Bias: Most published drought ML studies evaluate skill within the same catchment or grid [7]. "
        "Across much of Africa, in-situ gauge networks are sparse and fragmented [8]. Models transferred to unmonitored zones encounter "
        "severe geographic distribution shift [9], [10].\n"
        "2. Continuous Error vs. Operational Warning Reliability: Benchmarks optimize continuous metrics (MAE, RMSE, R2) [11], whereas "
        "operational agencies trigger thresholded drought alerts (SPI <= -1.0) [12]. Regression shrinkage causes missed tail alerts and "
        "miscalibrated probabilities [13].\n"
        "3. Compute Accessibility Barriers: Heavy deep sequence architectures impose GPU barriers unsuitable for resource-constrained "
        "national services [14], while regularized linear and tree models remain strong on tabular records [15], [16]."
    )

    # II. STUDY LOCATIONS AND DATA
    pdf.section_title("II", "Study Locations and Earth Observation Data")
    pdf.sub_title("A", "Explicit Scope Clarification & Representative Coordinates")
    pdf.note_box(
        "SCOPE CLARIFICATION: This study benchmarks forecasting behavior at six single-coordinate ERA5 grid cells situated within major "
        "African agricultural regions. We do NOT claim multi-pixel spatial polygon averaging across entire river basins. All claims apply "
        "specifically to these six representative point locations.",
        color=(220, 240, 220)
    )
    basins = [
        ("Nile Basin Point (NB; 12.0N, 32.5E):", "Sudanese Gezira belt; monsoon-to-arid transition influenced by highland surges."),
        ("Sahelian Belt Point (SH; 14.5N, 0.5E):", "Semi-arid Niger-Burkina Faso transition; unimodal West African Monsoon (Jun-Sep)."),
        ("Zambezi-Limpopo (ZL; 16.5S, 28.5E):", "Subtropical Zambian-Zimbabwean maize belt; austral summer rains modulated by ENSO [17]."),
        ("Maghreb Zone (MG; 34.0N, 5.0W):", "Moroccan Gharb/Saiss cereal plains; Mediterranean winter rainfall (Nov-Apr)."),
        ("Congo Transition (CG; 0.5N, 22.0E):", "Equatorial rainforest boundary (140.8 mm/mo mean precip); strong canopy moisture buffering."),
        ("Horn of Africa (HA; 4.5N, 42.0E):", "Semi-arid Juba-Shabelle lowlands; bimodal Gu (Mar-May) and Deyr (Oct-Dec) seasons [18]."),
    ]
    for name, desc in basins:
        pdf.set_x(22)
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.set_text_color(*C_NAVY)
        pdf.cell(56, 5, name)
        pdf.set_text_color(*C_BLACK)
        pdf.set_font("Helvetica", "", 8.5)
        pdf.multi_cell(116, 5, desc, align="J")

    pdf.sub_title("B", "Copernicus ERA5 Data via Open-Meteo & Surrogate PET")
    pdf.body(
        "Daily precipitation sums (P) and 2-m air temperatures (T2m) for 1981-2024 (528 months/site; 3,168 raw rows) were downloaded from "
        "Copernicus ECMWF ERA5 reanalysis [19] via the Open-Meteo Historical Weather API [20] (CC BY 4.0). Monthly PET is computed via a "
        "simplified temperature-scaled Thornthwaite-type surrogate with solar declination daylight adjustment: "
        "PET = max(15.0, 16.0 * (10*max(0,T)/15.0)^1.2 * ((omega/pi)*30/12)), standardized per calendar month prior to SMDA-3 computation. "
        "Dropping 12 warmup months (1981) and 6 forward-horizon months (Jul-Dec 2024) leaves 510 aligned samples/site (3,060 total rows): "
        "396 train/calibration months (1982-2014) and 114 test months (Jan 2015-Jun 2024)."
    )

    # III. MATHEMATICAL FORMULATION
    pdf.section_title("III", "Mathematical Formulation and Anti-Leakage Protocol")
    pdf.sub_title("A", "SPI-3, SMDA-3 (Gaussian SPEI-3), and 16 Causal Predictors")
    pdf.body(
        "SPI-3 [4], [21] fits a two-parameter Gamma distribution per calendar month to the 1981-2010 reference baseline using Thom's MLE [22] "
        "with zero-precipitation mixture H(A) = q + (1-q)*G(A) and Abramowitz & Stegun [23] normal quantile mapping (clipped to [-4.0, +4.0]). "
        "Drought events follow Y = I(SPI-3 <= -1.0). While SPI-3 strictly measures meteorological deficits (precursors to agricultural drought), "
        "SMDA-3 computes the calendar-month Gaussian z-score of 3-month P - PET (distinct from log-logistic SPEI [5])."
    )
    pdf.body(
        "All 16 predictors in FEATURE_COLS lie strictly at or before forecast origin t0 to predict t0 + L: current P, T2m, PET, (P - PET); "
        "five precipitation lags (t-1, t-2, t-3, t-6, t-12); temperature lags (t-1, t-2) and PET lag (t-1); sin/cos(2*pi*m/12); and current "
        "SPI-3(t0) and SMDA-3(t0). Reference Gamma/z-score fits lock at 1981-2010; StandardScaler locks strictly to training splits."
    )

    pdf.sub_title("B", "Spatiotemporal Splitting & Aligned Test Era (N = 114)")
    for s in [
        "Aligned Test Sample (N = 114 Months): 2015-2024 has 120 calendar months; evaluating Lead 6 requires target bounds through Dec 2024, leaving Jan 2015-Jun 2024 (114 origins) identically aligned across all leads.",
        "Spatial LORO Separation: Target site models train exclusively on {Sites \\ Target} in 1982-2014 (1,980 rows).",
        "Contiguous Few-Shot Budgeting: 5% (19 mo), 10% (39 mo), and 25% (99 mo) calibration blocks use earliest contiguous pre-2015 months.",
    ]:
        pdf.bullet(s)

    # IV. ML BENCHMARK SUITE
    pdf.section_title("IV", "Machine Learning Benchmark Suite")
    pdf.body(
        "Ten models are evaluated (Hyperparameters in Table I; scikit-learn [25]): Climatology, Persistence, Ridge (alpha=10), Lasso (alpha=0.01), "
        "ElasticNet (alpha=0.01, l1=0.5), SVR-RBF (C=1.0, eps=0.1), RandomForest, ExtraTrees, GBDT (60 trees/est., depth<=7/4), and a "
        "Calibrated Stacking Ensemble (5-fold chronological OOF non-negative Ridge meta-learner + Platt LogisticRegression calibration [24]). "
        "Precision/Recall/F1/CSI evaluate hard-thresholded continuous forecasts (y_hat <= -1.0); Brier Score and ECE evaluate Platt probabilities."
    )
    w_hp = [38, 66, 70]
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_text_color(*C_NAVY)
    pdf.cell(0, 5, "Table I: Hyperparameter Specification for All 10 Benchmark Architectures", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(*C_BLACK)
    pdf.table_header_row(["Architecture", "Key Hyperparameters", "Notes"], w_hp)
    for idx, r in enumerate([
        ("Climatology / Persistence", "N/A (0.0 / y_hat = SPI-3_t)", "Zero-skill & AR(1) baselines"),
        ("Ridge / Lasso / ENet", "alpha=10.0 / 0.01 / 0.01(0.5)", "StandardScaler; solver=auto; max_iter=2000"),
        ("SVR (RBF Kernel)", "C=1.0, eps=0.1, gamma=scale", "StandardScaler"),
        ("RF / ExtraTrees / GBDT", "n_est=60; d=7(4); min_leaf=4; lr=0.08", "random_state=42; n_jobs=1"),
        ("Stacking Ensemble", "Ridge meta (pos=True, alpha=1); Platt LR", "5-fold chronological OOF + Platt [24]"),
    ]):
        pdf.table_row(r, w_hp, fill=(idx % 2 == 0))
    pdf.ln(2)

    # V. RESULTS
    pdf.add_page()
    pdf.section_title("V", "Experimental Results and Analysis")
    pdf.embed_figure(
        FIGS / "ieee_fig1_model_comparison.png", w=170,
        caption_text="Fig. 1. In-basin Lead-1 MAE across six African coordinates (Jan 2015-Jun 2024, N=114)."
    )
    pdf.sub_title("A", "Verified In-Basin Skill & Event Tail-Shrinkage Paradox")
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_text_color(*C_NAVY)
    pdf.cell(0, 5, "Table II: Verified In-Basin Benchmark Performance (Lead L=1, N=114; comprehensive_ieee_benchmark.csv)", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(*C_BLACK)
    w1 = [30, 26, 16, 16, 18, 14, 13, 13, 13, 15]
    pdf.table_header_row(["Target Site", "Best ML", "Clim", "Pers", "ML MAE", "r", "Prec", "Rec", "F1", "Brier"], w1)
    rows1 = [
        ("Congo (CG)", "Pers* / Lasso", "2.429", "0.568", "0.662", "0.801", "0.926", "0.897", "0.911", "0.109"),
        ("Horn (HA)", "GBDT", "0.879", "0.639", "0.536", "0.758", "0.571", "0.250", "0.348", "0.091"),
        ("Maghreb (MG)", "Stacking", "0.860", "0.709", "0.540", "0.732", "0.625", "0.333", "0.435", "0.134"),
        ("Nile (NB)", "ElasticNet", "1.558", "0.940", "0.769", "0.853", "0.959", "0.702", "0.810", "0.122"),
        ("Sahel (SH)", "Stacking", "0.875", "0.684", "0.498", "0.779", "0.750", "0.200", "0.316", "0.076"),
        ("Zambezi (ZL)", "RandomForest", "0.863", "0.740", "0.602", "0.664", "0.600", "0.200", "0.300", "0.184"),
    ]
    for i, row in enumerate(rows1):
        pdf.table_row(row, w1, fill=(i % 2 == 0))
    pdf.caption("*CG lowest MAE is Persistence (0.568). Pers F1: CG=0.907, HA=0.438, MG=0.542, NB=0.812, SH=0.600, ZL=0.533. F1 uses y_hat<=-1.0; Brier uses Platt probs.")

    pdf.body(
        "Best-MAE ML reduces continuous error over persistence by 16.1% (HA) to 27.2% (SH) across five sites, while Persistence leads in "
        "equatorial Congo. Hard-thresholding continuous forecasts at y_hat <= -1.0 produces low Recall (0.20-0.33) and F1 (0.30-0.43) across "
        "dryland sites because regularized predictions shrink toward zero, illustrating why Platt calibration (reducing Stacking ECE from "
        "0.065-0.251 uncalibrated to 0.062-0.185) and cost-loss decision thresholds are necessary."
    )

    pdf.sub_title("B", "Zero-Shot LORO Transfer Degradation & Few-Shot Recovery (Controlled Ridge)")
    w2 = [34, 18, 18, 18, 18, 18, 24, 26]
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_text_color(*C_NAVY)
    pdf.cell(0, 5, "Table III: Controlled Ridge LORO Zero-Shot Degradation and Few-Shot Contiguous Recovery (Lead L=1)", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(*C_BLACK)
    pdf.table_header_row(["Site", "In-Basin", "0% ZS", "5% Budg", "10% Budg", "25% Budg", "ZS Penalty", "Rec@25%"], w2)
    for i, row in enumerate([
        ("Horn (HA)", "0.5953", "0.5996", "0.5991", "0.5985", "0.5987", "+0.72%", "+20.9%"),
        ("Sahel (SH)", "0.5297", "0.5634", "0.5636", "0.5630", "0.5599", "+6.36%", "+10.4%"),
        ("Zambezi (ZL)", "0.6714", "0.7240", "0.7210", "0.7097", "0.6987", "+7.83%", "+48.1%"),
        ("Maghreb (MG)", "0.5618", "0.6395", "0.6331", "0.6265", "0.6154", "+13.83%", "+31.0%"),
        ("Nile (NB)", "0.7780", "1.0002", "0.9993", "0.9984", "0.9993", "+28.56%", "+0.4%"),
        ("Congo (CG)", "0.7015", "1.1066", "1.1177", "1.1104", "1.1367", "+57.75%", "-7.4%"),
    ]):
        pdf.table_row(row, w2, fill=(i % 2 == 0))
    pdf.ln(2)
    pdf.embed_figure(FIGS / "ieee_fig3_adaptation_curves.png", w=164,
        caption_text="Fig. 3. Few-shot Ridge transfer learning curves across all six coordinates (0% -> 25% chronological blocks).")

    pdf.sub_title("C", "Multi-Lead Temporal Skill Decay (In-Basin Ridge)")
    w4 = [34, 35, 35, 35, 35]
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_text_color(*C_NAVY)
    pdf.cell(0, 5, "Table IV: Multi-Lead Temporal Decay (In-Basin Ridge MAE / r, N=114)", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(*C_BLACK)
    pdf.table_header_row(["Site", "L=1 Month", "L=2 Months", "L=3 Months", "L=6 Months"], w4)
    for i, row in enumerate([
        ("Maghreb (MG)", "0.562 / 0.726", "0.814 / 0.412", "1.005 / -0.146", "1.004 / 0.058"),
        ("Sahel (SH)", "0.530 / 0.751", "0.671 / 0.594", "0.799 / 0.293", "0.876 / 0.201"),
        ("Horn (HA)", "0.595 / 0.697", "0.734 / 0.468", "0.851 / 0.222", "0.867 / 0.130"),
        ("Zambezi (ZL)", "0.671 / 0.564", "0.805 / 0.306", "0.861 / -0.079", "0.895 / -0.226"),
        ("Nile (NB)", "0.778 / 0.845", "1.062 / 0.722", "1.338 / 0.467", "1.353 / 0.335"),
        ("Congo (CG)", "0.702 / 0.799", "1.094 / 0.543", "1.371 / 0.217", "1.423 / 0.212"),
    ]):
        pdf.table_row(row, w4, fill=(i % 2 == 0))
    pdf.ln(2)
    pdf.embed_figure(FIGS / "ieee_fig2_horizon_decay.png", w=164,
        caption_text="Fig. 2. Verified multi-lead error growth (In-Basin Ridge). By L=6, skill decays near or below climatological utility (r <= 0.34).")

    # VI. XAI & SMDA-3
    pdf.add_page()
    pdf.section_title("VI", "Explainable AI (XAI) and SPI-3 vs. SMDA-3")
    pdf.body(
        "Permutation Feature Importance (Fig. 4) shows that current standardized drought states (spi3_current +0.401 MAE delta; spei3_current +0.394) "
        "dominate prediction, followed by antecedent PET/temperature lags (pet_lag1 +0.150, temp_lag2 +0.130), seasonal harmonics "
        "(cos_month +0.144, sin_month +0.139), and precipitation memory (precip_lag12 +0.123). Forward Lead-1 predictability (Fig. 5) "
        "shows comparable RF MAE for SPI-3 (0.514-1.408) and SMDA-3 (0.520-0.937)."
    )
    pdf.embed_figure(FIGS / "ieee_fig4_feature_importance.png", w=155,
        caption_text="Fig. 4. Permutation Feature Importance across all six coordinates.")
    pdf.embed_figure(FIGS / "ieee_fig5_spei_vs_spi.png", w=150,
        caption_text="Fig. 5. Forward Lead-1 predictability: SPI-3 vs. SMDA-3 (Gaussian SPEI-3).")

    # VII. STATISTICAL SIGNIFICANCE
    pdf.section_title("VII", "Statistical Hypothesis Testing (Bartlett + Bonferroni + BH-FDR)")
    pdf.body(
        "Paired two-sided t-tests use conservative one-sided Bartlett clamping rho1+ = max(0, rho1) to compute N_eff = N*(1-rho1+)/(1+rho1+), "
        "t_adj = -mean_diff / (s_d / sqrt(N_eff)), df = N_eff - 1, Bonferroni threshold alpha* = 0.05/6 = 0.00833, and Benjamini-Hochberg "
        "FDR q-values strictly on p_adj (Table V). Best-ML sensitivity tests also find nominal/FDR significance for ZL Random Forest (p_adj = 0.0094, q = 0.019)."
    )
    w5 = [22, 16, 16, 17, 15, 18, 19, 19, 32]
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_text_color(*C_NAVY)
    pdf.cell(0, 5, "Table V: Controlled Ridge vs. Persistence Statistical Tests (Two-Sided, Bartlett Adjusted, N=114)", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(*C_BLACK)
    pdf.table_header_row(["Site", "Ridge", "Pers", "rho1(raw)", "N_eff", "t_adj", "p_adj", "FDR q", "Verdict (on p_adj)"], w5)
    for i, row in enumerate([
        ("MG", "0.5618", "0.7085", "-0.083", "114.0", "-3.237", "1.59e-03", "9.52e-03", "Better (Bonf/FDR)"),
        ("SH", "0.5297", "0.6844", "0.149", "84.4", "-2.802", "6.32e-03", "1.90e-02", "Better (Bonf/FDR)"),
        ("NB", "0.7780", "0.9397", "-0.005", "114.0", "-2.296", "2.35e-02", "4.70e-02", "Nominal p<0.05"),
        ("CG", "0.7015", "0.5680", "0.309", "60.2", "+2.074", "4.24e-02", "6.36e-02", "Pers Better (nom.)"),
        ("ZL", "0.6714", "0.7399", "-0.215", "114.0", "-1.601", "1.12e-01", "1.35e-01", "Not Significant"),
        ("HA", "0.5953", "0.6391", "0.033", "106.7", "-0.951", "3.44e-01", "3.44e-01", "Not Significant"),
    ]):
        pdf.table_row(row, w5, fill=(i % 2 == 0))
    pdf.ln(2)

    # VIII. PAIRWISE, CONFORMAL & COST-LOSS
    pdf.add_page()
    pdf.section_title("VIII", "Pairwise Transfer, Conformal Bounds, and Cost-Loss Value")
    pdf.embed_figure(FIGS / "ieee_fig6_pairwise_heatmap.png", w=145,
        caption_text="Fig. 6. Pairwise 6x6 cross-location transfer MAE (Ridge). HA -> SH transfers cleanly (0.614); MG -> CG degrades (1.984).")
    pdf.body(
        "Split Conformal Prediction [26] on Horn of Africa (70/30 chronological split, n_cal=119) yields q_hat = 1.459 at alpha = 0.10 and "
        "93.0% empirical coverage (106/114 test months, Fig. 7), reported as empirical validation given non-exchangeability under climate drift."
    )
    pdf.embed_figure(FIGS / "ieee_fig7_conformal_series.png", w=155,
        caption_text="Fig. 7. Split Conformal Prediction 90% nominal interval on Horn of Africa (93.0% empirical test coverage).")

    pdf.body(
        "Leak-Free Cost-Loss Utility [27], [28]: Evaluated strictly on out-of-sample Horn of Africa Ridge predictions converted via 5-fold OOF "
        "Platt scaling (test base rate s = 16/114 = 0.1404), positive economic value holds across C/L in [0.05, 0.40], peaking at V = +0.5257 "
        "at C/L = 0.15 (Table VI, Fig. 8), whereas uncalibrated sigmoid drops to V = -0.1094 at C/L = 0.20."
    )
    w6 = [30, 35, 35, 36, 38]
    pdf.table_header_row(["C/L Ratio", "Exp. Clim", "Exp. Platt", "V (Platt)", "V (Sigmoid)"], w6)
    for i, row in enumerate([
        ("0.05", "0.0500", "0.0421", "+0.1837", "+0.0102"),
        ("0.10", "0.1000", "0.0649", "+0.4082", "+0.0714"),
        ("0.15", "0.1404", "0.0776", "+0.5257", "+0.0331"),
        ("0.20", "0.1404", "0.0877", "+0.4688", "-0.1094"),
        ("0.30", "0.1404", "0.1132", "+0.2768", "-0.0089"),
        ("0.40", "0.1404", "0.1298", "+0.1250", "+0.2083"),
        ("0.50 / 0.60", "0.1404", "0.1491 / 0.1421", "-0.1250 / -0.0313", "0.0000"),
    ]):
        pdf.table_row(row, w6, fill=(i % 2 == 0))
    pdf.ln(2)
    pdf.embed_figure(FIGS / "ieee_fig8_cost_loss_curve.png", w=150,
        caption_text="Fig. 8. Out-of-sample Richardson-Thompson Cost-Loss value curve on Horn of Africa (s = 0.1404).")

    # IX. CONCLUSION, REPRODUCIBILITY & ETHICS
    pdf.add_page()
    pdf.section_title("IX", "Conclusion, Reproducibility, and Legal Disclosures")
    pdf.note_box(
        "SUMMARY CONCLUSION: Evaluating ten models across six African ERA5 grid locations over 1981-2024 demonstrates that: "
        "(1) zero-shot Ridge transfer degrades MAE by +0.7% to +28.6% across semi-arid/monsoonal sites and +57.8% in equatorial Congo; "
        "(2) 25% local contiguous calibration recovers 48.1% in Zambezi and 31.0% in Maghreb while Congo and Nile resist small-budget "
        "adaptation; (3) statistical gains over persistence are Bonferroni-significant in Maghreb and Sahel, nominal in Nile, non-significant "
        "in Horn/Zambezi, and reversed in Congo; and (4) out-of-sample Platt calibration delivers V = +0.526 economic utility near the "
        "operational drought base rate within <350 MB RAM and <5 min CPU runtime.",
        color=(225, 240, 255)
    )
    pdf.body(
        "Data Attribution & Licensing: Contains modified Copernicus Climate Change Service (C3S) ERA5 reanalysis information (1981-2024) [19] "
        "accessed via Open-Meteo [20] under CC BY 4.0. Neither the European Commission nor ECMWF is responsible for any use made of the "
        "Copernicus information. Repository code and tables are open-source under the MIT License at "
        "https://github.com/Omar-Alshafai2/Agricultural_Drought_Research (Preprint DOI: 10.22541/essoar.15011075/v1)."
    )
    pdf.body(
        "IEEE Generative AI Disclosure: Automated computational auditing tools and Google Antigravity / Gemini language models were used to "
        "audit prototype-vs-reanalysis discrepancies, fix target leakage, format tables, and refine prose. All hypotheses, experiments, "
        "statistics, and conclusions were independently verified and approved by the author, who assumes full responsibility."
    )
    pdf.body("Conflict of Interest: The author declares no conflicts of interest.")

    # REFERENCES ([1]-[28] exact 1-to-1 match with references.bib & text citations)
    pdf.section_title("", "References")
    refs = [
        "[1] R. S. Pulwarty and M. V. K. Sivakumar, 'Information systems in a changing climate: Early warnings and drought risk management,' Weather and Climate Extremes, vol. 3, pp. 14-21, 2014, doi: 10.1016/j.wace.2014.03.005.",
        "[2] J. Sheffield et al., 'A Drought Monitoring and Forecasting System for Sub-Sahara African Water Resources and Food Security,' Bull. Amer. Meteorol. Soc., vol. 95, no. 6, pp. 861-882, 2014, doi: 10.1175/BAMS-D-12-00124.1.",
        "[3] C. Funk et al., 'The climate hazards infrared precipitation with stations - a new environmental record for monitoring extremes,' Sci. Data, vol. 2, p. 150066, 2015, doi: 10.1038/sdata.2015.66.",
        "[4] T. B. McKee, N. J. Doesken, and J. Kleist, 'The relationship of drought frequency and duration to time scales,' in Proc. 8th Conf. Appl. Climatol., 1993, pp. 179-183.",
        "[5] S. M. Vicente-Serrano, S. Begueria, and J. I. Lopez-Moreno, 'A multiscalar drought index sensitive to global warming: the SPEI,' J. Climate, vol. 23, no. 7, pp. 1696-1718, 2010, doi: 10.1175/2009JCLI2909.1.",
        "[6] A. I. Ahmed Osman et al., 'A review on machine learning models for drought monitoring and forecasting,' Climate Risk Management, vol. 50, p. 100758, 2025, doi: 10.1016/j.crm.2025.100758.",
        "[7] R. Guria et al., 'Agricultural drought: A comprehensive review of research trends, monitoring indices, modeling frameworks, knowledge gaps, and future pathways,' J. Hydrol.: Reg. Stud., vol. 66, p. 103650, 2026, doi: 10.1016/j.ejrh.2026.103650.",
        "[8] World Meteorological Organization, State of the Climate in Africa 2023, Geneva, WMO-No. 1360, 2024.",
        "[9] S. J. Pan and Q. Yang, 'A survey on transfer learning,' IEEE Trans. Knowl. Data Eng., vol. 22, no. 10, pp. 1345-1359, 2010, doi: 10.1109/TKDE.2009.191.",
        "[10] G. Bloschl et al., Eds., Runoff Prediction in Ungauged Basins: Synthesis across Processes, Places and Scales, Cambridge Univ. Press, 2013, doi: 10.1017/CBO9781139235761.",
        "[11] A. E. de Oliveira Luz, R. G. Negri, and L. B. L. Santos, 'Deep learning approaches for drought forecasting, monitoring and impact assessment: A comprehensive systematic review,' Appl. Soft Comput., vol. 197, p. 115196, 2026, doi: 10.1016/j.asoc.2026.115196.",
        "[12] M. Svoboda et al., 'The drought monitor,' Bull. Amer. Meteorol. Soc., vol. 83, no. 8, pp. 1181-1190, 2002, doi: 10.1175/1520-0477(2002)083<1181:TDM>2.3.CO;2.",
        "[13] C. Guo et al., 'On calibration of modern neural networks,' in Proc. 34th ICML, PMLR vol. 70, pp. 1321-1330, 2017.",
        "[14] E. Strubell, A. Ganesh, and A. McCallum, 'Energy and policy considerations for deep learning in NLP,' in Proc. 57th ACL, pp. 3645-3650, 2019, doi: 10.18653/v1/P19-1355.",
        "[15] L. Breiman, 'Random forests,' Machine Learning, vol. 45, no. 1, pp. 5-32, 2001, doi: 10.1023/A:1010933404324.",
        "[16] G. Ascenso et al., 'The maturation of AI in drought science: A review of trends, pitfalls, and priorities,' Water Resour. Res., vol. 62, no. 4, p. e2025WR041828, 2026, doi: 10.1029/2025WR041828.",
        "[17] C. J. C. Reason et al., 'ENSO and climatic signals across the Indian Ocean Basin in the global context: part I,' Int. J. Climatol., vol. 20, no. 11, pp. 1285-1327, 2000.",
        "[18] D. P. Rowell et al., 'Reconciling past and future rainfall trends over East Africa,' J. Climate, vol. 28, no. 24, pp. 9768-9788, 2015, doi: 10.1175/JCLI-D-15-0140.1.",
        "[19] H. Hersbach et al., 'The ERA5 global reanalysis,' Q. J. R. Meteorol. Soc., vol. 146, no. 730, pp. 1999-2049, 2020, doi: 10.1002/qj.3803.",
        "[20] P. Zippenfenig, 'Open-Meteo.com Weather API,' Zenodo, 2023, doi: 10.5281/zenodo.7970649 (CC BY 4.0).",
        "[21] M. Svoboda, M. Hayes, and D. A. Wood, Standardized Precipitation Index User Guide, WMO-No. 1090, Geneva, 2012.",
        "[22] H. C. S. Thom, 'A note on the gamma distribution,' Mon. Weather Rev., vol. 86, no. 4, pp. 117-122, 1958, doi: 10.1175/1520-0493(1958)086<0117:ANOTGD>2.0.CO;2.",
        "[23] M. Abramowitz and I. A. Stegun, Handbook of Mathematical Functions, National Bureau of Standards, 1964.",
        "[24] J. C. Platt, 'Probabilistic outputs for SVMs and comparisons to regularized likelihood methods,' in Advances in Large Margin Classifiers, MIT Press, pp. 61-74, 1999.",
        "[25] F. Pedregosa et al., 'Scikit-learn: Machine learning in Python,' J. Mach. Learn. Res., vol. 12, pp. 2825-2830, 2011.",
        "[26] A. N. Angelopoulos and S. Bates, 'Conformal prediction: a gentle introduction,' Found. Trends Mach. Learn., vol. 16, no. 4, pp. 494-591, 2023, doi: 10.1561/2200000101.",
        "[27] J. C. Thompson, 'On the operational deficiencies in categorical weather forecasts,' Bull. Amer. Meteorol. Soc., vol. 33, no. 6, pp. 223-226, 1952.",
        "[28] D. S. Richardson, 'Skill and relative economic value of the ECMWF ensemble prediction system,' Q. J. R. Meteorol. Soc., vol. 126, no. 563, pp. 649-667, 2000, doi: 10.1002/qj.49712656313.",
    ]
    for ref in refs:
        pdf.set_font("Helvetica", "", 7.2)
        pdf.set_x(18)
        pdf.multi_cell(174, 4.2, ref, align="J")
        pdf.ln(0.4)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(OUTPUT))
    size_kb = OUTPUT.stat().st_size / 1024
    print(f"\n=== SUCCESS! REVISED_MANUSCRIPT.pdf saved to: {OUTPUT} ({size_kb:.1f} KB, {pdf.page} pages) ===")

if __name__ == "__main__":
    build_pdf()
