# IEEE JSTARS Submission Checklist & Verification Summary

**Target Journal:** *IEEE Journal of Selected Topics in Applied Earth Observations and Remote Sensing (JSTARS)*  
**Manuscript Title:** *Reliable Seasonal Prediction of Agricultural Drought Precursors Under Geographic Shift: A Multi-Location Benchmark Across Six African Basins*  
**Author:** Omar Abdelfattah Rashad Ismail Alshafai (Independent Researcher, Cairo, Egypt)  
**Preprint:** ESS Open Archive working draft (DOI: `10.22541/essoar.15011075/v1`)  
**Repository:** https://github.com/Omar-Alshafai2/Agricultural_Drought_Research

---

## Pre-Submission Integrity & Compliance Checklist

- [x] **1. Authoritative Data Extraction (`data/raw/real_satellite_africa_1981_2024.csv`):** 3,168 monthly rows across 6 coordinates (1981–2024, 528 months/site, 0 missing values) retrieved from Copernicus ECMWF ERA5 via Open-Meteo Historical Weather Archive API (`archive-api.open-meteo.com/v1/archive`).
- [x] **2. Causal Feature Engineering (`data/processed/real_drought_master.csv`):** 3,060 aligned rows (510/site: 396 `train_val` 1982–2014 + 114 `test` Jan 2015–Jun 2024). All 16 predictors strictly observed at forecast origin $t_0$; Gamma parameters and Gaussian SMDA-3 normalization (`spei3_current`) frozen on 1981–2010.
- [x] **3. Complete 10-Model & 4-Lead Benchmark (`results/reconciled/comprehensive_ieee_benchmark.csv`):** Exact verified metrics across Climatology, Persistence, Ridge, Lasso, ElasticNet, SVR-RBF, Random Forest, ExtraTrees, Gradient Boosting, and 5-fold chronological OOF Calibrated Stacking Ensemble at $L \in \{1, 2, 3, 6\}$ months.
- [x] **4. No Fabricated Spatial Claims:** Synthetic `centroid_validation.csv` deleted; manuscript explicitly states single-coordinate ERA5 grid representation without polygon-level spatial aggregation (Section II-A & Section VIII-B).
- [x] **5. Leak-Free Calibration, Conformal & Cost-Loss Analysis:**
  - Split Conformal Prediction (Horn of Africa, 70%/30% pre-2015 chronological split $n_{\text{proper}}=277$, $n_{\text{cal}}=119$): $\hat{q} = 1.459$, empirical coverage $106/114 = 93.0\%$ at nominal $\alpha=0.10$ target (reported as empirical validation under non-stationarity).
  - Richardson–Thompson Economic Value evaluated strictly out-of-sample on trained Ridge + 5-fold chronological OOF Platt scaling (without zero-clamping): positive $V$ across $C/L \in [0.05, 0.40]$ peaking at $V = +0.5257$ near $s = 16/114 = 0.1404$, outperforming uncalibrated sigmoid ($V = -0.1094$ at $C/L = 0.20$).
- [x] **6. Honest Statistical Reporting (Bartlett Clamping + Bonferroni & BH-FDR on $p_{\text{adj}}$):**
  - Controlled Ridge vs. Persistence ($N=114$): Maghreb ($p_{\text{adj}} = 0.0016$, Bonf/FDR sig), Sahel ($p_{\text{adj}} = 0.0063$, Bonf/FDR sig), Nile ($p_{\text{adj}} = 0.0235$, nominal & FDR sig), Congo (Persistence better nominally $p_{\text{adj}} = 0.0424$, not Bonf/FDR sig), Zambezi ($p_{\text{adj}} = 0.112$, n.s.), Horn ($p_{\text{adj}} = 0.344$, n.s.).
- [x] **7. All 8 Figures Reconciled (`results/figures/ieee_fig1..8.png`):** Re-generated directly from `results/reconciled/*.csv`, including complete 6-basin curves in Fig. 3, SMDA-3 labels in Fig. 5, and calibrated vs. uncalibrated curves in Fig. 8.
- [x] **8. Verified Bibliography (`references.bib`):** 28 verified references (`Zippenfenig 2023` Open-Meteo, `Hersbach 2020` ERA5, `Thompson 1952`, `Richardson 2000`, `Thom 1958`, `WMO-No. 1090`, `Platt 1999`, `Abramowitz 1964`, `Angelopoulos & Bates 2023`, etc.) synchronized across `.tex`, PDF, DOCX, and Markdown.
- [x] **9. Legal Attribution & Ethics Compliance (Section X):** Explicit Copernicus C3S/ECMWF disclaimer, Open-Meteo CC BY 4.0 attribution, MIT license for code/tables, IEEE PSPB Generative AI disclosure, and ESS Open Archive v1 preprint disclosure.
- [ ] **10. External User Actions Required Before Uploading to IEEE Author Portal:**
  1. Confirm any earlier Elsevier *Remote Sensing of Environment* draft/submission is completely withdrawn or inactive in Editorial Manager so there is zero dual-submission conflict.
  2. `git add` / `git commit` / `git push` the reconciled repository changes to GitHub (`Omar-Alshafai2/Agricultural_Drought_Research`).
  3. Optionally upload this reconciled v2 manuscript to ESS Open Archive (`10.22541/essoar.15011075`) so the public preprint matches the IEEE submission.

---

## Anticipated Reviewer Questions & Verified Evidence Responses

1. **"Are results basin-wide spatial averages?"**  
   No. Section II-A and Section VIII-B explicitly restrict conclusions to six single-coordinate ERA5 grid cells chosen across contrasting hydroclimates; polygon-level multi-pixel averaging is left for future cloud-scale work.
2. **"Why does ML underperform Persistence on F1 or in Congo?"**  
   Regularized regression shrinks predictions toward the conditional mean, reducing thresholded recall at $\hat{y} \le -1.0$ (the Tail-Shrinkage Paradox, Section V-A). In humid equatorial Congo ($85.1\%$ test months below $-1.0$ relative to 1981–2010), persistence maintains lower MAE ($0.568$ vs. Ridge $0.702$ / Lasso $0.662$), demonstrating regime dependence rather than uniform ML superiority.
3. **"Does SPI-3 or SMDA-3 leakage occur in calibration or testing?"**  
   No. Gamma parameters and SMDA-3 standardization (`spei3_current`) are fitted solely on 1981–2010, `StandardScaler` is fitted solely per training split, targets $y_{t_0+L}$ lie strictly after forecast origin $t_0$, and Platt probabilities use 5-fold chronological OOF fits on 1982–2014 only (Sections III-B, III-C, IV).
4. **"Why N = 114 test months instead of 120?"**  
   Evaluating all leads $L \in \{1, 2, 3, 6\}$ on the exact same aligned origin window within 2015–2024 ($120$ calendar months) requires reserving July–December 2024 as forward target bounds ($120 - 6 = 114$, Section III-C).
5. **"Why is 93.0% conformal coverage empirical rather than guaranteed?"**  
   Split conformal validity assumes exchangeability. Because climatic trends induce slight temporal non-stationarity between 1982–2014 calibration and 2015–2024 test years, 93.0% ($106/114$) is reported transparently as empirical test validation (Section VII-A).
