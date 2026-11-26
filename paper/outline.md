# Manuscript Structure Outline (IEEE JSTARS Submission)

- **Section I — Introduction:** Operational drought forecasting, geographic evaluation bias, tail-shrinkage vs. continuous error, compute accessibility, and six core contributions.
- **Section II — Study Locations and Earth Observation Data:** Explicit single-coordinate scope notice; six representative African hydroclimates (NB, SH, ZL, MG, CG, HA); Copernicus ECMWF ERA5 extraction via Open-Meteo (1981–2024); simplified PET surrogate formula.
- **Section III — Mathematical Formulation and Anti-Leakage Protocol:** 1981–2010 frozen Gamma SPI-3 and Gaussian SMDA-3 (`spei3_current`); 16 strictly causal predictors in `FEATURE_COLS`; aligned sample count (`N=114` test months = `120 - 6`), LORO holdouts, and contiguous few-shot budgets (`19, 39, 99` months).
- **Section IV — Machine Learning Benchmark Suite:** Hyperparameter table for all 10 architectures (Table I in text / `tab:hyperparams`); distinction between hard thresholding ($\hat{y} \le -1.0$) and Platt probability calibration.
- **Section V — Experimental Results and Analysis:** In-basin benchmark & Tail-Shrinkage Paradox (`tab:in_basin`, Fig. 1); LORO Ridge transfer penalty (`tab:transfer_penalty`); complete 6-site few-shot recovery (`tab:fewshot`, Fig. 3); multi-lead decay (`tab:lead_decay`, Fig. 2).
- **Section VI — Explainable AI and SPI-3 vs. SMDA-3:** Permutation Feature Importance (Fig. 4) and forward SPI-3 vs. SMDA-3 predictability with `spei3_current` ablation (Fig. 5).
- **Section VII — Statistical Significance and Hypothesis Testing:** Conservative clamped Bartlett adjustment, Bonferroni ($\alpha^*=0.00833$), BH-FDR on $p_{\text{adj}}$, and lowest-MAE sensitivity checks (`tab:stats`).
- **Section VIII — Pairwise Transfer, Conformal Bounds, and Cost-Loss Value:** $6 \times 6$ Ridge heatmap (Fig. 6), Horn of Africa empirical 93.0% conformal intervals ($\hat{q}=1.459$, Fig. 7), and out-of-sample Platt Ridge Cost-Loss utility (`tab:costloss`, Fig. 8).
- **Section IX — Discussion, Study Limitations, and Reproducibility:** Regime-dependent behavior, 5 key limitations, CPU hardware specs, metric equations.
- **Section X — Declarations, Licensing, and Ethics:** Open-Meteo CC BY 4.0 & Copernicus C3S/ECMWF notice, MIT code license, IEEE PSPB Generative AI disclosure, conflict of interest, and ESS Open Archive v1 preprint disclosure.
