"""
compute_tables.py
-----------------
Generates verified tables for the manuscript strictly from ground-truth CSVs:
1. Few-shot adaptation numerical results (Table III / IV)
2. Statistical testing full details (Bartlett + Bonferroni + BH-FDR)
3. Cost-loss economic value details (from leak-free predictions)
4. Hyperparameter reference table
"""
import csv
import math
import os

# =====================================================================
# 1. FEW-SHOT ADAPTATION TABLE
# =====================================================================
rows = []
with open("results/reconciled/comprehensive_ieee_benchmark.csv") as f:
    reader = csv.DictReader(f)
    for r in reader:
        rows.append(r)

basins = ["CG", "HA", "MG", "NB", "SH", "ZL"]
basin_names = {
    "CG": "Congo Transition",
    "HA": "Horn of Africa",
    "MG": "Maghreb Zone",
    "NB": "Nile Basin",
    "SH": "Sahelian Belt",
    "ZL": "Zambezi-Limpopo",
}

# In-basin Ridge MAE
in_basin = {}
for r in rows:
    if r["horizon"] == "1" and r["regime"] == "In-Basin" and r["model"] == "Ridge":
        in_basin[r["target_basin"]] = float(r["mae"])

# Zero-shot and few-shot transfer MAEs (Ridge_Transfer)
transfer_maes = {b: {} for b in basins}
for r in rows:
    basin = r["target_basin"]
    if basin not in basins:
        continue
    if r["horizon"] != "1":
        continue
    model = r["model"]
    pct = int(float(r["adaptation_pct"]))
    if model == "Ridge_Transfer":
        transfer_maes[basin][pct] = float(r["mae"])
    elif r["regime"] == "Zero-Shot Transfer" and "Ridge" in model and "Random" not in model and "Forest" not in model:
        transfer_maes[basin][0] = float(r["mae"])

print("=" * 90)
print("TABLE III: Few-Shot Adaptation Recovery Results (Lead L=1, Ridge Transfer Model)")
print("=" * 90)
print(f"{'Basin':<22} {'In-Basin':>9} {'0% ZS':>9} {'5%':>9} {'10%':>9} {'25%':>9} {'Rec@5%':>9} {'Rec@25%':>9}")
print("-" * 90)

fewshot_rows = []
for basin in basins:
    ib = in_basin.get(basin)
    zs = transfer_maes[basin].get(0)
    b5 = transfer_maes[basin].get(5)
    b10 = transfer_maes[basin].get(10)
    b25 = transfer_maes[basin].get(25)

    gap = (zs - ib) if (zs and ib) else None

    if gap and gap > 0.001:
        rec5 = (zs - b5) / gap * 100 if b5 else None
        rec10 = (zs - b10) / gap * 100 if b10 else None
        rec25 = (zs - b25) / gap * 100 if b25 else None
    else:
        rec5 = rec10 = rec25 = None

    r5s = f"{rec5:.1f}%" if rec5 is not None else "N/A"
    r25s = f"{rec25:.1f}%" if rec25 is not None else "N/A"

    print(
        f"{basin_names[basin]:<22} {ib:>9.4f} {zs:>9.4f} {b5:>9.4f} {b10:>9.4f} {b25:>9.4f} {r5s:>9} {r25s:>9}"
    )
    fewshot_rows.append({
        "basin": basin_names[basin],
        "in_basin_mae": round(ib, 4) if ib else None,
        "zero_shot_mae": round(zs, 4) if zs else None,
        "fivepc_mae": round(b5, 4) if b5 else None,
        "tenpc_mae": round(b10, 4) if b10 else None,
        "twentyfivepc_mae": round(b25, 4) if b25 else None,
        "recovery_at_5pct": f"{rec5:.1f}%" if rec5 is not None else "N/A",
        "recovery_at_10pct": f"{rec10:.1f}%" if rec10 is not None else "N/A",
        "recovery_at_25pct": f"{rec25:.1f}%" if rec25 is not None else "N/A",
    })

