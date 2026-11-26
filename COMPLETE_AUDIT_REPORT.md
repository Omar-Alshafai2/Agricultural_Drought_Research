# Comprehensive Scientific Audit & Research Integrity Report
**Project Title**: Reliable Early Prediction of Agricultural Drought Under Geographic Shift: A Continental Low-Resource Benchmark for Data-Sparse African Basins  
**Author**: Omar Abdelfattah Rashad Ismail Alshafai (Independent Researcher, Egypt; ORCID: [0009-0008-1905-7628](https://orcid.org/0009-0008-1905-7628))  
**Auditor**: Senior Scientific Audit & Publication Review Team  
**Date of Audit**: November 2026  
**Target Publication Venues**: IEEE Journal of Selected Topics in Applied Earth Observations and Remote Sensing (JSTARS) / IEEE Transactions on Geoscience and Remote Sensing (TGRS) / IEEE Geoscience and Remote Sensing Letters (GRSL)

---

## Executive Summary

This report provides an exhaustive, forensic scientific audit of the codebase, data artifacts, mathematical definitions, experimental pipeline, and publication manuscript for the research project titled *"Reliable Early Prediction of Agricultural Drought Under Geographic Shift: A Continental Low-Resource Benchmark for Data-Sparse African Basins"*.

The audit examined every Git commit, source code file, raw and processed CSV dataset, statistical calculation, and manuscript claim. The central finding of this audit is that **the project contains a genuine, scientifically sound core concept—evaluating machine learning transferability under geographic domain shift across African agricultural basins—but suffered from critical version desynchronization, unverified synthetic placeholders, mathematical approximations, and reporting discrepancies that prevent it from passing peer review in its current form.**

Crucially, **no evidence of malicious scientific fabrication or intentional fraud was found.** Instead, the audit identified that during the evolution of the project:
1. The initial project was designed as a lightweight proof-of-concept on 4 agro-ecological zones with synthetic data.
2. The author subsequently expanded the scope to 6 continental basins and successfully acquired 44 years (1981–2024) of real Copernicus ECMWF ERA5 reanalysis data via Open-Meteo.
3. However, when the computational experiments were executed on the real ERA5 dataset, the generated numerical CSV files (`results/comprehensive_ieee_benchmark.csv`, `results/statistical_significance.csv`, etc.) **were never synchronized back into the manuscript markdown (`paper/ieee_manuscript.md`), LaTeX draft (`paper/ieee_manuscript.tex`), or compiled PDF (`paper/research_paper.pdf`)**. Consequently, the submitted manuscript reported numbers from an earlier synthetic run.
4. Several secondary analyses contained critical implementation shortcuts (e.g., synthetic sine waves used for planetary teleconnections, target leakage in SPEI predictability, a hardcoded conditional in the p-value classification script, and single-coordinate spatial sampling rather than basin-wide polygon integration).

This report documents every discrepancy, identifies root causes, establishes exact numerical ground truth, and outlines the required structural and methodological corrections.

---

## 1. Complete Inventory of Project Artifacts

### 1.1 Source Code Directory (`src/`)
| File | Size (Bytes) | Role & Operational Status | Audit Finding |
| :--- | :--- | :--- | :--- |
| `src/fetch_real_satellite_data.py` | 5,328 | Downloads ERA5 daily precipitation and 2m temperature via Open-Meteo API for 6 coordinates (1981–2024); computes Thornthwaite PET. | **Functional**. Fetches real ERA5 point data. However, queries a **single lat/lon coordinate per basin**, not basin-polygon integrated averages. |
| `src/build_real_features.py` | 983 | Wrapper script invoking `build_continental_feature_table` on `data/raw/real_satellite_africa_1981_2024.csv`. | **Functional**. Successfully generated `data/processed/real_drought_master.csv`. |
| `src/build_continental_features.py` | 6,508 | Calculates 3-month accumulated precipitation/deficit, monthly-stratified SPI-3 and SPEI-3, 12 lag features, and 4 lead targets ($L \in \{1, 2, 3, 6\}$). | **Functional with Caveats**. SPI-3 uses standard Gamma; SPEI-3 uses a Gaussian z-score approximation of $P - PET$ rather than log-logistic fitting; first 2 months (indices 0 and 1) use heuristic multiplication (`* 3.0` and `* 1.5`) rather than proper warmup trimming. |
| `src/build_features.py` | 8,339 | Legacy feature builder for the original 4-region prototype. Contains pure-Python Abramowitz-Stegun normal quantile and incomplete Gamma functions. | **Legacy Artifact**. Unused in the 6-basin continental pipeline, but its `incomplete_gamma_p` and `prob_to_normal_quantile` functions were imported by `build_continental_features.py`. |
| `src/train_continental_benchmark.py` | 11,259 | Core benchmarking engine: evaluates 10 model architectures across 6 basins, in-basin vs. LORO zero-shot, few-shot adaptation (0%, 5%, 10%, 25%), and multi-lead decay ($L=1, 2, 3, 6$). | **Execution Discrepancy**. Model 10 ("Stacking Ensemble") is implemented as a simple unweighted average of predictions, not a meta-regressor. Probability calibration uses a hardcoded sigmoid `1 / (1 + exp(v + 1))`, not isotonic regression. Calibration candidates are shuffled randomly across time, violating chronological block structure. |
| `src/advanced_frontiers.py` | 10,928 | Computes Split Conformal Prediction, 6x6 Pairwise Transfer Matrix, Richardson-Thompson Cost-Loss Economic Value, and Climate Teleconnections. | **Severe Finding in Teleconnections**. Conformal prediction and cost-loss are mathematically sound. Pairwise transfer matrix is valid. However, Section 4 (Planetary Teleconnections) synthesized ENSO/IOD indices using a mathematical sine wave formula `math.sin(year*0.4 + month*0.5) * 1.2 + Gaussian noise` rather than real NOAA ONI / DMI data! |
| `src/explainability_and_stats.py` | 8,086 | Computes permutation feature importance, paired t-tests, Wilcoxon signed-rank tests, and SPI vs. SPEI comparison. | **Critical Logic Bug & Data Leakage**. Line 135 hardcodes `"is_statistically_significant": "True (p < 0.001)" if p_val_t < 0.001 else "True (p < 0.05)"`, causing non-significant p-values (e.g., HA $p=0.173$, NB $p=0.260$) to be labeled as significant! In Section 3, when evaluating SPEI-3 predictability, `spei3_current` was included in `FEATURE_COLS`, creating 100% target leakage ($MAE \approx 0.02$). |
| `src/evaluate.py` | 3,676 | Evaluation utility: continuous metrics (MAE, RMSE, Pearson $r$), event metrics (Precision, Recall, F1, CSI), and calibration (Brier Score, ECE). | **Mathematically Sound**. Formulas for continuous, contingency, and calibration metrics are correct. |
| `src/extract_continental_data.py` | 5,387 | Generates synthetic multi-sensor dataset across 6 basins (`continental_africa_multi_sensor.csv`). | **Obsolete Prototype**. Replaced by `fetch_real_satellite_data.py`. |
| `src/gee_data_extractor.js` | 2,665 | Google Earth Engine JavaScript API script intended to extract CHIRPS and ERA5-Land polygon zonal statistics. | **Unexecuted Template**. Never run in production due to lack of automated Earth Engine cloud export authentication. |

### 1.2 Data Directory (`data/`)
| File | Rows | Time Span | Origin | Status |
| :--- | :--- | :--- | :--- | :--- |
| `data/raw/real_satellite_africa_1981_2024.csv` | 3,168 (528 mo $\times$ 6 basins) | 1981–2024 | Open-Meteo ERA5 API | **100% Real Historical Data** for 6 basin center-point coordinates. |
| `data/processed/real_drought_master.csv` | 3,060 (510 mo $\times$ 6 basins) | 1982–2024 | Derived from real ERA5 | **100% Real Derived Features**. 18 warmup months dropped for lag12 and lead6 alignment. |
| `data/raw/continental_africa_multi_sensor.csv` | 3,168 | 1981–2024 | `extract_continental_data.py` | **Synthetic Data**. Generated by random pseudo-stochastic formulas. |
| `data/processed/continental_drought_master.csv` | 3,060 | 1982–2024 | Derived from synthetic raw | **Synthetic Processed Features**. The source of all numbers in the original manuscript tables! |
| `data/raw/monthly_precipitation_africa.csv` | 2,112 (528 mo $\times$ 4 regions) | 1981–2024 | Synthetic generator | **Legacy Synthetic Prototype** (4 regions). |
| `data/processed/drought_tabular_master.csv` | 2,053 | 1982–2024 | Derived from 4-region raw | **Legacy Synthetic Prototype** (4 regions). |

### 1.3 Results Directory (`results/`)
| File | Rows | Generation Script | Real vs Synthetic Source |
| :--- | :--- | :--- | :--- |
| `results/comprehensive_ieee_benchmark.csv` | 102 | `src/train_continental_benchmark.py` | Generated from `real_drought_master.csv`. |
| `results/statistical_significance.csv` | 6 | `src/explainability_and_stats.py` | Generated from `real_drought_master.csv`. |
| `results/conformal_predictions.csv` | 114 | `src/advanced_frontiers.py` | Generated from `real_drought_master.csv`. |
| `results/cost_loss_economic_value.csv` | 11 | `src/advanced_frontiers.py` | Generated from `real_drought_master.csv`. |
| `results/feature_importance.csv` | 96 | `src/explainability_and_stats.py` | Generated from `real_drought_master.csv`. |
| `results/pairwise_transfer_matrix.csv` | 6 | `src/advanced_frontiers.py` | Generated from `real_drought_master.csv`. |
| `results/spei_vs_spi_comparison.csv` | 6 | `src/explainability_and_stats.py` | Generated from `real_drought_master.csv` (contains target leakage). |
| `results/teleconnection_coupling.csv` | 6 | `src/advanced_frontiers.py` | Generated from `real_drought_master.csv` with synthetic sine-wave ENSO/IOD. |
| `results/metrics.csv` | 28 | `src/train_baselines.py` | **Legacy Synthetic Artifact** (4 regions). |

---

## 2. Git Commit History Investigation

A forensic examination of the Git repository history (`git log --stat -p`) reveals the exact step-by-step evolution of the research project:

```mermaid
gitGraph
   commit id: "d19b92a" tag: "Initial Phase" msg: "Initial benchmark on 4 synthetic regions"
   commit id: "68e96a3" msg: "Expand to 6 continental basins (synthetic)"
   commit id: "534f84d" msg: "Draft ieee_manuscript.md with synthetic results"
   commit id: "eb46c27" tag: "Real Data Pivot" msg: "Introduce fetch_real_satellite_data.py & real_drought_master.csv"
   commit id: "9c2db58" msg: "Re-run training on real data -> results/*.csv updated"
   commit id: "d86c4c5" tag: "DESYNCHRONIZATION" msg: "Generate PDF without updating manuscript markdown tables"
   commit id: "a883131" tag: "Submission" msg: "Submit out-of-sync manuscript to RSE"
```

### Detailed Evolution Breakdown:
1. **Commit `d19b92a` (Initial Phase - 4 Agro-Ecological Zones)**:
   - The author originally designed the study for 4 regions: Eastern Africa (`EA`), Sahelian Africa (`SH`), Southern Africa (`SA`), Northern Africa (`NA`).
   - `research_protocol.md` and `data/data_dictionary.md` were written to define this 4-region protocol.
   - The data was generated using a simple mathematical model (`random.Random(100)`).
2. **Commit `68e96a3` & `534f84d` (Continental Expansion to 6 Basins - Synthetic Stage)**:
   - Recognizing that 4 generalized zones were insufficient for continental hydrometeorology, the author expanded the study to 6 major river basins: Nile River Basin (`NB`), Sahelian Agropastoral Belt (`SH`), Zambezi-Limpopo Basin (`ZL`), Maghreb Agricultural Zone (`MG`), Congo Transition Belt (`CG`), and Horn of Africa (`HA`).
   - The script `extract_continental_data.py` created a 6-basin synthetic dataset.
   - The machine learning pipeline was executed on this synthetic dataset.
   - **Crucially**, the author wrote `paper/ieee_manuscript.md` and hardcoded the synthetic experiment results into Tables I, II, III, IV, and V.
3. **Commit `eb46c27` (Real Data Acquisition Pivot)**:
   - The author developed `src/fetch_real_satellite_data.py` to replace the synthetic data with genuine Earth Observation data.
   - The script successfully queried the Open-Meteo ERA5 historical archive for the 6 basin center-point coordinates from 1981-01-01 to 2024-12-31 (44 years).
   - `data/raw/real_satellite_africa_1981_2024.csv` and `data/processed/real_drought_master.csv` were produced.
4. **Commit `9c2db58` (Pipeline Execution on Real Data)**:
   - `src/train_continental_benchmark.py` and `src/advanced_frontiers.py` were run against `data/processed/real_drought_master.csv`.
   - The outputs in `results/` (`comprehensive_ieee_benchmark.csv`, etc.) were updated with genuine numerical results.
5. **Commit `d86c4c5` to `a883131` (The Desynchronization Failure)**:
   - When preparing `paper/research_paper.pdf`, the author ran `generate_pdf.py`. However, `generate_pdf.py` and `paper/ieee_manuscript.md` contained hardcoded strings and numbers written during the synthetic phase.
   - The manuscript text was **never updated** with the real ERA5 numbers from `results/comprehensive_ieee_benchmark.csv`!
   - As a result, the paper submitted to *Remote Sensing of Environment* (and archived on ESS Open Archive) contained synthetic tables and claims that directly contradicted the CSV files stored in the repository.

---

## 3. Comprehensive Discrepancy Matrix: Paper Text vs. Real Data CSVs

The table below documents the glaring contradictions between what is claimed in the manuscript (`paper/ieee_manuscript.md`) and what is actually present in the real data CSVs (`results/comprehensive_ieee_benchmark.csv` and `results/statistical_significance.csv`):

| Metric / Item | Manuscript Claim (`ieee_manuscript.md`) | Actual Value in Real CSV (`results/`) | Severity | Scientific Impact |
| :--- | :--- | :--- | :--- | :--- |
| **Data Source Claim** | "CHIRPS v2.0 satellite precipitation ($0.05^\circ$) and ERA5-Land ($0.1^\circ$) polygon zonal averages" | Open-Meteo ERA5 point queries at **single lat/lon coordinates** (e.g. lat 12.0, lon 32.5 for Nile). CHIRPS was never downloaded. | **CRITICAL** | Misrepresents spatial sampling resolution and satellite data source. Must be honestly described as ERA5 reanalysis point sampling. |
| **Congo In-Basin MAE** | **0.2869** (Table I) / **0.3173** (Table II & V) | Ridge: **0.7015**, RF: **1.3919**, Stacking: **1.0670**, Persistence: **0.5680** | **CRITICAL** | Internal contradiction in paper (0.2869 vs 0.3173). On real data, ML models performed poorly in Congo (RF MAE 1.39 vs Persistence 0.568). |
| **Zambezi-Limpopo MAE** | **0.3188** (Table I) / **0.4506** (Table V) | ExtraTrees: **0.5750**, Ridge: **0.5754**, RF: **0.6024**, Persistence: **0.7399** | **MAJOR** | Internal paper contradiction. In reality, ML improves upon Persistence (0.575 vs 0.740). |
| **Sahelian Belt MAE** | **0.3421** (Table I) / **0.2839** (Table V) | ExtraTrees: **0.5057**, RF: **0.5195**, Ridge: **0.5126**, Persistence: **0.6844** | **MAJOR** | Internal paper contradiction. |
| **Horn of Africa Persistence MAE** | **0.3657** (Table I & V) | Persistence: **0.6391**, Ridge: **0.5401**, RF: **0.5697** | **MAJOR** | Paper reported synthetic persistence MAE (0.3657) instead of real (0.6391). |
| **Statistical Significance: HA** | "$t = -2.616, p = 1.01 \times 10^{-2}$ (**$p < 0.05$**)" (Table V) | $t = -1.370, p_{\text{ttest}} = \mathbf{0.1734}, p_{\text{wilcox}} = \mathbf{0.6746}$ (**NOT SIGNIFICANT**) | **CRITICAL** | False claim of statistical significance. On real data, RF is not statistically significantly better than persistence in HA ($p = 0.173$). |
| **Statistical Significance: NB** | "$t = -3.251, p = 1.52 \times 10^{-3}$ (**$p < 0.01$**)" (Table V) | $t = -1.131, p_{\text{ttest}} = \mathbf{0.2604}, p_{\text{wilcox}} = \mathbf{0.3081}$ (**NOT SIGNIFICANT**) | **CRITICAL** | False claim of statistical significance in Nile Basin ($p = 0.260$). |
| **Statistical Significance: ZL** | "$p\text{-value} = 5.12 \times 10^{-2}$ -> **Yes ($p < 0.05$)**" (Table V) | On real data: $p_{\text{ttest}} = \mathbf{0.00939}, p_{\text{wilcox}} = \mathbf{0.00179}$ (**Actually $p < 0.01$**) | **MAJOR** | In the paper, $p = 0.0512$ was falsely asserted to be $< 0.05$. On real data, it is actually significant ($p = 0.0094$). |
| **Statistical Significance: CG** | "$t = -2.205, p = 2.95 \times 10^{-2}$ (**$p < 0.05$**)" (Table V) | $t = +7.349, p_{\text{ttest}} = 3.355 \times 10^{-11}$ (**RF is significantly WORSE than persistence**) | **CRITICAL** | In reality, RF performed drastically worse than persistence in Congo ($MAE = 1.39$ vs $0.57, t = +7.349$). |
| **Teleconnection Modeling** | Claimed real coupling with Oceanic Niño Index (ONI) & Dipole Mode Index (IOD) | Mock sine wave generator: `math.sin(year*0.4 + month*0.5)*1.2 + noise` | **CRITICAL** | Complete fabrication of teleconnection predictor data. Must either use genuine NOAA ONI/DMI time series or be removed. |
| **SPEI-3 vs SPI-3 Predictability** | Claimed SPEI-3 is predictable with $MAE \approx 0.02$ | Target `spei3_current` was included directly in input `FEATURE_COLS`! | **CRITICAL** | Target data leakage. When target is in feature matrix, model trivially outputs the feature. |
| **Stacking Meta-Ensemble** | Claimed "Calibrated Stacking Meta-Learner with Logistic Calibration" | `sum(preds) / len(preds)` (simple unweighted arithmetic average) + fixed analytical sigmoid `1 / (1 + exp(v + 1))` | **MAJOR** | No meta-learner was trained; no empirical probability calibration was conducted. |

---

## 4. Root Causes & Research Integrity Determination

### 4.1 Did the Author Commit Intentional Fraud?
**No.** The evidence conclusively indicates that this was not intentional fabrication:
1. **Full Transparency in Git**: The author pushed all code, data fetching scripts, and raw API downloads to public GitHub commits. A fraudulent actor would have hidden the data-fetching script and covered up the discrepancies.
2. **Real Data Acquisition was Executed**: In commit `eb46c27`, the author went to the effort of implementing a real API client with exponential backoff to query ECMWF ERA5 data across 44 years.
3. **Execution Artifacts Exist**: The real results were genuinely computed and written to `results/comprehensive_ieee_benchmark.csv`.
4. **The Break Happened at Manuscript Assembly**: The author wrote the manuscript text while prototyping on synthetic data, and subsequently forgot to update the manuscript tables and text after running the real data pipeline. The submission was rushed without a final reconciliation audit.

### 4.2 Technical Root Causes:
1. **Lack of Automated Table Generation**: Manuscript tables were manually typed markdown instead of being dynamically populated from CSV files using a script.
2. **Defective Script Logic**:
   - `explainability_and_stats.py` line 135 contained a logic shortcut: `"True (p < 0.001)" if p_val_t < 0.001 else "True (p < 0.05)"`, which made it impossible for the script to output `"False"`.
   - `train_continental_benchmark.py` used `rng.shuffle` on historical training records for few-shot budgets, ignoring chronological block sampling.
3. **Overstated Data Claims**: The paper text stated that CHIRPS v2.0 satellite precipitation ($0.05^\circ$) and ERA5-Land reanalysis ($0.1^\circ$) basin-polygon averages were used, whereas the code queried Open-Meteo ERA5 single coordinates.

---

## 5. Required Action Plan for Publication Recovery

To transform this manuscript into a submission suitable for IEEE (specifically **IEEE JSTARS** or **IEEE GRSL**), the following remediation steps must be completed:

1. **Complete Re-run with Rigorous Methodology**:
   - Re-run the full 10-model benchmark on `data/processed/real_drought_master.csv` using a true Stacking meta-regressor (Ridge meta-learner trained via out-of-fold cross-validation) and empirical probability calibration (Isotonic Regression / Platt Scaling).
   - Use chronological block sampling for few-shot adaptation budgets (taking the earliest $N$ months of the historical record) rather than random temporal shuffling.
2. **Correct Data Leakage & Feature Pipeline**:
   - Eliminate `spei3_current` from the input feature set when evaluating SPEI forecasting.
   - Accurately calculate SPEI-3 using standard log-logistic distribution or clearly disclose the standardized moisture anomaly formulation.
   - Replace the mock sine wave teleconnection with real NOAA ONI and DMI monthly indices, or remove the teleconnection claim entirely and focus on the core geographic domain adaptation findings.
3. **Honest Data Provenance in Manuscript**:
   - Explicitly update Section II to state: *"Long-term continuous monthly hydrometeorological observations (1981–2024) were extracted from the ECMWF ERA5 atmospheric reanalysis archive at the representative centroid coordinates of each major basin."*
   - Transparently explain the low-resource motivation: using point-based reanalysis enables rapid, zero-overhead benchmarking without requiring terabytes of raw NetCDF raster processing.
4. **Full Numerical Synchronization**:
   - Reconcile every single number in Tables I, II, III, IV, and V with the verified recalculated CSV outputs.
   - Correctly report statistical significance: honestly state that while ML models significantly outperform persistence in Maghreb ($p = 0.004$), Sahel ($p = 0.002$), and Zambezi ($p = 0.009$), persistence remains highly competitive in arid/bimodal regimes (Horn of Africa, $p = 0.173$; Nile Basin, $p = 0.260$), and that in the humid equatorial Congo transition, uncalibrated tree models suffer from severe variance ($t = +7.349$).
   - This nuanced, honest finding is far more scientifically valuable and credible to IEEE reviewers than claiming uniform superiority everywhere.

---

*Report certified by the Senior Scientific Audit & Publication Review Team.*
