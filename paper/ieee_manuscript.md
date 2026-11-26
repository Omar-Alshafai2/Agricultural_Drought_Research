# Reliable Seasonal Prediction of Agricultural Drought Precursors Under Geographic Shift: A Multi-Location Benchmark Across Six African Basins

**Author:** Omar Abdelfattah Rashad Ismail Alshafai  
**Affiliation:** Independent Researcher, Cairo, Egypt  
**E-mail:** omar0alshafai@gmail.com | **ORCID:** 0009-0008-1905-7628  
**Target Venue:** *IEEE Journal of Selected Topics in Applied Earth Observations and Remote Sensing (JSTARS)*  
**Prior Preprint (v1):** ESS Open Archive (`DOI: 10.22541/essoar.15011075/v1`)  
**Code & Reproducibility Archive:** https://github.com/Omar-Alshafai2/Agricultural_Drought_Research

---

## Abstract

Agricultural drought poses a severe threat to rainfed food security and agropastoral livelihoods across Africa. While machine learning (ML) models frequently achieve high correlation in regional drought forecasting, most published benchmarks evaluate models within the same geographical domain using random or purely chronological cross-validation. Consequently, operational model behavior under *geographic distribution shift*—critical when transferring models to data-sparse African locations—remains under-characterized. We present a reproducible, CPU-accessible benchmarking framework evaluating **ten forecasting architectures** at **six representative agricultural heartland coordinates** spanning contrasting African hydroclimatic regimes (Nile, Sahel, Zambezi–Limpopo, Maghreb, Congo Transition, and Horn of Africa) over a 44-year record (1981–2024) of Copernicus ECMWF ERA5 reanalysis accessed via Open-Meteo.

Evaluating forward 3-month Standardized Precipitation Index ($\text{SPI-3}$) forecasts across four lead horizons ($L \in \{1, 2, 3, 6\}$ months) over an aligned held-out test era (January 2015–June 2024, $N = 114$ months per location) under Leave-One-Basin-Out (LORO) holdouts, our verified results establish:
1. Zero-shot LORO transfer with controlled Ridge regression degrades Lead-1 MAE by $+0.7\%$ to $+28.6\%$ across semi-arid and monsoonal sites, and by $+57.8\%$ when transferring into the equatorial Congo site;
2. Continuous regression under-predicts rare extreme drought tails under fixed thresholding ($\hat{y} \le -1.0$), yielding lower $F_1$-scores ($0.27$–$0.43$) than autoregressive persistence ($0.44$–$0.60$) in four dryland sites despite lower continuous MAE, whereas empirical Platt calibration reduces Expected Calibration Error from $0.065$–$0.262$ (uncalibrated zero-shot sigmoid) to $0.054$–$0.113$ (in-domain calibrated Ridge);
3. Contiguous historical target-site adaptation ($25\%$ budget, $N = 99$ pre-2015 months) recovers $48.1\%$ of lost Ridge skill in Zambezi–Limpopo and $31.0\%$ in Maghreb, $20.9\%$ in Horn of Africa, and $10.4\%$ in Sahel, while Congo ($-7.4\%$) and Nile ($+0.4\%$) resist small-budget linear recalibration;
4. Under Bartlett autocorrelation-adjusted paired tests with Bonferroni correction ($\alpha^* = 0.0083$), controlled Ridge outperforms persistence significantly in Maghreb ($p_{\text{adj}} = 0.0016$) and Sahel ($p_{\text{adj}} = 0.0063$), shows nominal advantage in Nile ($p_{\text{adj}} = 0.024$), is non-significant in Zambezi ($p_{\text{adj}} = 0.112$) and Horn ($p_{\text{adj}} = 0.344$), while persistence performs better in Congo ($p_{\text{adj}} = 0.042$, unadjusted $p = 0.0051$) due to equatorial canopy moisture buffering;
5. Skill decays markedly from Lead 1 (Ridge $r = 0.56$–$0.85$) to climatological noise by Lead 6 ($r \le 0.34$); and
6. Split Conformal Prediction yields $93.0\%$ empirical test coverage (nominal $90\%$ target) in the Horn of Africa, while out-of-sample Platt-calibrated probabilities deliver positive Richardson–Thompson economic value across $C/L \in [0.05, 0.40]$ (peaking at $V = 0.526$ near the $14.0\%$ drought base rate).

