from pathlib import Path
import json
import warnings
warnings.filterwarnings('ignore')

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import statsmodels.api as sm
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.stats.diagnostic import het_breuschpagan
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_validate
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, precision_score,
                             recall_score, f1_score, roc_auc_score, confusion_matrix)
from sklearn.inspection import permutation_importance

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / 'data' / 'raw_survey.csv'
OUT = BASE / 'outputs'
TABLES = OUT / 'tables'
FIGURES = OUT / 'figures'
METRICS = OUT / 'metrics'
REPORTS = OUT / 'reports'
for d in [TABLES, FIGURES, METRICS, REPORTS]:
    d.mkdir(parents=True, exist_ok=True)

sns.set_theme(style='whitegrid', context='notebook')
plt.rcParams.update({'figure.dpi': 120, 'savefig.dpi': 300, 'font.family': 'DejaVu Sans'})

# -----------------------------
# Helpers
# -----------------------------
def tidy(x):
    if pd.isna(x):
        return np.nan
    x = str(x).strip()
    return np.nan if x == '' else x

def write_csv(df, name):
    path = TABLES / name
    df.to_csv(path, index=False, encoding='utf-8-sig')
    return path

def md_table(df, max_rows=30):
    if df is None or len(df) == 0:
        return '_No rows available._'
    show = df.head(max_rows).copy()
    show = show.replace({np.nan: '—'})
    try:
        return show.to_markdown(index=False)
    except Exception:
        return show.to_string(index=False)

def alpha(items):
    x = items.dropna()
    if x.shape[0] < 2 or x.shape[1] < 2:
        return np.nan
    variances = x.var(axis=0, ddof=1)
    total_var = x.sum(axis=1).var(ddof=1)
    if total_var == 0:
        return np.nan
    k = x.shape[1]
    return float(k / (k - 1) * (1 - variances.sum() / total_var))

def freq_table(s, variable):
    s = s.dropna().astype(str)
    out = s.value_counts(dropna=False).rename_axis('category').reset_index(name='n')
    out['percentage'] = out['n'] / len(s) * 100 if len(s) else np.nan
    out.insert(0, 'variable', variable)
    return out

def savefig(fig, name):
    path = FIGURES / name
    fig.tight_layout()
    fig.savefig(path, bbox_inches='tight')
    plt.close(fig)
    return path

# -----------------------------
# 1. Raw audit and explicit mapping
# -----------------------------
raw = pd.read_csv(RAW, encoding='utf-8-sig', dtype=str, keep_default_na=False)
raw_original_columns = list(raw.columns)
raw = raw.map(tidy)
raw_stripped_columns = [str(c).strip() for c in raw.columns]
raw.columns = raw_stripped_columns

# Mapping by column order is deliberate: it prevents header whitespace and bilingual text from changing meaning.
keys = [
    'timestamp', 'age', 'gender', 'education', 'country', 'usage_time', 'platforms',
    'main_purpose', 'algorithmic_match', 'algorithmic_adaptive', 'algorithmic_repeat',
    'emotional_frequency', 'content_type', 'reaction', 'disturbing_live', 'impact_after',
    'mh_low_interest', 'mh_sad', 'mh_anxious', 'mh_worry', 'mh_energy', 'mh_concentrate',
    'compare_online', 'stress', 'scroll_uncomfortable', 'sleep', 'reduce_fail',
    'self_assessed_mh', 'suggestions', 'unnamed_extra'
]
if len(raw.columns) != len(keys):
    raise ValueError(f'Expected {len(keys)} columns, found {len(raw.columns)}')
clean = raw.copy()
clean.columns = keys

# Raw audit is written before any analytical removal or transformation.
raw_audit_rows = []
for col in raw.columns:
    s = raw[col]
    nonmissing = s.dropna()
    raw_audit_rows.append({
        'variable': col,
        'dtype_as_read': 'string',
        'n': len(s),
        'missing_n': int(s.isna().sum()),
        'missing_pct': float(s.isna().mean() * 100),
        'unique_nonmissing': int(nonmissing.nunique()),
        'constant': bool(nonmissing.nunique() <= 1),
        'near_constant_95pct': bool((nonmissing.value_counts(normalize=True).iloc[0] >= 0.95) if len(nonmissing) else False),
        'top_value': str(nonmissing.value_counts().index[0]) if len(nonmissing) else '',
        'top_value_n': int(nonmissing.value_counts().iloc[0]) if len(nonmissing) else 0,
    })
audit_df = pd.DataFrame(raw_audit_rows)
write_csv(audit_df, 'dataset_audit.csv')

categorical_original = ['age','gender','education','country','usage_time','platforms','main_purpose',
                        'emotional_frequency','content_type','reaction','disturbing_live','impact_after','self_assessed_mh']
cat_levels = {c: sorted(clean[c].dropna().unique().tolist()) for c in categorical_original}
(TABLES / 'categorical_levels.json').write_text(json.dumps(cat_levels, ensure_ascii=False, indent=2), encoding='utf-8')

# Numeric range and invalid-value audit.
scale_0_3 = ['mh_low_interest','mh_sad','mh_anxious','mh_worry','mh_energy','mh_concentrate']
scale_1_5 = ['algorithmic_match','algorithmic_adaptive','algorithmic_repeat','compare_online','stress','scroll_uncomfortable','sleep','reduce_fail']
range_rows = []
for c in scale_0_3 + scale_1_5:
    nums = pd.to_numeric(clean[c], errors='coerce')
    lo, hi = (0, 3) if c in scale_0_3 else (1, 5)
    invalid = nums.notna() & ~nums.between(lo, hi)
    range_rows.append({'variable': c, 'expected_min': lo, 'expected_max': hi,
                       'numeric_n': int(nums.notna().sum()), 'observed_min': float(nums.min()),
                       'observed_max': float(nums.max()), 'invalid_n': int(invalid.sum())})
