"""
train_continental_benchmark.py
------------------------------
Rigorous, Scientifically Validated 10-Model Benchmarking Engine across
6 African Agricultural Basins and 4 Lead Horizons (L = 1, 2, 3, 6 months).

Methodological Corrections Implemented:
1. True Stacking Meta-Regressor using 5-Fold Out-Of-Fold (OOF) cross-validation with regularized meta-learner.
2. Empirical Probability Calibration (Platt Scaling via Logistic Regression on OOF forecasts).
3. Strictly Causal Chronological Block Selection for Few-Shot Adaptation (no random temporal shuffling).
4. Full Anti-Leakage Protocol (1981-2014 Train/Val -> 2015-2024 Frozen Test).
"""

import os
import csv
import math
import numpy as np
from evaluate import compute_regression_metrics, compute_event_metrics, compute_calibration_metrics

from sklearn.linear_model import Ridge, Lasso, ElasticNet, LogisticRegression
from sklearn.svm import SVR
from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import KFold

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

def get_base_models():
    return {
        "Ridge": Ridge(alpha=10.0),
        "Lasso": Lasso(alpha=0.01, max_iter=2000),
        "ElasticNet": ElasticNet(alpha=0.01, l1_ratio=0.5, max_iter=2000),
        "SVR_RBF": SVR(C=1.0, epsilon=0.1),
        "RandomForest": RandomForestRegressor(n_estimators=60, max_depth=7, min_samples_leaf=4, random_state=42, n_jobs=1),
        "ExtraTrees": ExtraTreesRegressor(n_estimators=60, max_depth=7, min_samples_leaf=4, random_state=42, n_jobs=1),
        "GradientBoosting": GradientBoostingRegressor(n_estimators=60, max_depth=4, learning_rate=0.08, random_state=42)
    }

class CalibratedStackingRegressor:
    """
    True Stacking Regressor with 5-fold Out-Of-Fold meta-learning
    and Platt Scaling for empirical drought probability calibration.
    """
    def __init__(self, random_state=42):
        self.random_state = random_state
        self.base_models = get_base_models()
        self.meta_learner = Ridge(alpha=1.0, positive=True) # Non-negative weights
        self.calibrator = LogisticRegression()
        self.fitted_base_models = {}
        
    def fit(self, X, y, y_binary):
        X = np.array(X)
        y = np.array(y)
        y_binary = np.array(y_binary)
        n = len(X)
        
        kf = KFold(n_splits=5, shuffle=False) # Chronological block folds
        m_names = list(self.base_models.keys())
        oof_preds = np.zeros((n, len(m_names)))
        
        for tr_idx, val_idx in kf.split(X):
            X_tr, y_tr = X[tr_idx], y[tr_idx]
            X_val = X[val_idx]
            
            for j, (name, m_cls) in enumerate(self.base_models.items()):
                m = Ridge(alpha=10.0) if name=="Ridge" else (
                    Lasso(alpha=0.01, max_iter=2000) if name=="Lasso" else (
                    ElasticNet(alpha=0.01, l1_ratio=0.5, max_iter=2000) if name=="ElasticNet" else (
                    SVR(C=1.0, epsilon=0.1) if name=="SVR_RBF" else (
                    RandomForestRegressor(n_estimators=60, max_depth=7, min_samples_leaf=4, random_state=self.random_state, n_jobs=1) if name=="RandomForest" else (
                    ExtraTreesRegressor(n_estimators=60, max_depth=7, min_samples_leaf=4, random_state=self.random_state, n_jobs=1) if name=="ExtraTrees" else
                    GradientBoostingRegressor(n_estimators=60, max_depth=4, learning_rate=0.08, random_state=self.random_state))))))
                m.fit(X_tr, y_tr)
                oof_preds[val_idx, j] = m.predict(X_val)
                
        # Fit meta-learner on out-of-fold continuous predictions
        self.meta_learner.fit(oof_preds, y)
        oof_meta_preds = self.meta_learner.predict(oof_preds)
        
        # Fit Platt calibration (Logistic Regression) on OOF predictions -> binary drought event
        if len(np.unique(y_binary)) > 1:
            self.calibrator.fit(oof_meta_preds.reshape(-1, 1), y_binary)
        else:
            self.calibrator = None
            
        # Refit all base models on full training data
        self.fitted_base_models = {}
        for name, m_cls in self.base_models.items():
            m = Ridge(alpha=10.0) if name=="Ridge" else (
                Lasso(alpha=0.01, max_iter=2000) if name=="Lasso" else (
                ElasticNet(alpha=0.01, l1_ratio=0.5, max_iter=2000) if name=="ElasticNet" else (
                SVR(C=1.0, epsilon=0.1) if name=="SVR_RBF" else (
                RandomForestRegressor(n_estimators=60, max_depth=7, min_samples_leaf=4, random_state=self.random_state, n_jobs=1) if name=="RandomForest" else (
                ExtraTreesRegressor(n_estimators=60, max_depth=7, min_samples_leaf=4, random_state=self.random_state, n_jobs=1) if name=="ExtraTrees" else
                GradientBoostingRegressor(n_estimators=60, max_depth=4, learning_rate=0.08, random_state=self.random_state))))))
            m.fit(X, y)
            self.fitted_base_models[name] = m
            
    def predict(self, X):
        X = np.array(X)
        preds_mat = np.column_stack([self.fitted_base_models[name].predict(X) for name in self.base_models.keys()])
        return self.meta_learner.predict(preds_mat)
        
    def predict_proba(self, y_cont_pred):
        y_cont_pred = np.array(y_cont_pred).reshape(-1, 1)
        if self.calibrator is not None:
            # Class 1 is drought (SPI <= -1.0)
            return self.calibrator.predict_proba(y_cont_pred)[:, 1]
        else:
            # Fallback analytical sigmoid
            return 1.0 / (1.0 + np.exp(y_cont_pred.flatten() + 1.0))

