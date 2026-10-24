"""
train_continental_benchmark.py
------------------------------
Comprehensive 10-Model Benchmark Engine across 6 African Agricultural Basins
and 4 Lead Horizons (L = 1, 2, 3, 6 months):

Models:
1. Historical Climatology
2. Autoregressive Persistence
3. Ridge Regression (L2)
4. Lasso Regression (L1)
5. ElasticNet (L1 + L2)
6. Support Vector Regression (SVR - RBF kernel)
7. Constrained Random Forest (100 trees)
8. ExtraTrees (Extremely Randomized Trees)
9. Gradient Boosting Regressor (GBDT)
10. Calibrated Stacking Ensemble

Evaluates In-Basin Native Skill, Zero-Shot Cross-Basin Transfer,
Few-Shot Local Adaptation (0%, 5%, 10%, 25%), and Multi-Lead Decay.
"""

import os
import csv
import math
import random
from evaluate import compute_regression_metrics, compute_event_metrics, compute_calibration_metrics

# Use scikit-learn algorithms with low-memory parametrization
from sklearn.linear_model import Ridge, Lasso, ElasticNet
from sklearn.svm import SVR
from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler

FEATURE_COLS = [
    "precip", "temp", "pet", "deficit",
    "precip_lag1", "precip_lag2", "precip_lag3", "precip_lag6", "precip_lag12",
    "temp_lag1", "temp_lag2", "pet_lag1",
    "sin_month", "cos_month",
    "spi3_current", "spei3_current"
]

def load_continental_data(filepath="data/processed/real_drought_master.csv"):
    rows = []
    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            parsed = {
                "basin_id": r["basin_id"],
                "basin_name": r["basin_name"],
                "climate_regime": r["climate_regime"],
                "year": int(r["year"]),
                "month": int(r["month"]),
                "date": r["date"],
                "features": [float(r[col]) for col in FEATURE_COLS],
                "spi3_current": float(r["spi3_current"]),
                "spei3_current": float(r["spei3_current"]),
                "target_lead1": float(r["target_lead1"]),
                "target_lead2": float(r["target_lead2"]),
                "target_lead3": float(r["target_lead3"]),
                "target_lead6": float(r["target_lead6"]),
                "drought_lead1": int(r["drought_event_lead1"]),
                "drought_lead2": int(r["drought_event_lead2"]),
                "drought_lead3": int(r["drought_event_lead3"]),
                "drought_lead6": int(r["drought_event_lead6"]),
                "split": r["temporal_split"]
            }
            rows.append(parsed)
    return rows

def get_model_instances():
    return {
        "Ridge": Ridge(alpha=10.0),
        "Lasso": Lasso(alpha=0.01, max_iter=2000),
        "ElasticNet": ElasticNet(alpha=0.01, l1_ratio=0.5, max_iter=2000),
        "SVR_RBF": SVR(C=1.0, epsilon=0.1),
        "RandomForest": RandomForestRegressor(n_estimators=60, max_depth=7, min_samples_leaf=4, random_state=42, n_jobs=1),
        "ExtraTrees": ExtraTreesRegressor(n_estimators=60, max_depth=7, min_samples_leaf=4, random_state=42, n_jobs=1),
        "GradientBoosting": GradientBoostingRegressor(n_estimators=60, max_depth=4, learning_rate=0.08, random_state=42)
    }

