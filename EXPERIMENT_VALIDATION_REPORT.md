# Reconciled Experiment Validation Report

**Audit Status:** PASSED (Reconciled Pipeline & Verified CSV/Figure Consistency)  
**Target Venue:** *IEEE Journal of Selected Topics in Applied Earth Observations and Remote Sensing (JSTARS)*  
**Aligned Test Era:** January 2015 – June 2024 ($N = 114$ months/location; $120$ calendar months minus $L_{\max}=6$ forward target bounds)

---

## 1. Dataset & Temporal Split Integrity

- **Raw Archive (`data/raw/real_satellite_africa_1981_2024.csv`):** $3,168$ monthly rows ($6$ coordinates $\times 528$ months from 1981-01 to 2024-12), $0$ NaN values, extracted from Copernicus ECMWF ERA5 via Open-Meteo (`archive-api.open-meteo.com/v1/archive`).
- **Aligned Benchmark Dataset (`data/processed/real_drought_master.csv`):** $3,060$ rows ($510$ per coordinate):
  - `1981` dropped after 12-month lag warmup (`range(12, n - 6)`).
  - `Jul–Dec 2024` reserved as forward target bounds (`target_lead1..6`).
  - `train_val` (1982–2014): $396$ months/site ($2,376$ total rows).
  - `test` (Jan 2015–Jun 2024): $114$ months/site ($684$ total rows).
- **Normalizer Isolation:** Gamma SPI-3 parameters and Gaussian SMDA-3 normalization (`spei3_current`) fitted strictly on `1981–2010`; `StandardScaler` fitted per experiment training split; OOF `LogisticRegression` Platt scaling fitted strictly on pre-2015 training folds.

---

## 2. Reconciled Lead-1 In-Basin Benchmark (`comprehensive_ieee_benchmark.csv`)

Independent mathematical recomputation of Ridge regression ($\alpha=10.0$) matches reported CSV metrics to `0.0000` MAE difference across all in-basin, LORO transfer, few-shot, multi-lead, and pairwise cells.

| Site | Lowest-MAE ML Architecture | Clim MAE | Pers MAE | Best ML MAE | Ridge MAE | Stacking MAE | Best ML $r$ | Best ML $F_1$ | Pers $F_1$ |
|---|---|---|---|---|---|---|---|---|---|
| **CG** | Persistence* / Lasso | 2.4287 | **0.5680** | 0.6619 | 0.7015 | 1.2070 | 0.8012 | 0.9110 | 0.9072 |
| **HA** | GradientBoosting | 0.8791 | 0.6391 | **0.5364** | 0.5953 | 0.5497 | 0.7578 | 0.3478 | 0.4375 |
| **MG** | Stacking_Ensemble | 0.8595 | 0.7085 | **0.5397** | 0.5618 | **0.5397** | 0.7322 | 0.4348 | 0.5424 |
| **NB** | ElasticNet | 1.5580 | 0.9397 | **0.7690** | 0.7780 | 0.8024 | 0.8529 | 0.8103 | 0.8120 |
| **SH** | Stacking_Ensemble | 0.8748 | 0.6844 | **0.4980** | 0.5297 | **0.4980** | 0.7788 | 0.3158 | 0.6000 |
| **ZL** | RandomForest | 0.8626 | 0.7399 | **0.6024** | 0.6714 | 0.6028 | 0.6639 | 0.3000 | 0.5333 |

*\*In humid Congo (CG), persistence achieves lower continuous MAE ($0.5680$) than every ML model.*

---

## 3. Reconciled Zero-Shot Transfer & Complete 6-Site Few-Shot Recovery (`fewshot_adaptation_table.csv`)

Zero-shot LORO transfer (Controlled Ridge, $\alpha=10.0$) increases MAE by $+0.72\%$ (HA) to $+28.56\%$ (NB) and $+57.75\%$ (CG). Contiguous historical local calibration ($5\%=19$, $10\%=39$, $25\%=99$ pre-2015 months) yields:
- **Zambezi–Limpopo (ZL):** `Rec@25% = +48.1%` (`0.7240 -> 0.6987`)
- **Maghreb Zone (MG):** `Rec@25% = +31.0%` (`0.6395 -> 0.6154`)
- **Horn of Africa (HA):** `Rec@25% = +20.9%` (`0.5996 -> 0.5987`)
- **Sahelian Belt (SH):** `Rec@25% = +10.4%` (`0.5634 -> 0.5599`)
- **Nile Basin (NB):** `Rec@25% = +0.4%` (`1.0002 -> 0.9993`)
- **Congo Transition (CG):** `Rec@25% = -7.4%` (`1.1066 -> 1.1367`, negative recovery)

All 6 sites are plotted in `results/figures/ieee_fig3_adaptation_curves.png` and tabulated completely in `fewshot_adaptation_table.csv`.

---

## 4. Statistical Hypothesis Testing & Calibration Validation (`statistical_significance.csv`)

- **Autocorrelation Adjustment:** One-sided Bartlett clamping $\hat{\rho}_1^+ = \max(0, \min(0.9, \hat{\rho}_1))$ prevents upward $N_{\text{eff}}$ inflation on negative lag-1 autocorrelation (`MG`, `NB`, `ZL`), with Bonferroni ($\alpha^*=0.00833$) and BH-FDR ($q_{\text{FDR}}$) computed strictly on `p_value_autocorr_adj`:
  - **MG:** $p_{\text{adj}} = 1.59\times10^{-3}$ (Bonferroni & FDR sig)
  - **SH:** $p_{\text{adj}} = 6.32\times10^{-3}$ (Bonferroni & FDR sig)
  - **NB:** $p_{\text{adj}} = 2.35\times10^{-2}$ (Nominal & FDR sig)
  - **CG:** Persistence better nominally ($t_{\text{adj}}=+2.074, p_{\text{unadj}}=5.13\times10^{-3}, p_{\text{adj}}=4.24\times10^{-2}, q=0.064$)
  - **ZL ($p_{\text{adj}}=0.112$) & HA ($p_{\text{adj}}=0.344$):** Non-significant for Ridge; sensitivity test in `statistical_significance_best_ml.csv` shows ZL Random Forest reaches $p_{\text{adj}}=9.39\times10^{-3}, q=0.019$.
- **Conformal Bounds (`conformal_predictions.csv`):** Horn of Africa split conformal ($n_{\text{proper}}=277$, $n_{\text{cal}}=119$, $\hat{q}=1.459$, nominal $90\%$) achieves **$93.0\%$ empirical test coverage** ($106/114$ months).
- **Leak-Free Cost-Loss Utility (`cost_loss_economic_value.csv`):** Out-of-sample Horn of Africa Ridge + 5-fold chronological OOF Platt calibration ($s = 16/114 = 0.1404$) yields positive $V$ across $C/L \in [0.05, 0.40]$ (peaking at **$V = +0.5257$**), outperforming uncalibrated sigmoid ($V = -0.1094$ at $C/L = 0.20$).
- **Removed Synthetic Artifact:** `results/reconciled/centroid_validation.csv` and all unverified spatial polygon claims (`r > 0.85` / `r = 0.883–0.912`) were permanently deleted.
