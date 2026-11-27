# Agricultural Drought Precursor Forecasting Under Geographic Shift: Six African Basin Locations

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

**Author:** Omar Abdelfattah Rashad Ismail Alshafai (Independent Researcher, Cairo, Egypt)  
**ORCID:** `0009-0008-1905-7628` | **Preprint (v1):** ESS Open Archive (`10.22541/essoar.15011075/v1`)  
**Target Journal:** *Earth Science Informatics* (Springer Nature) — Q1, IF ~4.2, Subscription Track ($0 APC)  
**Repository:** https://github.com/Omar-Alshafai2/Agricultural_Drought_Research

---

## Overview

This repository provides the complete, leak-free computational pipeline, verified tabular outputs, publication figures, and submission manuscripts accompanying:

> **Reliable Seasonal Prediction of Agricultural Drought Precursors Under Geographic Shift: A Multi-Location Benchmark Across Six African Basins**

The benchmark evaluates **10 forecasting architectures** (Climatology, Persistence AR1, Ridge, Lasso, ElasticNet, SVR-RBF, Random Forest, ExtraTrees, Gradient Boosting, and a 5-fold chronological OOF Calibrated Stacking Ensemble) across **44 years (1981–2024)** of Copernicus ECMWF ERA5 daily reanalysis retrieved via Open-Meteo at **six representative single-coordinate African locations**:
- **Nile Basin (NB):** `12.0°N, 32.5°E`
- **Sahelian Belt (SH):** `14.5°N, 0.5°E`
- **Zambezi–Limpopo (ZL):** `16.5°S, 28.5°E`
- **Maghreb Zone (MG):** `34.0°N, 5.0°W`
- **Congo Transition (CG):** `0.5°N, 22.0°E`
- **Horn of Africa (HA):** `4.5°N, 42.0°E`

> **Explicit Scope Notice:** All results evaluate six single-coordinate ERA5 grid cells rather than multi-pixel catchment polygon averages.

---

## Key Verified Findings (Test Era: Jan 2015–Jun 2024, $N = 114$ months/site)

1. **Geographic Distribution Shift (Controlled Ridge, Lead 1):** Zero-shot Leave-One-Basin-Out (LORO) transfer increases Lead-1 MAE by $+0.72\%$ (HA), $+6.36\%$ (SH), $+7.83\%$ (ZL), $+13.83\%$ (MG), $+28.56\%$ (NB), and $+57.75\%$ in equatorial humid Congo (CG).
2. **Complete Few-Shot Adaptation Recovery ($25\%$ budget, $N = 99$ pre-2015 months):** Recovers $+48.1\%$ of lost Ridge skill in ZL, $+31.0\%$ in MG, $+20.9\%$ in HA, $+10.4\%$ in SH, $+0.4\%$ in NB, and $-7.4\%$ in CG.
3. **Statistical Significance (Bartlett-Adjusted Paired Tests, Bonferroni $\alpha^* = 0.00833$):** Controlled Ridge significantly outperforms persistence in Maghreb ($p_{\text{adj}} = 0.0016$) and Sahel ($p_{\text{adj}} = 0.0063$), reaches nominal/FDR significance in Nile ($p_{\text{adj}} = 0.0235, q = 0.047$), is non-significant in Zambezi ($p_{\text{adj}} = 0.112$) and Horn ($p_{\text{adj}} = 0.344$), while persistence outperforms ML in humid Congo ($p_{\text{adj}} = 0.0424$).
4. **Tail-Shrinkage Paradox & Calibration:** Continuous ML reduces Lead-1 MAE across five semi-arid/monsoonal sites but exhibits lower thresholded $\hat{y} \le -1.0$ $F_1$-scores ($0.30$–$0.43$) than raw persistence ($0.44$–$0.60$) in dryland sites; empirical Platt calibration lowers Ridge ECE to $0.054$–$0.113$ (mean $0.089$).
5. **Empirical Conformal Bounds & Leak-Free Economic Utility (Horn of Africa):** Split Conformal Prediction ($\hat{q} = 1.459$, nominal $90\%$ target) achieves **$93.0\%$ empirical test coverage** ($106/114$ months). Strictly out-of-sample Platt-calibrated Ridge achieves positive Richardson–Thompson relative economic value over $C/L \in [0.05, 0.40]$ (peaking at **$V = +0.5257$** near base rate $s = 0.1404$), whereas uncalibrated sigmoid probabilities drop negative ($V = -0.1094$ at $C/L = 0.20$).
6. **Hardware Footprint:** Full execution runs deterministically (`random_state=42`, `n_jobs=1`) on a single CPU in `<5 min` and `<350 MB` RAM.