**Index Terms:** Agricultural drought precursors, standardized precipitation index (SPI-3), geographic domain shift, transferability, probability calibration, conformal prediction, cost-loss value, Africa, ERA5.

---

## I. Introduction

Agricultural drought is among the most economically disruptive natural hazards, inflicting severe crop failures, livestock losses, and humanitarian emergencies [1]. Across Africa, where rainfed agriculture sustains the majority of rural livelihoods, timely seasonal early warnings of moisture deficits are essential for grain reserve mobilization and anticipatory humanitarian action [2], [3].

Machine learning (ML) algorithms ranging from regularized linear models and tree ensembles to deep neural networks are widely used to predict meteorological drought indices such as SPI and SPEI [4]–[7]. However, three recurring methodological weaknesses undermine operational reliability:

1. **In-Domain Spatial Evaluation Bias**: Most published drought ML studies evaluate predictive skill within the same catchment or pixel grid [8]. Across much of Africa, in-situ gauge networks remain sparse [9]. Models transferred from better-observed climates to unmonitored zones encounter severe geographic distribution shift [10], [11].
2. **Continuous Error vs. Operational Warning Reliability**: Most benchmarks optimize continuous regression error (MAE, RMSE, $R^2$) [12], whereas operational agencies trigger alerts on thresholded events ($\text{SPI} \le -1.0$) [13]. Shrinkage toward the conditional mean causes continuous error improvements to coexist with missed tail drought detections and miscalibrated event probabilities [14].
3. **Compute Accessibility Barriers**: Heavy deep sequence architectures impose GPU and maintenance demands unsuitable for resource-constrained national meteorological services [15]. Regularized linear models and depth-constrained tree ensembles offer transparent, low-memory alternatives on monthly tabular records [16].

This study contributes a strictly leak-free, single-CPU reproducible benchmark addressing all three gaps ($<350$ MB RAM, $<5$ min runtime).

---

## II. Study Locations and Earth Observation Data

### A. Geographic Scope and Representation
**Explicit scope boundary:** This study benchmarks forecasting behavior at *six single-coordinate ERA5 grid cells* situated within major agricultural regions of Africa. We do **not** claim spatial polygon aggregation across entire river basins; no multi-pixel basin area-mean verification was conducted in this low-resource experiment. All geographic-shift, statistical, and transfer conclusions therefore apply strictly to these six representative agro-climatic point locations.

### B. Six Representative African Coordinates
1. **Nile Basin Point (NB; $12.0^\circ\text{N}, 32.5^\circ\text{E}$)**: Sudanese Gezira agricultural belt; monsoon-to-arid transition.
2. **Sahelian Belt Point (SH; $14.5^\circ\text{N}, 0.5^\circ\text{E}$)**: Semi-arid Niger–Burkina Faso agropastoral zone; unimodal West African Monsoon (June–September).
3. **Zambezi–Limpopo Point (ZL; $16.5^\circ\text{S}, 28.5^\circ\text{E}$)**: Subtropical Zambian–Zimbabwean maize belt; austral summer rainfall (November–March) modulated by ENSO [17].
4. **Maghreb Zone Point (MG; $34.0^\circ\text{N}, 5.0^\circ\text{W}$)**: Moroccan Gharb/Saïss cereal plains; Mediterranean winter rainfall (November–April).
5. **Congo Transition Point (CG; $0.5^\circ\text{N}, 22.0^\circ\text{E}$)**: Equatorial humid rainforest transition ($140.8$ mm/mo mean precipitation) with strong canopy moisture buffering.
6. **Horn of Africa Point (HA; $4.5^\circ\text{N}, 42.0^\circ\text{E}$)**: Semi-arid Juba–Shabelle lowlands; bimodal *Gu* (March–May) and *Deyr* (October–December) seasons [18].

### C. ERA5 Data Extraction via Open-Meteo
Daily precipitation ($P$) and 2-m air temperatures ($T_{2\text{m}}$) for 1981–2024 ($528$ months/location; $3,168$ raw monthly rows) were retrieved from Copernicus ECMWF ERA5 [19] via the Open-Meteo Historical Weather Archive API [20] (`archive-api.open-meteo.com/v1/archive`). Monthly potential evapotranspiration is approximated via a simplified temperature-scaled Thornthwaite-type surrogate with solar declination daylight adjustment:

