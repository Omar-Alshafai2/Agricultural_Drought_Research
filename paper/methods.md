# Section 3: Methodology and Benchmark Protocol

## 3.1 Mathematical Formulation of the Target Index

To ensure reproducibility and comparability across heterogeneous climatological regimes, we adopt the 3-month Standardized Precipitation Index ($\text{SPI-3}$) as the primary forecast target. $\text{SPI-3}$ quantifies precipitation anomalies over an accumulated 90-day window, capturing medium-term moisture stress relevant to rainfed agricultural cycles.

For a given geographic region $r$ and monthly time index $t$, accumulated precipitation is:
$$A_{r,t} = \sum_{k=0}^{2} P_{r,t-k}$$

A two-parameter Gamma distribution $\Gamma(\alpha_{r,m}, \beta_{r,m})$ is fitted to the 30-year climatological baseline period (1981–2010) independently for each calendar month $m \in \{1, \dots, 12\}$:
$$g(A; \alpha, \beta) = \frac{1}{\beta^\alpha \Gamma(\alpha)} A^{\alpha - 1} \exp\left(-\frac{A}{\beta}\right), \quad A > 0$$

Maximum likelihood estimation following Thom's approximation is used to determine shape ($\alpha$) and scale ($\beta$):
$$D = \ln(\bar{A}) - \frac{1}{N} \sum_{i=1}^N \ln(A_i)$$
$$\hat{\alpha} = \frac{1 + \sqrt{1 + 4D/3}}{4D}, \quad \hat{\beta} = \frac{\bar{A}}{\hat{\alpha}}$$

The cumulative probability $H(A)$ accounts for zero-precipitation months ($q = P(A = 0)$):
$$H(A) = q + (1 - q) G(A)$$
where $G(A) = \frac{1}{\Gamma(\alpha)} \int_0^{A/\beta} t^{\alpha - 1} e^{-t} dt$. The cumulative distribution $H(A)$ is subsequently mapped to standard normal quantiles $Z \sim \mathcal{N}(0, 1)$ via the Abramowitz and Stegun rational approximation:
$$\text{SPI}_{r,t} = \Phi^{-1}(H(A_{r,t}))$$

Drought events are classified according to WMO guidelines:
$$Y_{r,t} = \mathbb{I}(\text{SPI}_{r,t} \le -1.0)$$

---

## 3.2 Feature Construction and Anti-Leakage Protocol

All predictors are strictly lagged to reflect operational forecasting constraints at lead times $L \in \{1, 2, 3\}$ months ahead:
1. **Precipitation Lags**: Monthly totals at lags $t, t-1, t-2, t-3, t-6, t-12$.
2. **Current State**: $\text{SPI-3}_t$.
3. **Harmonic Seasonality**: Cyclical calendar features $\sin(2\pi m / 12)$ and $\cos(2\pi m / 12)$.

### Strict Spatiotemporal Partitioning
- **Chronological Separation**: 1981–2014 ($N = 408$ months per zone) is dedicated to model training and calibration. The final decade, 2015–2024 ($N = 120$ months per zone), is strictly reserved as an unseen evaluation horizon.
- **Spatial Separation (Leave-One-Region-Out, LORO)**: For any target evaluation region $R_{\text{target}}$, the model is trained exclusively on source regions $\{R \setminus R_{\text{target}}\}$.
- **Causal Local Adaptation**: When evaluating few-shot adaptation budgets $B_{\text{local}} \in \{5\%, 10\%, 25\%\}$, historical samples are drawn exclusively from the target region's 1981–2014 archive. The 2015–2024 evaluation window remains completely unobserved.

---

## 3.3 Model Architecture Hierarchy

In accordance with our low-resource hardware constraints ($\le 2\text{ GB RAM}$), we employ a parsimonious model hierarchy:

1. **Climatology Baseline**: Constant prediction of the climatological mean ($\hat{y} = 0.0$) and historical empirical drought frequency $\hat{p} = \bar{Y}_{\text{train}}$.
2. **Persistence Baseline**: $\hat{y}_{t+L} = \text{SPI-3}_t$.
3. **Regularized Linear Ridge Regression**:
   $$\min_{\mathbf{w}} \|\mathbf{y} - \mathbf{X}\mathbf{w}\|_2^2 + \lambda \|\mathbf{w}\|_2^2$$
   solved in closed form with explicit $L_2$ regularization ($\lambda = 10.0$) and online feature standardization.
4. **Constrained Random Forest**: Shallow ensemble ($T = 50$ trees, max depth $d = 6$, min samples per leaf $n_{\text{leaf}} = 5$) designed to prevent overfitting and eliminate RAM spikes.
5. **Probability Calibration**: Continuous index forecasts $\hat{y}$ are converted to drought probabilities $\hat{p} = \sigma(-(\hat{y} + 1.0))$ and calibrated via empirical bin partitioning.
