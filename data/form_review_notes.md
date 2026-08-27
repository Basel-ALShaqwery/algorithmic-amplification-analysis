# Survey-form verification notes

The supplied Google Form screenshots and public form page were reviewed against `data/raw_survey.csv`.

## Verified form metadata

The form title displayed in the supplied link is **Algorithmic Amplification and Digital Contagion: Effects of AI-Driven Social Media Algorithms on Mental Health Outcomes Among Egyptian Youth**. The introductory text describes the survey as anonymous and voluntary, states that participants may skip questions or stop at any time, and includes a trigger warning about emotional experiences and mental well-being.

## Verified sections and response formats

| Section | Verified content | CSV correspondence |
|---|---|---|
| Demographic Information | Age, gender, education level, and country of residence | Corresponds to `age`, `gender`, `education`, `country` |
| Social Media Usage | Daily usage time, multi-select platforms, main purpose | Corresponds to `usage_time`, `platforms`, `main_purpose` |
| AI Recommendation Exposure | Three 1–5 agreement items about interest matching, feed changes based on activity, and repeated content patterns | Corresponds to `algorithmic_match`, `algorithmic_adaptive`, `algorithmic_repeat` |
| Emotional Content Exposure | Frequency, content type, reaction, and disturbing-live-content exposure | Corresponds to `emotional_frequency`, `content_type`, `reaction`, `disturbing_live` |
| Mental Health Indicators (Past 2 Weeks) | Six 0–3 frequency items ranging from not at all to almost every day | Corresponds to `mh_low_interest`, `mh_sad`, `mh_anxious`, `mh_worry`, `mh_energy`, `mh_concentrate` |
| Behavioral Effects | Five 1–5 agreement items about comparison, stress, uncomfortable scrolling, sleep, and failed reduction attempts | Corresponds to `compare_online`, `stress`, `scroll_uncomfortable`, `sleep`, `reduce_fail` |
| Final self-assessment and safety suggestions | Overall perceived mental-health effect and multi-select safety suggestions | Corresponds to `self_assessed_mh`, `suggestions` |

## Reconciliation findings

The CSV contains 30 raw columns: 29 survey-related fields plus one unlabelled export artifact, `Unnamed: 29`, which contains one non-missing value and is excluded from analysis. The six mental-health items are explicitly framed in the form as referring to the past two weeks. The two fields with one missing value in the CSV correspond to optional-looking behavioral/final responses in the screenshots; missingness was preserved rather than imputed for those items.

The form records **country of residence**, not nationality. Based on the researcher's clarification, participants are Egyptian, including Egyptians living outside Egypt. Because nationality is not a separate CSV variable, the report should state that this sample description comes from the recruitment/context information and should not imply that country of residence identifies nationality.

The survey is researcher-designed. No validated clinical instrument or formal psychological-vulnerability screening tool is identified in the form. Consequently, the analysis uses careful labels such as `mental-health symptom-item mean` and `algorithmic-exposure proxy`, and does not interpret them as diagnoses, clinical risk scores, or audited algorithmic measurements.

## Screenshot verification record

The supplied screenshots were reviewed in reading order. They show the trigger warning, demographic section, social-media usage section, AI recommendation exposure section, emotional-content exposure section, six past-two-weeks mental-health items, and five behavioral-effects items. The response scales visible in the screenshots match the CSV coding used in the analysis: AI recommendation items use 1–5 agreement responses; mental-health items use 0–3 frequency responses; behavioral-effects items use 1–5 agreement responses. The trigger-warning text states that the survey includes questions about emotional experiences and mental well-being and that participants may stop at any time.

The screenshot set does not visibly include the final overall self-assessment and safety-suggestion fields, but those fields are present in the CSV and were included as categorical/multi-response descriptive variables. No additional quantitative variables were identified that would require changing the completed statistical models.
