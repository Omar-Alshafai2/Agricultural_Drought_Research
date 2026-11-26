"""
advanced_frontiers.py
--------------------
Rigorous Implementations of Advanced Frontiers for IEEE Earth Observation Publication:
1. Split Conformal Prediction (empirical test evaluation of 90% confidence intervals)
2. Continental 6x6 Pairwise Cross-Basin Transfer Compatibility Matrix
3. Socioeconomic Cost-Loss Decision Model (Richardson-Thompson Economic Value Curve
   computed strictly from out-of-sample Platt-calibrated model forecasts, zero leakage)
"""

import os
import csv
import math
import numpy as np
from train_continental_benchmark import load_continental_data, FEATURE_COLS
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.model_selection import KFold
from sklearn.preprocessing import StandardScaler

def run_conformal_prediction(dataset, basin_id="HA", alpha=0.10, seed=42):
    """
    Split Conformal Prediction: Produces non-parametric prediction intervals
    evaluated empirically on the held-out test era (exchangeability is perturbed
    under temporal/climate shift, so empirical coverage is reported directly).
    """
    basin_data = [r for r in dataset if r["basin_id"] == basin_id]
    train_calib = [r for r in basin_data if r["split"] == "train_val"]
    test_records = [r for r in basin_data if r["split"] == "test"]
    
    # Chronological partition: 70% proper training, 30% calibration
    split_idx = int(len(train_calib) * 0.70)
    proper_train = train_calib[:split_idx]
    calib_set = train_calib[split_idx:]
    
    X_tr = [r["features"] for r in proper_train]
    y_tr = [r["target_lead1"] for r in proper_train]
    
    X_cal = [r["features"] for r in calib_set]
    y_cal = [r["target_lead1"] for r in calib_set]
    
    X_te = [r["features"] for r in test_records]
    y_te = [r["target_lead1"] for r in test_records]
    
    sc = StandardScaler()
    X_tr_s = sc.fit_transform(X_tr)
    X_cal_s = sc.transform(X_cal)
    X_te_s = sc.transform(X_te)
    
    model = Ridge(alpha=10.0)
    model.fit(X_tr_s, y_tr)
    
    # 1. Non-conformity scores on calibration set: R_i = |y_i - y_hat_i|
    cal_preds = model.predict(X_cal_s)
    scores = np.abs(np.array(y_cal) - cal_preds)
    
    # 2. Conformal quantile: ceil((n + 1) * (1 - alpha)) / n
    n_cal = len(scores)
    q_level = math.ceil((n_cal + 1) * (1.0 - alpha)) / n_cal
    q_level = min(1.0, q_level)
    q_hat = float(np.quantile(scores, q_level, method="higher"))
    
    # 3. Form prediction intervals on test set: [y_hat - q_hat, y_hat + q_hat]
    test_preds = model.predict(X_te_s)
    lower_bounds = test_preds - q_hat
    upper_bounds = test_preds + q_hat
    
    # Empirical test coverage
    covered = (np.array(y_te) >= lower_bounds) & (np.array(y_te) <= upper_bounds)
    empirical_coverage = float(np.mean(covered))
    
    rows = []
    for i in range(len(y_te)):
        rows.append({
            "basin_id": basin_id,
            "date": test_records[i]["date"],
            "y_true": round(y_te[i], 3),
            "y_pred": round(float(test_preds[i]), 3),
            "lower_bound_90": round(float(lower_bounds[i]), 3),
            "upper_bound_90": round(float(upper_bounds[i]), 3),
            "interval_width": round(2 * q_hat, 3),
            "is_covered": bool(covered[i])
        })
        
    print(f"Conformal Prediction ({basin_id}): Target {int((1-alpha)*100)}% | Empirical Coverage: {empirical_coverage*100:.1f}% | Margin: +/-{q_hat:.3f}")
    return rows, empirical_coverage, q_hat

def run_pairwise_transfer_matrix(dataset, basins):
    """
    Computes full 6x6 pairwise cross-basin transfer matrix:
    Train on Basin i (1981-2014), test on Basin j (2015-2024).
    """
    matrix = {b1: {b2: 0.0 for b2 in basins} for b1 in basins}
    
    for src in basins:
        src_train = [r for r in dataset if r["basin_id"] == src and r["split"] == "train_val"]
        X_tr = [r["features"] for r in src_train]
        y_tr = [r["target_lead1"] for r in src_train]
        
        sc = StandardScaler()
        X_tr_s = sc.fit_transform(X_tr)
        
        model = Ridge(alpha=10.0)
        model.fit(X_tr_s, y_tr)
        
        for tgt in basins:
            tgt_test = [r for r in dataset if r["basin_id"] == tgt and r["split"] == "test"]
            X_te = [r["features"] for r in tgt_test]
            y_te = [r["target_lead1"] for r in tgt_test]
            
            X_te_s = sc.transform(X_te)
            preds = model.predict(X_te_s)
            mae = float(np.mean(np.abs(np.array(y_te) - preds)))
            matrix[src][tgt] = round(mae, 4)
            
    return matrix

