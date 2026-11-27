# AI Disclosure, Data Licensing, and Publication Ethics Compliance

**Author:** Omar Abdelfattah Rashad Ismail Alshafai (ORCID: `0009-0008-1905-7628`)  
**Target Journal:** *Earth Science Informatics* (Springer Nature) — Q1, Subscription Track (\$0 APC)

---

## 1. Third-Party Earth Observation Data Licensing & Attribution

### Copernicus ECMWF ERA5 via Open-Meteo Historical Weather API
All meteorological precipitation and 2-m air temperature series (1981–2024) used in this study originate from the Copernicus Climate Change Service (C3S) ERA5 reanalysis (Hersbach et al., 2020) accessed via the **Open-Meteo Historical Weather Archive API** (`https://archive-api.open-meteo.com/v1/archive`; Zippenfenig, 2023, `doi:10.5281/zenodo.7970649`).

- **Open-Meteo Attribution License:** Creative Commons Attribution 4.0 International (**CC BY 4.0**).
- **Mandatory Copernicus / ECMWF Notice (included in manuscript Declarations, `README.md`, and `fetch_real_satellite_data.py`):**
  > *Contains modified Copernicus Climate Change Service (C3S) ERA5 reanalysis information (1981–2024). Neither the European Commission nor ECMWF is responsible for any use made of the Copernicus information.*

### Original Code & Derived Benchmark Tables
- All original Python scripts (`REVISED_SOURCE_CODE/*.py`, root build/table scripts) and reconciled CSV benchmark artifacts are released by the author under the permissive **MIT License** ([LICENSE](LICENSE)).

---

## 2. Springer Nature Generative AI Disclosure

In full compliance with **Springer Nature** editorial policy on Generative AI-assisted copy editing and software verification:

- **Tools Used:** Automated Python auditing/verification scripts and Google Antigravity / Gemini language models.
- **Permitted Assistance Scope:** Detecting target leakage in secondary frontier scripts, checking cross-table/cross-figure consistency, fixing LaTeX/BibTeX syntax and typography, updating submission scripts, and polishing English prose.
- **Human Scientific Ownership & Verification:** All research hypotheses, data extraction runs, mathematical formulations, model configurations, statistical evaluations, and final scientific interpretations (including reporting negative results in Congo and non-significant differences in Zambezi/Horn) were executed deterministically on local hardware and independently verified by the human author, who assumes sole accountability for all content.

---

## 3. Prior Preprint, Pre-Submission Exclusivity, and Plagiarism/Fabrication Audit

- **Prior Preprint Disclosure:** A preliminary unrevised working draft of this research was posted on ESS Open Archive (`DOI: 10.22541/essoar.15011075/v1`). Consistent with Springer Nature preprint policy, this preprint is explicitly disclosed in the manuscript title header/Declarations and the *Earth Science Informatics* cover letter. This revised submission supersedes v1 with corrected Open-Meteo ERA5 provenance, removed synthetic artifacts (`centroid_validation.csv`), leak-free OOF Platt cost-loss evaluation, and reconciled statistics.
- **Simultaneous Submission Prohibition:** Springer Nature prohibits submitting a manuscript concurrently under review at another journal. Any earlier submission or inactive draft at another venue **must be confirmed withdrawn/closed** before uploading to Editorial Manager (`https://www.editorialmanager.com/esinf/`).
- **Zero-Fabrication & Honesty Commitment:** Unverified basin-wide centroid correlations present in earlier scratch drafts were deleted cleanly; conformal coverage ($93.0\%$) is stated strictly as empirical validation under temporal non-stationarity; statistical verdicts reflect Bonferroni/FDR corrections on conservative Bartlett autocorrelation-adjusted $p$-values; and all non-significant or persistence-favored regimes (Congo, Horn, Zambezi) are reported prominently.
