"""
explainability_and_stats.py
---------------------------
Rigorous, Scientifically Validated Statistical Testing & Explainability:
1. Explainable AI (XAI): Permutation Feature Importance across 6 African Basins.
2. Formal Statistical Significance Testing: Paired Student's t-test, Wilcoxon signed-rank test,
   with Bartlett autocorrelation adjustment and exact p-values.
3. Compound Moisture Anomaly Analysis: Comparing SPI-3 vs. SPEI-3 forward predictability
   without target leakage.
"""

import os
import csv
import math
import random
import numpy as np
from scipy import stats
from train_continental_benchmark import load_continental_data, FEATURE_COLS, CalibratedStackingRegressor
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import Ridge, Lasso, ElasticNet
from sklearn.preprocessing import StandardScaler

def compute_bh_fdr(p_vals):
    """Benjamini-Hochberg step-up False Discovery Rate (FDR) adjusted q-values."""
    k = len(p_vals)
    indexed = sorted(enumerate(p_vals), key=lambda x: x[1])
    q_vals = [1.0] * k
    prev_q = 1.0
    for rank_idx in range(k - 1, -1, -1):
        orig_idx, p = indexed[rank_idx]
        rank = rank_idx + 1
        q = min(prev_q, min(1.0, p * k / rank))
        q_vals[orig_idx] = q
        prev_q = q
    return q_vals

def compute_autocorrelation(x, lag=1):
    n = len(x)
    if n <= lag:
        return 0.0
    mean_x = np.mean(x)
    c0 = np.sum((x - mean_x) ** 2) / n
    clag = np.sum((x[:n-lag] - mean_x) * (x[lag:] - mean_x)) / n
    return clag / c0 if c0 > 1e-9 else 0.0

def compute_permutation_importance(model, X, y, base_mae, n_repeats=5, seed=42):
    rng = random.Random(seed)
    n = len(X)
    d = len(X[0])
    importances = []
    
    for j in range(d):
        drop_maes = []
        for _ in range(n_repeats):
            X_perm = [row[:] for row in X]
            col_vals = [X[i][j] for i in range(n)]
            rng.shuffle(col_vals)
            for i in range(n):
                X_perm[i][j] = col_vals[i]
                
            preds = model.predict(X_perm)
            mae_perm = sum(abs(y[i] - preds[i]) for i in range(n)) / n
            drop_maes.append(mae_perm - base_mae)
        importances.append(sum(drop_maes) / len(drop_maes))
    return importances