def run_cost_loss_decision_model(y_true_bin, probs_calibrated, probs_uncalibrated=None, cost_loss_ratios=None):
    """
    Richardson-Thompson Cost-Loss Economic Value Model:
    Calculates relative economic value V(C/L) of out-of-sample early warning
    probability forecasts versus climatological decision-making.
    No artificial zero-floor clamp is applied so negative V regions remain visible.
    """
    if cost_loss_ratios is None:
        cost_loss_ratios = [0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90]
        
    s = float(np.mean(y_true_bin)) # Climatological base rate in test era
    results = []
    
    def eval_probs(probs, cl, e_clim):
        decisions = [1 if p >= cl else 0 for p in probs]
        tp = sum(1 for yt, d in zip(y_true_bin, decisions) if yt == 1 and d == 1) / len(y_true_bin)
        fp = sum(1 for yt, d in zip(y_true_bin, decisions) if yt == 0 and d == 1) / len(y_true_bin)
        fn = sum(1 for yt, d in zip(y_true_bin, decisions) if yt == 1 and d == 0) / len(y_true_bin)
        e_model = (tp + fp) * cl + fn
        denom = (e_clim - s * cl)
        v = (e_clim - e_model) / denom if abs(denom) > 1e-6 else 0.0
        return min(1.0, v), e_model
        
    for cl in cost_loss_ratios:
        e_clim = min(cl, s)
        v_cal, e_cal = eval_probs(probs_calibrated, cl, e_clim)
        row = {
            "cost_loss_ratio": cl,
            "base_rate": round(s, 4),
            "economic_value": round(v_cal, 4),
            "expense_clim": round(e_clim, 4),
            "expense_model": round(e_cal, 4)
        }
        if probs_uncalibrated is not None:
            v_unc, e_unc = eval_probs(probs_uncalibrated, cl, e_clim)
            row["economic_value_uncalibrated"] = round(v_unc, 4)
            row["expense_uncalibrated"] = round(e_unc, 4)
        results.append(row)
    return results

def execute_all_frontiers():
    out_dir = "results/reconciled"
    os.makedirs(out_dir, exist_ok=True)
    dataset = load_continental_data()
    basins = sorted(list(set(r["basin_id"] for r in dataset)))
    
    print("--- 1. Executing Conformal Prediction ---")
    conf_rows, cov, q = run_conformal_prediction(dataset, basin_id="HA")
    with open(os.path.join(out_dir, "conformal_predictions.csv"), "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(conf_rows[0].keys()))
        writer.writeheader()
        writer.writerows(conf_rows)
        
    print("--- 2. Executing 6x6 Pairwise Cross-Basin Transfer Matrix ---")
    matrix = run_pairwise_transfer_matrix(dataset, basins)
    with open(os.path.join(out_dir, "pairwise_transfer_matrix.csv"), "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["source_basin"] + basins)
        for src in basins:
            writer.writerow([src] + [matrix[src][tgt] for tgt in basins])
            
    print("--- 3. Executing Leak-Free Socioeconomic Cost-Loss Decision Modeling ---")
    ha_train = [r for r in dataset if r["basin_id"] == "HA" and r["split"] == "train_val"]
    ha_test = [r for r in dataset if r["basin_id"] == "HA" and r["split"] == "test"]
    
    X_tr = np.array([r["features"] for r in ha_train])
    y_tr = np.array([r["target_lead1"] for r in ha_train])
    y_tr_bin = np.array([r["drought_lead1"] for r in ha_train])
    X_te = np.array([r["features"] for r in ha_test])
    y_bin = [r["drought_lead1"] for r in ha_test]
    
    sc = StandardScaler()
    X_tr_s = sc.fit_transform(X_tr)
    X_te_s = sc.transform(X_te)
    
    # 5-fold chronological OOF predictions for unbiased Platt calibration
    kf = KFold(n_splits=5, shuffle=False)
    oof_preds = np.zeros(len(y_tr))
    for tr_i, val_i in kf.split(X_tr_s):
        m_fold = Ridge(alpha=10.0)
        m_fold.fit(X_tr_s[tr_i], y_tr[tr_i])
        oof_preds[val_i] = m_fold.predict(X_tr_s[val_i])
        
    platt = LogisticRegression()
    platt.fit(oof_preds.reshape(-1, 1), y_tr_bin)
    
    model_ha = Ridge(alpha=10.0)
    model_ha.fit(X_tr_s, y_tr)
    y_pred_te = model_ha.predict(X_te_s)
    
    probs_platt = list(platt.predict_proba(y_pred_te.reshape(-1, 1))[:, 1])
    probs_uncal = [1.0 / (1.0 + math.exp(float(v) + 1.0)) for v in y_pred_te]
    
    cost_loss_rows = run_cost_loss_decision_model(y_bin, probs_platt, probs_uncalibrated=probs_uncal)
    with open(os.path.join(out_dir, "cost_loss_economic_value.csv"), "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(cost_loss_rows[0].keys()))
        writer.writeheader()
        writer.writerows(cost_loss_rows)
        
    print(f"=== Reconciled Frontiers Saved to {out_dir} ===")

if __name__ == "__main__":
    execute_all_frontiers()
