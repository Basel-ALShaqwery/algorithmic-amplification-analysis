# Final Quantitative Data Analysis Report

**Study title:** Algorithmic Amplification and Repeated Exposure to Psychologically Distressing Content in AI-Driven Social Media: Associations with Mental Health Outcomes Among Psychologically Vulnerable Egyptian Youth  
**Author:** Manus AI  
**Analysis date:** 2026-08-26  
**Data source:** The supplied CSV only, interpreted using the supplied analysis instructions.

## Scope and analytic safeguards

This report presents a reproducible quantitative analysis of the supplied observational survey. The form describes voluntary, anonymous participation, allows participants to skip questions or stop at any time, and identifies the six mental-health questions as referring to the **past two weeks**. The analysis does not make causal claims, diagnose psychological or psychiatric conditions, or claim that the items form clinically validated instruments. The six 0–3 symptom questions are summarized as a **mental-health symptom-item mean**; this is a descriptive index of the supplied responses, not a clinical score. The three algorithm-related questions are summarized as an **algorithmic-exposure proxy**, because they measure perceived feed behavior rather than verified platform-level algorithmic exposure.

## 1. Dataset overview and audit

The raw file contains **135 participant rows and 30 columns**. There are **0 exact duplicate rows**. The CSV is structurally rectangular: every data row has the same number of fields. One unlabelled column, `unnamed_extra`, contains **1 non-missing value** and is excluded from analysis as an export artifact; the raw CSV is preserved unchanged in `data/raw_survey.csv`.

The country field records residence rather than nationality. Based on the researcher’s clarification, the respondents are Egyptian, including participants residing in Egypt and abroad; the CSV itself does not contain a separate nationality variable. The observed residence entries include Egypt, Brazil, Canada, Saudi Arabia, and an Arabic free-text response. The age field includes `Under 15`, `15-17`, `18-20`, `21-24`, and `25-30`, so the eligibility range should be stated explicitly. Education also includes free-text entries beyond the main school/university categories. These are reported as data-quality and generalizability issues rather than silently deleted.

### Raw data quality report

