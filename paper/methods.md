# Benchmark Methodology Summary

See `paper/springer_manuscript.tex` (Sections 2–4) and `REVISED_SOURCE_CODE/` for exact implementation details.

1. **Locations & Data Source:** Six single-coordinate ERA5 grid cells (NB, SH, ZL, MG, CG, HA) extracted for 1981–2024 (`528` months/site, `3,168` total monthly rows) from Copernicus ECMWF ERA5 via Open-Meteo (`archive-api.open-meteo.com/v1/archive`, CC BY 4.0).
2. **Drought Indices:**
   - **SPI-3:** Two-parameter Gamma fit via Thom MLE (1981–2010 calendar-month baseline), zero-precipitation correction, and Abramowitz–Stegun inverse normal mapping clipped to `[-4.0, +4.0]`.
   - **SMDA-3 (`spei3_current`):** Calendar-month Gaussian $z$-score of 3-month $P - \text{PET}$ relative to 1981–2010 using a simplified temperature-scaled Thornthwaite-type surrogate (`den = 15.0` with solar declination adjustment).
3. **16 Causal Features (`FEATURE_COLS`) at Origin $t_0$:** `precip_mm`, `temp_c`, `pet_mm`, `p_minus_pet`, `precip_lag1/2/3/6/12`, `temp_lag1/2`, `pet_lag1`, `sin_month`, `cos_month`, `spi3_current`, `spei3_current`.
4. **Aligned Splits (`3,060` rows):** Drop `1981` (12-month warmup) and `Jul–Dec 2024` (6-month forward horizon bounds) -> `396` pre-2015 train/calibration months (`1982–2014`) + `114` held-out test months (`Jan 2015–Jun 2024`) per site.
5. **10 Evaluated Models:** Climatology, Persistence (AR1), Ridge ($\alpha=10.0$), Lasso ($\alpha=0.01$), ElasticNet ($\alpha=0.01, l_1=0.5$), SVR-RBF ($C=1.0$), Random Forest, ExtraTrees, Gradient Boosting, and 5-fold chronological OOF `CalibratedStackingRegressor`.
6. **Hypothesis Tests:** Two-sided paired Student $t$ and Wilcoxon signed-rank tests with one-sided clamped Bartlett adjustment $\hat{\rho}_1^+ = \max(0, \min(0.9, \hat{\rho}_1))$, Bonferroni ($\alpha^*=0.00833$), and BH-FDR on `p_value_autocorr_adj`.
