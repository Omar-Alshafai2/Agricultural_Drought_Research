# Research Manuscript Blueprint & Section Outline

**Target Venue Type**: Hydrology / Climate Risk / Remote Sensing Journal  
*(e.g., Journal of Hydrology: Regional Studies, Climate Risk Management, or Agricultural Water Management)*  
**Proposed Title**: *Reliable Drought Forecasting Under Geographic Shift: A Low-Resource Benchmark for Data-Sparse African Regions*

---

## Abstract
- **Context**: Rapid growth of machine learning for agricultural drought early warning, juxtaposed with the reality that most models are evaluated locally without spatial out-of-distribution stress-testing.
- **Problem**: In data-sparse African environments, models must often be transferred from data-rich reference zones. How severely do low-resource models deteriorate under geographic shift, and can tiny local historical adaptation budgets restore utility?
- **Method**: Strict leave-one-region-out benchmarking across four distinct African agro-climatic zones (East Africa, Sahel, Southern Africa, North Africa) using CHIRPS precipitation (1981–2024). Models evaluated include climatology, persistence, regularized linear models, and constrained random forests under $0\%$, $5\%$, $10\%$, and $25\%$ target-region historical calibration.
- **Key Findings**: *(To be populated upon empirical experiment completion)*
  - Quantification of the generalization drop ($\Delta \text{MAE}, \Delta \text{F1}$).
  - Required calibration sample size for threshold recovery.
  - Probability calibration error (ECE) under spatial shift.
- **Significance**: Delivers an open, low-compute benchmark protocol proving that expensive deep learning architectures are not mandatory for reliable, calibrated early warnings.

---

## 1. Introduction
- **1.1 The Challenge of Agricultural Drought in Africa**: Human impacts, vulnerability of rainfed agriculture, lack of dense meteorological station networks.
- **1.2 The Methodological Mirage in AI Drought Literature**: Current dominance of random cross-validation, lack of true spatial out-of-distribution holdouts, pervasive leakage risks.
- **1.3 Low-Compute Realities**: Why deep neural nets (transformers, large LSTMs) pose reproducibility and operational barriers in resource-constrained national hydromet services.
- **1.4 Research Objectives & Novelty**:
  - Quantifying degradation across distinct atmospheric regimes.
  - Investigating sample efficiency of few-shot local re-calibration.
  - Benchmarking probabilistic reliability and calibration alongside standard regression metrics.

---

## 2. Study Areas and Data
- **2.1 Agro-Ecological Zones**:
  - Bimodal East Africa (Horn of Africa).
  - Unimodal Sahelian semi-arid belt.
  - Subtropical Southern Africa.
  - Mediterranean-transition North Africa.
- **2.2 CHIRPS Gridded Precipitation Record**: 1981–2024 monthly series, resolution, station blending properties, validation history in Africa.
- **2.3 Standardized Precipitation Index Formulation**: Mathematical definition of SPI-3, two-parameter Gamma fitting, zero-precipitation correction, and standard normal quantile transformation.

---

## 3. Methodology & Benchmark Protocol
- **3.1 Anti-Leakage Experimental Design**:
  - Chronological holdout: 1981–2014 (training/calibration era) vs. 2015–2024 (unseen test era).
  - Spatial holdout: Leave-One-Region-Out (LORO).
- **3.2 Model Hierarchy**:
  - Climatology & Persistence (strict physical reference).
  - Ridge & Lasso Regularized Linear Baselines.
  - Constrained Random Forest (depth-limited, low RAM footprint).
- **3.3 Few-Shot Adaptation Regimes**:
  - Zero-shot ($0\%$ target data).
  - $5\%$, $10\%$, and $25\%$ pre-test historical samples.
- **3.4 Evaluation Metrics**:
  - Regression: MAE, RMSE, Pearson $r$.
  - Detection: Precision, Recall (POD), F1, Threat Score (CSI).
  - Calibration: Brier Score, Expected Calibration Error (ECE), Reliability Curves.

---

## 4. Results
- **4.1 Baseline Performance within Native Regions (In-Distribution)**: Table 1.
- **4.2 The Cost of Geographic Shift (Zero-Shot Transfer)**: Table 2, Figure 1.
- **4.3 Marginal Returns of Local Historical Calibration Data**: Figure 2 (Learning curves across budgets).
- **4.4 Warning Reliability & False Alarm Analysis**: Figure 3 (Reliability diagrams & ECE breakdown).

---

## 5. Discussion
- **5.1 Why Do Models Fail Across Geographic Boundaries?**: Differences in rainfall seasonality, teleconnection dominance (ENSO vs. IOD vs. NAO), and rainfall distribution tails.
- **5.2 The Practical Value of Low-Compute Modeling**: Demonstrating that small, calibrated tree ensembles can rival or exceed uncalibrated complex models without GPU infrastructure.
- **5.3 Policy & Operational Early-Warning Implications**: What this means for regional food security early-warning networks (FEWS NET, ICPAC, AGRHYMET).

---

## 6. Limitations and Future Work
- **6.1 Rainfall-Only Proxy Limitation**: SPI-3 measures meteorological deficits, not total soil moisture or crop yield losses (evapotranspiration and soil texture effects).
- **6.2 Gridded Satellite Uncertainty**: Inherent satellite retrieval uncertainties in complex topography.
- **6.3 Next Steps**: Incorporating low-footprint reanalysis temperature (SPEI) and NASA SMAP soil moisture validation.

---

## 7. Conclusion & Open Science Statement
- Summary of verified benchmark results.
- Open repository link (code, data pipelines, notebooks, and model checkpoints).
