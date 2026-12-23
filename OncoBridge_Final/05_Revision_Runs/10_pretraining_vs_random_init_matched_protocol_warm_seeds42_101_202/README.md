# Pretrained vs random-init Stage 2, matched protocol (warm split)

## What the run was
Checklist step E9, the matched rerun of the original pretraining control ([run 01](../01_pretraining_vs_random_init_warm_seed42/)). One GPU kernel, the random-init arm only:

| Arm | Kernel | Account |
|---|---|---|
| Random init, seed 42 | [`prout3104/oncobridge-e9-s2-randinit-warm-seed42-c`](https://www.kaggle.com/code/prout3104/oncobridge-e9-s2-randinit-warm-seed42-c) | `prout3104` |

Run 2026-12-22, 104 min on 2x Tesla T4. The pretrained arm is not rerun here: it is the three warm runs already archived in [run 09](../09_stage2_matched_protocol_warm_cellcold_drugcold_three_seeds/) (seeds 101 and 202) and [run 07](../07_finetune_depth_frozen_partial_full_warm_seed42/) (seed 42, partial arm). The notebook is the run-09 warm arm with `PRETRAINED = False`, so the Stage 1 checkpoint is never loaded and nothing else differs: warm split, seed 42, 25 + 30 epochs, early stopping off, the same 45,139,077 trainable parameters in phase 2, and both checkpoint-selection rules scored on test.

## What it answers
Reviewer 3's and the editor's request for a control separating the effect of TCGA pretraining from the Stage 2 architecture (R3-2). Run 01 could not answer it cleanly: it chose checkpoints on pooled validation PCC, a rule that cannot separate the arms and that picked the pretrained arm's Stage 2 epoch 1, a model with almost no fine-tuning. This run repeats the comparison under the protocol the paper now reports, full budget and selection on within-drug validation PCC.

## Results (warm test set, 60 drugs with at least 5 samples)
Both selection rules chose phase-2 epoch 20, so they give identical numbers.

| | Pooled PCC | Within-drug PCC | Within-drug AUROC | RMSE | R2 |
|---|---|---|---|---|---|
| Pretrained, mean of 3 seeds (run 09) | 0.9450 ± 0.0007 | 0.391 ± 0.025 | 0.655 ± 0.028 | 0.8832 | |
| Random init, seed 42 (this run) | 0.9428 | 0.2559 | 0.6024 | 0.8872 | 0.888 |
| Difference | +0.0022 | +0.135 | +0.053 | | |

- Within-drug PCC: the random-init run sits 0.135 below the pretrained mean, about 5.5 times the pretrained seed-to-seed SD, and below each pretrained seed on its own (0.4177, 0.3691, 0.3851).
- Within-drug AUROC: the gap (0.053) is under twice the pretrained SD, so this is the weaker of the two measures.
- Pooled PCC separates nothing, as in run 01.

Paired per-drug Wilcoxon signed-rank tests, random init against each pretrained run (`results/paired_tests/paired_per_drug_tests.csv`, recomputed by `paired_per_drug_tests.py` from the stored per-drug files):

| Pretrained run | Mean within-drug PCC | Mean difference | Pretrained better on | p |
|---|---|---|---|---|
| seed 42 | 0.4177 | +0.1618 | 40 of 60 drugs | 0.0018 |
| seed 101 | 0.3691 | +0.1131 | 38 of 60 | 0.0189 |
| seed 202 | 0.3851 | +0.1292 | 39 of 60 | 0.0058 |
| mean of three | 0.3906 | +0.1347 | 39 of 60 | 0.0018 |

## What it shows
Under the matched protocol the TCGA-pretrained backbone gives a within-drug advantage on the warm split, which reverses run 01's non-significant result. Most of the reversal sits on the pretrained side: random init barely moved between the two protocols (within-drug PCC 0.2515 in run 01, 0.2559 here), while the pretrained arm rose from 0.2930 in run 01 to 0.391 ± 0.025, because it is no longer cut off at Stage 2 epoch 1.

## Caveats
1. **One random-init seed.** The paired tests run across drugs within a single run, so they show the gap is consistent across drugs, not that it is stable across random-init seeds. No dispersion is available for the random-init arm; seeds 101 and 202 of this arm have not been run.
2. The advantage is a **warm-split, within-drug** result. Pooled PCC does not separate the arms, and the cell-cold and drug-cold splits were not rerun for random init.
3. The arm is TCGA-weight-free, not fully TCGA-free: the gene panels were still selected on TCGA.
4. The output summary JSON still carries `"arm": "partial"` and the Stage 1 `checkpoint_path`, which are configuration labels inherited from the run-09 notebook. The run log confirms the checkpoint was skipped ("RANDOM INIT: Stage 1 checkpoint NOT loaded") and the backbone started from random weights (82,719,813 parameters).
5. The `-c` suffix is the third attempt at this arm. Two earlier kernels on `proutkarshalternate` never had their inputs mounted and are not archived. The staged copy of the kernel metadata named `proutkarshalternate` and listed a model source; the metadata archived here is the one pulled from the kernel on `prout3104`, where the model source was dropped (the checkpoint is never read, so this has no effect on the computation).

## Files
- `notebook/oncobridge_e9_s2_randinit_warm_seed42.ipynb`, `notebook/kernel-metadata.json`: as pulled from Kaggle
- `results/randinit_warm_seed42/`: summary JSON and CSV, full results and per-epoch history, per-drug metrics for both selection rules, test predictions (`preds`, `targets`, `drug_ids`, `cell_ids`, `drug_names`), `run_log.txt`
- `results/paired_tests/`: the paired per-drug tests above and the script that produced them
- `figures/e8_val_curves_warm_seed42_randinit.{png,pdf}`: validation curves
