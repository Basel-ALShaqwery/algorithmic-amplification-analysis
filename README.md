# Algorithmic Amplification Survey Analysis

This project contains a complete reproducible Python analysis of a survey about perceived algorithmic amplification, repeated exposure to psychologically distressing content, and self-reported mental-health indicators. The analysis was prepared for a high-school research project. The raw CSV used for the local analysis is preserved at `data/raw_survey.csv`; the supplied analysis specification is preserved at `data/analysis_instructions.txt`.

## Privacy before publishing

The raw and cleaned CSV files contain participant-level responses, including sensitive mental-health items. They are intentionally excluded by `.gitignore` and should **not** be uploaded to a public GitHub repository unless every participant has provided appropriate explicit permission and the target venue permits public release. For a public repository, keep `data/raw_survey_template.csv`, upload the code and aggregate outputs, and run the pipeline locally after placing the private file at `data/raw_survey.csv`. Check the aggregate tables and figures for accidental disclosure before publishing.

## Reproduce the analysis

From the project root, run:

```bash
python3 -m pip install -r requirements.txt
python3 analysis/run_analysis.py
python3 analysis/validate_outputs.py
```

The main pipeline uses a fixed random seed (`42`) for the machine-learning split, cross-validation, and permutation importance. It reads only the supplied CSV. It does not download external data or modify the raw input.

To run an individual stage:

```bash
python3 analysis/01_data_audit.py
python3 analysis/02_cleaning.py
python3 analysis/03_descriptive_analysis.py
python3 analysis/04_statistical_analysis.py
python3 analysis/05_machine_learning.py
python3 analysis/06_visualizations.py
```

For a complete run, use `python3 analysis/run_analysis.py`.

## Project structure

```text
analysis/
  01_data_audit.py
  02_cleaning.py
  03_descriptive_analysis.py
  04_statistical_analysis.py
  05_machine_learning.py
  06_visualizations.py
  run_analysis.py
  validate_outputs.py

data/
  raw_survey.csv
  analysis_instructions.txt
  cleaned_dataset.csv

outputs/
  tables/
  figures/
  metrics/
  reports/
```

`run_analysis.py` is the authoritative end-to-end script. The numbered scripts are genuinely stage-specific entry points: each runs the pipeline only through the relevant stage and writes the outputs available at that point. Use `run_analysis.py` when you want the complete report and all final outputs.

## Analytical decisions

Headers and cell whitespace are stripped, blank cells become missing values, and numeric response items are coerced to numeric. No participant rows are deleted. The unlabelled `Unnamed: 29` export artifact is excluded from analysis because it has one non-missing value and no survey-question label; it remains present in the untouched raw file.

The three algorithm-related items are summarized as an exploratory perceived algorithmic-exposure proxy. The six 0–3 mental-health items are summarized as a descriptive symptom-item mean, not a diagnosis or clinically validated scale. The five social-media impact/behavior items are summarized as a heterogeneous exploratory mean. Composite scores require at least two of three algorithmic items and at least four of six or five items for the relevant constructs.

Spearman correlations and non-parametric group comparisons are used because many variables are ordinal. The exploratory OLS model uses HC3 robust standard errors. The exploratory machine-learning target is a transparent data-defined threshold: a symptom-item mean of at least 2 on the supplied 0–3 response scale. This threshold is not a clinical cutoff. Preprocessing is fitted inside each pipeline to prevent leakage; model performance is reported on a fixed 30% stratified test split and five-fold stratified cross-validation.

## Outputs

The final report is `outputs/reports/final_quantitative_analysis_report.md`. CSV tables include the raw audit, variable dictionary, cleaning log, descriptive statistics, reliability estimates, correlations, group comparisons, regression results and diagnostics, ML model comparison, confusion matrices, and feature importance. Five high-resolution PNG figures are saved under `outputs/figures/`. A machine-readable run summary is saved under `outputs/metrics/run_summary.json`.

## Interpretation boundaries

The survey is observational and cross-sectional. Results should be reported as associations or predictions within this sample, not causal effects. Based on the researcher’s clarification, the respondents are Egyptian, including Egyptians residing abroad; the CSV records country of residence rather than nationality. The age categories include both under-15 and 25–30 respondents, and the dataset contains free-text education and residence responses. Platform-level algorithmic behavior was not audited, and the survey does not establish a validated psychological instrument or clinical vulnerability screen. These limitations are documented in the final report.
