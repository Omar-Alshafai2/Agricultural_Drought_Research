"""
plots_advanced.py
-----------------
Generates advanced scientific figures:
- Figure 4: Explainable AI (XAI) Continental Feature Importance Ranking
- Figure 5: Compound Heat-Drought Comparison (SPI-3 vs. SPEI-3)
"""

import os
import csv
import matplotlib.pyplot as plt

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

def plot_feature_importance(csv_path="results/feature_importance.csv", out_dir="results/figures"):
    os.makedirs(out_dir, exist_ok=True)
    
    # Aggregate importance across all basins
    feat_agg = {}
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            feat = r["feature"]
            val = float(r["importance_mae_delta"])
            if feat not in feat_agg:
                feat_agg[feat] = []
            feat_agg[feat].append(val)
            
    avg_imp = {f: sum(v)/len(v) for f, v in feat_agg.items()}
    sorted_feats = sorted(avg_imp.items(), key=lambda x: x[1], reverse=True)[:10]
    
    names = [x[0] for x in sorted_feats]
    scores = [x[1] for x in sorted_feats]
    
    # Clean feature names for publication
    clean_labels = {
        "spi3_current": "Current Drought Index (SPI-3)",
        "spei3_current": "Current Moisture Index (SPEI-3)",
        "precip_lag1": "Precipitation Lag 1 (t-1)",
        "precip_lag12": "Annual Memory (t-12)",
        "precip": "Current Monthly Precipitation",
        "temp": "2m Air Temperature (ERA5)",
        "sin_month": "Seasonal Harmonic (sin)",
        "cos_month": "Seasonal Harmonic (cos)",
        "pet": "Potential Evapotranspiration",
        "deficit": "Moisture Deficit (P - PET)",
        "precip_lag2": "Precipitation Lag 2 (t-2)",
        "temp_lag1": "Temperature Lag 1 (t-1)"
    }
    display_names = [clean_labels.get(n, n) for n in names]
    
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    y_pos = range(len(names))
    
    colors = ["#2b5c8f" if s > 0.05 else "#41b6c4" for s in scores]
    bars = ax.barh(y_pos, scores, color=colors, edgecolor="#333333", linewidth=0.7)
    
    ax.set_yticks(list(y_pos))
    ax.set_yticklabels(display_names)
    ax.invert_yaxis()  # Top feature at the top
    ax.set_xlabel("Mean Permutation Importance (MAE Increase When Shuffled)")
    ax.set_title("Fig. 4: Explainable AI (XAI) Attribution of Continental Drought Predictors")
    ax.grid(axis="x", linestyle=":", alpha=0.6)
    
    for bar in bars:
        w = bar.get_width()
        ax.text(w + 0.003, bar.get_y() + bar.get_height()/2.0, f"+{w:.4f}", ha="left", va="center", fontsize=7.5)
        
    out_path = os.path.join(out_dir, "ieee_fig4_feature_importance.png")
    plt.savefig(out_path)
    plt.close()
    print(f"IEEE Fig 4 saved to {out_path}")

def plot_spei_vs_spi(csv_path="results/spei_vs_spi_comparison.csv", out_dir="results/figures"):
    os.makedirs(out_dir, exist_ok=True)
    
    basins = []
    spi_maes = []
    spei_maes = []
    
    basin_names = {
        "NB": "Nile Basin", "SH": "Sahelian Belt", "ZL": "Zambezi-Limpopo",
        "MG": "Maghreb Zone", "CG": "Congo Transition", "HA": "Horn of Africa"
    }
    
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            b = r["basin_id"]
            basins.append(basin_names.get(b, b))
            spi_maes.append(float(r["spi3_mae"]))
            spei_maes.append(float(r["spei3_mae"]))
            
    fig, ax = plt.subplots(figsize=(7.5, 4.0))
    x = range(len(basins))
    width = 0.35
    
    b1 = ax.bar([p - width/2 for p in x], spi_maes, width, label="Precipitation-Only Target (SPI-3)", color="#2b5c8f")
    b2 = ax.bar([p + width/2 for p in x], spei_maes, width, label="Compound Heat-Drought Target (SPEI-3)", color="#d95f02")
    
    ax.set_ylabel("Mean Absolute Error")
    ax.set_title("Fig. 5: Predictability of Meteorological (SPI) vs. Compound Heat-Drought (SPEI)")
    ax.set_xticks(list(x))
    ax.set_xticklabels(basins, rotation=25, ha="right")
    ax.legend(frameon=True, facecolor="#ffffff", edgecolor="#cccccc")
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    
    for bar in b1:
        yval = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2.0, yval + 0.01, f"{yval:.3f}", ha="center", va="bottom", fontsize=7.5)
    for bar in b2:
        yval = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2.0, yval + 0.01, f"{yval:.3f}", ha="center", va="bottom", fontsize=7.5)
        
    out_path = os.path.join(out_dir, "ieee_fig5_spei_vs_spi.png")
    plt.savefig(out_path)
    plt.close()
    print(f"IEEE Fig 5 saved to {out_path}")

if __name__ == "__main__":
    plot_feature_importance()
    plot_spei_vs_spi()
