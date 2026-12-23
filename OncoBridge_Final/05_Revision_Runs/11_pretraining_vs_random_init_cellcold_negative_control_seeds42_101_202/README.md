# Pretrained vs random-init Stage 2 on unseen cell lines (cell-cold split, three seeds each): negative control

## Status: archived, not reported
This run was not requested by any reviewer. It extends the warm-split control of [run 10](../10_pretraining_vs_random_init_matched_protocol_warm_seeds42_101_202/) to the cell-cold split, and was run to see whether the warm-split pretraining advantage carries over to unseen cell lines. It did not, and by the project owner's decision (2026-12-23) its numbers are **kept in this repository as a negative control and are not reported in the manuscript or the response letter**. The paper's pretraining claim is the warm-split result of run 10.

## What the run was
Three GPU kernels, the random-init arm on the cell-cold split at seeds 42, 101 and 202, all on `prout3104`, all run 2026-12-23 on 2x Tesla T4:

| Seed | Kernel | Minutes |
|---|---|---|
| 42 | [`oncobridge-e9-s2-randinit-cellcold-seed42`](https://www.kaggle.com/code/prout3104/oncobridge-e9-s2-randinit-cellcold-seed42) | 87.3 |
| 101 | [`oncobridge-e9-s2-randinit-cellcold-seed101`](https://www.kaggle.com/code/prout3104/oncobridge-e9-s2-randinit-cellcold-seed101) | 91.3 |
| 202 | [`oncobridge-e9-s2-randinit-cellcold-seed202`](https://www.kaggle.com/code/prout3104/oncobridge-e9-s2-randinit-cellcold-seed202) | 86.1 |

The pretrained arm is the three cell-cold runs already archived in [run 09](../09_stage2_matched_protocol_warm_cellcold_drugcold_three_seeds/). The notebook is the run-09 cell-cold arm with `PRETRAINED = False`: the Stage 1 checkpoint is never loaded (each log prints "RANDOM INIT: Stage 1 checkpoint NOT loaded"), and everything else is identical, namely the cell-cold split of 279 / 31 / 78 cell lines, the same seed, 25 + 30 epochs, early stopping off, the same 45,139,077 trainable phase-2 parameters, and selection on within-drug validation PCC. Test: 71 drugs with at least 5 samples.

## Results (cell-cold test set, 71 drugs, selection on within-drug validation PCC)

| Seed | Within-drug PCC, pretrained | Within-drug PCC, random init | Within-drug AUROC, pretrained | Within-drug AUROC, random init |
|---|---|---|---|---|
| 42 | 0.2236 | 0.2743 | 0.5894 | 0.6198 |
| 101 | 0.2156 | 0.2458 | 0.6079 | 0.6035 |
| 202 | 0.2477 | 0.2505 | 0.6131 | 0.6101 |
| **Mean ± SD** | **0.2290 ± 0.0167** | **0.2569 ± 0.0153** | **0.6035 ± 0.0125** | **0.6111 ± 0.0082** |

Pooled PCC: random init 0.9408, 0.9401, 0.9418 (0.9409 ± 0.0009) against pretrained 0.9359 ± 0.0033.

- Random init is nominally ahead on cell-cold, by 0.028 within-drug PCC (about 1.7 pretrained SDs) and 0.008 AUROC, but this is **not established**: the seed-mean paired per-drug Wilcoxon over the 71 drugs gives p = 0.13 for PCC and p = 0.35 for AUROC, and the seed ranges overlap (0.2156 to 0.2477 pretrained, 0.2458 to 0.2743 random).
- Of the nine seed pairings on within-drug PCC, two reach p < 0.05, both against random-init seed 42 (the strongest random-init run), and in the direction favouring random init. The other seven are not significant (`results/paired_tests/paired_per_drug_tests.csv`, recomputed by `paired_per_drug_tests.py` from the stored per-drug files).
- The pooled-PCC difference (random init higher by 0.005, about 1.5 pretrained SDs) is not tested here and is not a claim: pooled PCC mostly measures drug identity and does not separate arms elsewhere.

## What it rules out
The warm-split pretraining advantage (+0.111 within-drug PCC, run 10) does **not** transfer to unseen cell lines: no pretraining benefit is visible on the cell-cold split, and the point estimate leans slightly the other way. So the paper cannot say that pretraining helps on unseen cell lines, and the run adds a second, independent line to run 09's frozen-encoder finding that fine-tuning contributes nothing on cell-cold. Together they say that what pretraining adds is on cell lines seen during Stage 2 training, not on new ones.

## Caveats
1. Three seeds per arm, one split of 78 test cell lines; the null is "no difference shown", not "equivalence".
2. Per-drug values come from few cell lines per drug on the 78-line test set, so they are noisy and the paired tests have limited power.
3. The summary JSON files still carry `"arm": "partial"` and the Stage 1 `checkpoint_path`, configuration labels inherited from the run-09 notebook; the logs confirm the checkpoint was skipped.
4. `kernel-metadata_seed*.json` are the files pulled from Kaggle, with `model_sources` empty on purpose since the checkpoint is never read. Seed 42's outputs were not staged elsewhere, so they were checked against nothing but the Kaggle pull itself; seeds 101 and 202 match the staged copies byte for byte (PNGs pixel-identical, notebook sources identical).

## Files
- `notebook/oncobridge_e9_s2_randinit_cellcold_seed{42,101,202}.ipynb` and `notebook/kernel-metadata_seed{42,101,202}.json`: as pulled from Kaggle
- `results/randinit_cellcold_seed{42,101,202}/`: summary JSON and CSV, full results and per-epoch history, per-drug metrics for both selection rules, test predictions (`preds`, `targets`, `drug_ids`, `cell_ids`, `drug_names`), `run_log.txt`
- `results/paired_tests/`: `paired_per_drug_tests.py`, its output, the nine pairings for PCC and AUROC, and per-seed means and SDs
- `figures/e8_val_curves_cell_cold_seed{42,101,202}_randinit.{png,pdf}`: validation curves