| variable                                                                                   | dtype_as_read   |   n |   missing_n |   missing_pct |   unique_nonmissing | constant   | near_constant_95pct   | top_value                                               |   top_value_n |
|:-------------------------------------------------------------------------------------------|:----------------|----:|------------:|--------------:|--------------------:|:-----------|:----------------------|:--------------------------------------------------------|--------------:|
| طابع زمني                                                                                  | string          | 135 |           0 |      0        |                 135 | False      | False                 | 2026/04/24 8:59:02 م غرينتش+3                           |             1 |
| Age                                                                                        | string          | 135 |           0 |      0        |                   5 | False      | False                 | 15-17                                                   |            68 |
| Gender                                                                                     | string          | 135 |           0 |      0        |                   3 | False      | False                 | Female                                                  |            78 |
| Education level                                                                            | string          | 135 |           0 |      0        |                   9 | False      | False                 | High school                                             |            81 |
| Country of residence                                                                       | string          | 135 |           0 |      0        |                   5 | False      | True                  | Egypt                                                   |           130 |
| Daily usage time / وقت الاستخدام اليومي                                                    | string          | 135 |           0 |      0        |                   4 | False      | False                 | 4–6 hours                                               |            54 |
| Platforms used / المنصات المستخدمة                                                         | string          | 135 |           0 |      0        |                  29 | False      | False                 | TikTok                                                  |            16 |
| Main purpose / الهدف الأساسي                                                               | string          | 135 |           0 |      0        |                  17 | False      | False                 | Entertainment / ترفيه                                   |            73 |
| Content matches my interests / المحتوى يناسب اهتماماتي                                     | string          | 135 |           0 |      0        |                   5 | False      | False                 | 3                                                       |            47 |
| Feed changes based on my activity / المحتوى يتغير حسب نشاطي                                | string          | 135 |           0 |      0        |                   5 | False      | False                 | 5                                                       |            52 |
| I see repeated content patterns / أرى محتوى مكرر                                           | string          | 135 |           0 |      0        |                   5 | False      | False                 | 3                                                       |            45 |
| Frequency of emotional content / تكرار المحتوى العاطفي                                     | string          | 135 |           0 |      0        |                   5 | False      | False                 | Sometimes / أحياناً                                     |            66 |
| Type of content seen / نوع المحتوى                                                         | string          | 135 |           0 |      0        |                   4 | False      | False                 | Neutral content / محايد                                 |            93 |
| Reaction after exposure / الشعور بعد المشاهدة                                              | string          | 135 |           0 |      0        |                   4 | False      | False                 | Slight negative feeling / تأثير سلبي بسيط               |            62 |
| Exposure to disturbing live content / التعرض لبث مباشر مزعج                                | string          | 135 |           0 |      0        |                   3 | False      | False                 | No                                                      |            66 |
| Impact after exposure / التأثير بعد المشاهدة                                               | string          | 135 |           0 |      0        |                   4 | False      | False                 | Short-term mood change / تغيير مؤقت في المزاج           |            68 |
| Low interest or pleasure / قلة الاهتمام أو المتعة                                          | string          | 135 |           0 |      0        |                   4 | False      | False                 | 2                                                       |            53 |
| Feeling sad or hopeless / الشعور بالحزن أو اليأس                                           | string          | 135 |           0 |      0        |                   4 | False      | False                 | 1                                                       |            46 |
| Feeling anxious or nervous / الشعور بالقلق أو التوتر                                       | string          | 135 |           0 |      0        |                   4 | False      | False                 | 2                                                       |            48 |
| Difficulty controlling worry / صعوبة التحكم في القلق                                       | string          | 135 |           0 |      0        |                   4 | False      | False                 | 1                                                       |            42 |
| Low energy / قلة الطاقة                                                                    | string          | 135 |           0 |      0        |                   4 | False      | False                 | 3                                                       |            50 |
| Difficulty concentrating / صعوبة التركيز                                                   | string          | 135 |           0 |      0        |                   4 | False      | False                 | 3                                                       |            55 |
| I compare myself with others online / أقارن نفسي بالآخرين                                  | string          | 135 |           0 |      0        |                   5 | False      | False                 | 1                                                       |            36 |
| Social media increases my stress / السوشيال ميديا تزيد التوتر                              | string          | 135 |           0 |      0        |                   5 | False      | False                 | 4                                                       |            37 |
| I scroll even when uncomfortable / أستمر في التصفح رغم الانزعاج                            | string          | 135 |           0 |      0        |                   5 | False      | False                 | 4                                                       |            37 |
| Social media affects my sleep / تؤثر على نومي                                              | string          | 135 |           1 |      0.740741 |                   5 | False      | False                 | 5                                                       |            46 |
| I try to reduce usage but fail / أحاول تقليل الاستخدام ولا أنجح                            | string          | 135 |           1 |      0.740741 |                   5 | False      | False                 | 5                                                       |            37 |
| How does social media affect your mental health / كيف تؤثر السوشيال ميديا على صحتك النفسية | string          | 135 |           1 |      0.740741 |                   5 | False      | False                 | Slightly negative / سلبية قليلًا                        |            58 |
| Suggestions to improve social media safety / اقتراحات لتحسين أمان السوشيال ميديا           | string          | 135 |           1 |      0.740741 |                  47 | False      | False                 | Limit screen time features / أدوات لتقليل وقت الاستخدام |            18 |
| Unnamed: 29                                                                                | string          | 135 |         134 |     99.2593   |                   1 | True       | True                  | 4                                                       |             1 |

### Numeric range audit

| variable             |   expected_min |   expected_max |   numeric_n |   observed_min |   observed_max |   invalid_n |
|:---------------------|---------------:|---------------:|------------:|---------------:|---------------:|------------:|
| mh_low_interest      |              0 |              3 |         135 |              0 |              3 |           0 |
| mh_sad               |              0 |              3 |         135 |              0 |              3 |           0 |
| mh_anxious           |              0 |              3 |         135 |              0 |              3 |           0 |
| mh_worry             |              0 |              3 |         135 |              0 |              3 |           0 |
| mh_energy            |              0 |              3 |         135 |              0 |              3 |           0 |
| mh_concentrate       |              0 |              3 |         135 |              0 |              3 |           0 |
| algorithmic_match    |              1 |              5 |         135 |              1 |              5 |           0 |
| algorithmic_adaptive |              1 |              5 |         135 |              1 |              5 |           0 |
| algorithmic_repeat   |              1 |              5 |         135 |              1 |              5 |           0 |
| compare_online       |              1 |              5 |         135 |              1 |              5 |           0 |
| stress               |              1 |              5 |         135 |              1 |              5 |           0 |
| scroll_uncomfortable |              1 |              5 |         135 |              1 |              5 |           0 |
| sleep                |              1 |              5 |         134 |              1 |              5 |           0 |
| reduce_fail          |              1 |              5 |         134 |              1 |              5 |           0 |

