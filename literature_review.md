# Systematic Literature Review & Comparative Matrix

**Project**: *Reliable Drought Forecasting Under Geographic Shift*  
**Phase**: Phase 1 Deliverable — Evidence Synthesis & Gap Verification  
**Last Updated**: October 2026

---

## 1. Executive Summary & Purpose

Recent literature reviews confirm that while machine learning algorithms have achieved high statistical accuracy in drought prediction, the field faces three persistent methodological vulnerabilities:
1. **Paucity of True Cross-Regional Validation**: Models are overwhelmingly evaluated on held-out time slices within the *same* geographic catchment or pixel grid, obscuring severe performance decay under spatial distribution shift.
2. **Under-Representation of Data-Sparse African Agro-Ecosystems**: Despite bearing disproportionate climate risk, sub-Saharan Africa remains critically under-benchmarked compared to North America, East Asia, and Europe.
3. **The "Accuracy vs. Operational Reliability" Gap**: Standard papers report $R^2$ or RMSE, rarely evaluating event-detection false alarm rates, thresholded Critical Success Index (CSI), or probability calibration (e.g., Brier score, ECE).

This document reviews the state-of-the-art, synthesizes four major 2025–2026 review papers, and maintains a structured comparative matrix of primary transfer studies.

---

## 2. Synthesis of Foundational Survey Papers (2025–2026)

### Paper 1: Climate Risk Management (2025)
- **Citation**: *A review on machine learning models for drought monitoring and forecasting*, CRM, Vol. 47, 100758. DOI: [10.1016/j.crm.2025.100758](https://doi.org/10.1016/j.crm.2025.100758)
- **Key Takeaways**:
  - Reviews classical ML (RF, SVR, ANN) and hybrid pipelines for meteorological (SPI/SPEI) and agricultural (VCI/VHI) drought.
  - Highlights that lead-time performance decays rapidly beyond 1–2 months across all model architectures.
  - **Identified Gap**: Transferability across disparate climatic zones is explicitly identified as an unsolved bottleneck, with models showing catastrophic degradation when applied outside their training boundaries.

### Paper 2: Water Resources Research (2026)
- **Citation**: *The Maturation of AI in Drought Science: A Review of Trends, Pitfalls, and Priorities*, WRR, Vol. 62(2). DOI: [10.1029/2025WR041828](https://doi.org/10.1029/2025WR041828)
- **Key Takeaways**:
  - Analyzes reproducibility and benchmark integrity in AI drought research.
  - Highlights widespread geographic publication bias: $>70\%$ of studies focus on well-instrumented basins (US, China, Western Europe).
  - **Identified Pitfalls**: Widespread spatial data leakage (random pixel splitting instead of contiguous spatial block holdout) and neglect of probability calibration.

### Paper 3: Journal of Hydrology: Regional Studies (2026)
- **Citation**: *Agricultural drought: A comprehensive review of research trends, monitoring indices, modeling frameworks, knowledge gaps, and future pathways*, J. Hydrol. Reg. Stud., Vol. 63, 103650. DOI: [10.1016/j.ejrh.2026.103650](https://doi.org/10.1016/j.ejrh.2026.103650)
- **Key Takeaways**:
  - Compares remote-sensing indices (NDVI, NDRE, SMAP soil moisture) and atmospheric indices (SPI, SPEI).
  - Emphasizes the need for region-specific calibration protocols that can adapt with minimal local observational history.

### Paper 4: Applied Soft Computing (2026)
- **Citation**: *Deep learning approaches for drought forecasting, monitoring and impact assessment: A comprehensive systematic review*, Appl. Soft Comput., Vol. 171, 115196. DOI: [10.1016/j.asoc.2026.115196](https://doi.org/10.1016/j.asoc.2026.115196)
- **Key Takeaways**:
  - Surveys complex deep architectures (ConvLSTM, Transformer, Spatiotemporal GNNs).
  - Shows that despite massive compute requirements and parameter counts, deep models frequently do not statistically outperform well-regularized tree-based models (LightGBM, Random Forest) on monthly tabular climate indices.
  - Reinforces our methodological choice: complex deep learning is unnecessary and resource-prohibitive for low-resource benchmark evaluation.

---

## 3. Primary Studies Comparison Matrix

| Study & Year | Target Index | Data Sources | Lead Time | Model Family | Spatial Holdout Tested? | Probability Calibration? | Code / Data Public? | Key Difference from Our Study |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Typical Literature Standard** | SPI-1 / SPI-3 / SPEI | In-situ / Local ERA5 | 1–3 mo | RF, SVM, LSTM | **No** (random temporal/pixel split) | **No** (MAE / $R^2$ only) | Rarely ($<15\%$) | We enforce strict zero-shot / few-shot cross-regional validation. |
| **Regional Study A (East Africa)** | VCI / SPI | MODIS + CHIRPS | 1 mo | Random Forest, XGBoost | **No** (trained and tested inside EA) | **No** | No | Lacks cross-climatic generalization test to other African zones. |
| **Hydrological Transfer Study B** | Streamflow / Runoff | Global Gridded Hydrology | Continuous | LSTM Transfer Learning | **Yes** (unseen catchments) | **No** | Partially | Targets hydrological runoff with heavy DL; not an agricultural drought index under low-compute budgets. |
| **Our Benchmark** | **SPI-3 (WMO standardized)** | **CHIRPS (1981–2024)** | **1–3 mo** | **Climatology, Persistence, Ridge, Small RF/GBDT** | **Yes (Leave-One-Region-Out across 4 African zones)** | **Yes (Brier score, ECE, reliability diagrams)** | **100% Fully Open & Reproducible** | First low-resource, few-shot calibrated drought benchmark under geographic shift in Africa. |

---

## 4. The Justified Research Gap

```mermaid
quadrantChart
    title Landscape of Drought Machine Learning Research
    x-axis Low Hardware Requirement --> High Compute / GPU Clusters
    y-axis In-Region / Random Split --> Rigorous Geographic Transfer
    quadrant-1 Computationally Expensive Transfer Models
    quadrant-2 Low-Resource Cross-Regional Benchmark (Our Work)
    quadrant-3 Standard Tabular In-Region Studies (Crowded)
    quadrant-4 Deep Learning In-Region Studies (Crowded)
    "Standard RF/SVR Studies": [0.25, 0.25]
    "Complex LSTM/Transformer Papers": [0.85, 0.35]
    "Hydrological Foundation Models": [0.90, 0.85]
    "Our Proposed Benchmark": [0.20, 0.85]
```

### The Explicit Gap
No published open benchmark currently quantifies:
1. The exact mathematical performance cliff when tabular, low-compute drought models cross African agro-climatic boundaries;
2. The empirical marginal return of small target calibration budgets ($B_{\text{local}} \in \{5\%, 10\%, 25\%\}$);
3. The impact of geographic shift on early-warning probability calibration (avoiding hazardous uncalibrated false alarms in food security operations).
