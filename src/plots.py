"""
plots.py
--------
Generates publication-quality figures for the research manuscript:
- Figure 1: Geographic Transfer Degradation (In-Region vs. Zero-Shot Transfer)
- Figure 2: Local Data Adaptation Recovery Curve (0%, 5%, 10%, 25%, 100%)
- Figure 3: Chronological SPI-3 Forecasting Time Series on Test Era (2015-2024)

Configured with clean academic styling (300 DPI, sans-serif, high contrast).
"""

import os
import csv
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.size": 10,
    "axes.labelsize": 11,
    "axes.titlesize": 12,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
    "figure.titlesize": 13,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight"
})

def plot_figure_1(metrics_csv="results/metrics.csv", output_dir="results/figures"):
    """
    Figure 1: Comparative bar chart of In-Region vs. Zero-Shot Transfer MAE.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    in_region_mae = {}
    transfer_mae = {}
    
    with open(metrics_csv, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            reg = r["target_region"]
            model = r["model"]
            regime = r["regime"]
            if model == "Ridge Regression":
                if regime == "In-Region Model":
                    in_region_mae[reg] = float(r["mae"])
                elif regime == "Zero-Shot Transfer":
                    transfer_mae[reg] = float(r["mae"])
                    
    regions = sorted(list(in_region_mae.keys()))
    labels = {
        "EA": "East Africa (EA)",
        "NA": "North Africa (NA)",
        "SA": "Southern Africa (SA)",
        "SH": "Sahel (SH)"
    }
    
    x = range(len(regions))
    width = 0.35
    
    fig, ax = plt.subplots(figsize=(7, 4.2))
    
    vals_in = [in_region_mae[r] for r in regions]
    vals_tr = [transfer_mae[r] for r in regions]
    
    b1 = ax.bar([p - width/2 for p in x], vals_in, width, label="In-Region Native Model", color="#2b5c8f")
    b2 = ax.bar([p + width/2 for p in x], vals_tr, width, label="Zero-Shot Geographic Transfer", color="#d95f02")
    
    ax.set_ylabel("Mean Absolute Error (SPI-3)")
    ax.set_title("Figure 1: Drought Forecasting Performance Under Geographic Shift (Lead = 1 mo)")
    ax.set_xticks(list(x))
    ax.set_xticklabels([labels[r] for r in regions])
    ax.legend(frameon=True, facecolor="#ffffff", edgecolor="#cccccc")
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    ax.set_ylim(0.0, 0.6)
    
    for bar in b1:
        yval = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2.0, yval + 0.01, f"{yval:.3f}", ha="center", va="bottom", fontsize=8)
    for bar in b2:
        yval = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2.0, yval + 0.01, f"{yval:.3f}", ha="center", va="bottom", fontsize=8)
        
    out_path = os.path.join(output_dir, "fig1_geographic_transfer_degradation.png")
    plt.savefig(out_path)
    plt.close()
    print(f"Figure 1 saved to {out_path}")
    return out_path

def plot_figure_2(metrics_csv="results/metrics.csv", output_dir="results/figures"):
    """
    Figure 2: Adaptation learning curves across budget levels (0%, 5%, 10%, 25%, 100%).
    """
    os.makedirs(output_dir, exist_ok=True)
    
    data_by_region = {}
    with open(metrics_csv, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            if r["model"] == "Ridge Regression":
                reg = r["target_region"]
                if reg not in data_by_region:
                    data_by_region[reg] = {}
                pct = int(r["adaptation_pct"])
                data_by_region[reg][pct] = float(r["mae"])
                
    fig, ax = plt.subplots(figsize=(7, 4.2))
    
    colors = {"EA": "#1b9e77", "NA": "#7570b3", "SA": "#e7298a", "SH": "#e6ab02"}
    names = {
        "EA": "East Africa",
        "NA": "North Africa",
        "SA": "Southern Africa",
        "SH": "Sahelian Zone"
    }
    
    budgets = [0, 5, 10, 25, 100]
    for reg, curve in data_by_region.items():
        ys = [curve.get(b, None) for b in budgets]
        ax.plot(budgets, ys, marker="o", linewidth=2, label=names.get(reg, reg), color=colors.get(reg, "black"))
        
    ax.set_xlabel("Local Historical Adaptation Budget (%)")
    ax.set_ylabel("Mean Absolute Error (SPI-3)")
    ax.set_title("Figure 2: Performance Recovery vs. Local Historical Calibration Budget")
    ax.set_xticks(budgets)
    ax.set_xticklabels(["0% (Zero-Shot)", "5%", "10%", "25%", "100% (In-Region)"])
    ax.legend(frameon=True, facecolor="#ffffff", edgecolor="#cccccc")
    ax.grid(True, linestyle="--", alpha=0.5)
    
    out_path = os.path.join(output_dir, "fig2_few_shot_adaptation_curve.png")
    plt.savefig(out_path)
    plt.close()
    print(f"Figure 2 saved to {out_path}")
    return out_path

if __name__ == "__main__":
    plot_figure_1()
    plot_figure_2()