## 2. Cleaning decisions

The cleaning procedure stripped header and cell whitespace, converted empty cells to missing values, coerced the supplied numeric item responses to numeric values, created explicitly documented ordinal encodings, and excluded only the unlabelled export artifact. No participant rows were removed, no duplicate rows were removed, and non-standard categorical responses were preserved. The full log is in `outputs/tables/data_cleaning_log.csv`.

| Decision | Result |
|---|---:|
| Participant rows removed | 0 |
| Exact duplicate rows removed | 0 |
| Unlabelled `unnamed_extra` column excluded | 1 non-missing value; 134 missing |
| Cleaned dataset | `data/cleaned_dataset.csv` |

## 3. Variable dictionary and roles

The variable dictionary is supplied as `outputs/tables/variable_dictionary.csv`. Roles were assigned conservatively from the literal survey wording. In particular, algorithmic variables are treated as perceived-exposure proxies, and mental-health items as self-reported symptom indicators.

| variable                    | type                             | meaning                                                                                | possible_role                     | recommended_analysis                                                 |
|:----------------------------|:---------------------------------|:---------------------------------------------------------------------------------------|:----------------------------------|:---------------------------------------------------------------------|
| algorithmic_match           | Ordinal 1–5                      | Content matches respondent interests                                                   | Algorithmic-exposure proxy        | Descriptive statistics; Spearman correlation; exploratory regression |
| algorithmic_adaptive        | Ordinal 1–5                      | Feed changes based on respondent activity                                              | Algorithmic-exposure proxy        | Descriptive statistics; Spearman correlation; exploratory regression |
| algorithmic_repeat          | Ordinal 1–5                      | Repeated content patterns are observed                                                 | Algorithmic-exposure proxy        | Descriptive statistics; Spearman correlation; exploratory regression |
| emotional_frequency         | Ordered categorical              | Reported frequency of emotional content                                                | Exposure characteristic           | Frequency table; ordinal score for association analyses              |
| disturbing_live             | Categorical                      | Reported exposure to disturbing live content                                           | Exposure indicator                | Frequency table; Yes-versus-No sensitivity comparison                |
| mental_health_symptoms_mean | Composite mean of six 0–3 items  | Mean endorsement across the six supplied symptom questions                             | Descriptive outcome proxy         | Descriptives; Spearman correlation; Kruskal-Wallis/Mann-Whitney; OLS |
| social_media_impact_mean    | Composite mean of five 1–5 items | Mean of comparison, stress, uncomfortable scrolling, sleep, and failed reduction items | Exploratory impact/behavior proxy | Descriptives; reliability check; Spearman correlation                |

## 4. Descriptive statistics

The complete categorical tables are in `outputs/tables/categorical_descriptives.csv`; numeric summaries are in `outputs/tables/numeric_descriptives.csv`. Multi-response platform and safety-suggestion frequencies are in separate tables because each response can contain multiple selections.

### Numeric summaries of principal variables

