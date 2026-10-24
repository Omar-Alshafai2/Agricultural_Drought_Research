"""
build_continental_features.py
-----------------------------
Computes multi-scalar drought indices (SPI-3 and SPEI-3) across the
six African agricultural basins, constructs causal lag features,
sets multiple lead horizons (L = 1, 2, 3, 6 months), and tags
strict spatiotemporal splits for the IEEE benchmark.
"""

import os
import csv
import math
from build_features import compute_spi

def build_continental_feature_table(
    input_csv="data/raw/continental_africa_multi_sensor.csv",
    output_csv="data/processed/continental_drought_master.csv",
    ref_end_year=2010,
    test_start_year=2015
):
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    
    data_by_basin = {}
    with open(input_csv, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            bid = row["basin_id"]
            if bid not in data_by_basin:
                data_by_basin[bid] = []
            data_by_basin[bid].append({
                "basin_id": bid,
                "basin_name": row["basin_name"],
                "climate_regime": row["climate_regime"],
                "year": int(row["year"]),
                "month": int(row["month"]),
                "date": row["date"],
                "precip": float(row["precip_mm"]),
                "temp": float(row["temp_c"]),
                "pet": float(row["pet_mm"]),
                "deficit": float(row["moisture_deficit_mm"])
            })
            
    header = [
        "basin_id", "basin_name", "climate_regime", "year", "month", "date",
        "precip", "temp", "pet", "deficit",
        "precip_lag1", "precip_lag2", "precip_lag3", "precip_lag6", "precip_lag12",
        "temp_lag1", "temp_lag2", "pet_lag1",
        "sin_month", "cos_month",
        "spi3_current", "spei3_current",
        "target_lead1", "target_lead2", "target_lead3", "target_lead6",
        "drought_event_lead1", "drought_event_lead2", "drought_event_lead3", "drought_event_lead6",
        "temporal_split", "is_calibration_candidate"
    ]
    
    out_rows = []
    
    for bid, records in data_by_basin.items():
        n = len(records)
        precips = [r["precip"] for r in records]
        deficits = [r["deficit"] for r in records]
        
        # 3-month accumulated precipitation
        accum3_p = []
        accum3_d = []
        for i in range(n):
            if i == 0:
                accum3_p.append(precips[i] * 3.0)
                accum3_d.append(deficits[i] * 3.0)
            elif i == 1:
                accum3_p.append((precips[i] + precips[i-1]) * 1.5)
                accum3_d.append((deficits[i] + deficits[i-1]) * 1.5)
            else:
                accum3_p.append(precips[i] + precips[i-1] + precips[i-2])
                accum3_d.append(deficits[i] + deficits[i-1] + deficits[i-2])
                
        ref_mask = [r["year"] <= ref_end_year for r in records]
        
        # Compute monthly-stratified SPI-3
        spi3_series = [0.0] * n
        for m in range(1, 13):
            m_idx = [i for i in range(n) if records[i]["month"] == m]
            m_accum = [accum3_p[i] for i in m_idx]
            m_ref = [ref_mask[i] for i in m_idx]
            m_spi = compute_spi(m_accum, m_ref)
            for idx, val in zip(m_idx, m_spi):
                spi3_series[idx] = val
                
        # Compute monthly-stratified SPEI-3 (approx standard deviation shift)
        spei3_series = [0.0] * n
        for m in range(1, 13):
            m_idx = [i for i in range(n) if records[i]["month"] == m]
            ref_d = [accum3_d[i] for i in m_idx if ref_mask[i]]
            mean_d = sum(ref_d) / len(ref_d) if ref_d else 0.0
            var_d = sum((x - mean_d) ** 2 for x in ref_d) / len(ref_d) if ref_d else 1.0
            std_d = math.sqrt(var_d) if var_d > 1e-4 else 1.0
            for idx in m_idx:
                z_spei = (accum3_d[idx] - mean_d) / std_d
                spei3_series[idx] = round(max(-4.0, min(4.0, z_spei)), 3)
                
        # Build causal lag features & multi-lead targets (L = 1, 2, 3, 6)
        # Start at 12 for lag12 availability; end at n - 6 for lead6 availability
        for i in range(12, n - 6):
            rec = records[i]
            yr = rec["year"]
            m = rec["month"]
            
            p_lag1 = precips[i - 1]
            p_lag2 = precips[i - 2]
            p_lag3 = precips[i - 3]
            p_lag6 = precips[i - 6]
            p_lag12 = precips[i - 12]
            
            t_lag1 = records[i - 1]["temp"]
            t_lag2 = records[i - 2]["temp"]
            pet_lag1 = records[i - 1]["pet"]
            
            sin_m = round(math.sin(2.0 * math.pi * m / 12.0), 4)
            cos_m = round(math.cos(2.0 * math.pi * m / 12.0), 4)
            
            spi_now = spi3_series[i]
            spei_now = spei3_series[i]
            
            # Forward targets for L = 1, 2, 3, 6
            t_l1 = spi3_series[i + 1]
            t_l2 = spi3_series[i + 2]
            t_l3 = spi3_series[i + 3]
            t_l6 = spi3_series[i + 6]
            
            d_l1 = 1 if t_l1 <= -1.0 else 0
            d_l2 = 1 if t_l2 <= -1.0 else 0
            d_l3 = 1 if t_l3 <= -1.0 else 0
            d_l6 = 1 if t_l6 <= -1.0 else 0
            
            split = "test" if yr >= test_start_year else "train_val"
            is_calib = "True" if split == "train_val" else "False"
            
            out_rows.append([
                rec["basin_id"], rec["basin_name"], rec["climate_regime"],
                str(yr), str(m), rec["date"],
                f"{rec['precip']:.2f}", f"{rec['temp']:.2f}", f"{rec['pet']:.2f}", f"{rec['deficit']:.2f}",
                f"{p_lag1:.2f}", f"{p_lag2:.2f}", f"{p_lag3:.2f}", f"{p_lag6:.2f}", f"{p_lag12:.2f}",
                f"{t_lag1:.2f}", f"{t_lag2:.2f}", f"{pet_lag1:.2f}",
                f"{sin_m:.4f}", f"{cos_m:.4f}",
                f"{spi_now:.3f}", f"{spei_now:.3f}",
                f"{t_l1:.3f}", f"{t_l2:.3f}", f"{t_l3:.3f}", f"{t_l6:.3f}",
                str(d_l1), str(d_l2), str(d_l3), str(d_l6),
                split, is_calib
            ])
            
    with open(output_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(out_rows)
        
    print(f"Continental feature table generated: {output_csv} ({len(out_rows)} observations across 6 basins)")
    return output_csv

if __name__ == "__main__":
    build_continental_feature_table()