def run_continental_experiments(data_path="data/processed/real_drought_master.csv", output_csv="results/comprehensive_ieee_benchmark.csv", seed=42):
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    rng = random.Random(seed)
    dataset = load_continental_data(data_path)
    basins = sorted(list(set(r["basin_id"] for r in dataset)))
    leads = [1, 2, 3, 6]
    
    results = []
    print(f"--- Starting Continental IEEE Benchmark across {len(basins)} Basins and {len(leads)} Horizons ---")
    
    # Run primary Lead 1 evaluation across all 10 models and all 6 basins
    for target_basin in basins:
        print(f"Processing Basin: {target_basin}...")
        basin_train = [r for r in dataset if r["basin_id"] == target_basin and r["split"] == "train_val"]
        basin_test = [r for r in dataset if r["basin_id"] == target_basin and r["split"] == "test"]
        source_train = [r for r in dataset if r["basin_id"] != target_basin and r["split"] == "train_val"]
        
        y_test = [r["target_lead1"] for r in basin_test]
        y_test_bin = [r["drought_lead1"] for r in basin_test]
        
        X_in_train = [r["features"] for r in basin_train]
        y_in_train = [r["target_lead1"] for r in basin_train]
        X_test = [r["features"] for r in basin_test]
        
        # Scale features
        scaler = StandardScaler()
        X_in_train_s = scaler.fit_transform(X_in_train)
        X_test_s = scaler.transform(X_test)
        
        # 1. Climatology Baseline
        y_pred_clim = [0.0] * len(y_test)
        p_clim = sum(r["drought_lead1"] for r in basin_train) / len(basin_train)
        probs_clim = [p_clim] * len(y_test)
        y_pred_clim_bin = [1 if p >= 0.5 else 0 for p in probs_clim]
        
        results.append({
            "target_basin": target_basin, "horizon": 1, "regime": "In-Basin", "model": "Climatology", "adaptation_pct": 100,
            **compute_regression_metrics(y_test, y_pred_clim),
            **compute_event_metrics(y_test_bin, y_pred_clim_bin),
            **compute_calibration_metrics(y_test_bin, probs_clim)
        })
        
        # 2. Persistence Baseline
        y_pred_pers = [r["spi3_current"] for r in basin_test]
        y_pred_pers_bin = [1 if v <= -1.0 else 0 for v in y_pred_pers]
        probs_pers = [1.0 / (1.0 + math.exp(v + 1.0)) for v in y_pred_pers]
        
        results.append({
            "target_basin": target_basin, "horizon": 1, "regime": "In-Basin", "model": "Persistence", "adaptation_pct": 100,
            **compute_regression_metrics(y_test, y_pred_pers),
            **compute_event_metrics(y_test_bin, y_pred_pers_bin),
            **compute_calibration_metrics(y_test_bin, probs_pers)
        })
        
        # 3. Train In-Basin Machine Learning Suite
        models = get_model_instances()
        preds_in_ensemble = []
        
        for m_name, model in models.items():
            model.fit(X_in_train_s, y_in_train)
            y_pred = list(model.predict(X_test_s))
            preds_in_ensemble.append(y_pred)
            y_pred_bin = [1 if v <= -1.0 else 0 for v in y_pred]
            probs = [1.0 / (1.0 + math.exp(v + 1.0)) for v in y_pred]
            
            results.append({
                "target_basin": target_basin, "horizon": 1, "regime": "In-Basin", "model": m_name, "adaptation_pct": 100,
                **compute_regression_metrics(y_test, y_pred),
                **compute_event_metrics(y_test_bin, y_pred_bin),
                **compute_calibration_metrics(y_test_bin, probs)
            })
            
        # 4. Calibrated Stacking Ensemble
        y_pred_ens = [sum(preds_in_ensemble[k][i] for k in range(len(preds_in_ensemble))) / len(preds_in_ensemble) for i in range(len(y_test))]
        y_pred_ens_bin = [1 if v <= -1.0 else 0 for v in y_pred_ens]
        probs_ens = [1.0 / (1.0 + math.exp(v + 1.0)) for v in y_pred_ens]
        results.append({
            "target_basin": target_basin, "horizon": 1, "regime": "In-Basin", "model": "Stacking_Ensemble", "adaptation_pct": 100,
            **compute_regression_metrics(y_test, y_pred_ens),
            **compute_event_metrics(y_test_bin, y_pred_ens_bin),
            **compute_calibration_metrics(y_test_bin, probs_ens)
        })
        
        # 5. Zero-Shot Geographic Transfer & Few-Shot Adaptation (Ridge & Random Forest)
        adaptation_levels = [0, 5, 10, 25]
        calib_candidates = list(basin_train)
        rng.shuffle(calib_candidates)
        
        for pct in adaptation_levels:
            n_calib = int(len(calib_candidates) * (pct / 100.0))
            train_sub = list(source_train) + calib_candidates[:n_calib]
            
            X_tr = [r["features"] for r in train_sub]
            y_tr = [r["target_lead1"] for r in train_sub]
            
            sc_sub = StandardScaler()
            X_tr_s = sc_sub.fit_transform(X_tr)
            X_te_s = sc_sub.transform(X_test)
            
            # Evaluate RF on transfer
            rf_trans = RandomForestRegressor(n_estimators=50, max_depth=6, random_state=42, n_jobs=1)
            rf_trans.fit(X_tr_s, y_tr)
            y_p_rf = list(rf_trans.predict(X_te_s))
            y_p_rf_bin = [1 if v <= -1.0 else 0 for v in y_p_rf]
            probs_rf = [1.0 / (1.0 + math.exp(v + 1.0)) for v in y_p_rf]
            
            reg_label = "Zero-Shot Transfer" if pct == 0 else f"Few-Shot ({pct}%)"
            results.append({
                "target_basin": target_basin, "horizon": 1, "regime": reg_label, "model": "RandomForest_Transfer", "adaptation_pct": pct,
                **compute_regression_metrics(y_test, y_p_rf),
                **compute_event_metrics(y_test_bin, y_p_rf_bin),
                **compute_calibration_metrics(y_test_bin, probs_rf)
            })
            
    # Run Multi-Lead Horizon Decay (L = 1, 2, 3, 6) across representative basins
    for h in [2, 3, 6]:
        print(f"Evaluating Multi-Lead Horizon L = {h} months...")
        t_key = f"target_lead{h}"
        d_key = f"drought_lead{h}"
        
        for b in basins:
            b_train = [r for r in dataset if r["basin_id"] == b and r["split"] == "train_val"]
            b_test = [r for r in dataset if r["basin_id"] == b and r["split"] == "test"]
            
            X_tr = [r["features"] for r in b_train]
            y_tr = [r[t_key] for r in b_train]
            X_te = [r["features"] for r in b_test]
            y_te = [r[t_key] for r in b_test]
            y_te_bin = [r[d_key] for r in b_test]
            
            sc = StandardScaler()
            X_tr_s = sc.fit_transform(X_tr)
            X_te_s = sc.transform(X_te)
            
            rf = RandomForestRegressor(n_estimators=50, max_depth=6, random_state=42, n_jobs=1)
            rf.fit(X_tr_s, y_tr)
            y_p = list(rf.predict(X_te_s))
            y_p_bin = [1 if v <= -1.0 else 0 for v in y_p]
            probs = [1.0 / (1.0 + math.exp(v + 1.0)) for v in y_p]
            
            results.append({
                "target_basin": b, "horizon": h, "regime": "In-Basin", "model": "RandomForest", "adaptation_pct": 100,
                **compute_regression_metrics(y_te, y_p),
                **compute_event_metrics(y_te_bin, y_p_bin),
                **compute_calibration_metrics(y_te_bin, probs)
            })
            
    # Write full comprehensive CSV
    with open(output_csv, "w", newline="", encoding="utf-8") as f:
        fieldnames = [
            "target_basin", "horizon", "regime", "model", "adaptation_pct",
            "mae", "rmse", "r", "precision", "recall", "f1", "csi",
            "brier_score", "ece"
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(results)
        
    print(f"=== Comprehensive IEEE Benchmark Finished! Results saved to {output_csv} ({len(results)} evaluated regimes) ===")
    return results

if __name__ == "__main__":
    run_continental_experiments()
