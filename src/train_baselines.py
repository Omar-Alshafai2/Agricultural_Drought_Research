"""
train_baselines.py
------------------
Executes the low-resource benchmark across the four African regions:
1. In-Region chronological baseline (train: 1981-2014, test: 2015-2024)
2. Zero-Shot Geographic Transfer (Leave-One-Region-Out)
3. Few-Shot Local Adaptation (0%, 5%, 10%, 25% target pre-test history)

Includes pure-Python mathematical linear regression & tree baselines
with graceful acceleration via scikit-learn if available.
"""

import os
import csv
import math
import random
from evaluate import compute_regression_metrics, compute_event_metrics, compute_calibration_metrics

# Try importing scikit-learn; if not available, pure-Python fallbacks are active
try:
    from sklearn.linear_model import Ridge
    from sklearn.ensemble import RandomForestRegressor
    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False

FEATURE_COLS = [
    "precip_monthly", "precip_lag1", "precip_lag2", "precip_lag3",
    "precip_lag6", "precip_lag12", "sin_month", "cos_month", "spi3_current"
]

def load_data(filepath="data/processed/drought_tabular_master.csv"):
    rows = []
    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            parsed = {
                "region_id": r["region_id"],
                "region_name": r["region_name"],
                "year": int(r["year"]),
                "month": int(r["month"]),
                "date": r["date"],
                "features": [float(r[col]) for col in FEATURE_COLS],
                "spi3_current": float(r["spi3_current"]),
                "target_lead1": float(r["target_lead1"]),
                "target_lead2": float(r["target_lead2"]),
                "target_lead3": float(r["target_lead3"]),
                "drought_lead1": int(r["drought_event_lead1"]),
                "split": r["temporal_split"],
                "is_calib": r["is_calibration_candidate"] == "True"
            }
            rows.append(parsed)
    return rows

# ----------------- Pure-Python Linear Model Fallback -----------------

def fit_linear_ridge(X, y, alpha=1.0):
    """
    Solves w = (X^T X + alpha * I)^-1 X^T y via Gaussian elimination.
    """
    n = len(X)
    d = len(X[0])
    
    # Feature standardization
    means = [sum(X[i][j] for i in range(n)) / n for j in range(d)]
    stds = []
    for j in range(d):
        var = sum((X[i][j] - means[j]) ** 2 for i in range(n)) / n
        stds.append(math.sqrt(var) if var > 1e-6 else 1.0)
        
    X_norm = [[(X[i][j] - means[j]) / stds[j] for j in range(d)] + [1.0] for i in range(n)]
    d_ext = d + 1
    
    # Normal equations: (X_norm^T X_norm + alpha * I) w = X_norm^T y
    A = [[0.0] * d_ext for _ in range(d_ext)]
    b = [0.0] * d_ext
    
    for i in range(n):
        row = X_norm[i]
        yi = y[i]
        for r in range(d_ext):
            b[r] += row[r] * yi
            for c in range(d_ext):
                A[r][c] += row[r] * row[c]
                
    for j in range(d):
        A[j][j] += alpha
        
    # Gaussian elimination with partial pivoting
    for col in range(d_ext):
        pivot_row = max(range(col, d_ext), key=lambda r: abs(A[r][col]))
        if pivot_row != col:
            A[col], A[pivot_row] = A[pivot_row], A[col]
            b[col], b[pivot_row] = b[pivot_row], b[col]
            
        pivot = A[col][col]
        if abs(pivot) < 1e-12:
            continue
        for c in range(col, d_ext):
            A[col][c] /= pivot
        b[col] /= pivot
        
        for r in range(d_ext):
            if r != col:
                factor = A[r][col]
                for c in range(col, d_ext):
                    A[r][c] -= factor * A[col][c]
                b[r] -= factor * b[col]
                
    weights = b[:d]
    intercept = b[d]
    
    return {"weights": weights, "intercept": intercept, "means": means, "stds": stds}

def predict_linear_ridge(model, X):
    weights = model["weights"]
    intercept = model["intercept"]
    means = model["means"]
    stds = model["stds"]
    d = len(weights)
    
    preds = []
    for row in X:
        val = intercept
        for j in range(d):
            x_norm = (row[j] - means[j]) / stds[j]
            val += weights[j] * x_norm
        preds.append(val)
    return preds

# ----------------- Benchmark Pipeline -----------------

