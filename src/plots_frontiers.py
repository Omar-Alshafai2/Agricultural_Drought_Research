"""
plots_frontiers.py
------------------
Generates the final 3 publication figures (Figures 6, 7, and 8) for the IEEE Paper:
- Figure 6: 6x6 Continental Pairwise Cross-Basin Transfer Compatibility Heatmap
- Figure 7: Split Conformal Prediction 90% Confidence Interval Band (Time Series)
- Figure 8: Socioeconomic Cost-Loss Economic Value Curve
"""

import os
import csv
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 9,
    "axes.labelsize": 10,
    "axes.titlesize": 11,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8.5,
    "figure.titlesize": 12,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight"
})

def plot_pairwise_heatmap(csv_path="results/pairwise_transfer_matrix.csv", out_dir="results/figures"):
    os.makedirs(out_dir, exist_ok=True)
    
    basins = []
    matrix_data = []
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        basins = header[1:]
        for row in reader:
            matrix_data.append([float(x) for x in row[1:]])
            
    data_arr = np.array(matrix_data)
    
    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    cax = ax.matshow(data_arr, cmap="YlOrRd", alpha=0.85)
    fig.colorbar(cax, ax=ax, fraction=0.046, pad=0.04, label="Mean Absolute Error (SPI-3)")
    
    ax.set_xticks(range(len(basins)))
    ax.set_yticks(range(len(basins)))
    ax.set_xticklabels(basins)
    ax.set_yticklabels(basins)
    ax.tick_params(top=False, bottom=True, labeltop=False, labelbottom=True)
    
    ax.set_xlabel("Target Evaluation Basin (Held-Out Test Era 2015-2024)")
    ax.set_ylabel("Source Training Basin (1981-2014 Archive)")
    ax.set_title("Fig. 6: Continental 6x6 Pairwise Cross-Basin Transferability Matrix")
    
    for i in range(len(basins)):
        for j in range(len(basins)):
            val = data_arr[i, j]
            color = "white" if val > 0.45 else "black"
            fontweight = "bold" if i == j else "normal"
            ax.text(j, i, f"{val:.3f}", ha="center", va="center", color=color, fontsize=8, fontweight=fontweight)
            
    out_path = os.path.join(out_dir, "ieee_fig6_pairwise_heatmap.png")
    plt.savefig(out_path)
    plt.close()
    print(f"IEEE Fig 6 saved to {out_path}")

def plot_conformal_series(csv_path="results/conformal_predictions.csv", out_dir="results/figures"):
    os.makedirs(out_dir, exist_ok=True)
    
    dates = []
    y_true = []
    y_pred = []
    lower = []
    upper = []
    
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            dates.append(r["date"])
            y_true.append(float(r["y_true"]))
            y_pred.append(float(r["y_pred"]))
            lower.append(float(r["lower_bound_90"]))
            upper.append(float(r["upper_bound_90"]))
            
    # Sample last 48 months for a clean, publication-grade time series
    dates_sub = dates[-48:]
    y_true_sub = y_true[-48:]
    y_pred_sub = y_pred[-48:]
    lower_sub = lower[-48:]
    upper_sub = upper[-48:]
    
    x = range(len(dates_sub))
    fig, ax = plt.subplots(figsize=(8.0, 4.0))
    
    # 90% Confidence Band
    ax.fill_between(x, lower_sub, upper_sub, color="#9ecae1", alpha=0.5, label="Conformal 90% Prediction Band")
    ax.plot(x, y_true_sub, color="#000000", linewidth=1.8, label="Observed SPI-3 Target")
    ax.plot(x, y_pred_sub, color="#d95f02", linestyle="--", linewidth=1.5, label="Random Forest Forecast")
    
    # Drought threshold line
    ax.axhline(-1.0, color="#de2d26", linestyle=":", linewidth=1.2, label="WMO Drought Warning Threshold (SPI <= -1.0)")
    
    ax.set_ylabel("SPI-3 Index")
    ax.set_xlabel("Observation Month (2021-2024 Test Period)")
    ax.set_title("Fig. 7: Conformal Prediction Bounds (90% Guaranteed Coverage) in Horn of Africa")
    
    # Select every 6th tick label
    tick_indices = list(range(0, len(dates_sub), 6))
    ax.set_xticks(tick_indices)
    ax.set_xticklabels([dates_sub[i] for i in tick_indices])
    ax.legend(frameon=True, facecolor="#ffffff", edgecolor="#cccccc", loc="lower left", fontsize=8)
    ax.grid(True, linestyle=":", alpha=0.5)
    
    out_path = os.path.join(out_dir, "ieee_fig7_conformal_series.png")
    plt.savefig(out_path)
    plt.close()
    print(f"IEEE Fig 7 saved to {out_path}")

def plot_cost_loss_curve(csv_path="results/cost_loss_economic_value.csv", out_dir="results/figures"):
    os.makedirs(out_dir, exist_ok=True)
    
    cl_ratios = []
    econ_values = []
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            cl_ratios.append(float(r["cost_loss_ratio"]))
            econ_values.append(float(r["economic_value"]))
            
    fig, ax = plt.subplots(figsize=(7.0, 4.0))
    ax.plot(cl_ratios, econ_values, marker="o", color="#2ca02c", linewidth=2.0, label="AI Early Warning System")
    ax.axhline(0.0, color="#777777", linestyle="--", linewidth=1.0, label="Climatological Baseline (Zero Value)")
    
    ax.set_xlabel("Cost-Loss Ratio of Action (C / L)")
    ax.set_ylabel("Relative Economic Value V(C/L)")
    ax.set_title("Fig. 8: Socioeconomic Value of Early Warning across Action Thresholds")
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(-0.05, 1.05)
    ax.legend(frameon=True, facecolor="#ffffff", edgecolor="#cccccc")
    ax.grid(True, linestyle=":", alpha=0.6)
    
    out_path = os.path.join(out_dir, "ieee_fig8_cost_loss_curve.png")
    plt.savefig(out_path)
    plt.close()
    print(f"IEEE Fig 8 saved to {out_path}")

if __name__ == "__main__":
    plot_pairwise_heatmap()
    plot_conformal_series()
    plot_cost_loss_curve()
