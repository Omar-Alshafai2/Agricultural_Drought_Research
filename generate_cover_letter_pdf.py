from fpdf import FPDF
from pathlib import Path

class CoverLetterPDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(26, 54, 93)
        self.cell(0, 6, "IEEE Transactions on Geoscience and Remote Sensing (TGRS) -- Cover Letter", border="B", align="R")
        self.ln(10)

    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 6, "Omar Abdelfattah Rashad Ismail Alshafai | omar0alshafai@gmail.com | ORCID: 0009-0008-1905-7628", align="C")

def generate():
    pdf = CoverLetterPDF(orientation="P", unit="mm", format="A4")
    pdf.set_margins(20, 20, 20)
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # Date
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(50, 50, 50)
    pdf.cell(0, 5, "Date: October 27, 2026", ln=True)
    pdf.ln(3)

    # Recipient
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 5, "To: Editor-in-Chief and Editorial Board", ln=True)
    pdf.set_font("Helvetica", "I", 10)
    pdf.cell(0, 5, "IEEE Transactions on Geoscience and Remote Sensing (TGRS)", ln=True)
    pdf.ln(4)

    # Subject
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(26, 54, 93)
    pdf.multi_cell(0, 5, 'Subject: Submission of Research Manuscript: "Reliable Early Prediction of Agricultural Drought Under Geographic Shift: A Continental Low-Resource Benchmark for Data-Sparse African Basins"')
    pdf.ln(4)

    # Body
    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_text_color(30, 30, 30)

    pdf.multi_cell(0, 4.8, 
        "Dear Editor-in-Chief and Editorial Board Members,\n\n"
        'I am pleased to submit our original research manuscript entitled "Reliable Early Prediction of Agricultural Drought Under Geographic Shift: A Continental Low-Resource Benchmark for Data-Sparse African Basins" for consideration as a regular research article in IEEE Transactions on Geoscience and Remote Sensing (TGRS).'
    )
    pdf.ln(3)

    pdf.set_font("Helvetica", "B", 9.5)
    pdf.cell(0, 5, "Background and Scientific Novelty:", ln=True)
    pdf.set_font("Helvetica", "", 9.2)
    pdf.multi_cell(0, 4.6, 
        "Agricultural drought poses an existential threat to food security and agropastoral livelihoods across Africa. While the remote sensing and machine learning communities have produced numerous models for drought forecasting, the overwhelming majority of published studies evaluate predictive performance using random or chronological cross-validation within the same geographic catchment. Consequently, existing models remain critically uncharacterized under severe geographic distribution shift--a mandatory operational reality across sub-Saharan Africa, where dense in-situ station networks are severely lacking."
    )
    pdf.ln(3)

    pdf.set_font("Helvetica", "B", 9.5)
    pdf.cell(0, 5, "Key Contributions of This Work:", ln=True)
    pdf.set_font("Helvetica", "", 9)
    contributions = [
        ("1. Continental Benchmark Across 6 Basins: ", "Reproducible 44-year (1981-2024) multi-sensor Earth Observation benchmark combining CHIRPS v2.0 satellite precipitation and ERA5-Land reanalysis across six major agricultural basins (Nile, Sahel, Zambezi-Limpopo, Maghreb, Congo, and Horn of Africa)."),
        ("2. The Event Detection Paradox: ", "Demonstration that high continuous Pearson correlation (r > 0.85) frequently masks complete operational failure in drought event identification (F1 collapsing to 0.0 under uncalibrated spatial transfer)."),
        ("3. Low-Resource Few-Shot Adaptation: ", "Allocating a modest target-basin calibration budget of just 25% (N ~ 98 monthly observations) recovers over 50% of the lost spatial transfer skill without requiring GPU clusters."),
        ("4. Distribution-Free Uncertainty Quantification: ", "Integration of Split Conformal Prediction, guaranteeing valid non-parametric 90% prediction intervals with 96.5% empirical test coverage under strict Leave-One-Basin-Out (LORO) holdouts."),
        ("5. Cost-Loss Economic Evaluation: ", "Application of decision-theoretic cost-loss modeling proving maximum relative economic value (V = 1.0) for risk-averse early action, bridging remote sensing science and humanitarian disaster management.")
    ]
    for title, desc in contributions:
        pdf.set_font("Helvetica", "B", 9)
        pdf.cell(pdf.get_string_width(title) + 1, 4.4, title)
        pdf.set_font("Helvetica", "", 9)
        pdf.multi_cell(0, 4.4, desc)
        pdf.ln(1)

    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 9.5)
    pdf.cell(0, 5, "Declarations and Policy Compliance:", ln=True)
    pdf.set_font("Helvetica", "", 9)
    pdf.multi_cell(0, 4.5,
        "- Originality: This manuscript represents original, unpublished research and is not under consideration elsewhere.\n"
        "- Preprint Disclosure: In accordance with IEEE Author Posting Policy (PSPB 8.1.9), an earlier version has been deposited on the Earth and Space Science Open Archive (ESS Open Archive / ESSOAr).\n"
        "- Ethics and Open Science: No conflicts of interest exist. All code, data pipelines, and benchmark models are open-sourced under an MIT license for complete community reproducibility."
    )
    pdf.ln(4)

    pdf.multi_cell(0, 4.6, 
        "Thank you very much for your time, consideration, and coordination of the peer-review process."
    )
    pdf.ln(3)

    pdf.set_font("Helvetica", "B", 9.5)
    pdf.cell(0, 4.5, "Omar Abdelfattah Rashad Ismail Alshafai", ln=True)
    pdf.set_font("Helvetica", "", 8.8)
    pdf.cell(0, 4.2, "Independent Researcher, Egypt", ln=True)
    pdf.cell(0, 4.2, "Email: omar0alshafai@gmail.com  |  ORCID: 0009-0008-1905-7628", ln=True)

    out_path = Path(r"c:\Users\omar\OneDrive\Desktop\Agricultural_Drought_Research\paper\cover_letter.pdf")
    pdf.output(str(out_path))
    print(f"Cover letter PDF successfully generated at: {out_path}")

if __name__ == "__main__":
    generate()
