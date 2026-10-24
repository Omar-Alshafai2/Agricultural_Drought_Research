"""
build_real_features.py
----------------------
Processes 100% REAL Copernicus ECMWF ERA5 observations (1981-2024)
into the master feature dataset:
- Standardized Precipitation Index (SPI-3) using WMO 1981-2010 Gamma baseline
- Standardized Precipitation-Evapotranspiration Index (SPEI-3)
- Causal lags and forward lead horizons (L = 1, 2, 3, 6 months)
"""

from build_continental_features import build_continental_feature_table

def build_real_master():
    input_csv = "data/raw/real_satellite_africa_1981_2024.csv"
    output_csv = "data/processed/real_drought_master.csv"
    
    print(f"Building master feature table from REAL satellite observations: {input_csv}...")
    res = build_continental_feature_table(
        input_csv=input_csv,
        output_csv=output_csv,
        ref_end_year=2010,
        test_start_year=2015
    )
    print(f"[DONE] Real satellite master features ready at: {output_csv}")
    return res

if __name__ == "__main__":
    build_real_master()