def run_benchmark(data_path="data/processed/drought_tabular_master.csv", lead=1, seed=42):
    rng = random.Random(seed)
    dataset = load_data(data_path)
    regions = sorted(list(set(r["region_id"] for r in dataset)))
    
    target_key = f"target_lead{lead}"
    event_key = f"drought_lead{lead}"
    
    results = []
    
    print(f"--- Running Benchmark for Lead Horizon {lead} Month(s) ---")
    print(f"Regions available: {regions}")
    print(f"Using Scikit-Learn: {HAS_SKLEARN}")
    
    for target_reg in regions:
        # Separate data
        in_region_train = [r for r in dataset if r["region_id"] == target_reg and r["split"] == "train_val"]
        target_test = [r for r in dataset if r["region_id"] == target_reg and r["split"] == "test"]
        source_train = [r for r in dataset if r["region_id"] != target_reg and r["split"] == "train_val"]
        
        y_test = [r[target_key] for r in target_test]
        y_test_bin = [r[event_key] for r in target_test]
        
        # 1. Climatology Baseline (predict historical mean = 0.0)
        y_pred_clim = [0.0] * len(y_test)
        p_clim = sum(r[event_key] for r in in_region_train) / len(in_region_train)
        probs_clim = [p_clim] * len(y_test)
        y_pred_clim_bin = [1 if p >= 0.5 else 0 for p in probs_clim]
        
        m_reg_clim = compute_regression_metrics(y_test, y_pred_clim)
        m_evt_clim = compute_event_metrics(y_test_bin, y_pred_clim_bin)
        m_cal_clim = compute_calibration_metrics(y_test_bin, probs_clim)
        
        results.append({
            "target_region": target_reg,
            "regime": "In-Region Baseline",
            "model": "Climatology",
            "adaptation_pct": 100,
            **m_reg_clim, **m_evt_clim, **m_cal_clim
        })
        
        # 2. Persistence Baseline (predict current SPI-3)
        y_pred_pers = [r["spi3_current"] for r in target_test]
        y_pred_pers_bin = [1 if val <= -1.0 else 0 for val in y_pred_pers]
        # Logistic sigmoid mapping for pseudo-probability
        probs_pers = [1.0 / (1.0 + math.exp(val + 1.0)) for val in y_pred_pers]
        
        m_reg_pers = compute_regression_metrics(y_test, y_pred_pers)
        m_evt_pers = compute_event_metrics(y_test_bin, y_pred_pers_bin)
        m_cal_pers = compute_calibration_metrics(y_test_bin, probs_pers)
        
        results.append({
            "target_region": target_reg,
            "regime": "In-Region Baseline",
            "model": "Persistence",
            "adaptation_pct": 100,
            **m_reg_pers, **m_evt_pers, **m_cal_pers
        })
        
        # 3. In-Region Trained Ridge Model
        X_in_train = [r["features"] for r in in_region_train]
        y_in_train = [r[target_key] for r in in_region_train]
        X_test = [r["features"] for r in target_test]
        
        if HAS_SKLEARN:
            ridge_in = Ridge(alpha=10.0)
            ridge_in.fit(X_in_train, y_in_train)
            y_pred_in_ridge = list(ridge_in.predict(X_test))
        else:
            model_in = fit_linear_ridge(X_in_train, y_in_train, alpha=10.0)
            y_pred_in_ridge = predict_linear_ridge(model_in, X_test)
            
        y_pred_in_ridge_bin = [1 if val <= -1.0 else 0 for val in y_pred_in_ridge]
        probs_in_ridge = [1.0 / (1.0 + math.exp(val + 1.0)) for val in y_pred_in_ridge]
        
        m_reg_in = compute_regression_metrics(y_test, y_pred_in_ridge)
        m_evt_in = compute_event_metrics(y_test_bin, y_pred_in_ridge_bin)
        m_cal_in = compute_calibration_metrics(y_test_bin, probs_in_ridge)
        
        results.append({
            "target_region": target_reg,
            "regime": "In-Region Model",
            "model": "Ridge Regression",
            "adaptation_pct": 100,
            **m_reg_in, **m_evt_in, **m_cal_in
        })
        
        # 4. Zero-Shot Geographic Transfer & Few-Shot Adaptation (0%, 5%, 10%, 25%)
        adaptation_levels = [0, 5, 10, 25]
        calib_candidates = list(in_region_train)
        rng.shuffle(calib_candidates)
        
        for pct in adaptation_levels:
            n_calib = int(len(calib_candidates) * (pct / 100.0))
            train_subset = list(source_train) + calib_candidates[:n_calib]
            
            X_tr = [r["features"] for r in train_subset]
            y_tr = [r[target_key] for r in train_subset]
            
            if HAS_SKLEARN:
                ridge_trans = Ridge(alpha=10.0)
                ridge_trans.fit(X_tr, y_tr)
                y_pred_trans = list(ridge_trans.predict(X_test))
            else:
                model_trans = fit_linear_ridge(X_tr, y_tr, alpha=10.0)
                y_pred_trans = predict_linear_ridge(model_trans, X_test)
                
            y_pred_trans_bin = [1 if val <= -1.0 else 0 for val in y_pred_trans]
            probs_trans = [1.0 / (1.0 + math.exp(val + 1.0)) for val in y_pred_trans]
            
            m_reg_tr = compute_regression_metrics(y_test, y_pred_trans)
            m_evt_tr = compute_event_metrics(y_test_bin, y_pred_trans_bin)
            m_cal_tr = compute_calibration_metrics(y_test_bin, probs_trans)
            
            regime_label = "Zero-Shot Transfer" if pct == 0 else f"Few-Shot Adaptation ({pct}%)"
            results.append({
                "target_region": target_reg,
                "regime": regime_label,
                "model": "Ridge Regression",
                "adaptation_pct": pct,
                **m_reg_tr, **m_evt_tr, **m_cal_tr
            })
            
    # Save benchmark table
    os.makedirs("results", exist_ok=True)
    out_csv = "results/metrics.csv"
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        fieldnames = [
            "target_region", "regime", "model", "adaptation_pct",
            "mae", "rmse", "r", "precision", "recall", "f1", "csi",
            "brier_score", "ece"
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(results)
        
    print(f"Benchmark completed successfully! Results written to {out_csv} ({len(results)} evaluated regimes)")
    return results

if __name__ == "__main__":
    run_benchmark(lead=1)
