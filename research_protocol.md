# Formal Research Protocol & Preregistration Specification

**Working Title**: *Reliable Drought Forecasting Under Geographic Shift: A Low-Resource Benchmark for Data-Sparse African Regions*  
**Version**: 1.0.0 (Preregistered Protocol)  
**Date**: October 2026  
**Status**: Pre-experimental Protocol (Design frozen prior to test-set evaluation)

---

## 1. Primary Research Questions

1. **Geographic Generalization Degradation ($Q_1$)**:
   $$\Delta \mathcal{M} = \mathcal{M}_{\text{in-region}} - \mathcal{M}_{\text{held-out-transfer}}$$
   When a drought forecasting model trained on source agro-climatic zones is evaluated in an unseen target zone, how severe is the performance penalty across lead times ($L \in \{1, 2, 3\}$ months)?

2. **Local Data-Efficiency Curve ($Q_2$)**:
   $$\mathcal{M}(B_{\text{local}}), \quad B_{\text{local}} \in \{0\%, 5\%, 10\%, 25\%\}$$
   Can a constrained, historical calibration budget $B_{\text{local}}$ of target-region data bridge the transferability gap without requiring deep neural architectures?

3. **Operational Reliability & Calibration ($Q_3$)**:
   Do models that produce acceptable continuous regression metrics ($R^2$, RMSE) also produce calibrated, reliable early-warning probabilities for extreme drought events ($\text{SPI} \le -1.0$), or do they exhibit systematic overconfidence under geographic shift?

---

## 2. Target Variable & Mathematical Formulation

### 2.1 Primary Target: Standardized Precipitation Index (SPI-3)
The 3-month Standardized Precipitation Index ($\text{SPI-3}$) reflects seasonal agricultural moisture deficits over a standard 90-day window:

1. **Precipitation Accumulation**:
   For month $t$, cumulative precipitation is calculated as:
   $$A_t = \sum_{k=0}^{2} P_{t-k}$$
2. **Distribution Fitting**:
   A two-parameter Gamma distribution $\Gamma(\alpha, \beta)$ is fitted to the climatological baseline (1981–2010 reference climatology) for each calendar month:
   $$g(A; \alpha, \beta) = \frac{1}{\beta^\alpha \Gamma(\alpha)} A^{\alpha-1} e^{-A/\beta}, \quad A > 0$$
   with probability of zero rainfall $q = P(A = 0)$ explicitly accounted for:
   $$H(A) = q + (1 - q) G(A)$$
3. **Standard Normal Transformation**:
   $H(A)$ is transformed to standard normal deviation $Z \sim \mathcal{N}(0, 1)$ using the Abramowitz-Stegun approximation:
   $$\text{SPI}_t = \Phi^{-1}(H(A_t))$$

### 2.2 Drought Event Classification
Drought categories follow the World Meteorological Organization (WMO) standard thresholds:

| Condition | Threshold | Classification Target |
| :--- | :--- | :--- |
| **Normal / Wet** | $\text{SPI} > -1.0$ | Class 0 (Non-event) |
| **Moderate Drought** | $-1.5 < \text{SPI} \le -1.0$ | Class 1 (Drought Warning) |
| **Severe Drought** | $-2.0 < \text{SPI} \le -1.5$ | Class 1 (Drought Alert) |
| **Extreme Drought** | $\text{SPI} \le -2.0$ | Class 1 (Emergency) |

Primary binary target: $Y_t = \mathbb{I}(\text{SPI}_t \le -1.0)$.

---

## 3. Candidate Study Regions (African Agro-Ecological Zones)

To test genuine geographic shift across contrasting atmospheric and rainfall regimes, four representative regions with distinct climate dynamics are defined:

1. **East Africa / Horn of Africa (Region EA)**:
   - Bimodal rainfall regime (Long Rains: Mar–May; Short Rains: Oct–Dec).
   - High vulnerability to ENSO / Indian Ocean Dipole (IOD) teleconnections.
2. **Sahelian Transition Zone (Region SH)**:
   - Strong unimodal West African Monsoon (Jun–Sep).
   - Steep meridional rainfall gradient with high interannual variability.
