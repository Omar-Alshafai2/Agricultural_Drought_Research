# Reproducibility Guide

Every experiment, CSV table, figure, and formatted manuscript in this repository can be reproduced deterministically on standard single-CPU hardware (`<350 MB` peak RAM, `<5 minutes` total runtime).

---

## 1. Software & Determinism Specification

- **Tested Runtime:** Python 3.8 / 3.13
- **Core Packages:** `numpy`, `pandas`, `scikit-learn`, `scipy`, `matplotlib`, `fpdf2`, `python-docx`
- **Deterministic Controls:** `random_state=42`, `n_jobs=1` across all ensemble regressors (`RandomForestRegressor`, `ExtraTreesRegressor`, `GradientBoostingRegressor`, permutation feature importance, and out-of-fold calibration splits).

Install core dependencies cleanly if needed:
```bash
pip install numpy pandas scikit-learn scipy matplotlib fpdf2 python-docx requests
```

---

## 2. Step-by-Step Pipeline Execution

### Step 1 — Fetch ERA5 Archive via Open-Meteo (CC BY 4.0)
```bash
python REVISED_SOURCE_CODE/fetch_real_satellite_data.py
```
- Retrieves 44 years (1981–2024) of daily precipitation and 2-m temperature at the six target coordinates via `archive-api.open-meteo.com/v1/archive` (`3,168` monthly rows = `6 x 528`, `0` NaNs) -> writes `data/raw/real_satellite_africa_1981_2024.csv`.

### Step 2 — Causal Feature Engineering & Reference Normalization
```bash
python REVISED_SOURCE_CODE/build_continental_features.py
```
- Fits two-parameter Gamma SPI-3 distributions and Gaussian SMDA-3 parameters (`spei3_current`) strictly on `1981–2010` per calendar month.
- Computes all 16 predictors (`FEATURE_COLS`) strictly at forecast origin $t_0$ and extracts aligned horizon targets `target_lead1`, `target_lead2`, `target_lead3`, `target_lead6` across `range(12, n - 6)`.
- Output: `data/processed/real_drought_master.csv` (`3,060` rows: `396` pre-2015 training/calibration rows + `114` aligned Jan 2015–Jun 2024 test rows per site).

### Step 3 — 10-Model, LORO Transfer, Few-Shot & Multi-Lead Benchmarks
```bash
python REVISED_SOURCE_CODE/train_continental_benchmark.py
```
- Evaluates Climatology, Persistence (AR1), Ridge ($\alpha=10.0$), Lasso ($\alpha=0.01$), ElasticNet ($\alpha=0.01, l_1=0.5$), SVR-RBF ($C=1.0$), Random Forest, ExtraTrees, Gradient Boosting, and 5-fold chronological OOF `CalibratedStackingRegressor`.
- Runs Leave-One-Basin-Out (LORO) zero-shot transfer, contiguous few-shot adaptation (`5% = 19`, `10% = 39`, `25% = 99` earliest 1982–2014 months), and multi-lead evaluation ($L \in \{1, 2, 3, 6\}$).
- Outputs: `results/reconciled/comprehensive_ieee_benchmark.csv`, `fewshot_adaptation_table.csv`.

### Step 4 — XAI Permutation Importance, Bartlett-Adjusted Stats & SMDA-3 Comparison
```bash
python REVISED_SOURCE_CODE/explainability_and_stats.py
```
- Computes permutation feature importance (`feature_importance.csv`), forward SPI-3 vs. SMDA-3 comparison with and without `spei3_current` (`spei_vs_spi_comparison.csv`), and paired Student $t$ / Wilcoxon tests with conservative clamped Bartlett adjustment ($\hat{\rho}_1^+ = \max(0, \min(0.9, \hat{\rho}_1))$), Bonferroni ($\alpha^*=0.00833$), and BH-FDR on `p_value_autocorr_adj` (`statistical_significance.csv`, `statistical_significance_best_ml.csv`).

### Step 5 — Pairwise Matrix, Split Conformal Bounds & Leak-Free Cost-Loss Utility
```bash
python REVISED_SOURCE_CODE/advanced_frontiers.py
```
- Generates $6 \times 6$ Ridge pairwise transfer MAE (`pairwise_transfer_matrix.csv`), Horn of Africa split conformal bounds ($n_{\text{proper}}=277$, $n_{\text{cal}}=119$, $\hat{q}=1.459$, empirical test coverage $106/114 = 93.0\%$ in `conformal_predictions.csv`), and out-of-sample Platt-calibrated Ridge Richardson–Thompson economic value (`cost_loss_economic_value.csv`).

### Step 6 — Reconciliation Tables, Figures & Formatted Manuscripts
```bash
python compute_tables.py
python generate_reconciled_figures.py
python generate_revised_pdf.py
python generate_revised_docx.py
python generate_cover_letter_pdf.py
python generate_pdf.py
```

---

## 3. Expected Verified Reference Checksums (Sanity Check)

After running Steps 1–6 cleanly, verify these exact benchmarks:
- **In-Basin Ridge Lead-1 MAE (`comprehensive_ieee_benchmark.csv`):** `0.5297` (SH), `0.5618` (MG), `0.5953` (HA), `0.6714` (ZL), `0.7015` (CG), `0.7780` (NB).
- **Congo Persistence Lead-1 MAE:** `0.5680` (beats every ML architecture in Congo).
- **25% Few-Shot Ridge Recovery (`fewshot_adaptation_table.csv`):** `+48.1%` (ZL), `+31.0%` (MG), `+20.9%` (HA), `+10.4%` (SH), `+0.4%` (NB), `-7.4%` (CG).
- **Conformal Coverage (HA):** `106/114 = 93.0%` ($\hat{q} = 1.459$).
- **Peak Economic Value (HA Out-of-Sample Platt Ridge):** `V = +0.5257` at `C/L = 0.15` (positive over `C/L in [0.05, 0.40]`; base rate `s = 16/114 = 0.1404`).
