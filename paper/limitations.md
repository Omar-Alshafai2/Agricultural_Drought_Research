# Section 6: Boundary Conditions, Limitations, and Negative Results

A scientifically defensible benchmark must candidly document its operating boundaries and negative findings rather than only reporting cherry-picked success metrics.

---

## 6.1 Meteorological Deficit vs. Real-World Agricultural Water Stress

1. **Proxy Disconnect**: The 3-month Standardized Precipitation Index ($\text{SPI-3}$) quantifies atmospheric moisture anomalies. While critical for rainfed agronomy, it does not directly capture:
   - **Evaporative Demand**: Temperature extremes, vapor pressure deficit (VPD), and wind run (as modeled in SPEI).
   - **Soil Hydrology**: Infiltration dynamics, soil moisture holding capacity, and rooting zone depletion.
   - **Agronomic Factors**: Crop phenology, planting dates, irrigation buffering, and cultivar drought resilience.
2. **Mitigation / Next Step**: Secondary validation against satellite surface soil moisture (NASA SMAP) or vegetation condition indices (MODIS VCI/VHI) is required before asserting that early warnings translate directly into harvest loss predictions.

---

## 6.2 The Regional Transferability Penalty in Distinct Monsoon Regimes

Our empirical findings demonstrate a clear **negative result**:
- While linear regularized models transferred reasonably well between bimodal East Africa and subtropical Southern Africa ($\Delta \text{MAE} \le +2.2\%$), transfer into the Sahelian unimodal monsoon zone suffered severe degradation ($\Delta \text{MAE} = +9.59\%$).
- Furthermore, under severe spatial shift, standard probability thresholding without local recalibration yielded an **F1-Score of 0.0** on extreme Sahelian drought events during the test era, revealing that high continuous correlation ($r$) can mask a complete operational failure to detect localized threshold crossings.

---

## 6.3 Low-Resource Hardware & Data Scope

1. **Spatial Aggregation Level**: To ensure full reproducibility on constrained hardware ($2\text{ GB RAM}$, entry-level dual-core CPU), regional rainfall was aggregated across representative agro-climatic zones rather than processed as full $0.05^\circ$ gridded continental rasters in local memory.
2. **Tabular Simplification**: While monthly tabular features run in milliseconds and consume $< 15\text{ MB RAM}$, they omit fine-grained sub-monthly flash drought dynamics (e.g., 10-day pentad dry spells during critical flowering phases).
