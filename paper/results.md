# Summary of Verified Results (Test Era: Jan 2015–Jun 2024, $N = 114$ Months/Site)

All metrics below match `results/reconciled/comprehensive_ieee_benchmark.csv`, `fewshot_adaptation_table.csv`, `statistical_significance.csv`, `conformal_predictions.csv`, and `cost_loss_economic_value.csv`.

## 1. In-Basin Lead-1 Benchmark
- **Maghreb (MG):** Stacking Ensemble `0.5397` ($r=0.732$, Ridge `0.5618`) vs. Persistence `0.7085` ($p_{\text{adj}}=0.0016$, Bonferroni sig.)
- **Sahel (SH):** Stacking Ensemble `0.4980` ($r=0.779$, Ridge `0.5297`) vs. Persistence `0.6844` ($p_{\text{adj}}=0.0063$, Bonferroni sig.)
- **Horn of Africa (HA):** GBDT `0.5364` ($r=0.758$, Ridge `0.5953`) vs. Persistence `0.6391` (Ridge $p_{\text{adj}}=0.344$, n.s.)
- **Zambezi–Limpopo (ZL):** Random Forest `0.6024` ($r=0.664$, Ridge `0.6714`) vs. Persistence `0.7399` (Ridge $p_{\text{adj}}=0.112$, n.s.; RF $p_{\text{adj}}=0.0094$)
- **Nile Basin (NB):** ElasticNet `0.7690` ($r=0.853$, Ridge `0.7780`) vs. Persistence `0.9397` (Ridge $p_{\text{adj}}=0.0235$, nominal/FDR sig.)
- **Congo Transition (CG):** **Persistence `0.5680`** beats every ML model (Lasso `0.6619`, Ridge `0.7015`; Persistence advantage $p_{\text{adj}}=0.0424$).

## 2. LORO Zero-Shot Transfer & Few-Shot Recovery (Controlled Ridge, $\alpha=10.0$)
- **Zero-Shot Penalty:** $+0.72\%$ (HA), $+6.36\%$ (SH), $+7.83\%$ (ZL), $+13.83\%$ (MG), $+28.56\%$ (NB), $+57.75\%$ (CG).
- **25% Chronological Recovery ($N=99$ months):** `+48.1%` (ZL), `+31.0%` (MG), `+20.9%` (HA), `+10.4%` (SH), `+0.4%` (NB), `-7.4%` (CG).

## 3. Uncertainty & Economic Utility (Horn of Africa)
- **Split Conformal ($\hat{q}=1.459$, $\alpha=0.10$):** Empirical test coverage `106/114 = 93.0%`.
- **Leak-Free Cost-Loss Utility (Out-of-Sample Platt Ridge, $s=0.1404$):** Positive $V$ over `C/L in [0.05, 0.40]`, peaking at `V = +0.5257` at `C/L = 0.15` (uncalibrated sigmoid `V = -0.1094` at `C/L = 0.20`).
