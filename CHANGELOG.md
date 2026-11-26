# Changelog & Forensic Reconciliation Log

## v2.0.0 — Reconciled IEEE JSTARS Submission Release (November 2026)

### Scientific & Anti-Leakage Fixes (`REVISED_SOURCE_CODE/`)
- **Eliminated Target Leakage in Cost-Loss Analysis (`advanced_frontiers.py`):** Replaced ground-truth target substitution in the Horn of Africa decision-value script with strictly out-of-sample `Ridge(alpha=10.0)` regression and 5-fold chronological out-of-fold (OOF) Platt scaling (`LogisticRegression`) trained solely on 1982–2014 (`n=396`). Removed zero-floor clamping so negative utility (`V = -0.1250` at `C/L = 0.50`, uncalibrated sigmoid `-0.1094` at `C/L = 0.20`) is reported transparently alongside positive calibrated value (`V = +0.5257` peak over `C/L in [0.05, 0.40]`).
- **Fixed Bartlett Statistical Testing & SMDA-3 Ablation (`explainability_and_stats.py`):**
  - Removed dead-code predictor bug and computed true ablation of antecedent `spei3_current` (`spei3_no_lag_mae` in `spei_vs_spi_comparison.csv`).
  - Applied one-sided Bartlett autocorrelation clamping $\hat{\rho}_1^+ = \max(0, \min(0.9, \hat{\rho}_1))$ so negative lag-1 correlation cannot artificially inflate effective sample size ($N_{\text{eff}} \le N$).
  - Standardized paired $t$-statistic sign to match `scipy.stats.ttest_rel` ($t < 0$ when ML MAE $<$ Persistence MAE) and applied Bonferroni ($\alpha^*=0.00833$) and Benjamini–Hochberg FDR ($q_{\text{FDR}}$) strictly on `p_value_autocorr_adj`.
  - Added `results/reconciled/statistical_significance_best_ml.csv` as sensitivity check alongside the controlled Ridge table (`statistical_significance.csv`).
- **Removed Synthetic Spatial Validation (`compute_tables.py`):** Permanently deleted fabricated `results/reconciled/centroid_validation.csv` and narrowed all geographic claims strictly to six single-coordinate ERA5 grid cells.

### Data Provenance, Attribution & Mathematical Precision
- **Open-Meteo & Copernicus C3S Attribution:** Explicitly documented that ERA5 daily variables (`1981–2024`, 3,168 monthly rows, 0 NaNs) are fetched via Open-Meteo (`archive-api.open-meteo.com/v1/archive`) under **CC BY 4.0** (`Zippenfenig 2023`, `Hersbach et al. 2020`), including the mandatory Copernicus/ECMWF non-endorsement notice.
- **PET Surrogate & SMDA-3 Clarification:** Explicitly documented the simplified temperature-scaled Thornthwaite-type surrogate (`den = 15.0`) and calendar-month Gaussian $z$-score definition (`SMDA-3`, coded as `spei3_current`), plus all `16` causal features in `FEATURE_COLS`.

### Figure, Table, Bibliography & Document Synchronization
- Regenerated all 8 figures (`results/figures/ieee_fig1..8.png`) directly from `results/reconciled/*.csv`, restoring Congo to Fig. 3, renaming Fig. 5 to SMDA-3, and plotting calibrated vs. uncalibrated curves in Fig. 8.
- Audited and verified all 28 entries in `references.bib` against publisher records (`WMO-No. 1090`, `WMO-No. 1360`, `Zippenfenig 2023`, `Thompson 1952`, `Richardson 2000`, `Thom 1958`, `Platt 1999`, `Abramowitz & Stegun 1964`, `Rowell 2015`, `Funk 2015`, `Strubell 2019`, etc.).
- Synchronized `paper/ieee_manuscript.tex`, `REVISED_MANUSCRIPT.pdf`, `paper/research_paper.pdf`, `REVISED_MANUSCRIPT.docx`, `paper/ieee_manuscript.md`, `paper/ieee_manuscript.html`, `paper/cover_letter.md`, `paper/cover_letter.pdf`, `paper/highlights.txt`, `paper/highlights.md`, and all repository documentation for **IEEE JSTARS** submission.

---

## v1.0.0 — Superseded Exploratory Prototype (`src/` Archive)
- Initial exploratory proof-of-concept scripts in `src/` superseded completely by `REVISED_SOURCE_CODE/`.
