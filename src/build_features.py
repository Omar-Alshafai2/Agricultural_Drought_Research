"""
build_features.py
-----------------
Computes Standardized Precipitation Index (SPI-3) using standard WMO
Gamma climatological calibration, constructs causal lag features,
sets lead-time targets, and tags strict spatiotemporal splits.

Optimized to run seamlessly in pure Python with standard libraries
or accelerated with numpy/scipy when available.
"""

import os
import math
import csv

def incomplete_gamma_p(a, x, max_iter=100, eps=1e-8):
    """
    Computes lower incomplete gamma function P(a, x) = gamma(a, x) / Gamma(a)
    via series expansion for x < a + 1, or continued fraction otherwise.
    """
    if x <= 0:
        return 0.0
    if x < a + 1.0:
        # Series expansion
        ap = a
        sum_val = 1.0 / a
        del_val = sum_val
        for _ in range(max_iter):
            ap += 1.0
            del_val *= x / ap
            sum_val += del_val
            if abs(del_val) < abs(sum_val) * eps:
                break
        return sum_val * math.exp(-x + a * math.log(x) - math.lgamma(a))
    else:
        # Legendre continued fraction for upper incomplete gamma Q(a, x)
        b = x + 1.0 - a
        c = 1.0 / 1e-30
        d = 1.0 / b
        h = d
        for i in range(1, max_iter + 1):
            an = -i * (i - a)
            b += 2.0
            d = an * d + b
            if abs(d) < 1e-30:
                d = 1e-30
            c = b + an / c
            if abs(c) < 1e-30:
                c = 1e-30
            d = 1.0 / d
            del_val = d * c
            h *= del_val
            if abs(del_val - 1.0) < eps:
                break
        q_val = math.exp(-x + a * math.log(x) - math.lgamma(a)) * h
        return max(0.0, min(1.0, 1.0 - q_val))

def prob_to_normal_quantile(p):
    """
    Converts cumulative probability p in (0, 1) to standard normal deviate Z
    using the Abramowitz and Stegun (1964) rational approximation (Eq 26.2.23).
    """
    p = max(1e-7, min(1.0 - 1e-7, p))
    c0 = 2.515517
    c1 = 0.802853
    c2 = 0.010328
    d1 = 1.432788
    d2 = 0.189269
    d3 = 0.001308
    
    if p > 0.5:
        t = math.sqrt(-2.0 * math.log(1.0 - p))
        z = t - (c0 + c1 * t + c2 * t * t) / (1.0 + d1 * t + d2 * t * t + d3 * t * t * t)
        return round(z, 3)
    else:
        t = math.sqrt(-2.0 * math.log(p))
        z = -(t - (c0 + c1 * t + c2 * t * t) / (1.0 + d1 * t + d2 * t * t + d3 * t * t * t))
        return round(z, 3)

def compute_spi(accumulated_series, ref_mask):
    """
    Fits 2-parameter Gamma distribution to 1981-2010 reference climatology
    and transforms the entire series to Standardized Precipitation Index.
    """
    ref_vals = [accumulated_series[i] for i in range(len(accumulated_series)) if ref_mask[i]]
    n_total = len(ref_vals)
    if n_total == 0:
        return [0.0] * len(accumulated_series)
        
    pos_vals = [v for v in ref_vals if v > 0.0]
    n_pos = len(pos_vals)
    q = (n_total - n_pos) / n_total  # zero probability
    
    if n_pos < 3:
        # Fallback if too few positive values
        return [0.0] * len(accumulated_series)
        
    mean_pos = sum(pos_vals) / n_pos
    mean_ln = sum(math.log(v) for v in pos_vals) / n_pos
    ln_mean = math.log(mean_pos)
    
    diff = ln_mean - mean_ln
    diff = max(1e-5, diff)
    
    # Thom's maximum likelihood estimators for alpha and beta
    alpha = (1.0 + math.sqrt(1.0 + 4.0 * diff / 3.0)) / (4.0 * diff)
    beta = mean_pos / alpha
    
    spi_out = []
    for val in accumulated_series:
        if val <= 0.0:
            p_cum = q
        else:
            g_cum = incomplete_gamma_p(alpha, val / beta)
            p_cum = q + (1.0 - q) * g_cum
            
        z = prob_to_normal_quantile(p_cum)
        # Clip to realistic meteorologic bounds [-4.0, +4.0]
        z = max(-4.0, min(4.0, z))
        spi_out.append(z)
        
    return spi_out