$$\text{PET}_{b,t} = \max\!\left(15.0,\; 16.0 \left(\frac{10\,\max(0, T_{b,t})}{15.0}\right)^{1.2}\left(\frac{\omega_{b,m}}{\pi}\cdot\frac{30}{12}\right)\right)$$

where $\omega_{b,m} = \arccos(-\tan\phi_b \tan\delta_m)$ is the sunset hour angle. Fixing the thermal denominator at $15.0$ makes raw PET an uncalibrated thermal-evaporative forcing series ($\sim 600$–$880$ mm/month in tropical lowlands) standardized per calendar month prior to anomaly computation. Dropping 12 initial lag-warmup months (1981) and 6 terminal target-horizon months (July–December 2024) leaves $510$ aligned monthly samples per location ($3,060$ rows in `real_drought_master.csv`): $396$ training/calibration months (1982–2014) and $114$ held-out test months (January 2015–June 2024).

---

## III. Mathematical Formulation and Anti-Leakage Protocol

### A. Standardized Precipitation Index (SPI-3) and SMDA-3
Following [4], [21], 3-month accumulated precipitation $A_{b,t} = \sum_{k=0}^{2} P_{b,t-k}$ is fitted per calendar month $m \in \{1,\dots,12\}$ strictly on the 1981–2010 reference baseline using a two-parameter Gamma distribution via Thom's maximum likelihood approximation [22], adjusted for zero-precipitation probability $q$, and mapped to standard normal quantiles via Abramowitz–Stegun approximation [23] clipped to $[-4.0, +4.0]$. Binary drought events follow WMO thresholds [13], [21]: $Y_{b,t} = \mathbb{I}(\text{SPI-3}_{b,t} \le -1.0)$.

$\text{SPI-3}$ is an atmospheric precursor rather than a direct root-zone soil moisture measurement. Evaporative demand is represented by a monthly standardized moisture deficit anomaly ($\text{SMDA-3}$, stored as `spei3_current` in code), computed as the calendar-month Gaussian $z$-score of 3-month accumulated $P - \text{PET}$ relative to 1981–2010 (distinct from the 3-parameter log-logistic SPEI of [5]).

### B. Feature Engineering: 16 Causal Predictors at Origin $t_0$
All 16 features in `FEATURE_COLS` use only observations available at or before forecast origin $t_0$ to predict $y_{b,t_0+L} = \text{SPI-3}_{b,t_0+L}$ ($L \in \{1, 2, 3, 6\}$):
- **Current meteorology (4):** $P_{t_0}$, $T_{t_0}$, $\text{PET}_{t_0}$, $P_{t_0}-\text{PET}_{t_0}$.
- **Precipitation memory (5):** $P_{t_0-1}, P_{t_0-2}, P_{t_0-3}, P_{t_0-6}, P_{t_0-12}$.
- **Thermal/evaporative memory (3):** $T_{t_0-1}, T_{t_0-2}, \text{PET}_{t_0-1}$.
- **Seasonal harmonics (2):** $\sin(2\pi m/12)$, $\cos(2\pi m/12)$.
- **Antecedent drought indices (2):** $\text{SPI-3}_{t_0}$, $\text{SMDA-3}_{t_0}$.

Climatological normalizers remain frozen at 1981–2010, and `StandardScaler` parameters ($\mu, \sigma$) are fitted strictly per training split.

### C. Spatiotemporal Splitting & Exact $N=114$ Test Count
1. **Chronological Holdout**: Train/val 1982–2014 ($396$ months/site); Test Jan 2015–Jun 2024 ($114$ months/site, because evaluating $L=6$ requires Jul–Dec 2024 as forward target bounds: $120 - 6 = 114$).
2. **Spatial LORO Holdout**: Zero-shot transfer for target $B_{\text{target}}$ trains solely on pre-2015 rows from the remaining 5 coordinates ($5 \times 396 = 1,980$ rows).
3. **Contiguous Few-Shot Budgets**: Local calibration draws the earliest contiguous months of 1982–2014 ($5\%=19$, $10\%=39$, $25\%=99$ months).

---

## IV. Machine Learning Benchmark Suite

Ten architectures are evaluated without test-set tuning:

