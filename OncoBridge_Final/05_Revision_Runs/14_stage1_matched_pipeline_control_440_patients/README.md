# Stage 1 matched-pipeline control: the same 440 patients through both processing routes

## Status: reported
Reported with the CPTAC-3 external validation ([run 12](../12_stage1_external_validation_cptac3_four_cohort_orderings/)) and the processing control ([run 13](../13_stage1_tcga_processing_control_717_patients/)). Run 2026-12-24, after an audit of run 13, with the project owner's authorisation.

## What the run was
The 440 patients of run 13 that sit in the Stage 1 **training split**, scored by the same checkpoint through the **original** pipeline (the Xena training matrices, scalers fitted on the training split) and compared with their score through the external route from run 13. Nothing moves but the processing route. CPU, project container, no Kaggle kernel.

## What it answers
It measures the processing route directly, on identical patients and identical weights, rather than arguing it from two different patient sets.

## Results
| The same 440 patients | 22-class accuracy | Over the label set present |
|---|---|---|
| Original pipeline | 99.77% (439 of 440) | 99.77% |
| External pipeline | 86.82% | 95.00% |

The processing route alone costs **13.0 points** on the 22-class scale and **4.8 points** on the restricted scale. Together with run 13 and run 12 this gives the decomposition on one scale at a time: 22-class, 95.83 (paper's test set) to 86.33 (re-derived control) to 78.27 (CPTAC-3), i.e. 9.5 points for the processing route and 8.1 for the new cohort; nine types present, 95.0 (control) to 89.7 (CPTAC-3), i.e. 5.3 points for the new cohort. The two scales are not to be mixed.

## Caveats
1. **The 440 span eight of the nine cancer types, not nine.** The 80 melanoma patients of the control fall in neither the training nor the test split, so the label set of this comparison is the eight types in `classes_present` in the JSON, and "restricted" here means those eight. The 99.77 and 95.00 figures are over the same eight types in both pipelines, so the comparison is matched; the label count is the only thing to state correctly.
2. These are training-split patients, so 99.77% reflects training membership; the point of the control is the 13.0-point drop from route alone.
3. Single case ordering for the external-route scores.

## Files
- `scripts/score_440_original_pipeline.py`: the scoring script, as run
- `results/pipeline_paired_control.json`, `results/pipeline_paired_control_predictions.npz`: the metrics and logits for the original-pipeline scoring (the external-route scores are in run 13's membership CSV)