3. **Southern Africa (Region SA)**:
   - Unimodal summer rainfall (Nov–Mar).
   - Strong ENSO sensitivity and frequent flash droughts.
4. **North African / Maghreb Mediterranean Zone (Region NA)**:
   - Winter rainfall (Nov–Apr), semi-arid Mediterranean transition.
   - Dominated by North Atlantic Oscillation (NAO) dynamics.

---

## 4. Predictor Feature Set

All features are constructed strictly with operational causal lag (no lookahead bias). For forecasting month $t + L$ (lead time $L \ge 1$):

1. **Precipitation Lags**: Monthly rainfall totals at lags $t, t-1, t-2, t-5, t-11$.
2. **Current Drought State**: $\text{SPI-1}_t, \text{SPI-3}_t, \text{SPI-6}_t$.
3. **Seasonal Indicators**: Cyclical calendar encoding $\sin(2\pi m / 12)$, $\cos(2\pi m / 12)$.
4. **Macro-Climate Teleconnection Indices** (optional low-volume predictors):
   - Oceanic Niño Index (ONI / Niño 3.4).
   - Dipole Mode Index (DMI).
   - North Atlantic Oscillation (NAO).

---

## 5. Experimental Design & Split Protocol

```mermaid
flowchart TD
    subgraph Data Partitioning
        A[All Historical Data: 1981 - 2024]
        A --> B[Training Era: 1981 - 2014]
        A --> C[Strict Chronological Test Era: 2015 - 2024]
    end
    subgraph Geographic Separation
        B --> D[Source Regions: e.g. EA + SH + SA]
        C --> E[Held-Out Target Region: e.g. NA]
    end
    subgraph Adaptation Regimes
        E --> F1[Zero-Shot Transfer: 0% target data]
        E --> F2[Few-Shot Calibration: 5%, 10%, 25% from 1981-2014]
        F1 --> G[Evaluate on Target 2015-2024]
        F2 --> G
    end
```

### 5.1 Strict Anti-Leakage Protocol
1. **Temporal Causality**: Normalization statistics (mean, standard deviation, imputation medians) are computed **exclusively** on training partitions and applied downstream.
2. **Spatial Separation**: In cross-regional benchmarking, the target region is completely excluded from source model selection and hyperparameter tuning.
3. **Historical Precedence for Adaptation**: Any local adaptation data ($5\%, 10\%, 25\%$) used for few-shot fine-tuning must be drawn from the historical pre-test period (1981–2014). The final evaluation period (2015–2024) remains untouched until final verification.

---

## 6. Evaluation Framework & Metrics

To avoid optimizing for vanity accuracy on imbalanced drought datasets, evaluation reports seven complementary metrics:

### 6.1 Continuous Forecasting Accuracy
- **Mean Absolute Error (MAE)**:
  $$\text{MAE} = \frac{1}{N}\sum_{i=1}^N |y_i - \hat{y}_i|$$
- **Root Mean Square Error (RMSE)**:
  $$\text{RMSE} = \sqrt{\frac{1}{N}\sum_{i=1}^N (y_i - \hat{y}_i)^2}$$
- **Correlation Coefficient ($r$)**: Pearson correlation between observed and predicted SPI values.

### 6.2 Drought Event Detection (Threshold $\text{SPI} \le -1.0$)
- **Precision**: Proportion of declared drought warnings that were true droughts.
- **Recall (Probability of Detection, POD)**: Proportion of true droughts successfully forecasted.
- **Critical Success Index (CSI / Threat Score)**:
  $$\text{CSI} = \frac{\text{Hits}}{\text{Hits} + \text{Misses} + \text{False Alarms}}$$
- **F1-Score**: Harmonic mean of Precision and Recall.

### 6.3 Probabilistic Calibration & Reliability
- **Brier Score**:
  $$\text{BS} = \frac{1}{N}\sum_{i=1}^N (\hat{p}_i - o_i)^2, \quad o_i \in \{0, 1\}$$
- **Expected Calibration Error (ECE)**:
  $$\text{ECE} = \sum_{m=1}^M \frac{|B_m|}{N} \left| \text{acc}(B_m) - \text{conf}(B_m) \right|$$
- **Reliability Diagrams**: Bin-wise plotted confidence vs. observed frequency.
