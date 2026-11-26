"""
evaluate.py
-----------
Comprehensive evaluation suite for agricultural drought forecasting:
- Continuous metrics: MAE, RMSE, Pearson r
- Event detection metrics: Precision, Recall (POD), F1, Critical Success Index (CSI / Threat Score)
- Probabilistic calibration metrics: Brier Score, Expected Calibration Error (ECE)

Designed for scientific reproducibility and zero external dependencies (pure Python & standard math).
"""

import math

def compute_regression_metrics(y_true, y_pred):
    n = len(y_true)
    if n == 0:
        return {"mae": 0.0, "rmse": 0.0, "r": 0.0}
        
    mae = sum(abs(yt - yp) for yt, yp in zip(y_true, y_pred)) / n
    mse = sum((yt - yp) ** 2 for yt, yp in zip(y_true, y_pred)) / n
    rmse = math.sqrt(mse)
    
    mean_t = sum(y_true) / n
    mean_p = sum(y_pred) / n
    
    var_t = sum((yt - mean_t) ** 2 for yt in y_true)
    var_p = sum((yp - mean_p) ** 2 for yp in y_pred)
    cov = sum((yt - mean_t) * (yp - mean_p) for yt, yp in zip(y_true, y_pred))
    
    if var_t > 1e-9 and var_p > 1e-9:
        r = cov / (math.sqrt(var_t) * math.sqrt(var_p))
    else:
        r = 0.0
        
    return {
        "mae": round(mae, 4),
        "rmse": round(rmse, 4),
        "r": round(r, 4)
    }

def compute_event_metrics(y_true_binary, y_pred_binary):
    """
    Evaluates drought event warnings (SPI <= -1.0).
    y_true_binary, y_pred_binary in {0, 1}
    """
    tp = sum(1 for yt, yp in zip(y_true_binary, y_pred_binary) if yt == 1 and yp == 1)
    fp = sum(1 for yt, yp in zip(y_true_binary, y_pred_binary) if yt == 0 and yp == 1)
    fn = sum(1 for yt, yp in zip(y_true_binary, y_pred_binary) if yt == 1 and yp == 0)
    tn = sum(1 for yt, yp in zip(y_true_binary, y_pred_binary) if yt == 0 and yp == 0)
    
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2.0 * precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
    csi = tp / (tp + fp + fn) if (tp + fp + fn) > 0 else 0.0  # Critical Success Index (Threat Score)
    
    return {
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "csi": round(csi, 4)
    }

def compute_calibration_metrics(y_true_binary, probs, n_bins=10):
    """
    Computes Brier Score, Expected Calibration Error (ECE), and bin reliability stats.
    probs: predicted probability of drought in [0, 1].
    """
    n = len(y_true_binary)
    if n == 0:
        return {"brier_score": 0.0, "ece": 0.0, "bins": []}
        
    brier = sum((p - y) ** 2 for p, y in zip(probs, y_true_binary)) / n
    
    bins = []
    bin_size = 1.0 / n_bins
    total_ece = 0.0
    
    for b in range(n_bins):
        low = b * bin_size
        high = (b + 1) * bin_size
        
        # Include upper boundary in last bin
        if b == n_bins - 1:
            indices = [i for i in range(n) if low <= probs[i] <= high]
        else:
            indices = [i for i in range(n) if low <= probs[i] < high]
            
        count = len(indices)
        if count > 0:
            avg_prob = sum(probs[i] for i in indices) / count
            empirical_acc = sum(y_true_binary[i] for i in indices) / count
            total_ece += (count / n) * abs(empirical_acc - avg_prob)
            bins.append({
                "bin_low": round(low, 2),
                "bin_high": round(high, 2),
                "count": count,
                "avg_prob": round(avg_prob, 4),
                "empirical_acc": round(empirical_acc, 4)
            })
            
    return {
        "brier_score": round(brier, 4),
        "ece": round(total_ece, 4),
        "bins": bins
    }