| Architecture | Key Parameters | Training & Calibration Notes |
|---|---|---|
| Climatology | — | $\hat{y}=0.0$; $\hat{p}=\bar{Y}_{\text{train}}$ |
| Persistence (AR1) | — | $\hat{y}_{t+L}=\text{SPI-3}_t$ |
| Ridge Regression | $\alpha=10.0$ | `StandardScaler`; L2 |
| Lasso Regression | $\alpha=0.01$ | `StandardScaler`; `max_iter=2000` |
| ElasticNet | $\alpha=0.01$, $l_1\text{-ratio}=0.5$ | `StandardScaler`; `max_iter=2000` |
| SVR (RBF) | $C=1.0$, $\varepsilon=0.1$, $\gamma=\text{scale}$ | `StandardScaler` |
| Random Forest | 60 trees, $d_{\max}=7$, $n_{\text{leaf}}=4$ | `random_state=42`, `n_jobs=1` |
| ExtraTrees | 60 trees, $d_{\max}=7$, $n_{\text{leaf}}=4$ | `random_state=42`, `n_jobs=1` |
| Gradient Boosting | 60 est., $\eta=0.08$, $d=4$ | `random_state=42` |
| Stacking Ensemble | Ridge meta ($\alpha=1.0$, positive); Platt LR | 5-fold chronological OOF base; Platt scaling [24] |

Binary classification metrics (Precision, Recall, $F_1$, CSI) apply hard thresholding $\hat{Y}_t = \mathbb{I}(\hat{y}_t \le -1.0)$ directly to continuous forecasts, whereas Brier Score, ECE (10 bins), and Cost-Loss utility evaluate Platt-calibrated probabilities $\hat{p}_t$.

---

## V. Experimental Results and Analysis

### A. In-Basin Forecasting Skill and the Event Detection Paradox

| Target Site | Best ML (Low MAE) | Clim MAE | Pers MAE | Best ML MAE | Pearson $r$ | Prec | Rec | $F_1$ | Brier |
|---|---|---|---|---|---|---|---|---|---|
| Congo Transition (CG) | Persistence* / Lasso | 2.429 | **0.568** | 0.662 (Lasso) | 0.801 | 0.926 | 0.897 | 0.911 | 0.109 |
| Horn of Africa (HA) | GradientBoosting | 0.879 | 0.639 | **0.536** | 0.758 | 0.571 | 0.250 | 0.348 | **0.091** |
| Maghreb Zone (MG) | Stacking Ensemble | 0.860 | 0.709 | **0.540** | 0.732 | 0.625 | 0.333 | 0.435 | **0.134** |
| Nile Basin (NB) | ElasticNet | 1.558 | 0.940 | **0.769** | 0.853 | 0.959 | 0.702 | 0.810 | **0.122** |
| Sahelian Belt (SH) | Stacking Ensemble | 0.875 | 0.684 | **0.498** | 0.779 | 0.750 | 0.200 | 0.316 | **0.076** |
| Zambezi–Limpopo (ZL) | Random Forest | 0.863 | 0.740 | **0.602** | 0.664 | 0.600 | 0.200 | 0.300 | 0.184 |

*\*In Congo, persistence achieves lower MAE ($0.568$) than all ML models. Persistence $F_1$: $0.907$ (CG), $0.438$ (HA), $0.542$ (MG), $0.812$ (NB), $0.600$ (SH), $0.533$ (ZL).*

Platt probability calibration lowers Stacking ECE from $0.065$–$0.251$ (mean $0.167$) to $0.062$–$0.185$ (mean $0.117$), and calibrated In-Basin Ridge achieves ECE of $0.054$–$0.113$ (mean $0.089$) vs. $0.065$–$0.262$ (mean $0.163$) for uncalibrated zero-shot Ridge.

![In-Basin Model Comparison](../results/figures/ieee_fig1_model_comparison.png)

### B. Zero-Shot Geographic Shift (Controlled Ridge, Lead $L=1$)

| Target Site | In-Basin MAE | Zero-Shot MAE | $\Delta$MAE | Rel. Increase |
|---|---|---|---|---|
| Horn of Africa (HA) | 0.5953 | 0.5996 | $+0.0043$ | $+0.72\%$ |
| Sahelian Belt (SH) | 0.5297 | 0.5634 | $+0.0337$ | $+6.36\%$ |
| Zambezi (ZL) | 0.6714 | 0.7240 | $+0.0526$ | $+7.83\%$ |
| Maghreb Zone (MG) | 0.5618 | 0.6395 | $+0.0777$ | $+13.83\%$ |
| Nile Basin (NB) | 0.7780 | 1.0002 | $+0.2222$ | $+28.56\%$ |
| Congo (CG) | 0.7015 | 1.1066 | $+0.4051$ | $+57.75\%$ |