| variable                    |   count |    mean |      std |   min |     25% |     50% |   75% |   max |
|:----------------------------|--------:|--------:|---------:|------:|--------:|--------:|------:|------:|
| mh_low_interest             |     135 | 1.71111 | 0.95313  |     0 | 1       | 2       |  2    |     3 |
| mh_sad                      |     135 | 1.62963 | 0.944274 |     0 | 1       | 2       |  2    |     3 |
| mh_anxious                  |     135 | 1.73333 | 1.00149  |     0 | 1       | 2       |  3    |     3 |
| mh_worry                    |     135 | 1.48148 | 1.06401  |     0 | 1       | 1       |  2    |     3 |
| mh_energy                   |     135 | 1.94074 | 1.00568  |     0 | 1       | 2       |  3    |     3 |
| mh_concentrate              |     135 | 1.97778 | 1.02554  |     0 | 1       | 2       |  3    |     3 |
| algorithmic_match           |     135 | 3.54815 | 1.01274  |     1 | 3       | 4       |  4    |     5 |
| algorithmic_adaptive        |     135 | 3.97037 | 1.03622  |     1 | 3       | 4       |  5    |     5 |
| algorithmic_repeat          |     135 | 3.25926 | 1.21534  |     1 | 3       | 3       |  4    |     5 |
| compare_online              |     135 | 2.75556 | 1.4061   |     1 | 1       | 3       |  4    |     5 |
| stress                      |     135 | 3.23704 | 1.29412  |     1 | 2       | 3       |  4    |     5 |
| scroll_uncomfortable        |     135 | 3.22963 | 1.40861  |     1 | 2       | 3       |  4    |     5 |
| sleep                       |     134 | 3.62687 | 1.36372  |     1 | 3       | 4       |  5    |     5 |
| reduce_fail                 |     134 | 3.17164 | 1.44329  |     1 | 2       | 3       |  5    |     5 |
| algorithmic_exposure_mean   |     135 | 3.59259 | 0.739399 |     1 | 3       | 3.66667 |  4    |     5 |
| mental_health_symptoms_mean |     135 | 1.74568 | 0.742522 |     0 | 1.16667 | 1.83333 |  2.25 |     3 |
| social_media_impact_mean    |     135 | 3.20111 | 0.985538 |     1 | 2.45    | 3.2     |  4    |     5 |

### Most frequent platform selections

| variable   | option      |   n |   percentage_of_respondents |
|:-----------|:------------|----:|----------------------------:|
| platforms  | Instagram   |  77 |                    57.037   |
| platforms  | YouTube     |  67 |                    49.6296  |
| platforms  | TikTok      |  63 |                    46.6667  |
| platforms  | Facebook    |  55 |                    40.7407  |
| platforms  | Snapchat    |  24 |                    17.7778  |
| platforms  | X (Twitter) |   4 |                     2.96296 |

## 5. Figures

The analysis generated five high-resolution PNG figures. Figure captions and file names are recorded in `outputs/tables/figure_list.csv`.

|   figure_number | title                                                | variables                                                                        | purpose                                                                        | file_name                             |
|----------------:|:-----------------------------------------------------|:---------------------------------------------------------------------------------|:-------------------------------------------------------------------------------|:--------------------------------------|
|               1 | Participant age and gender distributions             | age, gender                                                                      | Describe the sample composition without inference.                             | figure_01_demographics.png            |
|               2 | Distributions of principal composite scores          | algorithmic_exposure_mean, mental_health_symptoms_mean, social_media_impact_mean | Show observed score distributions used in association analyses.                | figure_02_composite_distributions.png |
|               3 | Spearman correlation matrix                          | principal composite and ordinal scores                                           | Display pairwise monotonic associations used in the correlation table.         | figure_03_correlation_heatmap.png     |
|               4 | Mental-health symptom-item means across usage groups | usage_time, mental_health_symptoms_mean                                          | Visualize the non-parametric group comparison.                                 | figure_04_usage_group_boxplot.png     |
|               5 | Hold-out ROC curves                                  | high_symptom_endorsement and ML model probabilities                              | Compare discrimination on the fixed test set; not a clinical prediction model. | figure_05_ml_roc_curves.png           |

## 6. Reliability and composite construction

The reliability estimates are exploratory because the supplied instructions do not identify a validated instrument, and the survey wording does not establish clinical scale validity. Composite means were calculated when at least four of six symptom items, at least two of three algorithmic items, or at least four of five social-impact items were available.

| construct                          |   item_count |   complete_item_rows |   minimum_items_used_for_composite |   cronbach_alpha_complete_cases | notes                                                                                                |
|:-----------------------------------|-------------:|---------------------:|-----------------------------------:|--------------------------------:|:-----------------------------------------------------------------------------------------------------|
| Algorithmic-exposure proxy         |            3 |                  135 |                                  2 |                        0.409707 | Exploratory; items reflect perceived interest matching, adaptive feed change, and repeated patterns. |
| Mental-health symptom items        |            6 |                  135 |                                  4 |                        0.837347 | Exploratory internal consistency only; not a clinical diagnosis or validated scale claim.            |
| Social-media impact/behavior items |            5 |                  133 |                                  4 |                        0.76066  | Exploratory; heterogeneous self-report items, not treated as a validated instrument.                 |

