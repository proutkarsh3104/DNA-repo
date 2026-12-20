# Stage 1 on repeated splits: seeds 42, 101 and 202

## What the run was
Checklist step E3. Two GPU kernels on `proutkarshtiwari`, both COMPLETE 2026-12-20, about 8 h each on Tesla T4:

- [`oncobridge-e3-stage1-seed101-full140`](https://www.kaggle.com/code/proutkarshtiwari/oncobridge-e3-stage1-seed101-full140)
- [`oncobridge-e3-stage1-seed202-full140`](https://www.kaggle.com/code/proutkarshtiwari/oncobridge-e3-stage1-seed202-full140)

Both notebooks are `02_Stage1_Cancer_Classification/stage1_22class_testset_true_MAIN_RESULTS.ipynb` with the seed changed and `patience` raised to 140, plus one added cell that saves the metrics JSON, the validation and test prediction arrays and a per-class CSV, so later tests cost no GPU. The seed drives both the stratified 70/15/15 split and weight initialisation, so each seed is a fresh split: 22 classes, train 5,138, val 1,101, test 1,102 throughout. The reported model is still the best-validation epoch.

The third split is the existing main run at seed 42, already in `02_Stage1_Cancer_Classification/`, not re-run here.

## What it answers
Reviewer 3's request for repeated runs with dispersion, and the editor's point that a single-split figure carries no uncertainty. It also answers whether the published 95.74% is an outlier.

## Results (held-out test set, 22 classes)
| Run | Epochs | Test accuracy | Weighted F1 | Macro F1 | MCC |
|---|---|---|---|---|---|
| seed 42 (main run) | 105 of 140, early stopping on | 95.74% | 0.9566 | 0.9486 | 0.9550 |
| seed 101 | 140, early stopping off | 94.92% | 0.9481 | 0.9393 | 0.9464 |
| seed 202 | 140, early stopping off | 95.64% | 0.9566 | 0.9482 | 0.9541 |
| **Across the three** | | **95.43% ± 0.45** | 0.9538 ± 0.0049 | 0.9454 ± 0.0053 | 0.9518 ± 0.0047 |

95% interval for accuracy across seeds, 94.32 to 96.55. Within-run bootstrap intervals over 2,000 resamples of the test set: 93.56 to 96.19 for seed 101, 94.37 to 96.82 for seed 202 (`results/cross_seed/e3_bootstrap_ci.csv`).

The published 95.74% is the highest of the three but sits inside the spread, so it is not an outlier. The honest way to report Stage 1 is the mean with its dispersion, naming 95.74% as the seed-42 run rather than as the result.

Seed 101 had the **highest** validation accuracy of the three, 96.46%, and the lowest test accuracy. That is ordinary split noise and is worth one sentence at most.

The pooling uses the Kaggle seed-42 run at 95.74%, not the local re-run of the same configuration at 95.83%, so all three splits come from the same hardware.

## The discarded first attempt, and why
Seeds 101 and 202 were first run with the original rule, patience 18. Both stopped early: seed 101 at epoch 26 for **70.33%** test accuracy, seed 202 at epoch 66 for **93.47%**. Kernels `oncobridge-e3-stage1-seed101` and `oncobridge-e3-stage1-seed202`; their metrics and logs are kept here under `results/first_attempt_seed101_earlystop/` and `results/first_attempt_seed202_earlystop/`.

The cause is a methods finding worth keeping. Validation accuracy on this cohort is very noisy, and with patience 18 an early spike sets a bar the model does not clear again for 18 epochs, which truncates the 140-epoch OneCycleLR schedule at an arbitrary point before the learning rate has annealed. Seed 101 stopped on a lucky validation spike of 71.21% at epoch 8. Accuracy then tracks how far the schedule got rather than how hard the split is, so reporting those three runs as a spread would have measured the stopping rule. Hence the rerun at patience 140. The figures are kept rather than dropped because the trap is real and a reader could fall into it.

## Caveats
1. **The three splits are not identically trained.** Seed 42 ran 105 of 140 epochs under the old early-stopping rule; seeds 101 and 202 ran the full 140. Rerunning seed 42 at a fixed 140 epochs would make them identical; that was judged unnecessary and was not done. State this wherever the pooled figure appears.
2. Three seeds is the minimum that yields a standard deviation; the interval above is wide.
3. The clustered significance tests Reviewer 3 asked for are not here yet. They run on the saved prediction arrays in `results/seed*_full140/`, CPU only, and will be added to this folder when done.
4. The three trained checkpoints (331 MB each) stay on Kaggle.

## Files
- `notebook/`: both notebooks as they ran
- `results/seed101_full140/`, `results/seed202_full140/`: metrics JSON, per-class test CSV, validation and test prediction arrays, full stdout
- `results/first_attempt_seed101_earlystop/`, `results/first_attempt_seed202_earlystop/`: metrics JSON, per-class CSV and stdout of the truncated runs
- `results/cross_seed/e3_cross_seed_summary.csv`: the pooled table above
- `results/cross_seed/e3_bootstrap_ci.csv`: within-run bootstrap intervals
- `figures/seed101_full140/`, `figures/seed202_full140/`: each run's confusion matrix, learning curves and per-class accuracy, 150 DPI as the notebook saved them