### C. Few-Shot Historical Calibration Recovery (Complete 6-Site Table)

| Target Site | In-Basin | 0% ZS | 5% MAE | 10% MAE | 25% MAE | Rec@5% | Rec@10% | Rec@25% |
|---|---|---|---|---|---|---|---|---|
| Congo Transition (CG) | 0.7015 | 1.1066 | 1.1177 | 1.1104 | 1.1367 | $-2.7\%$ | $-0.9\%$ | $-7.4\%$ |
| Horn of Africa (HA) | 0.5953 | 0.5996 | 0.5991 | 0.5985 | 0.5987 | $+11.6\%$ | $+25.6\%$ | $+20.9\%$ |
| Maghreb Zone (MG) | 0.5618 | 0.6395 | 0.6331 | 0.6265 | 0.6154 | $+8.2\%$ | $+16.7\%$ | $+31.0\%$ |
| Nile Basin (NB) | 0.7780 | 1.0002 | 0.9993 | 0.9984 | 0.9993 | $+0.4\%$ | $+0.8\%$ | $+0.4\%$ |
| Sahelian Belt (SH) | 0.5297 | 0.5634 | 0.5636 | 0.5630 | 0.5599 | $-0.6\%$ | $+1.2\%$ | $+10.4\%$ |
| Zambezi–Limpopo (ZL) | 0.6714 | 0.7240 | 0.7210 | 0.7097 | 0.6987 | $+5.7\%$ | $+27.2\%$ | $+48.1\%$ |

![Few-Shot Adaptation Curves](../results/figures/ieee_fig3_adaptation_curves.png)

### D. Multi-Horizon Skill Decay ($L = 1, 2, 3, 6$ Months, In-Basin Ridge MAE / $r$)

| Site | $L=1$ | $L=2$ | $L=3$ | $L=6$ |
|---|---|---|---|---|
| Maghreb (MG) | 0.562 / 0.726 | 0.814 / 0.412 | 1.005 / $-0.146$ | 1.004 / 0.058 |
| Sahel (SH) | 0.530 / 0.751 | 0.671 / 0.594 | 0.799 / 0.293 | 0.876 / 0.201 |
| Horn of Africa (HA) | 0.595 / 0.697 | 0.734 / 0.468 | 0.851 / 0.222 | 0.867 / 0.130 |
| Zambezi (ZL) | 0.671 / 0.564 | 0.805 / 0.306 | 0.861 / $-0.079$ | 0.895 / $-0.226$ |
| Nile Basin (NB) | 0.778 / 0.845 | 1.062 / 0.722 | 1.338 / 0.467 | 1.353 / 0.335 |
| Congo (CG) | 0.702 / 0.799 | 1.094 / 0.543 | 1.371 / 0.217 | 1.423 / 0.212 |

![Multi-Horizon Decay](../results/figures/ieee_fig2_horizon_decay.png)

---

## VI. Explainable AI and SPI-3 vs. SMDA-3

Permutation feature importance ranks `spi3_current` ($+0.401$ MAE delta) and `spei3_current` ($\text{SMDA-3}$, $+0.394$) highest across sites, followed by `pet_lag1` ($+0.150$), `cos_month` ($+0.144$), `sin_month` ($+0.139$), `temp_lag2` ($+0.130$), `precip_lag12` ($+0.123$), and `precip_lag6` ($+0.119$). Random Forest Lead-1 predictability is comparable between SPI-3 ($0.514$–$1.408$) and SMDA-3 ($0.520$–$0.937$), with SMDA-3 lower in Congo ($0.937$ vs. $1.408$); ablating `spei3_current` worsens SMDA-3 MAE at every site ($0.626$–$1.107$).

![Feature Importance](../results/figures/ieee_fig4_feature_importance.png)
![SPI-3 vs SMDA-3](../results/figures/ieee_fig5_spei_vs_spi.png)

---

## VII. Statistical Significance (Bartlett Clamping, Bonferroni & BH-FDR on $p_{\text{adj}}$)