## 7. Correlations

Spearman correlations were selected because several variables are ordinal or composite summaries of ordinal items. Coefficients are associations only and should not be described as causal effects.

| variable_1                        | variable_2                        |   rho_spearman |     p_value |   n |
|:----------------------------------|:----------------------------------|---------------:|------------:|----:|
| Algorithmic exposure proxy mean   | Emotional-content frequency score |      0.345026  | 4.16488e-05 | 135 |
| Algorithmic exposure proxy mean   | Daily usage-time score            |      0.147383  | 0.0880368   | 135 |
| Algorithmic exposure proxy mean   | Mental-health symptom-item mean   |      0.151292  | 0.079842    | 135 |
| Algorithmic exposure proxy mean   | Social-media impact/behavior mean |      0.207578  | 0.0157013   | 135 |
| Emotional-content frequency score | Daily usage-time score            |     -0.0344006 | 0.692032    | 135 |
| Emotional-content frequency score | Mental-health symptom-item mean   |      0.224153  | 0.00896074  | 135 |
| Emotional-content frequency score | Social-media impact/behavior mean |      0.268329  | 0.0016517   | 135 |
| Daily usage-time score            | Mental-health symptom-item mean   |      0.289568  | 0.000658092 | 135 |
| Daily usage-time score            | Social-media impact/behavior mean |      0.385545  | 3.87849e-06 | 135 |
| Mental-health symptom-item mean   | Social-media impact/behavior mean |      0.631526  | 2.17578e-16 | 135 |

## 8. Group comparisons

The group tests were selected before significance interpretation: Kruskal–Wallis tests compare the mental-health symptom-item mean across daily-use and emotional-content-frequency groups, while the two-group sensitivity comparison uses Mann–Whitney U for respondents selecting Yes versus No on disturbing live-content exposure. Prefer-not-to-say responses are excluded only from that binary comparison.

| comparison                                             | test             | groups                                                                                       |   n_total |   test_statistic |    p_value | effect_size_epsilon_squared   | note                                                               | effect_size_rank_biserial   |
|:-------------------------------------------------------|:-----------------|:---------------------------------------------------------------------------------------------|----------:|-----------------:|-----------:|:------------------------------|:-------------------------------------------------------------------|:----------------------------|
| Mental-health mean by daily usage time                 | Kruskal-Wallis H | 4–6 hours | Less than 2 hours | 2–4 hours | More than 6 hours                                |       135 |          11.8495 | 0.00791684 | 0.06755356374495743           | No post-hoc tests run.                                             | —                           |
| Mental-health mean by emotional-content frequency      | Kruskal-Wallis H | Often / كثيراً | Sometimes / أحياناً | Very often / دائماً | Rarely / نادراً | Never / أبداً |       135 |          11.293  | 0.0234609  | 0.056100157807399895          | No post-hoc tests run.                                             | —                           |
| Mental-health mean by disturbing live-content exposure | Mann-Whitney U   | Yes (n=52) vs No (n=66)                                                                      |       118 |        1811      | 0.607536   | —                             | Prefer-not-to-say responses excluded; this is an association test. | -0.055361305361305346       |

## 9. Regression analysis

An exploratory OLS model predicts the descriptive mental-health symptom-item mean from the algorithmic-exposure proxy mean, emotional-content frequency score, daily usage-time score, disturbing-live exposure (Yes versus No; prefer-not-to-say treated as missing), and age score. Inference uses HC3 robust standard errors. The complete coefficient table and diagnostics are in `outputs/tables/regression_coefficients_hc3.csv` and `outputs/tables/regression_metrics.csv`.

### Model fit

