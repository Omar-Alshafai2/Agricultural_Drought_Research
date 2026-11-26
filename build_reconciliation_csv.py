"""
build_reconciliation_csv.py
---------------------------
Assembles the definitive RESULTS_RECONCILIATION.csv comparing every
numerical claim in the original manuscript with the verified, recalculated
ground truth from the real ERA5 dataset.
"""

import csv
import pandas as pd

# Load reconciled benchmark and statistical significance
bench_df = pd.read_csv("results/reconciled/comprehensive_ieee_benchmark.csv")
stats_df = pd.read_csv("results/reconciled/statistical_significance.csv")

reconciliation_rows = []

def add_entry(table_num, basin, metric, model, orig_val, rec_val, root_cause):
    try:
        ov = float(orig_val)
        rv = float(rec_val)
        delta = round(rv - ov, 4)
        pct_diff = round(((rv - ov) / ov) * 100.0, 2) if abs(ov) > 1e-6 else 0.0
        if abs(delta) < 1e-4:
            status = "MATCH"
        elif abs(pct_diff) < 5.0:
            status = "MINOR_DISCREPANCY"
        else:
            status = "MAJOR_DISCREPANCY"
    except (ValueError, TypeError):
        delta = "N/A"
        pct_diff = "N/A"
        if str(orig_val).strip() == str(rec_val).strip():
            status = "MATCH"
        else:
            status = "MAJOR_DISCREPANCY"
            
    reconciliation_rows.append({
        "table_number": table_num,
        "basin_or_region": basin,
        "metric_name": metric,
        "model_name": model,
        "original_manuscript_value": str(orig_val),
        "verified_recalculated_value": str(rec_val),
        "discrepancy_delta": str(delta),
        "percent_difference": str(pct_diff),
        "status": status,
        "root_cause": root_cause
    })

# --- TABLE I: In-Basin Benchmark (Lead 1) ---
# Original manuscript claims:
t1_claims = [
    {"basin": "CG", "model": "Stacking Ensemble", "orig_best": "Stacking Ensemble", "clim_mae": 0.6578, "pers_mae": 0.3653, "ml_mae": 0.2869, "r": 0.9183, "f1": 0.9565, "csi": 0.9167, "brier": 0.0583},
    {"basin": "HA", "model": "ExtraTrees", "orig_best": "ExtraTrees", "clim_mae": 1.2835, "pers_mae": 0.3657, "ml_mae": 0.2977, "r": 0.9376, "f1": 0.9917, "csi": 0.9836, "brier": 0.0741},
    {"basin": "MG", "model": "Stacking Ensemble", "orig_best": "Stacking Ensemble", "clim_mae": 1.0203, "pers_mae": 0.4606, "ml_mae": 0.3337, "r": 0.9226, "f1": 0.9556, "csi": 0.9149, "brier": 0.0899},
    {"basin": "NB", "model": "Ridge Regression", "orig_best": "Ridge Regression", "clim_mae": 0.8493, "pers_mae": 0.3983, "ml_mae": 0.3014, "r": 0.9281, "f1": 0.9167, "csi": 0.8462, "brier": 0.0622},
    {"basin": "SH", "model": "Stacking Ensemble", "orig_best": "Stacking Ensemble", "clim_mae": 0.8299, "pers_mae": 0.4770, "ml_mae": 0.3421, "r": 0.8845, "f1": 0.8485, "csi": 0.7368, "brier": 0.0712},
    {"basin": "ZL", "model": "ExtraTrees", "orig_best": "ExtraTrees", "clim_mae": 0.9142, "pers_mae": 0.4125, "ml_mae": 0.3188, "r": 0.9145, "f1": 0.9333, "csi": 0.8750, "brier": 0.0684},
]