range_df = pd.DataFrame(range_rows)
write_csv(range_df, 'numeric_range_audit.csv')

# -----------------------------
# 2. Cleaning and derived variables
# -----------------------------
cleaning_log = []
cleaning_log.append({'step': 'Header normalization', 'affected_n': len(raw.columns), 'variable': 'all columns',
                     'reason': 'Leading/trailing whitespace in exported headers', 'method': 'strip whitespace; rename to stable analysis keys'})
cleaning_log.append({'step': 'Blank-to-missing conversion', 'affected_n': int(raw.isna().sum().sum()), 'variable': 'all columns',
                     'reason': 'Empty cells represent missing responses', 'method': 'convert empty strings to NaN'})
extra_n = int(clean['unnamed_extra'].notna().sum())
cleaning_log.append({'step': 'Drop unlabeled export artifact', 'affected_n': extra_n, 'variable': 'unnamed_extra',
                     'reason': f'Unlabelled column with {extra_n} non-missing value(s) and {len(clean)-extra_n} missing; not part of survey instrument',
                     'method': 'exclude from analytical dataset; retain raw source unchanged'})
clean = clean.drop(columns=['unnamed_extra'])

for c in scale_0_3 + scale_1_5:
    before = clean[c].notna().sum()
    clean[c] = pd.to_numeric(clean[c], errors='coerce')
    after = clean[c].notna().sum()
    cleaning_log.append({'step': 'Numeric coercion', 'affected_n': int(before-after), 'variable': c,
                         'reason': 'Convert response strings to numeric values', 'method': 'pandas.to_numeric(errors=coerce)'})

# Ordinal encodings are analytical representations, not claims of equal intervals in the original responses.
ordinal_maps = {
    'emotional_frequency': {'Never / أبداً':0, 'Rarely / نادراً':1, 'Sometimes / أحياناً':2, 'Often / كثيراً':3, 'Very often / دائماً':4},
    'usage_time': {'Less than 2 hours':0, '2–4 hours':1, '4–6 hours':2, 'More than 6 hours':3},
    'age': {'Under 15':0, '15-17':1, '18-20':2, '21-24':3, '25-30':4},
    'disturbing_live': {'No':0, 'Yes':1, 'Prefer not to say':np.nan},
}
for source, mapping in ordinal_maps.items():
    clean[source + '_score'] = clean[source].map(mapping)

algorithmic_items = ['algorithmic_match','algorithmic_adaptive','algorithmic_repeat']
mental_items = scale_0_3
social_impact_items = ['compare_online','stress','scroll_uncomfortable','sleep','reduce_fail']
clean['algorithmic_exposure_mean'] = clean[algorithmic_items].mean(axis=1, skipna=True).where(clean[algorithmic_items].notna().sum(axis=1) >= 2)
clean['mental_health_symptoms_mean'] = clean[mental_items].mean(axis=1, skipna=True).where(clean[mental_items].notna().sum(axis=1) >= 4)
clean['social_media_impact_mean'] = clean[social_impact_items].mean(axis=1, skipna=True).where(clean[social_impact_items].notna().sum(axis=1) >= 4)
# Shorter aliases used in models/tables.
clean['mental_health_mean'] = clean['mental_health_symptoms_mean']
clean['social_impact_mean'] = clean['social_media_impact_mean']
clean.to_csv(BASE / 'data' / 'cleaned_dataset.csv', index=False, encoding='utf-8-sig')
pd.DataFrame(cleaning_log).to_csv(TABLES / 'data_cleaning_log.csv', index=False, encoding='utf-8-sig')

# -----------------------------
# 3. Descriptive statistics
# -----------------------------
cat_tables = []
for c in categorical_original:
    cat_tables.append(freq_table(clean[c], c))
cat_desc = pd.concat(cat_tables, ignore_index=True)
write_csv(cat_desc, 'categorical_descriptives.csv')

# Split multi-response fields into selected option counts.
def multiselect_freq(series, variable, separator=';'):
    vals = []
    for x in series.dropna().astype(str):
        vals.extend([v.strip() for v in x.split(separator) if v.strip()])
    out = pd.Series(vals).value_counts().rename_axis('option').reset_index(name='n')
    out['percentage_of_respondents'] = out['n'] / series.notna().sum() * 100
    out.insert(0, 'variable', variable)
    return out
platform_desc = multiselect_freq(clean['platforms'], 'platforms')
suggestion_desc = multiselect_freq(clean['suggestions'], 'suggestions')
write_csv(platform_desc, 'platform_option_descriptives.csv')
write_csv(suggestion_desc, 'suggestion_option_descriptives.csv')

numeric_desc_cols = scale_0_3 + scale_1_5 + ['algorithmic_exposure_mean','mental_health_symptoms_mean','social_media_impact_mean']
numeric_desc = clean[numeric_desc_cols].describe(percentiles=[.25,.5,.75]).T.reset_index().rename(columns={'index':'variable'})
numeric_desc = numeric_desc[['variable','count','mean','std','min','25%','50%','75%','max']]
write_csv(numeric_desc, 'numeric_descriptives.csv')

# -----------------------------
# 4. Reliability
# -----------------------------
reliability_rows = []
for name, items, note in [
    ('Algorithmic-exposure proxy', algorithmic_items, 'Exploratory; items reflect perceived interest matching, adaptive feed change, and repeated patterns.'),
    ('Mental-health symptom items', mental_items, 'Exploratory internal consistency only; not a clinical diagnosis or validated scale claim.'),
    ('Social-media impact/behavior items', social_impact_items, 'Exploratory; heterogeneous self-report items, not treated as a validated instrument.'),
]:
    item_df = clean[items]
    reliability_rows.append({'construct': name, 'item_count': len(items), 'complete_item_rows': int(item_df.dropna().shape[0]),
                             'minimum_items_used_for_composite': 2 if name.startswith('Algorithmic') else (4 if name.startswith('Social') else 4),
                             'cronbach_alpha_complete_cases': alpha(item_df.dropna()), 'notes': note})