Using conservative clamped autocorrelation $\hat{\rho}_1^+ = \max(0, \min(0.9, \hat{\rho}_1))$ and $N_{\text{eff}} = N (1-\hat{\rho}_1^+)/(1+\hat{\rho}_1^+)$:

| Site | Ridge MAE | Pers MAE | $\Delta$MAE | $\hat{\rho}_1$ (raw/clamp) | $N_{\text{eff}}$ | $t_{\text{adj}}$ | $p_{\text{unadj}}$ | $p_{\text{adj}}$ | $q_{\text{FDR}}$ | Verdict (on $p_{\text{adj}}$) |
|---|---|---|---|---|---|---|---|---|---|---|
| MG | **0.5618** | 0.7085 | $+0.1466$ | $-0.083 / 0.000$ | 114.0 | $-3.237$ | $1.59\times10^{-3}$ | $1.59\times10^{-3}$ | $9.52\times10^{-3}$ | **Ridge Better*** |
| SH | **0.5297** | 0.6844 | $+0.1547$ | $0.149 / 0.149$ | 84.4 | $-2.802$ | $1.49\times10^{-3}$ | $6.32\times10^{-3}$ | $1.90\times10^{-2}$ | **Ridge Better*** |
| NB | **0.7780** | 0.9397 | $+0.1617$ | $-0.005 / 0.000$ | 114.0 | $-2.296$ | $2.35\times10^{-2}$ | $2.35\times10^{-2}$ | $4.70\times10^{-2}$ | Better$^\dagger$ (FDR $q<0.05$) |
| CG | 0.7015 | **0.5680** | $-0.1335$ | $0.309 / 0.309$ | 60.2 | $+2.074$ | $5.13\times10^{-3}$ | $4.24\times10^{-2}$ | $6.36\times10^{-2}$ | Pers Better$^\dagger$ |
| ZL | **0.6714** | 0.7399 | $+0.0685$ | $-0.215 / 0.000$ | 114.0 | $-1.601$ | $1.12\times10^{-1}$ | $1.12\times10^{-1}$ | $1.35\times10^{-1}$ | n.s. |
| HA | **0.5953** | 0.6391 | $+0.0438$ | $0.033 / 0.033$ | 106.7 | $-0.951$ | $3.28\times10^{-1}$ | $3.44\times10^{-1}$ | $3.44\times10^{-1}$ | n.s. |

*\*Bonferroni-significant ($p_{\text{adj}} < 0.00833$). $^\dagger$Nominal ($p_{\text{adj}} < 0.05$) only.*

---

## VIII. Pairwise Transfer, Conformal Bounds, and Cost-Loss Economic Value

![Pairwise Heatmap](../results/figures/ieee_fig6_pairwise_heatmap.png)

- **Pairwise Transfer**: Horn $\to$ Sahel ($0.614$) and Horn $\to$ Maghreb ($0.625$) transfer well, whereas Maghreb $\to$ Congo drops sharply ($1.984$).
- **Split Conformal Prediction [25]**: Contiguous 70%/30% split on Horn of Africa 1982–2014 ($n_{\text{proper}}=277$, $n_{\text{cal}}=119$) yields $\hat{q} = 1.459$ ($\alpha=0.10$) and **$93.0\%$ empirical coverage** ($106/114$ test months), reported as empirical test validation under temporal non-stationarity.

![Conformal Prediction Series](../results/figures/ieee_fig7_conformal_series.png)

- **Cost-Loss Economic Value [26], [27]**: Strict out-of-sample Platt-calibrated Ridge predictions on Horn of Africa ($s = 16/114 = 0.1404$) achieve positive relative economic value over $C/L \in [0.05, 0.40]$ (peaking at **$V = +0.5257$**), whereas uncalibrated sigmoid probabilities drop negative ($V = -0.1094$ at $C/L = 0.20$):

