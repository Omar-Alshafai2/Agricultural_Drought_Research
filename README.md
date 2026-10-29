# Reliable Early Prediction of Agricultural Drought Under Geographic Shift
### A Continental Low-Resource Benchmark for Data-Sparse African Basins

[![Preprint: ESS Open Archive](https://img.shields.io/badge/Preprint-10.22541%2Fessoar.15011075%2Fv1-blue.svg)](https://essopenarchive.org/doi/full/10.22541/essoar.15011075/v1)
[![ORCID: Omar Alshafai](https://img.shields.io/badge/ORCID-0009--0008--1905--7628-green.svg)](https://orcid.org/0009-0008-1905-7628)
[![Hardware: Low-Compute (<15MB RAM)](https://img.shields.io/badge/Hardware-Low--Compute%20(<15MB%20RAM)-brightgreen.svg)](#hardware-design)
[![License: MIT](https://img.shields.io/badge/License-MIT-lightgrey.svg)](LICENSE)

**Author:** Omar Abdelfattah Rashad Ismail Alshafai  
**Affiliation:** Independent Researcher, Egypt  
**Contact:** [omar0alshafai@gmail.com](mailto:omar0alshafai@gmail.com) | [ORCID Profile](https://orcid.org/0009-0008-1905-7628)  
**Preprint:** [https://essopenarchive.org/doi/full/10.22541/essoar.15011075/v1](https://essopenarchive.org/doi/full/10.22541/essoar.15011075/v1)  

---

## 1. Project Overview

Agricultural drought poses severe threats to food security, particularly across vulnerable agricultural systems in Africa where ground-based weather observation networks are sparse. While recent machine learning (ML) literature exhibits high accuracy in predicting drought indices, existing studies predominantly evaluate models within the **same geographical domain** using standard random or chronologically shuffled cross-validation.

This research project tests the **geographic generalization** and **data-efficiency** of drought forecasting models under strict spatiotemporal separation:
1. **Geographic Shift**: How severely does a drought forecasting model degrade when evaluated on an entirely unseen geographic region?
2. **Few-Shot Local Calibration**: Can a modest budget of local historical observations (e.g., 5%, 10%, 25%) restore model utility without requiring complex, computationally prohibitive architectures?
3. **Operational Reliability**: Evaluating not only statistical fit ($R^2$, RMSE, MAE) but also critical drought-event classification, false alarm ratios, Brier scores, and probability calibration.

---

## 2. Research Principles

- **Preregistration & Rigor**: Fix definitions, splits, and metrics *before* inspecting test set performance to eliminate data snooping.
- **Strict Leakage Prevention**:
  - Spatial independence: Test regions contribute zero training samples.
  - Temporal causality: Features at forecast time $t$ use only information available strictly before $t$.
  - Adaptation separation: Calibration data from target regions must strictly precede the target evaluation window.
- **Hardware-Aware Design**: Optimized for low-compute environments (e.g., dual-core Celeron / 2 GB RAM locally; free-tier cloud runtime for larger batch aggregation). No heavy neural networks or GPU dependencies required.

---

## 3. Directory Structure

```text
Agricultural_Drought_Research/
├── README.md                 # Project summary and quickstart
├── research_protocol.md      # Frozen experimental design & hypotheses
├── literature_review.md      # Systematic comparison matrix & literature synthesis
├── references.bib            # BibTeX reference archive
├── data/
│   ├── raw/                  # Download manifests and raw point/grid samples
│   ├── processed/            # Compact tabular features (lagged climate + SPI targets)
│   └── data_dictionary.md    # Metadata, feature definitions, and units
├── notebooks/                # Executable step-by-step exploration (Jupyter/Colab)
│   ├── 01_data_audit.ipynb
│   ├── 02_drought_index.ipynb
│   ├── 03_baselines.ipynb
│   ├── 04_geographic_transfer.ipynb
│   └── 05_reliability_analysis.ipynb
├── src/                      # Reproducible Python modules
│   ├── prepare_data.py       # CHIRPS retrieval & aggregation
│   ├── build_features.py     # Lagged predictor matrix & SPI computation
│   ├── train_baselines.py    # Climatology, Persistence, Linear, Small RF/GBDT
│   ├── evaluate.py           # Metrics (MAE, F1, Brier, Calibration)
│   └── plots.py              # Publication-ready figures & spatial maps
├── results/
│   ├── metrics.csv           # Tabulated benchmark scores
│   ├── experiment_log.csv    # Run logs and parameter tracking
│   └── figures/              # High-resolution publication plots
├── paper/                    # Manuscript drafts
│   ├── outline.md            # Target journal outline and section breakdown
│   ├── methods.md            # Detailed methodology section
│   ├── results.md            # Empirical findings & ablation tables
│   └── limitations.md        # Honest boundary conditions & negative results
└── environment/
    └── requirements.txt      # Lightweight dependencies (numpy, pandas, scikit-learn, etc.)
```

---

## 4. Hardware Strategy

| Environment | Purpose |
| :--- | :--- |
| **Local Machine (2 GB RAM)** | Protocol editing, manuscript drafting, lightweight unit tests, small CSV manipulation, generating Matplotlib plots. |
| **Cloud Runtimes (e.g., Colab)** | Gridded CHIRPS data retrieval, monthly spatial aggregation, baseline & tree model cross-validation. |
| **Storage Hygiene** | Raw regional rasters are aggregated to tabular timeseries ($< 50 \text{ MB}$) before committing locally. |

---

## 5. Permitted Model Stack

1. **Climatology Baseline**: Historical day-of-year / month empirical distribution.
2. **Persistence Baseline**: Current index conditions held constant.
3. **Linear & Regularized Regression**: Ridge ($L_2$) and Lasso ($L_1$) models for transparent, interpretable baselines.
4. **Constrained Random Forest**: Shallow ensemble ($\le 100$ trees, max depth $\le 8$) to capture nonlinear interactions without RAM blowup.
5. **Lightweight Gradient Boosting**: LightGBM or compact XGBoost for state-of-the-art tabular benchmark.
6. **Probability Calibration**: Platt scaling (logistic calibration) and Isotonic regression on predicted drought probabilities.
