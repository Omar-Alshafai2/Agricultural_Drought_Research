# Data Dictionary

This dictionary documents the authoritative raw and processed datasets used across `REVISED_SOURCE_CODE/` and all manuscript tables.

---

## 1. Raw Monthly Archive (`data/raw/real_satellite_africa_1981_2024.csv`)

- **Rows:** `3,168` (`6` coordinates $\times$ `528` monthly records from `1981-01` to `2024-12`; `0` missing values).
- **Source & Attribution:** Copernicus ECMWF ERA5 daily reanalysis retrieved via the Open-Meteo Historical Weather Archive API (`archive-api.open-meteo.com/v1/archive`, CC BY 4.0; Hersbach et al., 2020; Zippenfenig, 2023). Contains modified Copernicus Climate Change Service information (1981–2024).

| Column | Type | Description |
|---|---|---|
| `basin_id` | string | Coordinate code (`CG`, `HA`, `MG`, `NB`, `SH`, `ZL`). |
| `basin_name` | string | Descriptive coordinate/basin region name. |
| `climate_regime` | string | Hydroclimatic classification label. |
| `year` | int | Calendar year (`1981`–`2024`). |
| `month` | int | Calendar month (`1`–`12`). |
| `date` | string | Month identifier (`YYYY-MM`). |
| `precip_mm` | float | Monthly accumulated precipitation $P$ (mm/month). |
| `temp_c` | float | Monthly mean 2-m air temperature $T_{2\text{m}}$ ($^\circ\text{C}$). |
| `pet_mm` | float | Simplified temperature-scaled Thornthwaite-type PET surrogate (`den = 15.0`, solar declination daylight scaling). |
| `moisture_deficit_mm` | float | Monthly atmospheric moisture balance `precip_mm - pet_mm`. |

---

## 2. Aligned Benchmark Dataset (`data/processed/real_drought_master.csv`)

- **Rows:** `3,060` (`6` coordinates $\times$ `510` aligned samples spanning `1982-01` to `2024-06`; `1981` dropped for 12-month lag warmup, `2024-07..2024-12` reserved as horizon target bounds up to $L=6$).
- **Split Sizes:** `396` `train_val` rows (`1982–2014`) + `114` `test` rows (`2015-01..2024-06`) per coordinate.

| Column | Type | Role / Causal Timing (Origin $t_0$) |
|---|---|---|
| `basin_id`, `basin_name`, `climate_regime`, `year`, `month`, `date` | meta | Coordinate and calendar metadata. |
| `precip`, `temp`, `pet`, `deficit` | float | Current-month ($t_0$) precipitation, temperature, PET surrogate, and $P - \text{PET}$ (`FEATURE_COLS` 1–4). |
| `precip_lag1`, `precip_lag2`, `precip_lag3`, `precip_lag6`, `precip_lag12` | float | Past precipitation memory at $t_0 - \{1, 2, 3, 6, 12\}$ (`FEATURE_COLS` 5–9). |
| `temp_lag1`, `temp_lag2`, `pet_lag1` | float | Past temperature and PET surrogate at $t_0 - \{1, 2\}$ and $t_0 - 1$ (`FEATURE_COLS` 10–12). |
| `sin_month`, `cos_month` | float | Cyclical calendar month encoding $\sin(2\pi m/12), \cos(2\pi m/12)$ (`FEATURE_COLS` 13–14). |
| `spi3_current` | float | $\text{SPI-3}$ at origin $t_0$ (Gamma MLE fitted strictly on `1981–2010` per calendar month; `FEATURE_COLS` 15). |
| `spei3_current` | float | **SMDA-3** at origin $t_0$: calendar-month Gaussian $z$-score of 3-month $P - \text{PET}$ relative to `1981–2010` (`FEATURE_COLS` 16). |
| `target_lead1`, `target_lead2`, `target_lead3`, `target_lead6` | float | Future $\text{SPI-3}$ targets at $t_0 + \{1, 2, 3, 6\}$ months (strictly forward). |
| `drought_event_lead1`, `_lead2`, `_lead3`, `_lead6` | int | Binary drought indicator $\mathbb{I}(\text{target\_lead}L \le -1.0)$. |
| `temporal_split` | string | `"train_val"` (`1982–2014`, $N=396$/site) or `"test"` (`Jan 2015–Jun 2024`, $N=114$/site). |
| `is_calibration_candidate` | bool | `True` for all pre-2015 rows eligible for few-shot calibration. |
