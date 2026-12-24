# Stage 1 processing-route control: 717 TCGA patients re-derived through the external route

## Status: reported
Reported in the manuscript and letter as the control that makes the CPTAC-3 external figure readable ([run 12](../12_stage1_external_validation_cptac3_four_cohort_orderings/)).

## What the run was
717 TCGA patients in nine cancer types, whose data were re-derived from the GDC through the same pipeline as CPTAC-3 (GDC STAR counts instead of the Xena matrices, EPIC-era methylation, WGS-based ASCAT copy number, the same rank harmonisation) and scored with the unchanged Stage 1 checkpoint. CPU, project container, 2026-12-24, no Kaggle kernel. The model has seen most of these patients in training, so any drop from the published 95.83% is the processing route, not a new cohort.

## What it answers
R5-6 and R3-7: how much of the external-cohort drop is the change of data-processing route rather than the cohort. Without this control the CPTAC-3 figure cannot be interpreted.

## Results (original case order)
| Subset | n | 22-class accuracy | Nine types present |
|---|---|---|---|
| All control patients | 717 | 86.33% | 94.98% (macro F1 0.906 over nine) |
| In the Stage 1 training split | 440 | 86.82% | 95.00% |
| In the Stage 1 held-out test split | 88 | 84.09% | 96.59% |
| In neither (mostly validation) | 189 | 86.24% | 94.18% |

Each row recomputed from `results/tcga_control_split_membership.csv` and the stored logits. Training-split and test-split members score alike, so the drop is not a memorisation effect. For comparison, the same checkpoint scores 95.83% on the paper's own test set through the original pipeline. Run 14 isolates the processing route on identical patients.

## Caveats
1. A single case ordering was scored; run 12 shows the ordering moves CPTAC-3 by 0.19 points (22-class) and 0.52 points (nine types), and the control's ordering sensitivity was not measured separately beyond the median-handling variant in `results/superseded_not_reported/`.
2. Split membership is joined on the 12-character TCGA patient barcode against the reproduced seed-42 split (5,138 training, 1,102 test).
3. The built control matrices (`tcga_control_matrices.npz`, 33 MB) are not committed; the scripts in run 12 rebuild them.

## Files
- `results/tcga_control_qmap.json`, `results/tcga_control_qmap_predictions.npz`: metrics, per-class results, confusion matrix and logits
- `results/tcga_control_split_membership.csv`: per patient, the Stage 1 split, true class, both predictions and both correctness flags
- `results/superseded_not_reported/`: the pre-harmonisation scoring (80.33% / 90.10%) and the median-handling variant, not reported