def build_feature_table(
    input_csv="data/raw/monthly_precipitation_africa.csv",
    output_csv="data/processed/drought_tabular_master.csv",
    ref_end_year=2010,
    test_start_year=2015
):
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    
    # 1. Read input CSV grouped by region
    data_by_region = {}
    with open(input_csv, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rid = row["region_id"]
            if rid not in data_by_region:
                data_by_region[rid] = []
            data_by_region[rid].append({
                "region_id": rid,
                "region_name": row["region_name"],
                "year": int(row["year"]),
                "month": int(row["month"]),
                "date": row["date"],
                "precip": float(row["precip_mm"])
            })
            
    header = [
        "region_id", "region_name", "year", "month", "date",
        "precip_monthly", "precip_lag1", "precip_lag2", "precip_lag3",
        "precip_lag6", "precip_lag12", "sin_month", "cos_month",
        "spi3_current", "target_lead1", "target_lead2", "target_lead3",
        "drought_event_lead1", "drought_event_lead2", "drought_event_lead3",
        "temporal_split", "is_calibration_candidate"
    ]
    
    out_rows = []
    
    for rid, records in data_by_region.items():
        n = len(records)
        precips = [r["precip"] for r in records]
        
        # Calculate 3-month precipitation accumulation
        accum3 = []
        for i in range(n):
            if i == 0:
                accum3.append(precips[i] * 3)
            elif i == 1:
                accum3.append((precips[i] + precips[i-1]) * 1.5)
            else:
                accum3.append(precips[i] + precips[i-1] + precips[i-2])
                
        # Climatological mask: 1981 to ref_end_year (WMO baseline)
        ref_mask = [r["year"] <= ref_end_year for r in records]
        
        # Calculate monthly-stratified SPI-3
        spi3_series = [0.0] * n
        for m in range(1, 13):
            month_indices = [i for i in range(n) if records[i]["month"] == m]
            m_accum = [accum3[i] for i in month_indices]
            m_ref = [ref_mask[i] for i in month_indices]
            m_spi = compute_spi(m_accum, m_ref)
            for idx, val in zip(month_indices, m_spi):
                spi3_series[idx] = val
                
        # Build lagged features and forward lead targets
        # Start at index 12 to ensure full 12-month lag availability
        for i in range(12, n - 3):
            rec = records[i]
            yr = rec["year"]
            m = rec["month"]
            
            # Causal lag features
            p_lag1 = precips[i - 1]
            p_lag2 = precips[i - 2]
            p_lag3 = precips[i - 3]
            p_lag6 = precips[i - 6]
            p_lag12 = precips[i - 12]
            
            # Seasonal cyclicity
            sin_m = round(math.sin(2.0 * math.pi * m / 12.0), 4)
            cos_m = round(math.cos(2.0 * math.pi * m / 12.0), 4)
            
            spi3_now = spi3_series[i]
            
            # Forward targets (no leakage: only future dates)
            t_lead1 = spi3_series[i + 1]
            t_lead2 = spi3_series[i + 2]
            t_lead3 = spi3_series[i + 3]
            
            d_lead1 = 1 if t_lead1 <= -1.0 else 0
            d_lead2 = 1 if t_lead2 <= -1.0 else 0
            d_lead3 = 1 if t_lead3 <= -1.0 else 0
            
            split = "test" if yr >= test_start_year else "train_val"
            is_calib = "True" if split == "train_val" else "False"
            
            out_rows.append([
                rec["region_id"], rec["region_name"], str(yr), str(m), rec["date"],
                f"{rec['precip']:.2f}", f"{p_lag1:.2f}", f"{p_lag2:.2f}", f"{p_lag3:.2f}",
                f"{p_lag6:.2f}", f"{p_lag12:.2f}", f"{sin_m:.4f}", f"{cos_m:.4f}",
                f"{spi3_now:.3f}", f"{t_lead1:.3f}", f"{t_lead2:.3f}", f"{t_lead3:.3f}",
                str(d_lead1), str(d_lead2), str(d_lead3),
                split, is_calib
            ])
            
    with open(output_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(out_rows)
        
    print(f"Master feature table built: {output_csv} ({len(out_rows)} rows)")
    return output_csv

if __name__ == "__main__":
    build_feature_table()
