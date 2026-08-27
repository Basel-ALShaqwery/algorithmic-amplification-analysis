from pathlib import Path
import json
import pandas as pd
import numpy as np

BASE = Path(__file__).resolve().parents[1]
required = [
    BASE/'data/raw_survey.csv', BASE/'data/cleaned_dataset.csv',
    BASE/'outputs/reports/final_quantitative_analysis_report.md',
    BASE/'outputs/tables/dataset_audit.csv', BASE/'outputs/tables/variable_dictionary.csv',
    BASE/'outputs/tables/data_cleaning_log.csv', BASE/'outputs/tables/numeric_descriptives.csv',
    BASE/'outputs/tables/reliability.csv', BASE/'outputs/tables/correlations_spearman.csv',
    BASE/'outputs/tables/group_comparisons.csv', BASE/'outputs/tables/regression_coefficients_hc3.csv',
    BASE/'outputs/tables/regression_metrics.csv', BASE/'outputs/tables/ml_model_comparison.csv',
    BASE/'outputs/tables/ml_permutation_importance.csv', BASE/'outputs/tables/figure_list.csv',
]
missing = [str(p) for p in required if not p.exists()]
if missing:
    raise AssertionError(f'Missing required outputs: {missing}')

raw = pd.read_csv(BASE/'data/raw_survey.csv', encoding='utf-8-sig')
clean = pd.read_csv(BASE/'data/cleaned_dataset.csv', encoding='utf-8-sig')
assert len(raw) == len(clean) == 135
assert raw.duplicated().sum() == 0
assert len(pd.read_csv(BASE/'outputs/tables/dataset_audit.csv')) == 30
assert len(pd.read_csv(BASE/'outputs/tables/variable_dictionary.csv')) >= 30
for p in (BASE/'outputs/tables').glob('*.csv'):
    df = pd.read_csv(p)
    numeric = df.select_dtypes(include=[np.number])
    # Empty numeric cells are allowed only where a statistic is structurally not applicable;
    # any present numeric value must be finite.
    if not np.isfinite(numeric.dropna().to_numpy(dtype=float)).all():
        raise AssertionError(f'Non-finite present numeric value in {p}')
required_stats = pd.read_csv(BASE/'outputs/tables/group_comparisons.csv')
assert required_stats[['n_total','test_statistic','p_value']].notna().all().all()
figures = list((BASE/'outputs/figures').glob('*.png'))
assert len(figures) == 5, figures
report = (BASE/'outputs/reports/final_quantitative_analysis_report.md').read_text(encoding='utf-8')
for phrase in ['135 participant rows', 'HC3', 'observational', 'not a clinical cutoff', 'References']:
    assert phrase in report, phrase
summary = json.loads((BASE/'outputs/metrics/run_summary.json').read_text())
assert summary['rows_removed'] == 0
assert summary['raw_shape'] == [135, 30]
print(json.dumps({'status':'PASS','required_files':len(required),'figures':len(figures),'raw_rows':len(raw),'clean_rows':len(clean),'report_chars':len(report)}, indent=2))
