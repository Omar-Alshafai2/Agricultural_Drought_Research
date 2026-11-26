# Cover Letter - IEEE Journal of Selected Topics in Applied Earth Observations and Remote Sensing (JSTARS)

**Date:** November 2026  
**To:** The Editor-in-Chief and Editorial Board  
**Journal:** *IEEE Journal of Selected Topics in Applied Earth Observations and Remote Sensing (JSTARS)*  
**Subject:** Original Research Manuscript Submission

Dear Editor-in-Chief,

I am pleased to submit the original research manuscript entitled:

**"Reliable Seasonal Prediction of Agricultural Drought Precursors Under Geographic Shift: A Multi-Location Benchmark Across Six African Basins"**

for consideration for publication in *IEEE Journal of Selected Topics in Applied Earth Observations and Remote Sensing (JSTARS)*.

### Scope and Scientific Contributions
While machine learning models routinely achieve high correlation in regional drought forecasting, most evaluations rely on same-domain temporal cross-validation and continuous error metrics, obscuring how models fail when deployed across unseen climates or triggered operationally for thresholded early warnings. This manuscript presents a strictly leak-free, CPU-accessible benchmarking framework across **44 years (1981–2024)** of Copernicus ECMWF ERA5 reanalysis data (accessed via the Open-Meteo Historical Weather Archive API under CC BY 4.0) at **six representative agricultural heartland coordinates** spanning contrasting African hydroclimatic regimes (Congo Transition, Horn of Africa, Maghreb Zone, Nile Basin, Sahelian Belt, and Zambezi–Limpopo).

Key verified contributions of the manuscript include:
1. **Honest Single-Coordinate Scope & Transparent Reproducibility**: All spatial claims are scoped explicitly to six representative ERA5 grid points across 10 forecasting architectures, 16 causal predictors verified at forecast origin $t_0$, and an aligned held-out test era (January 2015–June 2024, $N = 114$ months/location), running end-to-end on standard CPU hardware ($<350$ MB RAM, $<5$ min).
2. **Quantified Zero-Shot Geographic Shift**: Using a controlled Ridge ($\alpha = 10.0$) baseline under Leave-One-Basin-Out (LORO) transfer, zero-shot Lead-1 MAE increases by $+0.72\%$ (Horn of Africa) to $+28.56\%$ (Nile Basin), and $+57.75\%$ when transferring into the humid equatorial Congo location.
3. **Complete Regime-Dependent Few-Shot Recovery**: Chronological pre-2015 local calibration at $25\%$ budget ($N = 99$ months) recovers $48.1\%$ of lost Ridge skill in Zambezi–Limpopo, $31.0\%$ in Maghreb, $20.9\%$ in Horn of Africa, and $10.4\%$ in Sahel, while Nile ($+0.4\%$) and Congo ($-7.4\%$) resist small-budget linear recalibration—reported alongside the full recovery table and multi-lead error decay ($L \in \{1, 2, 3, 6\}$ months).
4. **Tail-Shrinkage Paradox, Calibration, and Autocorrelation-Adjusted Hypothesis Tests**: Continuous regression models reduce Lead-1 MAE relative to persistence in five semi-arid/monsoonal sites yet suffer lower hard-thresholded $F_1$ ($0.30$–$0.43$ in four dryland sites vs. persistence $0.44$–$0.60$). Under Bartlett autocorrelation-adjusted paired tests with Bonferroni correction ($\alpha^* = 0.00833$), Ridge outperforms persistence significantly in Maghreb ($p_{\text{adj}} = 0.0016$) and Sahel ($p_{\text{adj}} = 0.0063$), nominally in Nile ($p_{\text{adj}} = 0.0235$), is non-significant in Zambezi ($p_{\text{adj}} = 0.112$) and Horn ($p_{\text{adj}} = 0.344$), and is outperformed by persistence in Congo ($p_{\text{adj}} = 0.0424$).
5. **Empirical Conformal Coverage and Leak-Free Economic Utility**: Split Conformal Prediction achieves $93.0\%$ empirical coverage ($106/114$ months; nominal $90\%$ target) in Horn of Africa, and strictly out-of-sample Platt-calibrated Ridge probabilities deliver positive Richardson–Thompson relative economic value across $C/L \in [0.05, 0.40]$ (peaking at $V = 0.5257$ near the $14.0\%$ observed base rate), whereas uncalibrated sigmoid probabilities produce negative value ($V = -0.1094$ at $C/L = 0.20$).

### Prior Preprint & Ethics Declarations
- **Prior Preprint Disclosure**: An earlier unrevised working draft of this study was posted on ESS Open Archive (DOI: `10.22541/essoar.15011075/v1`). The present manuscript supersedes that preliminary draft with reconciled calculations, leak-free calibration pipelines, and verified ERA5 provenance. This manuscript is not under simultaneous consideration at any other journal.
- **Data & Software Availability**: Full MIT-licensed reproduction code and reconciled CSV tables are openly available at `https://github.com/Omar-Alshafai2/Agricultural_Drought_Research`. ERA5 reanalysis is attributed to Copernicus C3S / ECMWF and Open-Meteo (CC BY 4.0).
- **Conflict of Interest & Generative AI Disclosure**: The author declares no conflicts of interest. In accordance with IEEE Publication Services and Products Board (PSPB) policy, generative AI and computational auditing scripts were disclosed in Section X for code auditing, table formatting, and English editing, with all scientific design, computations, and conclusions verified by the author.

Thank you for considering this work for publication in *IEEE JSTARS*.

Sincerely,

**Omar Abdelfattah Rashad Ismail Alshafai**  
Independent Researcher, Cairo, Egypt  
E-mail: omar0alshafai@gmail.com  
ORCID: `0009-0008-1905-7628`
