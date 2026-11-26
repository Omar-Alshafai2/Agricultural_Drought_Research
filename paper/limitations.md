# Study Limitations

1. **Single-Coordinate Sampling:** Each basin is represented by one ERA5 grid coordinate without multi-pixel basin polygon aggregation; results do not represent catchment-wide spatial averages.
2. **Meteorological Precursor Scope:** `SPI-3` and `SMDA-3` quantify atmospheric moisture deficits rather than direct root-zone soil moisture or crop yield. The simplified temperature-only PET surrogate (`den = 15.0`) omits wind speed, vapor pressure deficit, and net radiation used in FAO-56 Penman–Monteith.
3. **ERA5 Reanalysis Uncertainty:** Point reanalysis precipitation over convective tropical Africa carries systematic uncertainties relative to dense in-situ gauge networks.
4. **Conformal Exchangeability Under Climate Drift:** Temporal warming/drying trends perturb exchangeability between 1982–2014 calibration and 2015–2024 evaluation (notably in humid Congo); thus, `93.0%` Horn of Africa coverage is empirical validation rather than a distribution-free forward guarantee.
5. **Model Class Scope:** Heavy deep sequence architectures (LSTMs, Transformers) were omitted to adhere strictly to the `<350 MB` RAM, `<5 min` single-CPU reproducibility budget.