---

## Repository Structure

```text
├── REVISED_SOURCE_CODE/               # Reconciled leak-free scientific pipeline
│   ├── fetch_real_satellite_data.py   # Open-Meteo ERA5 archive extraction (1981-2024)
│   ├── build_continental_features.py  # 1981-2010 frozen SPI-3 / SMDA-3 & 16 causal features
│   ├── train_continental_benchmark.py # 10 models, LORO zero-shot, few-shot, 4 leads
│   ├── explainability_and_stats.py    # Permutation FI, Bartlett-clamped stats, SPI-3 vs SMDA-3
│   ├── advanced_frontiers.py          # Pairwise 6x6 matrix, split conformal, OOF cost-loss
│   └── evaluate.py                    # Core deterministic regression & event metrics
├── data/
│   ├── raw/real_satellite_africa_1981_2024.csv   # 3,168 monthly rows (0 NaNs)
│   └── processed/real_drought_master.csv         # 3,060 aligned rows (396 train + 114 test/site)
├── results/
│   ├── reconciled/                    # All verified benchmark CSVs & statistical tables
│   └── figures/                       # ieee_fig1..ieee_fig8.png publication figures
├── paper/                             # Springer LaTeX (springer_manuscript.tex), cover letter, highlights
├── compute_tables.py                  # Table reconciliation & hyperparameter summary
├── generate_reconciled_figures.py     # Generates ieee_fig1..ieee_fig8.png from CSVs
├── generate_revised_pdf.py            # Builds REVISED_MANUSCRIPT.pdf (Earth Science Informatics)
├── generate_revised_docx.py           # Builds REVISED_MANUSCRIPT.docx (Earth Science Informatics)
├── generate_cover_letter_pdf.py       # Builds paper/cover_letter.pdf (Earth Science Informatics)
├── generate_pdf.py                    # Syncs paper/research_paper.pdf with REVISED_MANUSCRIPT.pdf
├── SPRINGER_SUBMISSION_CHECKLIST.md   # Springer Nature portal & declarations checklist
├── references.bib                     # 28 verified BibTeX citations
└── src/                               # Archived initial exploratory scripts (superseded)
```

---

## Quick Reproduction

```bash
python REVISED_SOURCE_CODE/fetch_real_satellite_data.py
python REVISED_SOURCE_CODE/build_continental_features.py
python REVISED_SOURCE_CODE/train_continental_benchmark.py
python REVISED_SOURCE_CODE/explainability_and_stats.py
python REVISED_SOURCE_CODE/advanced_frontiers.py
python compute_tables.py
python generate_reconciled_figures.py
python generate_revised_pdf.py
python generate_revised_docx.py
```

---

## Data Attribution & License

- **Earth Observation Data:** Contains modified Copernicus Climate Change Service (C3S) ERA5 reanalysis information (1981–2024; Hersbach et al., 2020) accessed via the Open-Meteo Historical Weather API (Zippenfenig, 2023) under **Creative Commons Attribution 4.0 (CC BY 4.0)**. Neither the European Commission nor ECMWF is responsible for any use made of the Copernicus information.
- **Software & Derived Tables:** Released under the [MIT License](LICENSE).