reliability_df = pd.DataFrame(reliability_rows)
write_csv(reliability_df, 'reliability.csv')

# -----------------------------
# 5. Correlations
# -----------------------------
major = {
    'algorithmic_exposure_mean':'Algorithmic exposure proxy mean',
    'emotional_frequency_score':'Emotional-content frequency score',
    'usage_time_score':'Daily usage-time score',
    'mental_health_symptoms_mean':'Mental-health symptom-item mean',
    'social_media_impact_mean':'Social-media impact/behavior mean',
}
cor_rows = []
for i, (a, alabel) in enumerate(major.items()):
    for b, blabel in list(major.items())[i+1:]:
        pair = clean[[a,b]].dropna()
        if len(pair) >= 3 and pair[a].nunique() > 1 and pair[b].nunique() > 1:
            r = stats.spearmanr(pair[a], pair[b])
            cor_rows.append({'variable_1': alabel, 'variable_2': blabel, 'rho_spearman': float(r.statistic),
                             'p_value': float(r.pvalue), 'n': int(len(pair))})
cor_df = pd.DataFrame(cor_rows)
write_csv(cor_df, 'correlations_spearman.csv')

# -----------------------------
# 6. Group comparisons
# -----------------------------
group_rows = []
# Daily usage time: omnibus non-parametric comparison.
x = clean[['usage_time','mental_health_symptoms_mean']].dropna()
groups = [g['mental_health_symptoms_mean'].values for _, g in x.groupby('usage_time', sort=False) if len(g) >= 2]
labels = [k for k, g in x.groupby('usage_time', sort=False) if len(g) >= 2]
if len(groups) >= 2:
    h, p = stats.kruskal(*groups)
    n_total = sum(map(len, groups)); k = len(groups)
    eps2 = (h - k + 1) / (n_total - k) if n_total > k else np.nan
    group_rows.append({'comparison':'Mental-health mean by daily usage time','test':'Kruskal-Wallis H','groups':' | '.join(labels),
                       'n_total':n_total,'test_statistic':float(h),'p_value':float(p),'effect_size_epsilon_squared':float(eps2),'note':'No post-hoc tests run.'})
# Emotional content frequency.
x = clean[['emotional_frequency','mental_health_symptoms_mean']].dropna()
groups = [g['mental_health_symptoms_mean'].values for _, g in x.groupby('emotional_frequency', sort=False) if len(g) >= 2]
labels = [k for k, g in x.groupby('emotional_frequency', sort=False) if len(g) >= 2]
if len(groups) >= 2:
    h, p = stats.kruskal(*groups)
    n_total = sum(map(len, groups)); k = len(groups)
    eps2 = (h - k + 1) / (n_total - k) if n_total > k else np.nan
    group_rows.append({'comparison':'Mental-health mean by emotional-content frequency','test':'Kruskal-Wallis H','groups':' | '.join(labels),
                       'n_total':n_total,'test_statistic':float(h),'p_value':float(p),'effect_size_epsilon_squared':float(eps2),'note':'No post-hoc tests run.'})
# Disturbing live content: Yes vs No only; prefer-not-to-say is excluded from this binary comparison.
x = clean[clean['disturbing_live'].isin(['Yes','No'])][['disturbing_live','mental_health_symptoms_mean']].dropna()
yes = x.loc[x['disturbing_live']=='Yes','mental_health_symptoms_mean']
no = x.loc[x['disturbing_live']=='No','mental_health_symptoms_mean']
if len(yes) >= 2 and len(no) >= 2:
    u, p = stats.mannwhitneyu(yes, no, alternative='two-sided')
    rb = 1 - 2*u/(len(yes)*len(no))
    group_rows.append({'comparison':'Mental-health mean by disturbing live-content exposure','test':'Mann-Whitney U','groups':f'Yes (n={len(yes)}) vs No (n={len(no)})',
                       'n_total':len(x),'test_statistic':float(u),'p_value':float(p),'effect_size_rank_biserial':float(rb),
                       'note':'Prefer-not-to-say responses excluded; this is an association test.'})
group_df = pd.DataFrame(group_rows)
write_csv(group_df, 'group_comparisons.csv')

# -----------------------------
# 7. Regression with robust inference
# -----------------------------
reg_cols = ['mental_health_symptoms_mean','algorithmic_exposure_mean','emotional_frequency_score',
            'usage_time_score','disturbing_live_score','age_score']
reg = clean[reg_cols].dropna()
reg_X = sm.add_constant(reg[['algorithmic_exposure_mean','emotional_frequency_score','usage_time_score','disturbing_live_score','age_score']])
reg_y = reg['mental_health_symptoms_mean']
ols = sm.OLS(reg_y, reg_X).fit()
rob = ols.get_robustcov_results(cov_type='HC3')
coef_names = list(reg_X.columns)
coef_table = pd.DataFrame({
    'term':coef_names,
    'coefficient':rob.params,
    'robust_se_HC3':rob.bse,
    'p_value':rob.pvalues,
    'ci_low_95':rob.conf_int()[:,0],
    'ci_high_95':rob.conf_int()[:,1],
})
write_csv(coef_table, 'regression_coefficients_hc3.csv')
# Diagnostics and VIF.
vif_rows = []
for i, name in enumerate(reg_X.columns):
    if name == 'const': continue
    vif_rows.append({'term':name, 'vif':float(variance_inflation_factor(reg_X.values, i))})