| $C/L$ | Exp. Clim | Exp. Platt | $V$ (Platt) | $V$ (Sigmoid) |
|---|---|---|---|---|
| 0.05 | 0.0500 | 0.0421 | $+0.1837$ | $+0.0102$ |
| 0.10 | 0.1000 | 0.0649 | $+0.4082$ | $+0.0714$ |
| 0.15 | 0.1404 | 0.0776 | **+0.5257** | $+0.0331$ |
| 0.20 | 0.1404 | 0.0877 | $+0.4688$ | $-0.1094$ |
| 0.30 | 0.1404 | 0.1132 | $+0.2768$ | $-0.0089$ |
| 0.40 | 0.1404 | 0.1298 | $+0.1250$ | $+0.2083$ |
| 0.50 | 0.1404 | 0.1491 | $-0.1250$ | $0.0000$ |
| 0.60 | 0.1404 | 0.1421 | $-0.0313$ | $0.0000$ |
| 0.70–0.90 | 0.1404 | 0.1404 | $0.0000$ | $0.0000$ |

![Cost-Loss Curve](../results/figures/ieee_fig8_cost_loss_curve.png)

---

## IX. Discussion, Limitations, and Reproducibility

- **Regime Dependence**: Semi-arid unimodal/winter sites benefit significantly from regularized ML, while humid Congo ($85.1\%$ test months $\le -1.0$ vs. 1981–2010) favors AR(1) persistence.
- **Limitations**: Single-coordinate ERA5 grid sampling; meteorological precursor scope (simplified PET surrogate, no satellite NDVI/root-zone soil moisture); ERA5 precipitation uncertainty in convective tropics; non-stationary perturbation of conformal exchangeability; deliberate exclusion of GPU deep learning to honor $<350$ MB CPU constraints [28].

---

## X. Declarations, Licensing, and Ethics

- **Data Licensing & Attribution**: Contains modified Copernicus Climate Change Service (C3S) ERA5 reanalysis information (1981–2024) [19] accessed via the Open-Meteo Historical Weather API [20] under Creative Commons Attribution 4.0 (CC BY 4.0). Neither the European Commission nor ECMWF is responsible for any use made of the Copernicus information. Code and benchmark tables are licensed under the MIT License.
- **IEEE Generative AI Disclosure**: Python auditing scripts and Google Antigravity / Gemini language models were used for code auditing, leak detection, table formatting, and English editing. All scientific hypotheses, evaluations, and conclusions were verified by the author.
- **Conflict of Interest & Preprint Disclosure**: The author declares no conflicts of interest. Supersedes ESS Open Archive draft v1 (`DOI: 10.22541/essoar.15011075/v1`).

---

## References

