"""
Generate IEEE JSTARS submission cover letter PDF (paper/cover_letter.pdf)
matching paper/cover_letter.md and the verified REVISED_MANUSCRIPT.pdf results.
"""
from fpdf import FPDF


def clean(s):
    return (
        s.replace("\u2014", "--")
        .replace("\u2013", "-")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2264", "<=")
        .replace("\u00b0", " deg ")
    )


class CoverLetterPDF(FPDF):
    def header(self):
        pass

    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 8, f"Cover Letter -- IEEE JSTARS Submission | Page {self.page_no()}", align="C")


def main():
    pdf = CoverLetterPDF(format="A4")
    pdf.set_auto_page_break(True, margin=15)
    pdf.add_page()

    # Header block
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(0, 51, 102)
    pdf.cell(0, 7, "Omar Abdelfattah Rashad Ismail Alshafai", ln=True)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_text_color(60, 60, 60)
    pdf.cell(0, 5, "Independent Researcher | Cairo, Egypt | E-mail: omar0alshafai@gmail.com | ORCID: 0009-0008-1905-7628", ln=True)
    pdf.ln(3)
    pdf.set_draw_color(0, 51, 102)
    pdf.set_line_width(0.6)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)

    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 5.5, "November 2026", ln=True)
    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 5.5, "To: Editor-in-Chief and Editorial Board", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 5.5, "IEEE Journal of Selected Topics in Applied Earth Observations and Remote Sensing (JSTARS)", ln=True)
    pdf.ln(4)

    pdf.set_font("Helvetica", "B", 10.5)
    pdf.multi_cell(
        0,
        5.5,
        "Subject: Submission of Original Research Manuscript -- \"Reliable Seasonal Prediction of Agricultural "
        "Drought Precursors Under Geographic Shift: A Multi-Location Benchmark Across Six African Basins\"",
    )
    pdf.ln(3)

    pdf.set_font("Helvetica", "", 10)
    paragraphs = [
        "Dear Editor-in-Chief,",
        (
            "I am pleased to submit the original research manuscript referenced above for consideration in "
            "IEEE JSTARS. While machine learning (ML) architectures routinely report strong in-domain correlation "
            "for drought prediction, operational deployments to data-sparse African zones face geographic "
            "distribution shift, tail-shrinkage paradoxes under thresholded warning rules, and uncalibrated "
            "decision probabilities. This work establishes a strictly leak-free, CPU-reproducible benchmark across "
            "44 years (1981-2024) of Copernicus ECMWF ERA5 reanalysis (accessed via the Open-Meteo Historical "
            "Weather Archive API under CC BY 4.0) at six representative agricultural coordinates spanning contrasting "
            "African hydroclimatic regimes (Congo, Horn of Africa, Maghreb, Nile, Sahel, and Zambezi-Limpopo)."
        ),
    ]
    for p in paragraphs:
        pdf.multi_cell(0, 5.2, clean(p))
        pdf.ln(2.5)

    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 6, "Key Scientific Findings and Reproducibility Highlights:", ln=True)
    pdf.set_font("Helvetica", "", 9.5)
    bullets = [
        "1. Transparent Single-Coordinate Scope: Ten architectures (Climatology, Persistence, Ridge, Lasso, ElasticNet, SVR-RBF, Random Forest, ExtraTrees, GBDT, and Calibrated Stacking) are benchmarked across 16 causal predictors strictly observed at forecast origin t0 over an aligned held-out test era (Jan 2015-Jun 2024, N = 114 months/site), running under <350 MB RAM and <5 min on standard CPU hardware.",
        "2. Quantified Geographic Domain Shift: Under strict Leave-One-Basin-Out (LORO) transfer with controlled Ridge (alpha=10.0), zero-shot Lead-1 MAE rises by +0.72% (Horn) to +28.56% (Nile) and +57.75% (equatorial Congo).",
        "3. Regime-Dependent Few-Shot Recovery & Horizon Decay: Contiguous 25% pre-2015 local calibration (N = 99 months) recovers 48.1% (Zambezi), 31.0% (Maghreb), 20.9% (Horn), and 10.4% (Sahel) of lost Ridge skill, whereas Nile (+0.4%) and Congo (-7.4%) resist small-budget linear adaptation. Lead-1 correlation decays by Lead 6 (r <= 0.34).",
        "4. Tail Shrinkage & Bartlett-Adjusted Hypothesis Tests: Continuous ML reduces MAE over persistence across five non-equatorial sites yet lowers hard-thresholded F1 (0.30-0.43 vs. 0.44-0.60 in four dryland sites). With Bonferroni adjustment (alpha* = 0.00833) on Bartlett-adjusted p-values, Ridge is significantly better in Maghreb (p_adj = 0.0016) and Sahel (p_adj = 0.0063), nominal in Nile (p_adj = 0.0235), non-significant in Zambezi/Horn, while persistence outperforms ML in humid Congo (p_adj = 0.0424).",
        "5. Empirical Conformal Bounds & Leak-Free Economic Utility: Split Conformal Prediction yields 93.0% empirical test coverage (106/114 months; 90% nominal target) on Horn of Africa, and strictly out-of-sample Platt-calibrated Ridge probabilities achieve positive Richardson-Thompson economic value over C/L in [0.05, 0.40] (peak V = 0.5257 near the 14.0% base rate), whereas uncalibrated sigmoid probabilities drop negative (V = -0.1094 at C/L = 0.20).",
    ]
    for b in bullets:
        pdf.multi_cell(0, 4.9, clean(b))
        pdf.ln(1.5)

    pdf.ln(1)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 6, "Submission Declarations, Preprint Disclosure & Open Science:", ln=True)
    pdf.set_font("Helvetica", "", 9.5)
    decls = (
        "An earlier preliminary draft was posted on ESS Open Archive (DOI: 10.22541/essoar.15011075/v1); "
        "this manuscript supersedes that draft with corrected data provenance, leak-free calibration pipelines, "
        "and reconciled statistics. It is not under simultaneous consideration elsewhere. The author declares no "
        "conflicts of interest. Copernicus C3S ERA5 / Open-Meteo (CC BY 4.0) attributions and an IEEE PSPB Generative "
        "AI disclosure appear in Section X. Full MIT-licensed scripts and benchmark CSVs are archived at "
        "https://github.com/Omar-Alshafai2/Agricultural_Drought_Research."
    )
    pdf.multi_cell(0, 4.9, clean(decls))
    pdf.ln(4)

    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 5.5, "Sincerely,", ln=True)
    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 5.5, "Omar Abdelfattah Rashad Ismail Alshafai", ln=True)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.cell(0, 5, "Independent Researcher, Cairo, Egypt | omar0alshafai@gmail.com", ln=True)

    pdf.output("paper/cover_letter.pdf")
    print("Generated paper/cover_letter.pdf successfully.")


if __name__ == "__main__":
    main()