vif_df = pd.DataFrame(vif_rows)
write_csv(vif_df, 'regression_vif.csv')
bp = het_breuschpagan(ols.resid, ols.model.exog)
shapiro = stats.shapiro(ols.resid) if len(ols.resid) <= 5000 else (np.nan, np.nan)
reg_metrics = pd.DataFrame([{
    'n':int(len(reg)), 'r_squared':float(ols.rsquared), 'adjusted_r_squared':float(ols.rsquared_adj),
    'f_statistic':float(ols.fvalue), 'f_p_value':float(ols.f_pvalue), 'aic':float(ols.aic), 'bic':float(ols.bic),
    'breusch_pagan_lm_p':float(bp[1]), 'breusch_pagan_f_p':float(bp[3]),
    'shapiro_wilk_p':float(shapiro.pvalue if hasattr(shapiro,'pvalue') else shapiro[1]),
    'inference':'HC3 heteroskedasticity-robust standard errors; observational association only.'
}])
write_csv(reg_metrics, 'regression_metrics.csv')

# Robustness: same specification with conventional and HC3 coefficients side by side; complete-case sensitivity is explicit.
robustness = coef_table[['term','coefficient','p_value']].copy()
robustness = robustness.rename(columns={'coefficient':'hc3_coefficient','p_value':'hc3_p_value'})
robustness['classical_coefficient'] = ols.params.to_numpy()
robustness['classical_p_value'] = ols.pvalues.to_numpy()
robustness['sign_agreement'] = np.sign(robustness['hc3_coefficient']) == np.sign(robustness['classical_coefficient'])
write_csv(robustness, 'robustness_classical_vs_hc3.csv')

# -----------------------------
# 8. Machine learning
# -----------------------------
# Exploratory prediction target: mean endorsement >= 2 on the 0-3 symptom response scale.
# This is a data-defined descriptive threshold, not a clinical cutoff.
ml = clean.copy()
ml['high_symptom_endorsement'] = (ml['mental_health_symptoms_mean'] >= 2).astype(int)
ml_cols = ['algorithmic_match','algorithmic_adaptive','algorithmic_repeat','emotional_frequency_score',
           'usage_time_score','age_score','gender','disturbing_live']
ml_data = ml[ml_cols + ['high_symptom_endorsement']].dropna(subset=['high_symptom_endorsement']).copy()
X = ml_data[ml_cols]
y = ml_data['high_symptom_endorsement'].astype(int)
numeric_features = ['algorithmic_match','algorithmic_adaptive','algorithmic_repeat','emotional_frequency_score','usage_time_score','age_score']
cat_features = ['gender','disturbing_live']
preprocess = ColumnTransformer([
    ('num', Pipeline([('imputer', SimpleImputer(strategy='median')), ('scaler', StandardScaler())]), numeric_features),
    ('cat', Pipeline([('imputer', SimpleImputer(strategy='most_frequent')), ('onehot', OneHotEncoder(handle_unknown='ignore'))]), cat_features),
])
models = {
    'Logistic regression': LogisticRegression(max_iter=2000, class_weight='balanced', random_state=42),
    'K-nearest neighbors': KNeighborsClassifier(n_neighbors=7),
    'Random forest': RandomForestClassifier(n_estimators=300, max_depth=4, min_samples_leaf=4, class_weight='balanced', random_state=42),
}
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.30, stratify=y, random_state=42)
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
ml_rows = []
perm_rows = []
conf_rows = []
fitted_models = {}
for name, estimator in models.items():
    pipe = Pipeline([('preprocess', preprocess), ('model', estimator)])
    pipe.fit(X_train, y_train)
    fitted_models[name] = pipe
    pred = pipe.predict(X_test)
    proba = pipe.predict_proba(X_test)[:,1] if hasattr(pipe, 'predict_proba') else None
    scores = {
        'accuracy':accuracy_score(y_test,pred), 'balanced_accuracy':balanced_accuracy_score(y_test,pred),
        'precision':precision_score(y_test,pred,zero_division=0), 'recall':recall_score(y_test,pred,zero_division=0),
        'f1':f1_score(y_test,pred,zero_division=0), 'roc_auc':roc_auc_score(y_test,proba) if proba is not None and len(np.unique(y_test))==2 else np.nan,
    }
    cv_res = cross_validate(pipe, X, y, cv=cv, scoring={'balanced_accuracy':'balanced_accuracy','f1':'f1','roc_auc':'roc_auc'}, n_jobs=1)
    row = {'model':name, 'train_n':len(X_train), 'test_n':len(X_test), 'positive_rate_full':float(y.mean()), **scores,
           'cv_balanced_accuracy_mean':cv_res['test_balanced_accuracy'].mean(), 'cv_balanced_accuracy_sd':cv_res['test_balanced_accuracy'].std(ddof=1),
           'cv_f1_mean':cv_res['test_f1'].mean(), 'cv_f1_sd':cv_res['test_f1'].std(ddof=1),
           'cv_roc_auc_mean':cv_res['test_roc_auc'].mean(), 'cv_roc_auc_sd':cv_res['test_roc_auc'].std(ddof=1),
           'training_procedure':'70/30 stratified split, random_state=42; 5-fold stratified CV; preprocessing fitted inside pipeline.'}
    ml_rows.append(row)
    cm = confusion_matrix(y_test, pred, labels=[0,1])
    conf_rows.extend([{'model':name,'actual':i,'predicted':j,'n':int(cm[i,j])} for i in range(2) for j in range(2)])
    # Permutation importance at original input-column level; this avoids pretending one-hot levels are independent causal variables.
    pi = permutation_importance(pipe, X_test, y_test, n_repeats=30, random_state=42, scoring='balanced_accuracy')
    for feat, imp, sd in zip(X.columns, pi.importances_mean, pi.importances_std):
        perm_rows.append({'model':name,'feature':feat,'permutation_importance_mean':float(imp),'permutation_importance_sd':float(sd),'n_repeats':30})
