"""Reproduce the headline results of the Roorkee green-space / urban-heat project.

Part 1 (needs data/test_predictions.csv)
    Held-out test accuracy, per-class precision/recall/F1, confusion matrix and a
    bootstrap 95% CI. Classes: 1 vegetation, 2 built-up, 3 bare/other, 4 water;
    water is merged into bare/other (3-class evaluation), as in the report.

Part 2 (needs data/roorkee_fractions_final_30m.tif and data/roorkee_landsat_v2_may2026.tif)
    Green fraction vs Landsat LST: Pearson r and slope per +10 percentage points.

Outputs are written to results/.
"""
import json
import os

import numpy as np
import pandas as pd

DATA = os.environ.get("DATA_DIR", "data")
OUT = os.environ.get("RESULTS_DIR", "results")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(0)
results = {}

# ---------------------------------------------------------------- part 1
pred_csv = os.path.join(DATA, "test_predictions.csv")
if os.path.exists(pred_csv):
    from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support
    t = pd.read_csv(pred_csv)
    if "skipped" in t.columns:
        t = t[~t["skipped"].astype(bool)]
    m = {1: 0, 2: 1, 3: 2, 4: 2}                      # water merged into bare/other
    y, p = t["label"].map(m).to_numpy(), t["pred"].map(m).to_numpy()
    names = ["vegetation", "built-up", "bare/other"]
    acc = accuracy_score(y, p)
    pr, rc, f1, sup = precision_recall_fscore_support(y, p, labels=[0, 1, 2], zero_division=0)
    boot = [accuracy_score(y[i], p[i]) for i in (rng.integers(0, len(y), len(y)) for _ in range(2000))]
    lo, hi = np.percentile(boot, [2.5, 97.5])
    cm = confusion_matrix(y, p, labels=[0, 1, 2])
    results["test"] = {
        "n": int(len(y)), "accuracy": round(float(acc), 4),
        "accuracy_ci95_point_bootstrap": [round(float(lo), 3), round(float(hi), 3)],
        "per_class": {n: {"support": int(sup[k]), "precision": round(float(pr[k]), 3),
                          "recall": round(float(rc[k]), 3), "f1": round(float(f1[k]), 3)} for k, n in enumerate(names)},
        "confusion_matrix_rows_reference_cols_predicted": cm.tolist(),
    }
    print(f"Held-out test (n={len(y)}): accuracy {acc*100:.1f}%  (95% CI {lo*100:.1f} to {hi*100:.1f}%)")
    for k, n in enumerate(names):
        print(f"  {n:11s} n={sup[k]:3d}  precision {pr[k]:.2f}  recall {rc[k]:.2f}  F1 {f1[k]:.2f}")
else:
    print("data/test_predictions.csv not found: skipping the accuracy part.")

# ---------------------------------------------------------------- part 2
fr_tif = os.path.join(DATA, "roorkee_fractions_final_30m.tif")
ls_tif = os.path.join(DATA, "roorkee_landsat_v2_may2026.tif")
if os.path.exists(fr_tif) and os.path.exists(ls_tif):
    import rasterio
    with rasterio.open(fr_tif) as s:
        green = s.read(1).astype("float64")           # band 1 = green fraction
    with rasterio.open(ls_tif) as s:
        lst = s.read(1).astype("float64")             # band 1 = LST (deg C)
    ok = np.isfinite(green) & np.isfinite(lst)
    g, l = green[ok], lst[ok]
    r = np.corrcoef(g, l)[0, 1]
    slope = np.polyfit(g, l, 1)[0] * 0.1              # per +10 percentage points
    results["heat"] = {"n_cells": int(ok.sum()), "pearson_r_green_vs_LST": round(float(r), 3),
                       "slope_degC_per_10pp_green": round(float(slope), 3)}
    print(f"Green fraction vs LST (n={ok.sum()} cells): r = {r:.3f}, slope = {slope:.2f} C per +10 pp")
else:
    print("Fraction / Landsat rasters not found: skipping the heat part.")

with open(os.path.join(OUT, "reproduced_metrics.json"), "w") as f:
    json.dump(results, f, indent=2)
print("Saved results/reproduced_metrics.json")
