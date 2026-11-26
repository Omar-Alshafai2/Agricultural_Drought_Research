# Literature Review and Theoretical Foundations

## 1. Agricultural Drought Monitoring Indices and Physical Context

Timely drought early warning systems reduce humanitarian emergency response costs and protect rainfed livelihoods across Africa (Pulwarty & Sivakumar, 2014; Sheffield et al., 2014; Funk et al., 2015). Because gauge networks across rural Africa remain fragmented and sparse (WMO *State of the Climate in Africa 2023*, WMO-No. 1360, 2024), satellite and atmospheric reanalysis archives such as Copernicus ECMWF ERA5 (Hersbach et al., 2020)—accessible openly via Open-Meteo (Zippenfenig, 2023)—enable consistent multi-decadal drought benchmarking.

Standardized multi-scalar drought indicators translate raw precipitation anomalies into comparable probabilities:
- **Standardized Precipitation Index (SPI-3):** Introduced by McKee et al. (1993) and standardized operationally in the WMO *SPI User Guide* (Svoboda, Hayes, & Wood, WMO-No. 1090, 2012), SPI-3 fits two-parameter Gamma distributions via Thom's (1958) maximum likelihood approximation and maps cumulative probabilities to standard normal deviates (Abramowitz & Stegun, 1964). Following the US/WMO Drought Monitor convention (Svoboda et al., 2002), $\text{SPI-3} \le -1.0$ defines moderate-or-worse drought onset.
- **Evaporative Demand & SMDA-3:** Vicente-Serrano et al. (2010) incorporated temperature-driven potential evapotranspiration into the 3-parameter log-logistic SPEI. In our minimal-data benchmark, we retain strict Gamma SPI-3 as the primary forecasting target while computing a standardized atmospheric moisture deficit anomaly ($\text{SMDA-3}$, coded as `spei3_current`) using a simplified temperature-scaled PET surrogate normalized via calendar-month Gaussian $z$-scores relative to 1981–2010.

---

## 2. Machine Learning Drought Forecasting & Three Operational Gaps

Recent comprehensive reviews confirm rapid growth in statistical and deep learning drought models (Ahmed Osman et al., *Climate Risk Management*, 2025; Ascenso et al., *Water Resources Research*, 2026; Guria et al., *Journal of Hydrology: Regional Studies*, 2026; de Oliveira Luz et al., *Applied Soft Computing*, 2026). Yet three operational bottlenecks persist:

1. **Geographic Distribution Shift:** Transfer learning surveys (Pan & Yang, 2010) and hydrological ungauged-basin syntheses (Blöschl et al., 2013) warn that models trained on well-observed hydroclimates degrade sharply under synoptic regime shifts—such as transferring between Mediterranean winter rainfall (Maghreb), ENSO-teleconnected southern maize belts (Zambezi; Reason et al., 2000), bimodal East African rains (Horn of Africa; Rowell et al., 2015), West African monsoons (Sahel), and humid equatorial rainforests (Congo).
2. **Continuous Regression Error vs. Thresholded Decision Reliability:** Regression learners shrink noisy forecasts toward conditional means, hurting tail event recall while yielding miscalibrated probabilities unless recalibrated (Platt, 1999; Guo et al., 2017).
3. **Compute Equity:** GPU-intensive deep sequence models carry high computational and energy footprints (Strubell et al., 2019), whereas regularized linear models and depth-bounded tree ensembles (Breiman, 2001; Pedregosa et al., 2011) execute reproducibly under `<350 MB` RAM on standard national-agency CPUs.

---

## 3. Uncertainty Quantification & Economic Decision Value

- **Empirical Conformal Prediction:** Split Conformal Prediction (Angelopoulos & Bates, 2023) provides finite-sample distribution-free coverage guarantees under exchangeability. Under climate non-stationarity between 1982–2014 calibration and 2015–2024 evaluation, empirical coverage ($93.0\%$ at nominal $90\%$ target on Horn of Africa) serves as practical empirical validation rather than an unconditional forward guarantee.
- **Richardson–Thompson Cost-Loss Framework:** Originating with Thompson (1952) and formalized for ensemble forecast systems by Richardson (2000), relative economic value $V$ proves that calibrated probabilities ($\hat{p}_t \ge C/L$) outperform climatology primarily when probabilities are statistically well calibrated near the event base rate ($s = 0.1404$ in Horn of Africa, peaking at $V = +0.5257$), whereas uncalibrated sigmoid scores incur negative value ($V = -0.1094$ at $C/L = 0.20$).