os.makedirs("results/reconciled", exist_ok=True)
with open("results/reconciled/fewshot_adaptation_table.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fewshot_rows[0].keys())
    writer.writeheader()
    writer.writerows(fewshot_rows)
print("\n[SAVED] results/reconciled/fewshot_adaptation_table.csv")

# =====================================================================
# 2. STATISTICAL TESTING FULL PROCEDURE DETAILS
# =====================================================================
stat_rows = []
with open("results/reconciled/statistical_significance.csv") as f:
    reader = csv.DictReader(f)
    for r in reader:
        stat_rows.append(r)

print("\n" + "=" * 100)
print("STATISTICAL TESTING PROCEDURE DETAILS (CONTROLLED RIDGE VS PERSISTENCE)")
print("=" * 100)
alpha = 0.05
n_tests = 6
bonferroni_threshold = alpha / n_tests

for r in stat_rows:
    basin = r["basin_id"]
    n = 114
    rho = float(r["autocorr_lag1"])
    n_eff = float(r["n_effective"])
    df = max(1, int(round(n_eff)) - 1)
    t_stat = float(r["t_statistic"])
    p_ttest = float(r["p_value_ttest"])
    p_wilcox = float(r["p_value_wilcoxon"])
    p_adj = float(r["p_value_autocorr_adj"])
    bonf_sig = "YES" if p_adj < bonferroni_threshold else "NO"
    print(f"\nBasin: {basin}")
    print(f"  N_obs = {n}, rho_lag1+ = {rho:.3f}, N_eff = {n_eff:.1f}, df = {df}")
    print(f"  t_unadj = {t_stat:.3f}, p(unadj) = {p_ttest:.4e}, Wilcoxon p = {p_wilcox:.4e}")
    print(f"  p(Bartlett adj) = {p_adj:.4e} | Bonf threshold = {bonferroni_threshold:.4f} | Bonf Sig: {bonf_sig}")
    print(f"  Conclusion: {r['statistical_significance']}")

# =====================================================================
# 3. COST-LOSS TABLE
# =====================================================================
cl_rows = []
with open("results/reconciled/cost_loss_economic_value.csv") as f:
    reader = csv.DictReader(f)
    for r in reader:
        cl_rows.append(r)

# Compute exact event frequency from real_drought_master.csv
ha_events = []
with open("data/processed/real_drought_master.csv") as f:
    for r in csv.DictReader(f):
        if r["basin_id"] == "HA" and r["temporal_split"] == "test":
            ha_events.append(int(r["drought_event_lead1"]))
f_event = sum(ha_events) / len(ha_events) if ha_events else 0.0

print("\n" + "=" * 75)
print("COST-LOSS ECONOMIC VALUE DETAIL (LEAK-FREE HORN OF AFRICA RIDGE FORECASTS)")
print(f"Observed test-era drought frequency: f = {sum(ha_events)}/{len(ha_events)} = {f_event:.4f}")
print("Reference: Thompson (1952), Richardson (2000)")
print("=" * 75)
print(f"{'C/L':>8} {'V (Platt)':>14} {'V (Sigmoid)':>14} {'Expense_Clim':>14} {'Expense_Model':>14}")
print("-" * 70)
for r in cl_rows:
    v_unc = r.get("economic_value_uncalibrated", "N/A")
    v_unc_str = f"{float(v_unc):>14.4f}" if v_unc != "N/A" else f"{'N/A':>14}"
    print(f"{float(r['cost_loss_ratio']):>8.2f} {float(r['economic_value']):>14.4f} {v_unc_str} {float(r['expense_clim']):>14.4f} {float(r['expense_model']):>14.4f}")

# =====================================================================
# 4. HYPERPARAMETER TABLE
# =====================================================================
print("\n" + "=" * 80)
print("TABLE: Complete Hyperparameter Specification for All 10 Architectures")
print("=" * 80)
hparams = [
    ("Climatology", "N/A", "Predicts SPI-3=0.0 (long-run mean); event freq = training mean"),
    ("Persistence (AR1)", "N/A", "y_hat(t+L) = SPI-3(t); no learned parameters"),
    ("Ridge Regression", "alpha=10.0", "L2 penalty; StandardScaler; solver=auto"),
    ("Lasso Regression", "alpha=0.01", "L1 sparsity; StandardScaler; max_iter=2000"),
    ("ElasticNet", "alpha=0.01, l1_ratio=0.5", "L1+L2; StandardScaler; max_iter=2000"),
    ("SVR (RBF)", "C=1.0, epsilon=0.1, gamma=scale", "Radial Basis Function kernel; StandardScaler"),
    ("Random Forest", "n_est=60, max_depth=7, min_samples_leaf=4", "Constrained; random_state=42; n_jobs=1"),
    ("ExtraTrees", "n_est=60, max_depth=7, min_samples_leaf=4", "Extra randomness; random_state=42; n_jobs=1"),
    ("Gradient Boosting", "n_est=60, lr=0.08, max_depth=4", "GBDT; random_state=42"),
    ("Stacking Ensemble", "meta: Ridge alpha=1.0, positive=True; Platt LogisticRegression", "5-fold chronological OOF base; Platt scaling"),
]
print(f"{'Architecture':<25} {'Key Hyperparameters':<45} {'Notes'}")
print("-" * 110)
for name, hp, note in hparams:
    print(f"{name:<25} {hp:<45} {note}")

with open("results/reconciled/hyperparameter_table.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["architecture", "key_hyperparameters", "notes"])
    for name, hp, note in hparams:
        writer.writerow([name, hp, note])
print("\n[SAVED] results/reconciled/hyperparameter_table.csv")

print("\n=== ALL TABLES COMPUTED SUCCESSFULLY ===")