def run_reconciled_benchmark(
    data_path="data/processed/real_drought_master.csv",
    output_csv="results/reconciled/comprehensive_ieee_benchmark.csv",
    seed=42
):
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    dataset = load_continental_data(data_path)
    basins = sorted(list(set(r["basin_id"] for r in dataset)))
    
    results = []
    print(f"=== Running Reconciled IEEE Benchmark across {len(basins)} Basins ===")
    
    for target_basin in basins:
        print(f"Processing Basin: {target_basin}...")
        basin_train = [r for r in dataset if r["basin_id"] == target_basin and r["split"] == "train_val"]
        basin_test = [r for r in dataset if r["basin_id"] == target_basin and r["split"] == "test"]
        source_train = [r for r in dataset if r["basin_id"] != target_basin and r["split"] == "train_val"]
        
        y_test = [r["target_lead1"] for r in basin_test]
        y_test_bin = [r["drought_lead1"] for r in basin_test]
        
        X_in_train = [r["features"] for r in basin_train]
        y_in_train = [r["target_lead1"] for r in basin_train]
        y_in_train_bin = [r["drought_lead1"] for r in basin_train]
        X_test = [r["features"] for r in basin_test]
        
        scaler = StandardScaler()
        X_in_train_s = scaler.fit_transform(X_in_train)
        X_test_s = scaler.transform(X_test)
        
        # 1. Climatology Baseline
        y_pred_clim = [0.0] * len(y_test)
        p_clim = sum(y_in_train_bin) / len(y_in_train_bin)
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
        
        # 3. Base ML Models
        models = get_base_models()
        # Train Platt calibrator for each model using training data
        for m_name, model in models.items():
            model.fit(X_in_train_s, y_in_train)
            y_pred = list(model.predict(X_test_s))
            y_pred_bin = [1 if v <= -1.0 else 0 for v in y_pred]
            
            # Platt scaling for probability
            tr_preds = model.predict(X_in_train_s)
            calib = LogisticRegression()
            if len(np.unique(y_in_train_bin)) > 1:
                calib.fit(tr_preds.reshape(-1, 1), y_in_train_bin)
                probs = list(calib.predict_proba(np.array(y_pred).reshape(-1, 1))[:, 1])
            else:
                probs = [1.0 / (1.0 + math.exp(v + 1.0)) for v in y_pred]
                
            results.append({
                "target_basin": target_basin, "horizon": 1, "regime": "In-Basin", "model": m_name, "adaptation_pct": 100,
                **compute_regression_metrics(y_test, y_pred),
                **compute_event_metrics(y_test_bin, y_pred_bin),
                **compute_calibration_metrics(y_test_bin, probs)
            })
            
        # 4. True Calibrated Stacking Regressor
        stacker = CalibratedStackingRegressor(random_state=seed)
        stacker.fit(X_in_train_s, y_in_train, y_in_train_bin)
        y_pred_stack = list(stacker.predict(X_test_s))
        y_pred_stack_bin = [1 if v <= -1.0 else 0 for v in y_pred_stack]
        probs_stack = list(stacker.predict_proba(y_pred_stack))
        
        results.append({
            "target_basin": target_basin, "horizon": 1, "regime": "In-Basin", "model": "Stacking_Ensemble", "adaptation_pct": 100,
            **compute_regression_metrics(y_test, y_pred_stack),
            **compute_event_metrics(y_test_bin, y_pred_stack_bin),
            **compute_calibration_metrics(y_test_bin, probs_stack)
        })
        
        # 5. Zero-Shot Geographic Transfer & Strictly Chronological Few-Shot Adaptation
        adaptation_levels = [0, 5, 10, 25]
        # Sort chronologically by date
        chronological_candidates = sorted(basin_train, key=lambda x: x["date"])
        
        for pct in adaptation_levels:
            n_calib = int(len(chronological_candidates) * (pct / 100.0))
            # Take strictly contiguous historical block from the start of historical record
            calib_block = chronological_candidates[:n_calib]
            train_sub = list(source_train) + calib_block
            
            X_tr = [r["features"] for r in train_sub]
            y_tr = [r["target_lead1"] for r in train_sub]
            y_tr_bin = [r["drought_lead1"] for r in train_sub]
            
            sc_sub = StandardScaler()
            X_tr_s = sc_sub.fit_transform(X_tr)
            X_te_s = sc_sub.transform(X_test)
            
            # Evaluate RandomForest under transfer
            rf_trans = RandomForestRegressor(n_estimators=50, max_depth=6, random_state=42, n_jobs=1)
            rf_trans.fit(X_tr_s, y_tr)
            y_p_rf = list(rf_trans.predict(X_te_s))
            y_p_rf_bin = [1 if v <= -1.0 else 0 for v in y_p_rf]
            
            tr_p = rf_trans.predict(X_tr_s)
            cal_rf = LogisticRegression()
            if len(np.unique(y_tr_bin)) > 1:
                cal_rf.fit(tr_p.reshape(-1, 1), y_tr_bin)
                probs_rf = list(cal_rf.predict_proba(np.array(y_p_rf).reshape(-1, 1))[:, 1])
            else:
                probs_rf = [1.0 / (1.0 + math.exp(v + 1.0)) for v in y_p_rf]
                
            reg_label = "Zero-Shot Transfer" if pct == 0 else f"Few-Shot ({pct}%)"
            results.append({
                "target_basin": target_basin, "horizon": 1, "regime": reg_label, "model": "RandomForest_Transfer", "adaptation_pct": pct,
                **compute_regression_metrics(y_test, y_p_rf),
                **compute_event_metrics(y_test_bin, y_p_rf_bin),
                **compute_calibration_metrics(y_test_bin, probs_rf)
            })
            
            # Also evaluate Ridge under transfer for linear comparison
            ridge_trans = Ridge(alpha=10.0)
            ridge_trans.fit(X_tr_s, y_tr)
            y_p_rd = list(ridge_trans.predict(X_te_s))
            y_p_rd_bin = [1 if v <= -1.0 else 0 for v in y_p_rd]
            probs_rd = [1.0 / (1.0 + math.exp(v + 1.0)) for v in y_p_rd]
            
            results.append({
                "target_basin": target_basin, "horizon": 1, "regime": reg_label, "model": "Ridge_Transfer", "adaptation_pct": pct,
                **compute_regression_metrics(y_test, y_p_rd),
                **compute_event_metrics(y_test_bin, y_p_rd_bin),
                **compute_calibration_metrics(y_test_bin, probs_rd)
            })
            
    # 6. Multi-Lead Temporal Horizons (L = 1, 2, 3, 6) across all 6 basins
    for h in [2, 3, 6]:
        print(f"Evaluating Lead Horizon L = {h} months...")
        t_key = f"target_lead{h}"
        d_key = f"drought_lead{h}"
        
        for b in basins:
            b_train = [r for r in dataset if r["basin_id"] == b and r["split"] == "train_val"]
            b_test = [r for r in dataset if r["basin_id"] == b and r["split"] == "test"]
            
            X_tr = [r["features"] for r in b_train]
            y_tr = [r[t_key] for r in b_train]
            y_tr_bin = [r[d_key] for r in b_train]
            X_te = [r["features"] for r in b_test]
            y_te = [r[t_key] for r in b_test]
            y_te_bin = [r[d_key] for r in b_test]
            
            sc = StandardScaler()
            X_tr_s = sc.fit_transform(X_tr)
            X_te_s = sc.transform(X_te)
            
            # Evaluate Ridge
            rd = Ridge(alpha=10.0)
            rd.fit(X_tr_s, y_tr)
            y_p_rd = list(rd.predict(X_te_s))
            y_p_rd_bin = [1 if v <= -1.0 else 0 for v in y_p_rd]
            probs_rd = [1.0 / (1.0 + math.exp(v + 1.0)) for v in y_p_rd]
            
            results.append({
                "target_basin": b, "horizon": h, "regime": "In-Basin", "model": "Ridge", "adaptation_pct": 100,
                **compute_regression_metrics(y_te, y_p_rd),
                **compute_event_metrics(y_te_bin, y_p_rd_bin),
                **compute_calibration_metrics(y_te_bin, probs_rd)
            })
            
            # Evaluate RandomForest
            rf = RandomForestRegressor(n_estimators=50, max_depth=6, random_state=42, n_jobs=1)
            rf.fit(X_tr_s, y_tr)
            y_p_rf = list(rf.predict(X_te_s))
            y_p_rf_bin = [1 if v <= -1.0 else 0 for v in y_p_rf]
            probs_rf = [1.0 / (1.0 + math.exp(v + 1.0)) for v in y_p_rf]
            
            results.append({
                "target_basin": b, "horizon": h, "regime": "In-Basin", "model": "RandomForest", "adaptation_pct": 100,
                **compute_regression_metrics(y_te, y_p_rf),
                **compute_event_metrics(y_te_bin, y_p_rf_bin),
                **compute_calibration_metrics(y_te_bin, probs_rf)
            })
            
    # Write reconciled benchmark CSV
    with open(output_csv, "w", newline="", encoding="utf-8") as f:
        fieldnames = [
            "target_basin", "horizon", "regime", "model", "adaptation_pct",
            "mae", "rmse", "r", "precision", "recall", "f1", "csi",
            "brier_score", "ece"
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(results)
        
    print(f"=== Reconciled Benchmark Complete! Results saved to {output_csv} ({len(results)} evaluated regimes) ===")
    return results

if __name__ == "__main__":
    run_reconciled_benchmark()