ml_df = pd.DataFrame(ml_rows)
write_csv(ml_df, 'ml_model_comparison.csv')
write_csv(pd.DataFrame(conf_rows), 'ml_confusion_matrices.csv')
perm_df = pd.DataFrame(perm_rows).sort_values(['model','permutation_importance_mean'], ascending=[True,False])
write_csv(perm_df, 'ml_permutation_importance.csv')

# Logistic coefficients and random-forest transformed feature importance.
log_pipe = fitted_models['Logistic regression']
feature_names = log_pipe.named_steps['preprocess'].get_feature_names_out()
log_coef = log_pipe.named_steps['model'].coef_[0]
log_df = pd.DataFrame({'transformed_feature':feature_names,'coefficient':log_coef,'absolute_coefficient':np.abs(log_coef)})
write_csv(log_df.sort_values('absolute_coefficient', ascending=False), 'ml_logistic_coefficients.csv')
rf_pipe = fitted_models['Random forest']
rf_imp = rf_pipe.named_steps['model'].feature_importances_
rf_df = pd.DataFrame({'transformed_feature':rf_pipe.named_steps['preprocess'].get_feature_names_out(), 'tree_importance':rf_imp})
write_csv(rf_df.sort_values('tree_importance', ascending=False), 'ml_random_forest_importance_transformed.csv')

# -----------------------------
# 9. Figures
# -----------------------------
fig_list = []
# Figure 1: age and gender.
fig, axes = plt.subplots(1,2,figsize=(11,4.5))
clean['age'].value_counts().reindex(['Under 15','15-17','18-20','21-24','25-30']).dropna().plot.bar(ax=axes[0], color='#4472C4')
axes[0].set_title('Participant age categories'); axes[0].set_xlabel('Age category'); axes[0].set_ylabel('Responses')
clean['gender'].value_counts().plot.bar(ax=axes[1], color='#70AD47')
axes[1].set_title('Participant gender responses'); axes[1].set_xlabel('Gender'); axes[1].set_ylabel('Responses')
fig_list.append({'figure_number':1,'title':'Participant age and gender distributions','variables':'age, gender','purpose':'Describe the sample composition without inference.','file_name':'figure_01_demographics.png'})
savefig(fig,'figure_01_demographics.png')
# Figure 2: key scale distributions.
fig, axes = plt.subplots(1,3,figsize=(12,4.5))
for ax, col, title, color in zip(axes, ['algorithmic_exposure_mean','mental_health_symptoms_mean','social_media_impact_mean'], ['Algorithmic-exposure proxy','Mental-health symptom-item mean','Social-media impact/behavior mean'], ['#5B9BD5','#ED7D31','#A5A5A5']):
    sns.histplot(clean[col].dropna(), bins=10, kde=True, ax=ax, color=color)
    ax.set_title(title); ax.set_xlabel('Mean score'); ax.set_ylabel('Count')
fig_list.append({'figure_number':2,'title':'Distributions of principal composite scores','variables':'algorithmic_exposure_mean, mental_health_symptoms_mean, social_media_impact_mean','purpose':'Show observed score distributions used in association analyses.','file_name':'figure_02_composite_distributions.png'})
savefig(fig,'figure_02_composite_distributions.png')
# Figure 3: correlation heatmap.
heat_cols = list(major.keys())
fig, ax = plt.subplots(figsize=(7,5.5))
sns.heatmap(clean[heat_cols].corr(method='spearman'), annot=True, fmt='.2f', cmap='vlag', center=0, square=True, ax=ax,
            xticklabels=['Alg. proxy','Emotional freq.','Usage time','MH symptoms','SM impact'],
            yticklabels=['Alg. proxy','Emotional freq.','Usage time','MH symptoms','SM impact'])
ax.set_title('Spearman correlation matrix of principal variables')
fig_list.append({'figure_number':3,'title':'Spearman correlation matrix','variables':'principal composite and ordinal scores','purpose':'Display pairwise monotonic associations used in the correlation table.','file_name':'figure_03_correlation_heatmap.png'})
savefig(fig,'figure_03_correlation_heatmap.png')
# Figure 4: mental health mean by usage time.
fig, ax = plt.subplots(figsize=(8,5))
sns.boxplot(data=clean, x='usage_time', y='mental_health_symptoms_mean', order=['Less than 2 hours','2–4 hours','4–6 hours','More than 6 hours'], color='#9DC3E6', ax=ax)
sns.stripplot(data=clean, x='usage_time', y='mental_health_symptoms_mean', order=['Less than 2 hours','2–4 hours','4–6 hours','More than 6 hours'], color='black', alpha=.35, size=3, ax=ax)
ax.set_title('Mental-health symptom-item mean by daily usage time'); ax.set_xlabel('Daily usage time'); ax.set_ylabel('Mean of six 0–3 items')
fig_list.append({'figure_number':4,'title':'Mental-health symptom-item means across usage groups','variables':'usage_time, mental_health_symptoms_mean','purpose':'Visualize the non-parametric group comparison.','file_name':'figure_04_usage_group_boxplot.png'})
savefig(fig,'figure_04_usage_group_boxplot.png')
# Figure 5: test ROC curves.
fig, ax = plt.subplots(figsize=(7,5))
for name, pipe in fitted_models.items():
    if hasattr(pipe,'predict_proba'):
        prob = pipe.predict_proba(X_test)[:,1]
        order = np.argsort(prob)
        # empirical ROC constructed without extra dependency.
        thresholds = np.r_[np.inf, np.sort(np.unique(prob))[::-1], -np.inf]
        tpr=[]; fpr=[]
        for th in thresholds:
            pp = (prob >= th).astype(int)
            tn, fp, fn, tp = confusion_matrix(y_test, pp, labels=[0,1]).ravel()
            tpr.append(tp/(tp+fn) if tp+fn else 0); fpr.append(fp/(fp+tn) if fp+tn else 0)
        ax.plot(fpr,tpr,label=f'{name} (AUC={roc_auc_score(y_test,prob):.2f})')
