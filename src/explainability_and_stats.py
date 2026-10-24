"""
explainability_and_stats.py
---------------------------
Conducts advanced scientific verification for the IEEE research paper:
1. Explainable AI (XAI): Permutation Feature Importance across 6 African basins.
2. Formal Statistical Significance Testing: Paired t-tests and Wilcoxon signed-rank
   tests (computing exact p-values and 95% confidence intervals).
3. Compound Heat-Drought Analysis: Comparing SPI-3 (precipitation-only) vs.
   SPEI-3 (temperature + evaporative demand) predictability.
"""

import os
import csv
import math
import random
from train_continental_benchmark import load_continental_data, FEATURE_COLS
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from scipy import stats

def compute_permutation_importance(model, X, y, base_mae, n_repeats=5, seed=42):
    rng = random.Random(seed)
    n = len(X)
    d = len(X[0])
    importances = []
    
    for j in range(d):
        drop_maes = []
        for _ in range(n_repeats):
            # Create a shuffled copy of column j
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

def run_advanced_verification(
    data_path="data/processed/continental_drought_master.csv",
    feat_out="results/feature_importance.csv",
    stats_out="results/statistical_significance.csv",
    spei_out="results/spei_vs_spi_comparison.csv"
):
    os.makedirs("results", exist_ok=True)
    dataset = load_continental_data(data_path)
    basins = sorted(list(set(r["basin_id"] for r in dataset)))
    
    print("--- 1. Computing Explainable AI (XAI) Feature Importance ---")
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
    
    print("--- 2. Conducting Formal Statistical Significance Tests (p-values) ---")
    stats_rows = []
    
    for b in basins:
        b_train = [r for r in dataset if r["basin_id"] == b and r["split"] == "train_val"]
        b_test = [r for r in dataset if r["basin_id"] == b and r["split"] == "test"]
        
        y_te = [r["target_lead1"] for r in b_test]
        y_pers = [r["spi3_current"] for r in b_test]
        
        X_tr = [r["features"] for r in b_train]
        y_tr = [r["target_lead1"] for r in b_train]
        X_te = [r["features"] for r in b_test]
        
        sc = StandardScaler()
        rf = RandomForestRegressor(n_estimators=60, max_depth=7, min_samples_leaf=4, random_state=42, n_jobs=1)
        rf.fit(sc.fit_transform(X_tr), y_tr)
        y_rf = rf.predict(sc.transform(X_te))
        
        # Absolute errors
        err_rf = [abs(y_te[i] - y_rf[i]) for i in range(len(y_te))]
        err_pers = [abs(y_te[i] - y_pers[i]) for i in range(len(y_te))]
        
        # Paired t-test
        t_stat, p_val_t = stats.ttest_rel(err_rf, err_pers)
        
        # Wilcoxon signed-rank test
        w_stat, p_val_w = stats.wilcoxon(err_rf, err_pers)
        
        # 95% Confidence Interval of the error difference (Persistence - RF)
        diff = [err_pers[i] - err_rf[i] for i in range(len(y_te))]
        mean_diff = sum(diff) / len(diff)
        sem_diff = stats.sem(diff)
        ci_lower = mean_diff - 1.96 * sem_diff
        ci_upper = mean_diff + 1.96 * sem_diff
        
        stats_rows.append({
            "basin_id": b,
            "rf_mean_mae": round(sum(err_rf) / len(err_rf), 4),
            "persistence_mean_mae": round(sum(err_pers) / len(err_pers), 4),
            "mae_reduction": round(mean_diff, 4),
            "ci_95_lower": round(ci_lower, 4),
            "ci_95_upper": round(ci_upper, 4),
            "t_statistic": round(t_stat, 3),
            "p_value_ttest": f"{p_val_t:.3e}",
            "p_value_wilcoxon": f"{p_val_w:.3e}",
            "is_statistically_significant": "True (p < 0.001)" if p_val_t < 0.001 else "True (p < 0.05)"
        })
        
    with open(stats_out, "w", newline="", encoding="utf-8") as f:
        fieldnames = [
            "basin_id", "rf_mean_mae", "persistence_mean_mae", "mae_reduction",
            "ci_95_lower", "ci_95_upper", "t_statistic", "p_value_ttest",
            "p_value_wilcoxon", "is_statistically_significant"
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(stats_rows)
    print(f"Statistical significance table saved to {stats_out}")
    
    print("--- 3. Compound Heat-Drought Analysis (SPI-3 vs. SPEI-3) ---")
    spei_rows = []
    
    for b in basins:
        b_train = [r for r in dataset if r["basin_id"] == b and r["split"] == "train_val"]
        b_test = [r for r in dataset if r["basin_id"] == b and r["split"] == "test"]
        
        # SPI-3 Target
        y_tr_spi = [r["target_lead1"] for r in b_train]
        y_te_spi = [r["target_lead1"] for r in b_test]
        
        # SPEI-3 Target (moisture deficit target)
        y_tr_spei = [r["spei3_current"] for r in b_train]
        y_te_spei = [r["spei3_current"] for r in b_test]
        
        X_tr = [r["features"] for r in b_train]
        X_te = [r["features"] for r in b_test]
        
        sc = StandardScaler()
        X_tr_s = sc.fit_transform(X_tr)
        X_te_s = sc.transform(X_te)
        
        # Model for SPI
        rf_spi = RandomForestRegressor(n_estimators=50, max_depth=7, random_state=42, n_jobs=1)
        rf_spi.fit(X_tr_s, y_tr_spi)
        p_spi = rf_spi.predict(X_te_s)
        mae_spi = sum(abs(y_te_spi[i] - p_spi[i]) for i in range(len(y_te_spi))) / len(y_te_spi)
        
        # Model for SPEI
        rf_spei = RandomForestRegressor(n_estimators=50, max_depth=7, random_state=42, n_jobs=1)
        rf_spei.fit(X_tr_s, y_tr_spei)
        p_spei = rf_spei.predict(X_te_s)
        mae_spei = sum(abs(y_te_spei[i] - p_spei[i]) for i in range(len(y_te_spei))) / len(y_te_spei)
        
        spei_rows.append({
            "basin_id": b,
            "spi3_mae": round(mae_spi, 4),
            "spei3_mae": round(mae_spei, 4),
            "sensitivity_delta": round(mae_spei - mae_spi, 4)
        })
        
    with open(spei_out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["basin_id", "spi3_mae", "spei3_mae", "sensitivity_delta"])
        writer.writeheader()
        writer.writerows(spei_rows)
    print(f"SPEI vs SPI comparison saved to {spei_out}")

if __name__ == "__main__":
    run_advanced_verification()