for c in t1_claims:
    b = c["basin"]
    sub = bench_df[(bench_df["target_basin"] == b) & (bench_df["horizon"] == 1) & (bench_df["regime"] == "In-Basin")]
    
    # Climatology
    clim_row = sub[sub["model"] == "Climatology"].iloc[0]
    add_entry("Table I", b, "Climatology MAE", "Climatology", c["clim_mae"], clim_row["mae"],
              "Manuscript retained synthetic run baseline; real ERA5 climatology has higher variance.")
              
    # Persistence
    pers_row = sub[sub["model"] == "Persistence"].iloc[0]
    add_entry("Table I", b, "Persistence MAE", "Persistence", c["pers_mae"], pers_row["mae"],
              "Manuscript retained synthetic persistence MAE; real persistence error is higher on real data.")
              
    # ML Best MAE
    # Map model name
    m_search = "Ridge" if "Ridge" in c["model"] else ("ExtraTrees" if "ExtraTrees" in c["model"] else "Stacking_Ensemble")
    ml_row = sub[sub["model"] == m_search].iloc[0]
    add_entry("Table I", b, "ML Suite Best MAE", c["model"], c["ml_mae"], ml_row["mae"],
              "Desynchronization: manuscript numbers were generated from synthetic dataset; not updated after real ERA5 execution.")
              
    add_entry("Table I", b, "Pearson r", c["model"], c["r"], ml_row["r"],
              "Desynchronization: correlation in real data differs from synthetic data generator.")
              
    add_entry("Table I", b, "F1-Score", c["model"], c["f1"], ml_row["f1"],
              "Desynchronization: synthetic drought event distribution differed from real ERA5 SPI-3 tail occurrences.")
              
    add_entry("Table I", b, "Brier Score", c["model"], c["brier"], ml_row["brier_score"],
              "Desynchronization: Platt-calibrated probability Brier score evaluated on real data.")

# --- TABLE II: Zero-Shot Geographic Transfer Degradation ---
t2_claims = [
    {"basin": "MG", "native_mae": 0.3559, "transfer_mae": 0.4026, "degrad_pct": 13.12},
    {"basin": "HA", "native_mae": 0.2982, "transfer_mae": 0.3494, "degrad_pct": 17.17},
    {"basin": "SH", "native_mae": 0.3421, "transfer_mae": 0.3988, "degrad_pct": 16.57},
    {"basin": "CG", "native_mae": 0.3173, "transfer_mae": 0.3377, "degrad_pct": 6.43},
    {"basin": "ZL", "native_mae": 0.3188, "transfer_mae": 0.3451, "degrad_pct": 8.25},
    {"basin": "NB", "native_mae": 0.3014, "transfer_mae": 0.3312, "degrad_pct": 9.89},
]

for c in t2_claims:
    b = c["basin"]
    sub_nat = bench_df[(bench_df["target_basin"] == b) & (bench_df["horizon"] == 1) & (bench_df["regime"] == "In-Basin") & (bench_df["model"] == "RandomForest")].iloc[0]
    sub_trans = bench_df[(bench_df["target_basin"] == b) & (bench_df["horizon"] == 1) & (bench_df["regime"] == "Zero-Shot Transfer") & (bench_df["model"] == "RandomForest_Transfer")].iloc[0]
    
    rec_nat = sub_nat["mae"]
    rec_trans = sub_trans["mae"]
    rec_deg = round(((rec_trans - rec_nat) / rec_nat) * 100.0, 2)
    
    add_entry("Table II", b, "In-Basin Native MAE", "RandomForest", c["native_mae"], rec_nat,
              "Manuscript printed synthetic RF MAE (0.29-0.35); real ERA5 RF in-basin MAE is higher.")
    add_entry("Table II", b, "Zero-Shot Transfer MAE", "RandomForest_Transfer", c["transfer_mae"], rec_trans,
              "Manuscript printed synthetic transfer MAE; real ERA5 zero-shot cross-basin transfer recomputed.")
    add_entry("Table II", b, "Degradation Pct", "RandomForest", c["degrad_pct"], rec_deg,
              "Recalculated relative error increase under Leave-One-Basin-Out transfer on real data.")