|   n |   r_squared |   adjusted_r_squared |   f_statistic |   f_p_value |     aic |     bic |   breusch_pagan_lm_p |   breusch_pagan_f_p |   shapiro_wilk_p | inference                                                                      |
|----:|------------:|---------------------:|--------------:|------------:|--------:|--------:|---------------------:|--------------------:|-----------------:|:-------------------------------------------------------------------------------|
| 118 |    0.186067 |              0.14973 |       5.12068 | 0.000288034 | 255.069 | 271.693 |             0.304935 |            0.312522 |        0.0155996 | HC3 heteroskedasticity-robust standard errors; observational association only. |

### Robust coefficient table

| term                      |   coefficient |   robust_se_HC3 |    p_value |   ci_low_95 |   ci_high_95 |
|:--------------------------|--------------:|----------------:|-----------:|------------:|-------------:|
| const                     |     0.659709  |       0.435908  | 0.132991   |  -0.203987  |     1.52341  |
| algorithmic_exposure_mean |     0.014311  |       0.111274  | 0.897896   |  -0.206165  |     0.234787 |
| emotional_frequency_score |     0.264873  |       0.083842  | 0.00203433 |   0.0987509 |     0.430995 |
| usage_time_score          |     0.272834  |       0.0818139 | 0.00115811 |   0.11073   |     0.434938 |
| disturbing_live_score     |     0.0722154 |       0.133003  | 0.588236   |  -0.191313  |     0.335744 |
| age_score                 |    -0.0402015 |       0.0721183 | 0.57834    |  -0.183095  |     0.102692 |

### Multicollinearity diagnostics

| term                      |     vif |
|:--------------------------|--------:|
| algorithmic_exposure_mean | 1.33183 |
| emotional_frequency_score | 1.20433 |
| usage_time_score          | 1.0821  |
| disturbing_live_score     | 1.02704 |
| age_score                 | 1.09319 |

## 10. Machine-learning methodology and results

The exploratory prediction task labels a response as `high_symptom_endorsement` when the six-item mean is at least 2 on the supplied 0–3 response scale. This threshold is a transparent descriptive rule and is **not a clinical cutoff**. Predictors exclude the six symptom items to reduce direct target leakage. The pipeline uses a 70/30 stratified split with `random_state=42`, preprocessing fitted inside each pipeline, and five-fold stratified cross-validation. Models are logistic regression, k-nearest neighbors, and a constrained random forest.

| model               |   train_n |   test_n |   positive_rate_full |   accuracy |   balanced_accuracy |   precision |   recall |       f1 |   roc_auc |   cv_balanced_accuracy_mean |   cv_balanced_accuracy_sd |   cv_f1_mean |   cv_f1_sd |   cv_roc_auc_mean |   cv_roc_auc_sd | training_procedure                                                                                   |
|:--------------------|----------:|---------:|---------------------:|-----------:|--------------------:|------------:|---------:|---------:|----------:|----------------------------:|--------------------------:|-------------:|-----------:|------------------:|----------------:|:-----------------------------------------------------------------------------------------------------|
| Logistic regression |        94 |       41 |             0.466667 |   0.439024 |            0.437799 |      0.4    | 0.421053 | 0.410256 |  0.476077 |                    0.580256 |                 0.0684517 |     0.575551 |  0.0769158 |          0.5984   |       0.0778778 | 70/30 stratified split, random_state=42; 5-fold stratified CV; preprocessing fitted inside pipeline. |
| K-nearest neighbors |        94 |       41 |             0.466667 |   0.390244 |            0.381579 |      0.3125 | 0.263158 | 0.285714 |  0.417464 |                    0.496648 |                 0.0452753 |     0.459508 |  0.0410873 |          0.496294 |       0.0527699 | 70/30 stratified split, random_state=42; 5-fold stratified CV; preprocessing fitted inside pipeline. |
| Random forest       |        94 |       41 |             0.466667 |   0.487805 |            0.486842 |      0.45   | 0.473684 | 0.461538 |  0.466507 |                    0.585879 |                 0.0578291 |     0.5706   |  0.0777963 |          0.540733 |       0.0377478 | 70/30 stratified split, random_state=42; 5-fold stratified CV; preprocessing fitted inside pipeline. |

Performance should be treated as unstable exploratory evidence given the modest sample size and the fact that the target is derived from the same survey instrument. Accuracy is shown alongside balanced accuracy, F1, and ROC-AUC; no model is presented as ready for clinical or operational deployment.

