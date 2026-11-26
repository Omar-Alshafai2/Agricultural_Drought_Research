# Methodology Corrections & Anti-Leakage Audit Record

This document records every scientific, statistical, provenance, and reproducibility correction applied between the preliminary draft and the final reconciled IEEE JSTARS submission package.

---

## 1. Data Provenance, Licensing, and PET Formulation
- **Original Discrepancy:** Earlier notes described raw data as CHIRPS/CDS API downloads paired with a textbook full-annual-heat-index $I$ Thornthwaite formula and 3-parameter log-logistic SPEI-3.
- **Verified Reality & Fix (`REVISED_SOURCE_CODE/fetch_real_satellite_data.py`, `build_continental_features.py`):**
  - Data are Copernicus ECMWF ERA5 daily precipitation and 2-m temperature (1981–2024; 3,168 monthly rows, 0 NaNs) accessed via the Open-Meteo Historical Weather Archive API (`archive-api.open-meteo.com/v1/archive`) under **CC BY 4.0**. Explicit Open-Meteo (Zippenfenig, 2023) and Copernicus C3S/ECMWF non-endorsement attributions were added across code, docs, and manuscript Section X.
  - `estimate_monthly_pet()` implements a simplified temperature-scaled Thornthwaite-type surrogate with fixed thermal denominator `15.0` and astronomical daylight factor scaling.
  - `spei3_current` computes a calendar-month Gaussian $z$-score of 3-month $P - \text{PET}$ relative to the 1981–2010 reference period (**SMDA-3**), distinct from the 3-parameter log-logistic SPEI of Vicente-Serrano et al. (2010).

## 2. Exact Geographic Scope (Removal of Unverified Spatial Validation)
- **Original Discrepancy:** `compute_tables.py` previously contained synthetic centroid validation values (`r = 0.883–0.912`) written to `results/reconciled/centroid_validation.csv`.
- **Fix:** Deleted `results/reconciled/centroid_validation.csv` and removed all basin-wide spatial correlation claims (`r > 0.85`). Sections II-A and VIII-B explicitly scope all findings strictly to **six single-coordinate ERA5 grid cells**.

## 3. Exact Sample Windows & Causal 16-Predictor Pipeline
- **Raw length:** `528` monthly rows per site (1981-01 to 2024-12).
- **Aligned slice:** `range(12, n - 6)` drops `1981` (12-month lag warmup) and `Jul–Dec 2024` (horizon targets up to $L = 6$), leaving **`510` rows/site** (`3,060` total rows in `data/processed/real_drought_master.csv`):
  - **Training/Calibration:** `1982–2014` (`396` months/site).
  - **Test Era:** `Jan 2015–Jun 2024` (`114` aligned months/site).
- **16 Predictors (`FEATURE_COLS`) available strictly at $t_0$:** `precip_mm`, `temp_c`, `pet_mm`, `p_minus_pet`, `precip_lag1`, `precip_lag2`, `precip_lag3`, `precip_lag6`, `precip_lag12`, `temp_lag1`, `temp_lag2`, `pet_lag1`, `sin_month`, `cos_month`, `spi3_current`, `spei3_current`.
- **Contiguous Few-Shot Calibration:** `5% = 19`, `10% = 39`, `25% = 99` earliest contiguous pre-2015 months (zero lookahead).

## 4. Event Thresholding vs. Platt Calibration Clarity
- Binary categorical metrics (Precision, Recall, $F_1$, CSI) apply hard thresholding $\hat{Y}_t = \mathbb{I}(\hat{y}_t \le -1.0)$ to continuous forecasts, exposing the regression **Tail-Shrinkage Paradox**.
- Brier Score, ECE (10 equal-width bins), and Cost-Loss decision expense evaluate Platt-calibrated probabilities (`LogisticRegression`), using 5-fold chronological OOF meta-predictions inside `CalibratedStackingRegressor`.

## 5. Statistical Hypothesis Testing Fixes (`REVISED_SOURCE_CODE/explainability_and_stats.py`)
- Fixed `FEATURE_COLS_NO_SPEI` dead-code bug and added `spei3_no_lag_mae` ablation outputs (`spei_vs_spi_comparison.csv`).
- Replaced naive un-clamped Bartlett factor with conservative one-sided clamping $\hat{\rho}_1^+ = \max(0, \min(0.9, \hat{\rho}_1))$ so negative $\hat{\rho}_1$ never inflates $N_{\text{eff}} > N$.
- Standardized paired $t$-statistic sign to match `scipy.stats.ttest_rel` ($t < 0$ when ML MAE $<$ Persistence MAE) and evaluated Bonferroni ($\alpha^*=0.00833$) and BH-FDR ($q_{\text{FDR}}$) strictly on `p_value_autocorr_adj`.
- Added `statistical_significance_best_ml.csv` as sensitivity check alongside the primary controlled-Ridge comparison (`statistical_significance.csv`).

## 6. Leak-Free Cost-Loss Utility & Empirical Conformal Coverage (`REVISED_SOURCE_CODE/advanced_frontiers.py`)
- **Target Leakage Eliminated:** Earlier prototype cost-loss evaluation used ground-truth test targets as predictions, falsely yielding `V = 1.0`. Replaced with strictly out-of-sample `Ridge(alpha=10.0)` predictions and 5-fold chronological OOF Platt calibration trained solely on 1982–2014 HA rows (`V` spans positive `[0.05, 0.40]`, peaking at `+0.5257` near $s = 16/114 = 0.1404$, with uncalibrated sigmoid dropping to `-0.1094` at $C/L = 0.20$). Zero-clamping removed so negative utility is plotted faithfully.
- **Conformal Framing:** Split Conformal Prediction (`n_proper = 277`, `n_cal = 119`, $\hat{q} = 1.459$, `106/114 = 93.0%`) is framed as empirical test-era validation under temporal climate non-stationarity rather than an unconditional distribution guarantee.

## 7. Multi-Lead & Figure Consistency
- Resolved old draft discrepancy between Table IV and Fig. 2 (e.g., CG Leads 1/2/3/6 are verified across all outputs as `0.702 / 1.094 / 1.371 / 1.423`).
- Restored missing Congo curve in Fig. 3 and verified all 6 sites in `fewshot_adaptation_table.csv` (`+48.1%` ZL down to `-7.4%` CG).
- Replaced non-existent/mismatched citations (`WMO-No. 1090`, Zippenfenig 2023, Thompson 1952, Richardson 2000, Thom 1958, Platt 1999, Abramowitz & Stegun 1964) across 28 verified references in `references.bib`.