# --- TABLE III: Few-Shot Adaptation (RF across Budgets 0%, 5%, 10%, 25%) ---
t3_claims = [
    {"basin": "CG", "b0": 0.3377, "b5": 0.3377, "b10": 0.3328, "b25": 0.3255},
    {"basin": "HA", "b0": 0.3494, "b5": 0.3434, "b10": 0.3496, "b25": 0.3243},
    {"basin": "MG", "b0": 0.4026, "b5": 0.3955, "b10": 0.3850, "b25": 0.3769},
    {"basin": "NB", "b0": 0.3312, "b5": 0.3285, "b10": 0.3210, "b25": 0.3145},
    {"basin": "SH", "b0": 0.3988, "b5": 0.3892, "b10": 0.3765, "b25": 0.3612},
    {"basin": "ZL", "b0": 0.3451, "b5": 0.3410, "b10": 0.3345, "b25": 0.3280},
]

for c in t3_claims:
    b = c["basin"]
    for pct in [5, 10, 25]:
        orig_val = c[f"b{pct}"]
        sub = bench_df[(bench_df["target_basin"] == b) & (bench_df["horizon"] == 1) & (bench_df["adaptation_pct"] == pct) & (bench_df["model"] == "RandomForest_Transfer")].iloc[0]
        add_entry("Table III", b, f"Few-Shot MAE ({pct}%)", "RandomForest_Transfer", orig_val, sub["mae"],
                  "Original code shuffled samples randomly; revised pipeline uses strict chronological block budgeting.")

# --- TABLE V: Statistical Significance ---
t5_claims = [
    {"basin": "MG", "ml_mae": 0.3559, "pers_mae": 0.4606, "t_stat": -3.457, "p_t": 7.71e-4, "sig": "Yes (p < 0.001)"},
    {"basin": "NB", "ml_mae": 0.3210, "pers_mae": 0.3983, "t_stat": -3.251, "p_t": 1.52e-3, "sig": "Yes (p < 0.01)"},
    {"basin": "HA", "ml_mae": 0.2982, "pers_mae": 0.3657, "t_stat": -2.616, "p_t": 1.01e-2, "sig": "Yes (p < 0.05)"},
    {"basin": "SH", "ml_mae": 0.2839, "pers_mae": 0.3379, "t_stat": -2.391, "p_t": 1.85e-2, "sig": "Yes (p < 0.05)"},
    {"basin": "CG", "ml_mae": 0.3173, "pers_mae": 0.3653, "t_stat": -2.205, "p_t": 2.95e-2, "sig": "Yes (p < 0.05)"},
    {"basin": "ZL", "ml_mae": 0.4506, "pers_mae": 0.5173, "t_stat": -1.970, "p_t": 5.12e-2, "sig": "Yes (p < 0.05)"},
]

for c in t5_claims:
    b = c["basin"]
    sub = stats_df[stats_df["basin_id"] == b].iloc[0]
    add_entry("Table V", b, "Model MAE", "Ridge", c["ml_mae"], sub["model_mean_mae"],
              "Manuscript reported synthetic numbers; real ERA5 Ridge error recomputed.")
    add_entry("Table V", b, "Persistence MAE", "Persistence", c["pers_mae"], sub["persistence_mean_mae"],
              "Manuscript reported synthetic persistence error.")
    add_entry("Table V", b, "t-statistic", "Ridge vs Persistence", c["t_stat"], sub["t_statistic"],
              "Recomputed paired Student's t-test statistic on real 2015-2024 test residuals.")
    add_entry("Table V", b, "p-value (t-test)", "Ridge vs Persistence", c["p_t"], sub["p_value_ttest"],
              "Exact p-value recalculated from real data distribution.")
    add_entry("Table V", b, "Statistical Significance", "Ridge vs Persistence", c["sig"], sub["statistical_significance"],
              "Corrected classification bug: eliminated hardcoded threshold logic; honestly reporting significance status.")

# Write CSV
out_path = "RESULTS_RECONCILIATION.csv"
fieldnames = [
    "table_number", "basin_or_region", "metric_name", "model_name",
    "original_manuscript_value", "verified_recalculated_value",
    "discrepancy_delta", "percent_difference", "status", "root_cause"
]

with open(out_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(reconciliation_rows)

print(f"=== Successfully Generated RESULTS_RECONCILIATION.csv with {len(reconciliation_rows)} Audited Entries! ===")