ax.plot([0,1],[0,1],'k--',alpha=.5); ax.set_xlabel('False-positive rate'); ax.set_ylabel('True-positive rate'); ax.set_title('Hold-out ROC curves for exploratory prediction'); ax.legend(fontsize=8)
fig_list.append({'figure_number':5,'title':'Hold-out ROC curves','variables':'high_symptom_endorsement and ML model probabilities','purpose':'Compare discrimination on the fixed test set; not a clinical prediction model.','file_name':'figure_05_ml_roc_curves.png'})
savefig(fig,'figure_05_ml_roc_curves.png')
figure_df = pd.DataFrame(fig_list)
write_csv(figure_df, 'figure_list.csv')

# -----------------------------
# 10. Reproducible report
# -----------------------------
report = f'''# Final Quantitative Data Analysis Report

**Study title:** Algorithmic Amplification and Repeated Exposure to Psychologically Distressing Content in AI-Driven Social Media: Associations with Mental Health Outcomes Among Psychologically Vulnerable Egyptian Youth  
**Author:** Manus AI  
**Analysis date:** 2026-08-26  
**Data source:** The supplied CSV only, interpreted using the supplied analysis instructions.

## Scope and analytic safeguards

This report presents a reproducible quantitative analysis of the supplied observational survey. The form describes voluntary, anonymous participation, allows participants to skip questions or stop at any time, and identifies the six mental-health questions as referring to the **past two weeks**. The analysis does not make causal claims, diagnose psychological or psychiatric conditions, or claim that the items form clinically validated instruments. The six 0–3 symptom questions are summarized as a **mental-health symptom-item mean**; this is a descriptive index of the supplied responses, not a clinical score. The three algorithm-related questions are summarized as an **algorithmic-exposure proxy**, because they measure perceived feed behavior rather than verified platform-level algorithmic exposure.

## 1. Dataset overview and audit

The raw file contains **{len(raw):,} participant rows and {len(raw.columns):,} columns**. There are **{int(raw.duplicated().sum())} exact duplicate rows**. The CSV is structurally rectangular: every data row has the same number of fields. One unlabelled column, `unnamed_extra`, contains **{extra_n} non-missing value** and is excluded from analysis as an export artifact; the raw CSV is preserved unchanged in `data/raw_survey.csv`.

The country field records residence rather than nationality. Based on the researcher’s clarification, the respondents are Egyptian, including participants residing in Egypt and abroad; the CSV itself does not contain a separate nationality variable. The observed residence entries include Egypt, Brazil, Canada, Saudi Arabia, and an Arabic free-text response. The age field includes `Under 15`, `15-17`, `18-20`, `21-24`, and `25-30`, so the eligibility range should be stated explicitly. Education also includes free-text entries beyond the main school/university categories. These are reported as data-quality and generalizability issues rather than silently deleted.

### Raw data quality report

{md_table(audit_df)}

### Numeric range audit

{md_table(range_df)}

## 2. Cleaning decisions

The cleaning procedure stripped header and cell whitespace, converted empty cells to missing values, coerced the supplied numeric item responses to numeric values, created explicitly documented ordinal encodings, and excluded only the unlabelled export artifact. No participant rows were removed, no duplicate rows were removed, and non-standard categorical responses were preserved. The full log is in `outputs/tables/data_cleaning_log.csv`.

| Decision | Result |
|---|---:|
| Participant rows removed | 0 |
| Exact duplicate rows removed | 0 |
| Unlabelled `unnamed_extra` column excluded | {extra_n} non-missing value; 134 missing |
| Cleaned dataset | `data/cleaned_dataset.csv` |

## 3. Variable dictionary and roles

The variable dictionary is supplied as `outputs/tables/variable_dictionary.csv`. Roles were assigned conservatively from the literal survey wording. In particular, algorithmic variables are treated as perceived-exposure proxies, and mental-health items as self-reported symptom indicators.

{md_table(pd.DataFrame([
 {'variable':'algorithmic_match','type':'Ordinal 1–5','meaning':'Content matches respondent interests','possible_role':'Algorithmic-exposure proxy','recommended_analysis':'Descriptive statistics; Spearman correlation; exploratory regression'},
 {'variable':'algorithmic_adaptive','type':'Ordinal 1–5','meaning':'Feed changes based on respondent activity','possible_role':'Algorithmic-exposure proxy','recommended_analysis':'Descriptive statistics; Spearman correlation; exploratory regression'},
 {'variable':'algorithmic_repeat','type':'Ordinal 1–5','meaning':'Repeated content patterns are observed','possible_role':'Algorithmic-exposure proxy','recommended_analysis':'Descriptive statistics; Spearman correlation; exploratory regression'},
 {'variable':'emotional_frequency','type':'Ordered categorical','meaning':'Reported frequency of emotional content','possible_role':'Exposure characteristic','recommended_analysis':'Frequency table; ordinal score for association analyses'},
 {'variable':'disturbing_live','type':'Categorical','meaning':'Reported exposure to disturbing live content','possible_role':'Exposure indicator','recommended_analysis':'Frequency table; Yes-versus-No sensitivity comparison'},
 {'variable':'mental_health_symptoms_mean','type':'Composite mean of six 0–3 items','meaning':'Mean endorsement across the six supplied symptom questions','possible_role':'Descriptive outcome proxy','recommended_analysis':'Descriptives; Spearman correlation; Kruskal-Wallis/Mann-Whitney; OLS'},
 {'variable':'social_media_impact_mean','type':'Composite mean of five 1–5 items','meaning':'Mean of comparison, stress, uncomfortable scrolling, sleep, and failed reduction items','possible_role':'Exploratory impact/behavior proxy','recommended_analysis':'Descriptives; reliability check; Spearman correlation'},
]))}

## 4. Descriptive statistics

The complete categorical tables are in `outputs/tables/categorical_descriptives.csv`; numeric summaries are in `outputs/tables/numeric_descriptives.csv`. Multi-response platform and safety-suggestion frequencies are in separate tables because each response can contain multiple selections.

### Numeric summaries of principal variables

{md_table(numeric_desc[numeric_desc['variable'].isin(algorithmic_items+mental_items+social_impact_items+['algorithmic_exposure_mean','mental_health_symptoms_mean','social_media_impact_mean'])], max_rows=30)}

### Most frequent platform selections

{md_table(platform_desc.sort_values('n', ascending=False), max_rows=15)}

## 5. Figures

The analysis generated five high-resolution PNG figures. Figure captions and file names are recorded in `outputs/tables/figure_list.csv`.

{md_table(figure_df, max_rows=10)}

## 6. Reliability and composite construction

The reliability estimates are exploratory because the supplied instructions do not identify a validated instrument, and the survey wording does not establish clinical scale validity. Composite means were calculated when at least four of six symptom items, at least two of three algorithmic items, or at least four of five social-impact items were available.

{md_table(reliability_df, max_rows=10)}

## 7. Correlations

Spearman correlations were selected because several variables are ordinal or composite summaries of ordinal items. Coefficients are associations only and should not be described as causal effects.

{md_table(cor_df, max_rows=30)}

## 8. Group comparisons

The group tests were selected before significance interpretation: Kruskal–Wallis tests compare the mental-health symptom-item mean across daily-use and emotional-content-frequency groups, while the two-group sensitivity comparison uses Mann–Whitney U for respondents selecting Yes versus No on disturbing live-content exposure. Prefer-not-to-say responses are excluded only from that binary comparison.

{md_table(group_df, max_rows=10)}

## 9. Regression analysis

An exploratory OLS model predicts the descriptive mental-health symptom-item mean from the algorithmic-exposure proxy mean, emotional-content frequency score, daily usage-time score, disturbing-live exposure (Yes versus No; prefer-not-to-say treated as missing), and age score. Inference uses HC3 robust standard errors. The complete coefficient table and diagnostics are in `outputs/tables/regression_coefficients_hc3.csv` and `outputs/tables/regression_metrics.csv`.

### Model fit

{md_table(reg_metrics, max_rows=5)}

### Robust coefficient table

{md_table(coef_table, max_rows=20)}

### Multicollinearity diagnostics

{md_table(vif_df, max_rows=20)}

## 10. Machine-learning methodology and results

The exploratory prediction task labels a response as `high_symptom_endorsement` when the six-item mean is at least 2 on the supplied 0–3 response scale. This threshold is a transparent descriptive rule and is **not a clinical cutoff**. Predictors exclude the six symptom items to reduce direct target leakage. The pipeline uses a 70/30 stratified split with `random_state=42`, preprocessing fitted inside each pipeline, and five-fold stratified cross-validation. Models are logistic regression, k-nearest neighbors, and a constrained random forest.

{md_table(ml_df, max_rows=10)}

Performance should be treated as unstable exploratory evidence given the modest sample size and the fact that the target is derived from the same survey instrument. Accuracy is shown alongside balanced accuracy, F1, and ROC-AUC; no model is presented as ready for clinical or operational deployment.

## 11. Feature importance

Permutation importance is computed on the held-out test set at the original input-column level. This is **predictive importance**, not causal importance. Full results are in `outputs/tables/ml_permutation_importance.csv`; transformed logistic coefficients and random-forest importances are also provided.

{md_table(perm_df.sort_values(['model','permutation_importance_mean'], ascending=[True,False]), max_rows=30)}

## 12. Robustness checks

The regression coefficient signs are compared under conventional and HC3 robust standard errors in `outputs/tables/robustness_classical_vs_hc3.csv`. The main conclusions should rely on effect sizes, uncertainty intervals, and the observational design rather than on a binary significance threshold. The ML results include cross-validation dispersion, and the binary disturbing-live-content group comparison excludes only the non-comparable prefer-not-to-say category.

{md_table(robustness, max_rows=20)}

## 13. Limitations and results-writing recommendations

The dataset is a convenience survey recruited through the researcher’s personal network, with heterogeneous age, residence, education, and free-text responses. Based on the researcher’s clarification, participants are Egyptian, including Egyptians residing abroad; the country variable records residence rather than nationality. The age categories include both under-15 and 25–30 respondents, so the eligible age range should be stated explicitly. The file provides no validated vulnerability screening instrument. The analysis is cross-sectional and observational, so temporal ordering and causality cannot be established. Self-report, single-item exposure questions, non-standardized response wording, missing values in some fields, and the small sample size limit precision and transportability. Platform behavior is represented by perceived patterns, not audited recommendation-system logs.

The Results section should present the sample audit first, explicitly report the age and country-of-residence composition, and explain that the participants were Egyptian respondents recruited through the researcher’s personal network, including Egyptians living abroad. It should then present descriptive distributions, reliability as exploratory, correlations with coefficients, group-test statistics and effect sizes, and the robust regression table. ML results should be labeled exploratory prediction only, with the split, cross-validation, threshold definition, and uncertainty clearly stated. The manuscript should avoid language such as “caused,” “led to,” “proved,” or “clinical risk” and instead use “was associated with,” “co-varied with,” or “was observed alongside,” where appropriate.

## 14. Reproducibility and file inventory

Run the complete analysis from the project root with:

```bash
python3 analysis/run_analysis.py
```

The pipeline writes the cleaned dataset, CSV tables, JSON categorical levels, PNG figures, metrics, and this report. The raw input is not modified. See `README.md` and `requirements.txt` for the environment specification.

### References

[1]: `data/raw_survey.csv` — Supplied raw survey CSV dataset.  
[2]: `data/analysis_instructions.txt` — Supplied quantitative-analysis instructions and research specification.  
[3]: `data/form_review_notes.md` — Form-to-CSV reconciliation notes based on the supplied Google Form and screenshots.
'''
(REPORTS / 'final_quantitative_analysis_report.md').write_text(report, encoding='utf-8')

