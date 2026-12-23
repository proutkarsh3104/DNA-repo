# Pretrained vs random-init Stage 2, matched protocol (warm split, three seeds each)

## What the run was
Checklist step E9, the matched rerun of the original pretraining control ([run 01](../01_pretraining_vs_random_init_warm_seed42/)). Three GPU kernels, the random-init arm at seeds 42, 101 and 202, all on `prout3104`:

| Seed | Kernel | Run | Minutes |
|---|---|---|---|
| 42 | [`oncobridge-e9-s2-randinit-warm-seed42-c`](https://www.kaggle.com/code/prout3104/oncobridge-e9-s2-randinit-warm-seed42-c) | 2026-12-22 | 104.2 |
| 101 | [`oncobridge-e9-s2-randinit-warm-seed101`](https://www.kaggle.com/code/prout3104/oncobridge-e9-s2-randinit-warm-seed101) | 2026-12-22/23 | 98.2 |
| 202 | [`oncobridge-e9-s2-randinit-warm-seed202`](https://www.kaggle.com/code/prout3104/oncobridge-e9-s2-randinit-warm-seed202) | 2026-12-22/23 | 100.2 |

Each ran on 2x Tesla T4. The pretrained arm is not rerun here: it is the three warm runs already archived in [run 07](../07_finetune_depth_frozen_partial_full_warm_seed42/) (seed 42, partial arm) and [run 09](../09_stage2_matched_protocol_warm_cellcold_drugcold_three_seeds/) (seeds 101 and 202). The notebook is the run-09 warm arm with `PRETRAINED = False`, so the Stage 1 checkpoint is never loaded and nothing else differs: warm split, same seed, 25 + 30 epochs, early stopping off, the same 45,139,077 trainable parameters in phase 2, and both checkpoint-selection rules scored on test.

## What it answers
Reviewer 3's request, repeated by Reviewer 4 and the editor, for a control separating the effect of TCGA pretraining from the Stage 2 architecture (R3-2, R4-T2, editor's point 2). Run 01 could not answer it cleanly: it chose checkpoints on pooled validation PCC, a rule that cannot separate the arms and that picked the pretrained arm's Stage 2 epoch 1, a model with almost no fine-tuning. This run repeats the comparison under the protocol the paper now reports, full budget and selection on within-drug validation PCC, with three seeds in each arm.

## Results (warm test set, 60 drugs with at least 5 samples, selection on within-drug validation PCC)

| Seed | Within-drug PCC, pretrained | Within-drug PCC, random init | Within-drug AUROC, pretrained | Within-drug AUROC, random init | Pooled PCC, random init |
|---|---|---|---|---|---|
| 42 | 0.4177 | 0.2559 | 0.6842 | 0.6024 | 0.9428 |
| 101 | 0.3691 | 0.2719 | 0.6521 | 0.5939 | 0.9449 |
| 202 | 0.3851 | 0.3101 | 0.6286 | 0.6219 | 0.9444 |
| **Mean ± SD** | **0.3906 ± 0.0248** | **0.2793 ± 0.0279** | **0.6550 ± 0.0279** | **0.6061 ± 0.0144** | **0.9440 ± 0.0011** |

- **Within-drug PCC:** the pretrained arm is ahead by 0.111, about four times either arm's seed-to-seed SD, and the seed ranges do not overlap: the worst pretrained seed (0.3691) is above the best random-init seed (0.3101).
- **Within-drug AUROC:** the gap (0.049) is directional only. The seed ranges nearly touch (0.6286 pretrained against 0.6219 random at seed 202), the weakest pairing differs by 0.007, and three of nine pairings are not significant. Nothing should rest on it.
- **Pooled PCC separates nothing:** a randomly initialised backbone reaches 0.9440 ± 0.0011 against the pretrained 0.9450 ± 0.0007.
- Selecting on pooled validation PCC instead gives random-init within-drug PCC 0.2559, 0.2605 and 0.3037 (mean 0.2734); the headline rows use the within-drug rule, as in run 09.

Paired per-drug Wilcoxon signed-rank tests over the 60 drugs, within-drug PCC, every pretrained seed against every random-init seed (`results/paired_tests/paired_per_drug_tests.csv`; mean difference, p):

| | random 42 | random 101 | random 202 |
|---|---|---|---|
| pretrained 42 | +0.162, p = 0.0018 | +0.146, p = 0.0063 | +0.108, p = 0.023 |
| pretrained 101 | +0.113, p = 0.019 | +0.097, p = 0.030 | +0.059, p = 0.20 |
| pretrained 202 | +0.129, p = 0.0058 | +0.113, p = 0.016 | +0.075, p = 0.092 |

All nine pairings favour pretraining and seven of nine are individually significant at 0.05; the two that are not (pretrained 101 and 202 against random 202) are still positive. Comparing the seed-mean per-drug curves: +0.111, median +0.127, pretrained better on 39 of 60 drugs, p = 0.0036. These are uncorrected for the nine comparisons, which reuse the same drugs and seeds, so the nine p-values are descriptive.

## What it shows
Under the matched protocol the TCGA-pretrained backbone gives a within-drug ranking advantage on the warm split, which reverses run 01's non-significant result. Most of the reversal sits on the pretrained side: random init barely moved between the two protocols (within-drug PCC 0.2515 in run 01, 0.2793 over three seeds here), while the pretrained arm rose from 0.2930 in run 01 to 0.3906 ± 0.0248, because it is no longer cut off at Stage 2 epoch 1.

## Caveats
1. **The warm split only.** E8's frozen cell-cold arm ([run 09](../09_stage2_matched_protocol_warm_cellcold_drugcold_three_seeds/)) showed fine-tuning adds nothing on unseen cell lines, so this advantage concerns cell lines already seen in training. Cell-cold and drug-cold were not rerun for random init.
2. **Seed 42 was the weakest random-init run.** The earlier single-seed result (this folder's first version) put the gap at +0.135, about 5.6 times the pretrained SD; with all three random-init seeds it is +0.111, and the magnitude in that first version was overstated. Direction and non-overlap held.
3. **No mechanism claim.** Everything else is held fixed, so the gap is attributable to the initial weights, but nothing here says what the pretrained weights contribute.
4. The arm is TCGA-weight-free, not fully TCGA-free: the gene panels were still selected on TCGA.
5. Three seeds per arm. The paired tests are across drugs and seeds from one pipeline; the seed-range separation is the cleaner statement.
6. The output summary JSON files still carry `"arm": "partial"` and the Stage 1 `checkpoint_path`, configuration labels inherited from the run-09 notebook. Each run log confirms the checkpoint was skipped ("RANDOM INIT: Stage 1 checkpoint NOT loaded").
7. `kernel-metadata_seed*.json` are the files pulled from Kaggle, with `model_sources` empty on purpose, since the checkpoint is never read. The `-c` suffix on seed 42 is the third attempt at that arm: two earlier kernels on `proutkarshalternate` never had their inputs mounted and are not archived.

## Files
- `notebook/oncobridge_e9_s2_randinit_warm_seed{42,101,202}.ipynb` and `notebook/kernel-metadata_seed{42,101,202}.json`: as pulled from Kaggle
- `results/randinit_warm_seed{42,101,202}/`: summary JSON and CSV, full results and per-epoch history, per-drug metrics for both selection rules, test predictions (`preds`, `targets`, `drug_ids`, `cell_ids`, `drug_names`), `run_log.txt`
- `results/paired_tests/`: `paired_per_drug_tests.py`, its output, the nine pairings for PCC and AUROC (`paired_per_drug_tests.csv`) and the per-seed means and SDs (`seed_summary.csv`)
- `figures/e8_val_curves_warm_seed{42,101,202}_randinit.{png,pdf}`: validation curves
