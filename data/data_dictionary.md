# Data Dictionary & Schema Specification

**Dataset Format**: Compact CSV (`data/processed/drought_tabular_master.csv`)  
**Spatial Level**: Representative Agro-Ecological Zones (Africa)  
**Temporal Resolution**: Monthly observations (1981–2024, 528 months per zone)  
**Memory Footprint**: $< 5 \text{ MB}$ in RAM

---

## 1. Primary Identifier & Metadata Fields

| Column Name | Type | Unit | Description |
| :--- | :--- | :--- | :--- |
| `region_id` | `str` | Categorical | Unique region code (`EA`: East Africa, `SH`: Sahel, `SA`: Southern Africa, `NA`: North Africa) |
| `region_name` | `str` | Text | Descriptive agro-ecological name |
| `year` | `int` | Year | Calendar year (1981–2024) |
| `month` | `int` | 1–12 | Calendar month index |
| `date` | `str` | `YYYY-MM` | ISO date string for time-series indexing |

---

## 2. Climate & Atmospheric Drivers

| Column Name | Type | Unit | Description |
| :--- | :--- | :--- | :--- |
| `precip_monthly` | `float` | mm/month | Total monthly precipitation derived from CHIRPS v2.0 |
| `precip_lag1` | `float` | mm/month | Precipitation at lag $t-1$ |
| `precip_lag2` | `float` | mm/month | Precipitation at lag $t-2$ |
| `precip_lag3` | `float` | mm/month | Precipitation at lag $t-3$ |
| `precip_lag6` | `float` | mm/month | Precipitation at lag $t-6$ |
| `precip_lag12` | `float` | mm/month | Precipitation at lag $t-12$ (year-over-year baseline) |
| `sin_month` | `float` | $[-1, 1]$ | $\sin(2\pi \cdot \text{month} / 12)$ seasonal cycle encoding |
| `cos_month` | `float` | $[-1, 1]$ | $\cos(2\pi \cdot \text{month} / 12)$ seasonal cycle encoding |

---

## 3. Drought Indices & Targets

| Column Name | Type | Unit | Description |
| :--- | :--- | :--- | :--- |
| `spi3_current` | `float` | Dimensionless | SPI-3 at current observation time $t$ |
| `target_lead1` | `float` | Dimensionless | **Primary Regression Target**: SPI-3 at lead time $t+1$ |
| `target_lead2` | `float` | Dimensionless | SPI-3 at lead time $t+2$ |
| `target_lead3` | `float` | Dimensionless | SPI-3 at lead time $t+3$ |
| `drought_event_lead1`| `int` | $\{0, 1\}$ | **Primary Event Target**: $\mathbb{I}(\text{target\_lead1} \le -1.0)$ |
| `drought_event_lead2`| `int` | $\{0, 1\}$ | $\mathbb{I}(\text{target\_lead2} \le -1.0)$ |
| `drought_event_lead3`| `int` | $\{0, 1\}$ | $\mathbb{I}(\text{target\_lead3} \le -1.0)$ |

---

## 4. Split Assignment Fields

| Column Name | Type | Values | Description |
| :--- | :--- | :--- | :--- |
| `temporal_split` | `str` | `train_val`, `test` | `train_val`: 1981–2014; `test`: 2015–2024 (held-out chronological evaluation) |
| `is_calibration_candidate` | `bool` | `True` / `False` | Identifies historical target records available for few-shot adaptation budgets (5%, 10%, 25%) |