## 11. Feature importance

Permutation importance is computed on the held-out test set at the original input-column level. This is **predictive importance**, not causal importance. Full results are in `outputs/tables/ml_permutation_importance.csv`; transformed logistic coefficients and random-forest importances are also provided.

| model               | feature                   |   permutation_importance_mean |   permutation_importance_sd |   n_repeats |
|:--------------------|:--------------------------|------------------------------:|----------------------------:|------------:|
| K-nearest neighbors | age_score                 |                   -0.00263158 |                   0.0373497 |          30 |
| K-nearest neighbors | disturbing_live           |                   -0.0119617  |                   0.0273903 |          30 |
| K-nearest neighbors | gender                    |                   -0.0133971  |                   0.0446119 |          30 |
| K-nearest neighbors | usage_time_score          |                   -0.0197767  |                   0.0337986 |          30 |
| K-nearest neighbors | algorithmic_adaptive      |                   -0.0361244  |                   0.0376676 |          30 |
| K-nearest neighbors | algorithmic_repeat        |                   -0.0463317  |                   0.0388095 |          30 |
| K-nearest neighbors | algorithmic_match         |                   -0.0878788  |                   0.0495642 |          30 |
| K-nearest neighbors | emotional_frequency_score |                   -0.0982057  |                   0.0420948 |          30 |
| Logistic regression | gender                    |                    0.0130781  |                   0.0263682 |          30 |
| Logistic regression | algorithmic_adaptive      |                    0.00657895 |                   0.0215195 |          30 |
| Logistic regression | usage_time_score          |                    0.00191388 |                   0.0379429 |          30 |
| Logistic regression | emotional_frequency_score |                   -0.00661882 |                   0.0426289 |          30 |
| Logistic regression | age_score                 |                   -0.0124402  |                   0.0317675 |          30 |
| Logistic regression | algorithmic_match         |                   -0.0472887  |                   0.0337888 |          30 |
| Logistic regression | disturbing_live           |                   -0.0475678  |                   0.0333582 |          30 |
| Logistic regression | algorithmic_repeat        |                   -0.0498804  |                   0.055738  |          30 |
| Random forest       | gender                    |                    0.0625997  |                   0.0377257 |          30 |
| Random forest       | algorithmic_repeat        |                    0.0365231  |                   0.0568945 |          30 |
| Random forest       | age_score                 |                    0.021252   |                   0.0198259 |          30 |
| Random forest       | usage_time_score          |                    0.00729665 |                   0.0354954 |          30 |
| Random forest       | disturbing_live           |                    0.00239234 |                   0.0155594 |          30 |
| Random forest       | emotional_frequency_score |                   -0.00227273 |                   0.0231789 |          30 |
| Random forest       | algorithmic_match         |                   -0.0106061  |                   0.0296926 |          30 |
| Random forest       | algorithmic_adaptive      |                   -0.0133174  |                   0.0204512 |          30 |

## 12. Robustness checks

The regression coefficient signs are compared under conventional and HC3 robust standard errors in `outputs/tables/robustness_classical_vs_hc3.csv`. The main conclusions should rely on effect sizes, uncertainty intervals, and the observational design rather than on a binary significance threshold. The ML results include cross-validation dispersion, and the binary disturbing-live-content group comparison excludes only the non-comparable prefer-not-to-say category.

| term                      |   hc3_coefficient |   hc3_p_value |   classical_coefficient |   classical_p_value | sign_agreement   |
|:--------------------------|------------------:|--------------:|------------------------:|--------------------:|:-----------------|
| const                     |         0.659709  |    0.132991   |               0.659709  |         0.10303     | True             |
| algorithmic_exposure_mean |         0.014311  |    0.897896   |               0.014311  |         0.889589    | True             |
| emotional_frequency_score |         0.264873  |    0.00203433 |               0.264873  |         0.0019176   | True             |
| usage_time_score          |         0.272834  |    0.00115811 |               0.272834  |         0.000840722 | True             |
| disturbing_live_score     |         0.0722154 |    0.588236   |               0.0722154 |         0.581761    | True             |
| age_score                 |        -0.0402015 |    0.57834    |              -0.0402015 |         0.578242    | True             |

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