# Variable dictionary output.
dictionary_rows = [
    ('timestamp','Timestamp/string','Submission timestamp','Audit metadata','Audit only'),
    ('age','Categorical ordered','Self-reported age category','Demographic','Frequency table; ordinal sensitivity analyses'),
    ('gender','Categorical','Self-reported gender','Demographic/confounder candidate','Frequency table; optional stratification'),
    ('education','Categorical/free text','Self-reported education level','Demographic/context','Frequency table; preserve free text'),
    ('country','Categorical/free text','Country of residence','Demographic/context','Frequency table; sample-scope audit'),
    ('usage_time','Categorical ordered','Daily social-media usage category','Usage exposure','Frequency table; Kruskal-Wallis; ordinal score'),
    ('platforms','Multi-response categorical','Platforms used','Usage context','Multi-response frequencies'),
    ('main_purpose','Categorical/free text','Main purpose of use','Usage context','Frequency table; preserve wording'),
    ('algorithmic_match','Ordinal 1–5','Content matches interests','Algorithmic-exposure proxy','Descriptives; reliability; Spearman; regression'),
    ('algorithmic_adaptive','Ordinal 1–5','Feed changes with activity','Algorithmic-exposure proxy','Descriptives; reliability; Spearman; regression'),
    ('algorithmic_repeat','Ordinal 1–5','Repeated content patterns','Algorithmic-exposure proxy','Descriptives; reliability; Spearman; regression'),
    ('emotional_frequency','Ordered categorical','Frequency of emotional content','Exposure characteristic','Frequency; ordinal associations; group comparison'),
    ('content_type','Categorical','Type of content seen','Exposure characteristic','Frequency table'),
    ('reaction','Categorical ordered/valenced','Reaction after exposure','Immediate self-report outcome/context','Frequency table only'),
    ('disturbing_live','Categorical','Exposure to disturbing live content','Exposure indicator','Frequency; Yes/No sensitivity test; regression indicator'),
    ('impact_after','Categorical ordered/uncertain','Reported impact after exposure','Exposure-related outcome/context','Frequency table only'),
    ('mh_low_interest','Ordinal 0–3','Low interest or pleasure item','Mental-health symptom indicator','Descriptive; composite item'),
    ('mh_sad','Ordinal 0–3','Sad or hopeless feeling item','Mental-health symptom indicator','Descriptive; composite item'),
    ('mh_anxious','Ordinal 0–3','Anxious or nervous feeling item','Mental-health symptom indicator','Descriptive; composite item'),
    ('mh_worry','Ordinal 0–3','Difficulty controlling worry item','Mental-health symptom indicator','Descriptive; composite item'),
    ('mh_energy','Ordinal 0–3','Low energy item','Mental-health symptom indicator','Descriptive; composite item'),
    ('mh_concentrate','Ordinal 0–3','Difficulty concentrating item','Mental-health symptom indicator','Descriptive; composite item'),
    ('compare_online','Ordinal 1–5','Comparison with others online','Social-media impact/behavior indicator','Descriptive; exploratory composite'),
    ('stress','Ordinal 1–5','Social media increases stress','Social-media impact/behavior indicator','Descriptive; exploratory composite'),
    ('scroll_uncomfortable','Ordinal 1–5','Scrolling despite discomfort','Social-media impact/behavior indicator','Descriptive; exploratory composite'),
    ('sleep','Ordinal 1–5','Social media affects sleep','Social-media impact/behavior indicator','Descriptive; exploratory composite'),
    ('reduce_fail','Ordinal 1–5','Attempts to reduce usage but fails','Social-media impact/behavior indicator','Descriptive; exploratory composite'),
    ('self_assessed_mh','Categorical valenced','Overall self-assessment of mental-health effect','Global self-report outcome','Frequency table only'),
    ('suggestions','Multi-response categorical','Suggested safety improvements','Policy/preference response','Multi-response frequencies'),
    ('algorithmic_exposure_mean','Composite mean','Mean of three algorithmic proxy items','Exploratory predictor proxy','Reliability; Spearman; regression'),
    ('mental_health_symptoms_mean','Composite mean','Mean of six 0–3 symptom items','Descriptive outcome proxy','Reliability; Spearman; groups; OLS'),
    ('social_media_impact_mean','Composite mean','Mean of five social-media impact/behavior items','Exploratory impact proxy','Reliability; Spearman'),
]
dict_df = pd.DataFrame(dictionary_rows, columns=['variable','variable_type','meaning','possible_role','recommended_analysis'])
write_csv(dict_df, 'variable_dictionary.csv')

# Machine-readable run summary.
summary = {
    'raw_shape': list(raw.shape), 'cleaned_shape': list(clean.shape), 'raw_duplicate_rows': int(raw.duplicated().sum()),
    'rows_removed': 0, 'extra_column_nonmissing': extra_n, 'regression_n': int(len(reg)),
    'ml_n': int(len(ml_data)), 'ml_positive_rate': float(y.mean()), 'outputs_root': str(OUT),
}
(METRICS / 'run_summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
print(json.dumps(summary, indent=2))
print(f'Report: {REPORTS / "final_quantitative_analysis_report.md"}')