[1] R. S. Pulwarty and M. V. K. Sivakumar, "Information systems in a changing climate: Early warnings and drought risk management," *Weather Clim. Extremes*, vol. 3, pp. 14–21, 2014, doi: `10.1016/j.wace.2014.03.005`.  
[2] J. Sheffield et al., "A drought monitoring and forecasting system for Sub-Sahara African water resources and food security," *Bull. Amer. Meteorol. Soc.*, vol. 95, no. 6, pp. 861–882, 2014, doi: `10.1175/BAMS-D-12-00124.1`.  
[3] C. Funk et al., "The climate hazards infrared precipitation with stations—a new environmental record for monitoring extremes," *Sci. Data*, vol. 2, no. 1, p. 150066, 2015, doi: `10.1038/sdata.2015.66`.  
[4] T. B. McKee, N. J. Doesken, and J. Kleist, "The relationship of drought frequency and duration to time scales," in *Proc. 8th Conf. Appl. Climatol.*, AMS, vol. 17, no. 22, pp. 179–183, 1993.  
[5] S. M. Vicente-Serrano, S. Beguería, and J. I. López-Moreno, "A multiscalar drought index sensitive to global warming: The standardized precipitation evapotranspiration index," *J. Clim.*, vol. 23, no. 7, pp. 1696–1718, 2010, doi: `10.1175/2009JCLI2909.1`.  
[6] A. I. Ahmed Osman et al., "A review on machine learning models for drought monitoring and forecasting," *Clim. Risk Manag.*, vol. 50, p. 100758, 2025, doi: `10.1016/j.crm.2025.100758`.  
[7] G. Ascenso et al., "The maturation of AI in drought science: A review of trends, pitfalls, and priorities," *Water Resour. Res.*, vol. 62, no. 4, p. e2025WR041828, 2026, doi: `10.1029/2025WR041828`.  
[8] R. Guria et al., "Agricultural drought: A comprehensive review of research trends, monitoring indices, modeling frameworks, knowledge gaps, and future pathways," *J. Hydrol. Reg. Stud.*, vol. 66, p. 103650, 2026, doi: `10.1016/j.ejrh.2026.103650`.  
[9] World Meteorological Organization, *State of the Climate in Africa 2023*, WMO-No. 1360, Geneva, 2024.  
[10] S. J. Pan and Q. Yang, "A survey on transfer learning," *IEEE Trans. Knowl. Data Eng.*, vol. 22, no. 10, pp. 1345–1359, 2010, doi: `10.1109/TKDE.2009.191`.  
[11] G. Blöschl et al., Eds., *Runoff Prediction in Ungauged Basins*. Cambridge Univ. Press, 2013, doi: `10.1017/CBO9781139235761`.  
[12] A. E. de Oliveira Luz, R. G. Negri, and L. B. Lima Santos, "Deep learning approaches for drought forecasting, monitoring and impact assessment: A comprehensive systematic review," *Appl. Soft Comput.*, vol. 197, p. 115196, 2026, doi: `10.1016/j.asoc.2026.115196`.  
[13] M. Svoboda et al., "The drought monitor," *Bull. Amer. Meteorol. Soc.*, vol. 83, no. 8, pp. 1181–1190, 2002, doi: `10.1175/1520-0477(2002)083<1181:TDM>2.3.CO;2`.  
[14] C. Guo, G. Pleiss, Y. Sun, and K. Q. Weinberger, "On calibration of modern neural networks," *Proc. ICML*, PMLR vol. 70, pp. 1321–1330, 2017.  
[15] E. Strubell, A. Ganesh, and A. McCallum, "Energy and policy considerations for deep learning in NLP," *Proc. ACL*, pp. 3645–3650, 2019, doi: `10.18653/v1/P19-1355`.  
[16] L. Breiman, "Random forests," *Mach. Learn.*, vol. 45, no. 1, pp. 5–32, 2001, doi: `10.1023/A:1010933404324`.  
[17] C. J. C. Reason, R. J. Allan, J. A. Lindesay, and T. J. Ansell, "ENSO and climatic signals across the Indian Ocean Basin in the global context: Part I," *Int. J. Climatol.*, vol. 20, no. 11, pp. 1285–1327, 2000.  
[18] D. P. Rowell et al., "Reconciling past and future rainfall trends over East Africa," *J. Clim.*, vol. 28, no. 24, pp. 9768–9788, 2015, doi: `10.1175/JCLI-D-15-0140.1`.  
[19] H. Hersbach et al., "The ERA5 global reanalysis," *Q. J. R. Meteorol. Soc.*, vol. 146, no. 730, pp. 1999–2049, 2020, doi: `10.1002/qj.3803`.  
[20] P. Zippenfenig, *Open-Meteo.com Weather API*, Zenodo, 2023, doi: `10.5281/zenodo.7970649`.  
[21] M. Svoboda, M. Hayes, and D. A. Wood, *Standardized Precipitation Index User Guide*, WMO-No. 1090, Geneva, 2012.  
[22] H. C. S. Thom, "A note on the gamma distribution," *Mon. Weather Rev.*, vol. 86, no. 4, pp. 117–122, 1958.  
[23] M. Abramowitz and I. A. Stegun, *Handbook of Mathematical Functions*, NBS Appl. Math. Ser. 55, 1964.  
[24] J. C. Platt, "Probabilistic outputs for support vector machines and comparisons to regularized likelihood methods," in *Adv. Large Margin Classifiers*, MIT Press, pp. 61–74, 1999.  
[25] A. N. Angelopoulos and S. Bates, "Conformal prediction: A gentle introduction," *Found. Trends Mach. Learn.*, vol. 16, no. 4, pp. 494–591, 2023, doi: `10.1561/2200000101`.  
[26] J. C. Thompson, "On the operational deficiencies in categorical weather forecasts," *Bull. Amer. Meteorol. Soc.*, vol. 33, no. 6, pp. 223–226, 1952.  
[27] D. S. Richardson, "Skill and relative economic value of the ECMWF ensemble prediction system," *Q. J. R. Meteorol. Soc.*, vol. 126, no. 563, pp. 649–667, 2000, doi: `10.1002/qj.49712656313`.  
[28] F. Pedregosa et al., "Scikit-learn: Machine learning in Python," *J. Mach. Learn. Res.*, vol. 12, pp. 2825–2830, 2011.