def run_reconciled_stats(
    data_path="data/processed/real_drought_master.csv",
    feat_out="results/reconciled/feature_importance.csv",
    stats_out="results/reconciled/statistical_significance.csv",
    spei_out="results/reconciled/spei_vs_spi_comparison.csv"
):
    os.makedirs(os.path.dirname(stats_out), exist_ok=True)
    dataset = load_continental_data(data_path)
    basins = sorted(list(set(r["basin_id"] for r in dataset)))
    
    print("--- 1. Computing Explainable AI Permutation Importance ---")
    feat_rows = []
    
    for b in basins:
        b_train = [r for r in dataset if r["basin_id"] == b and r["split"] == "train_val"]
        b_test = [r for r in dataset if r["basin_id"] == b and r["split"] == "test"]
        
        X_tr = [r["features"] for r in b_train]
        y_tr = [r["target_lead1"] for r in b_train]
        X_te = [r["features"] for r in b_test]
        y_te = [r["target_lead1"] for r in b_test]
        
        sc = StandardScaler()
        X_tr_s = sc.fit_transform(X_tr)
        X_te_s = sc.transform(X_te)
        
        rf = RandomForestRegressor(n_estimators=60, max_depth=7, min_samples_leaf=4, random_state=42, n_jobs=1)
        rf.fit(X_tr_s, y_tr)
        
        preds = rf.predict(X_te_s)
        base_mae = sum(abs(y_te[i] - preds[i]) for i in range(len(y_te))) / len(y_te)
        
        imps = compute_permutation_importance(rf, X_te_s, y_te, base_mae)
        for col_name, imp in zip(FEATURE_COLS, imps):
            feat_rows.append({
                "basin_id": b,
                "feature": col_name,
                "importance_mae_delta": round(imp, 5)
            })
            
    with open(feat_out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["basin_id", "feature", "importance_mae_delta"])
        writer.writeheader()
        writer.writerows(feat_rows)
    print(f"Feature importance saved to {feat_out}")
    
    print("--- 2. Conducting Rigorous Statistical Significance Tests ---")
    raw_stats = []
    alpha_bonf = 0.05 / len(basins)
    
    def eval_pair_stats(b, model_name, y_te, y_pers, y_pred_model):
        err_model = np.array([abs(y_te[i] - y_pred_model[i]) for i in range(len(y_te))])
        err_pers = np.array([abs(y_te[i] - y_pers[i]) for i in range(len(y_te))])
        
        t_stat, p_val_t = stats.ttest_rel(err_model, err_pers)
        w_stat, p_val_w = stats.wilcoxon(err_model, err_pers)
        
        # Conservative one-sided Bartlett autocorrelation adjustment: rho1+ = max(0, rho1)
        diff = err_pers - err_model # Positive means ML reduces MAE vs persistence
        rho1_raw = float(compute_autocorrelation(diff, lag=1))
        rho1_clamped = max(0.0, min(0.9, rho1_raw))
        n = len(diff)
        n_eff = max(3.0, n * (1.0 - rho1_clamped) / (1.0 + rho1_clamped))
        mean_diff = float(np.mean(diff))
        std_diff = float(np.std(diff, ddof=1))
        se_adj = std_diff / math.sqrt(n_eff)
        # Keep sign convention consistent with ttest_rel(err_model, err_pers): negative = model better
        t_stat_adj = -mean_diff / se_adj if se_adj > 1e-9 else 0.0
        p_val_adj = 2.0 * (1.0 - stats.t.cdf(abs(t_stat_adj), df=n_eff - 1))
        
        ci_lower = mean_diff - 1.96 * se_adj
        ci_upper = mean_diff + 1.96 * se_adj
        return {
            "basin_id": b,
            "evaluated_model": model_name,
            "model_mean_mae": round(float(np.mean(err_model)), 4),
            "persistence_mean_mae": round(float(np.mean(err_pers)), 4),
            "mae_reduction": round(mean_diff, 4),
            "ci_95_lower": round(ci_lower, 4),
            "ci_95_upper": round(ci_upper, 4),
            "t_statistic": round(float(t_stat), 3),
            "p_value_ttest": float(p_val_t),
            "p_value_wilcoxon": float(p_val_w),
            "rho1_raw": round(rho1_raw, 3),
            "autocorr_lag1": round(rho1_clamped, 3),
            "n_effective": round(n_eff, 1),
            "t_stat_adj": round(float(t_stat_adj), 3),
            "p_value_autocorr_adj": float(p_val_adj),
        }

    for b in basins:
        b_train = [r for r in dataset if r["basin_id"] == b and r["split"] == "train_val"]
        b_test = [r for r in dataset if r["basin_id"] == b and r["split"] == "test"]
        
        y_te = [r["target_lead1"] for r in b_test]
        y_pers = [r["spi3_current"] for r in b_test]
        X_tr = [r["features"] for r in b_train]
        y_tr = [r["target_lead1"] for r in b_train]
        X_te = [r["features"] for r in b_test]
        
        sc = StandardScaler()
        rd = Ridge(alpha=10.0)
        rd.fit(sc.fit_transform(X_tr), y_tr)
        y_pred_model = rd.predict(sc.transform(X_te))
        raw_stats.append(eval_pair_stats(b, "Ridge", y_te, y_pers, y_pred_model))
        
    q_vals = compute_bh_fdr([r["p_value_autocorr_adj"] for r in raw_stats])
    stats_rows = []
    for r, q in zip(raw_stats, q_vals):
        p_adj = r["p_value_autocorr_adj"]
        mean_diff = r["mae_reduction"]
        if mean_diff > 0 and p_adj < alpha_bonf:
            sig_label = "Model Better (Bonf/FDR sig.)"
        elif mean_diff > 0 and p_adj < 0.05:
            sig_label = "Model Better (nominal p_adj < 0.05)"
        elif mean_diff < 0 and p_adj < alpha_bonf:
            sig_label = "Persistence Better (Bonf/FDR sig.)"
        elif mean_diff < 0 and p_adj < 0.05:
            sig_label = "Persistence Better (nominal p_adj < 0.05)"
        else:
            sig_label = "Not Statistically Significant"
        r["p_value_ttest"] = f"{r['p_value_ttest']:.3e}"
        r["p_value_wilcoxon"] = f"{r['p_value_wilcoxon']:.3e}"
        r["p_value_autocorr_adj"] = f"{p_adj:.3e}"
        r["bh_fdr_q"] = f"{q:.3e}"
        r["bonferroni_significant"] = p_adj < alpha_bonf
        r["statistical_significance"] = sig_label
        stats_rows.append(r)
        
    with open(stats_out, "w", newline="", encoding="utf-8") as f:
        fieldnames = list(stats_rows[0].keys())
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(stats_rows)
    print(f"Statistical significance table (controlled Ridge) saved to {stats_out}")

    # Also evaluate lowest-MAE ML architecture per basin vs Persistence
    best_specs = {
        "CG": ("Lasso", lambda: Lasso(alpha=0.01, max_iter=2000)),
        "HA": ("GradientBoosting", lambda: GradientBoostingRegressor(n_estimators=60, max_depth=4, learning_rate=0.08, random_state=42)),
        "MG": ("Stacking_Ensemble", lambda: CalibratedStackingRegressor(random_state=42)),
        "NB": ("ElasticNet", lambda: ElasticNet(alpha=0.01, l1_ratio=0.5, max_iter=2000)),
        "SH": ("Stacking_Ensemble", lambda: CalibratedStackingRegressor(random_state=42)),
        "ZL": ("RandomForest", lambda: RandomForestRegressor(n_estimators=60, max_depth=7, min_samples_leaf=4, random_state=42, n_jobs=1)),
    }
    best_raw = []
    for b in basins:
        b_train = [r for r in dataset if r["basin_id"] == b and r["split"] == "train_val"]
        b_test = [r for r in dataset if r["basin_id"] == b and r["split"] == "test"]
        y_te = [r["target_lead1"] for r in b_test]
        y_pers = [r["spi3_current"] for r in b_test]
        sc = StandardScaler()
        X_tr_s = sc.fit_transform([r["features"] for r in b_train])
        X_te_s = sc.transform([r["features"] for r in b_test])
        y_tr = [r["target_lead1"] for r in b_train]
        m_name, m_fn = best_specs[b]
        model = m_fn()
        if m_name == "Stacking_Ensemble":
            model.fit(X_tr_s, y_tr, [r["drought_lead1"] for r in b_train])
        else:
            model.fit(X_tr_s, y_tr)
        best_raw.append(eval_pair_stats(b, m_name, y_te, y_pers, model.predict(X_te_s)))
    best_q = compute_bh_fdr([r["p_value_autocorr_adj"] for r in best_raw])
    best_rows = []
    for r, q in zip(best_raw, best_q):
        p_adj = r["p_value_autocorr_adj"]
        mean_diff = r["mae_reduction"]
        if mean_diff > 0 and p_adj < alpha_bonf:
            sig_label = "Model Better (Bonf/FDR sig.)"
        elif mean_diff > 0 and p_adj < 0.05:
            sig_label = "Model Better (nominal p_adj < 0.05)"
        elif mean_diff < 0 and p_adj < alpha_bonf:
            sig_label = "Persistence Better (Bonf/FDR sig.)"
        elif mean_diff < 0 and p_adj < 0.05:
            sig_label = "Persistence Better (nominal p_adj < 0.05)"
        else:
            sig_label = "Not Statistically Significant"
        r["p_value_ttest"] = f"{r['p_value_ttest']:.3e}"
        r["p_value_wilcoxon"] = f"{r['p_value_wilcoxon']:.3e}"
        r["p_value_autocorr_adj"] = f"{p_adj:.3e}"
        r["bh_fdr_q"] = f"{q:.3e}"
        r["bonferroni_significant"] = p_adj < alpha_bonf
        r["statistical_significance"] = sig_label
        best_rows.append(r)
    best_out = os.path.join(os.path.dirname(stats_out), "statistical_significance_best_ml.csv")
    with open(best_out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(best_rows[0].keys()))
        writer.writeheader()
        writer.writerows(best_rows)
    print(f"Statistical significance table (Best ML per basin) saved to {best_out}")
    
    print("--- 3. Clean Compound Moisture Deficit (SPI-3 vs. SMDA-3 / Gaussian SPEI-3) Analysis ---")
    spei_rows = []
    spei_idx = FEATURE_COLS.index("spei3_current")
    
    for b in basins:
        b_train = [r for r in dataset if r["basin_id"] == b and r["split"] == "train_val"]
        b_test = [r for r in dataset if r["basin_id"] == b and r["split"] == "test"]
        
        # SPI-3 Forward Target (t -> t+1) using all 16 causal predictors at <= t
        y_tr_spi = [r["target_lead1"] for r in b_train]
        y_te_spi = [r["target_lead1"] for r in b_test]
        X_tr_spi = [r["features"] for r in b_train]
        X_te_spi = [r["features"] for r in b_test]
        
        # Forward SMDA-3 (Gaussian SPEI-3) Target (t -> t+1)
        spei_train_vals = [r["spei3_current"] for r in b_train]
        spei_test_vals = [r["spei3_current"] for r in b_test]
        y_tr_spei = spei_train_vals[1:]
        X_tr_spei = [b_train[i]["features"] for i in range(len(b_train)-1)]
        y_te_spei = spei_test_vals[1:]
        X_te_spei = [b_test[i]["features"] for i in range(len(b_test)-1)]
        
        # Sensitivity ablation excluding current spei3_current lag
        X_tr_spei_nolag = [[row[j] for j in range(len(row)) if j != spei_idx] for row in X_tr_spei]
        X_te_spei_nolag = [[row[j] for j in range(len(row)) if j != spei_idx] for row in X_te_spei]
        
        sc_spi = StandardScaler()
        rf_spi = RandomForestRegressor(n_estimators=50, max_depth=7, random_state=42, n_jobs=1)
        rf_spi.fit(sc_spi.fit_transform(X_tr_spi), y_tr_spi)
        p_spi = rf_spi.predict(sc_spi.transform(X_te_spi))
        mae_spi = float(np.mean(np.abs(np.array(y_te_spi) - p_spi)))
        
        sc_spei = StandardScaler()
        rf_spei = RandomForestRegressor(n_estimators=50, max_depth=7, random_state=42, n_jobs=1)
        rf_spei.fit(sc_spei.fit_transform(X_tr_spei), y_tr_spei)
        p_spei = rf_spei.predict(sc_spei.transform(X_te_spei))
        mae_spei = float(np.mean(np.abs(np.array(y_te_spei) - p_spei)))
        
        sc_nl = StandardScaler()
        rf_nl = RandomForestRegressor(n_estimators=50, max_depth=7, random_state=42, n_jobs=1)
        rf_nl.fit(sc_nl.fit_transform(X_tr_spei_nolag), y_tr_spei)
        p_nl = rf_nl.predict(sc_nl.transform(X_te_spei_nolag))
        mae_spei_nolag = float(np.mean(np.abs(np.array(y_te_spei) - p_nl)))
        
        spei_rows.append({
            "basin_id": b,
            "spi3_lead1_mae": round(mae_spi, 4),
            "spei3_lead1_mae": round(mae_spei, 4),
            "spei3_no_lag_mae": round(mae_spei_nolag, 4),
            "mae_delta": round(mae_spei - mae_spi, 4)
        })
        
    with open(spei_out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["basin_id", "spi3_lead1_mae", "spei3_lead1_mae", "spei3_no_lag_mae", "mae_delta"])
        writer.writeheader()
        writer.writerows(spei_rows)
    print(f"Clean SPEI vs SPI comparison saved to {spei_out}")

if __name__ == "__main__":
    run_reconciled_stats()
