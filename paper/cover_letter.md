# Cover Letter - Earth Science Informatics (Springer Nature)

**Date:** November 2026  
**To:** The Editor-in-Chief and Editorial Board  
**Journal:** *Earth Science Informatics* (Springer Nature)  
**Subject:** Original Research Manuscript Submission

Dear Editor-in-Chief,

I am pleased to submit the original research manuscript entitled:

**"Reliable Seasonal Prediction of Agricultural Drought Precursors Under Geographic Shift: A Multi-Location Benchmark Across Six African Basins"**

for consideration for publication as an Original Research Article in *Earth Science Informatics*.

### Scope and Informatics Contributions
While machine learning (ML) models routinely report high correlation in regional drought forecasting, most benchmarks rely on same-domain temporal cross-validation and continuous error metrics, obscuring how pipelines behave under spatial deployment shifts or calibrated warning triggers. Fitting directly within the computational Earth-science focus of *Earth Science Informatics*, this manuscript establishes an open, strictly leak-free, CPU-accessible software and benchmark framework (`<350` MB RAM, `<5` min runtime) across **44 years (1981–2024)** of Copernicus ECMWF ERA5 reanalysis (accessed via the Open-Meteo Historical Weather Archive API under CC BY 4.0) at **six representative agricultural coordinates** spanning contrasting African hydroclimates (Congo Transition, Horn of Africa, Maghreb Zone, Nile Basin, Sahelian Belt, and Zambezi–Limpopo).

Key verified contributions include:
1. **Explicit Single-Coordinate Design & Full Pipeline Reproducibility**: Evaluates 10 forecasting architectures across 16 causal predictors strictly observed at forecast origin $t_0$ over an aligned held-out test era (January 2015–June 2024, $N = 114$ months/location) with deterministic execution (`random_state=42`, `n_jobs=1`). Spatial scope is bounded transparently to six single-coordinate ERA5 grid locations without unverified basin-polygon generalizations.
2. **Quantified Zero-Shot Geographic Shift**: Under Leave-One-Basin-Out (LORO) transfer with a controlled Ridge baseline ($\alpha = 10.0$), zero-shot Lead-1 MAE degrades by $+0.72\%$ (Horn of Africa) to $+28.56\%$ (Nile Basin), and $+57.75\%$ in humid equatorial Congo.
3. **Complete Chronological Few-Shot Adaptation & Horizon Decay**: Pre-2015 local calibration at $25\%$ budget ($N = 99$ months) recovers $48.1\%$ of lost Ridge skill in Zambezi–Limpopo, $31.0\%$ in Maghreb, $20.9\%$ in Horn of Africa, and $10.4\%$ in Sahel, while Nile ($+0.4\%$) and Congo ($-7.4\%$) resist linear recalibration; skill decays from Lead 1 ($r = 0.56$–$0.85$) toward climatological noise by Lead 6 ($r \le 0.34$).
4. **Tail-Shrinkage Paradox, Calibration & Bartlett Hypothesis Tests**: Continuous ML models reduce Lead-1 MAE across five semi-arid/monsoonal sites yet yield lower hard-thresholded $F_1$ ($0.30$–$0.43$ in four dryland sites vs. persistence $0.44$–$0.60$). Under conservative one-sided Bartlett clamping and Bonferroni correction ($\alpha^* = 0.00833$), Ridge outperforms persistence significantly in Maghreb ($p_{\text{adj}} = 0.0016$) and Sahel ($p_{\text{adj}} = 0.0063$), nominally in Nile ($p_{\text{adj}} = 0.0235$), is non-significant in Zambezi ($p_{\text{adj}} = 0.112$) and Horn ($p_{\text{adj}} = 0.344$), while persistence leads in Congo ($p_{\text{adj}} = 0.0424$).
5. **Empirical Conformal Uncertainty & Leak-Free Economic Utility**: Split Conformal Prediction yields $93.0\%$ empirical test coverage ($106/114$ months; nominal $90\%$ target) in Horn of Africa, and strictly out-of-sample Platt-calibrated Ridge probabilities deliver positive Richardson–Thompson economic value across $C/L \in [0.05, 0.40]$ (peaking at $V = +0.5257$ near the $14.0\%$ drought base rate), whereas uncalibrated sigmoid probabilities drop negative ($V = -0.1094$ at $C/L = 0.20$).

### Springer Nature Declarations Summary
- **Preprint Disclosure**: An earlier unrevised working draft was posted on ESS Open Archive (DOI: `10.22541/essoar.15011075/v1`). The submitted manuscript supersedes that preliminary draft with reconciled calculations, leak-free pipelines, and verified ERA5 provenance. This work is not under simultaneous consideration at any other journal.
- **Data & Code Availability**: All MIT-licensed reproduction scripts and verified CSV benchmark tables are openly archived at `https://github.com/Omar-Alshafai2/Agricultural_Drought_Research`. ERA5 data are attributed to Copernicus C3S / ECMWF and Open-Meteo (`CC BY 4.0`).
- **Funding & Competing Interests**: No external funding was received; the author declares no competing interests.
- **Generative AI Disclosure**: In accordance with Springer Nature policy, Python auditing scripts and Google Antigravity / Gemini language models were used for code auditing, table formatting, and prose editing under sole human author verification and accountability (detailed in manuscript Declarations).

Thank you for considering this submission for publication in *Earth Science Informatics*.

Sincerely,

**Omar Abdelfattah Rashad Ismail Alshafai**  
Independent Researcher, Cairo, Egypt  
E-mail: omar0alshafai@gmail.com  
ORCID: `0009-0008-1905-7628`
