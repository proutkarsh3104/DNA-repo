# Stage 2 on one matched protocol: warm, cell-cold and drug-cold, three seeds each

## What this is
These are the **Stage 2 numbers the manuscript reports**, not an ablation. Utkarsh settled on 2026-12-22 that Stage 2 is reported from this protocol. Checklist step E8, with the frozen cell-cold arm filed alongside as `frozen_cellcold_seed42/`.

Why a rerun was needed: run 07 showed that training the paper's own partial fine-tuning recipe for its full budget and selecting the checkpoint on validation per-drug PCC takes the warm within-drug PCC from the submitted 0.2965 to 0.4177. The submitted cell-cold and drug-cold figures came from the old protocol (early stopping at phase-2 epoch 9, pooled-PCC selection), so they could not be set beside the matched warm figure, and Stage 2 had no seed dispersion at all. Here every split runs the same recipe at three seeds.

## The runs
Eight matched runs plus one frozen arm. Warm seed 42 is not repeated: it is the `partial` arm of run 07, already run with identical settings, and the summary below reads it from there.

| Run | Kernel | Account |
|---|---|---|
| warm, seeds 101 and 202 | `oncobridge-e8-s2-warm-seed101`, `-seed202` | `proutkarshtiwari` |
| cell-cold, seeds 42, 101, 202 | `oncobridge-e8-s2-cellcold-seed42`, `-seed101`, `-seed202` | `proutkarshalternate` |
| drug-cold, seeds 42, 101, 202 | `oncobridge-e8-s2-drugcold-seed42`, `-seed101`, `-seed202` | `proutkarshalternate` |
| cell-cold, frozen encoder, seed 42 | `oncobridge-e9-s2-frozen-cellcold-seed42` | `proutkarshalternate` |

All GPU, private, Tesla T4. A third Kaggle account, `prout3104`, now exists and runs the matched random-init arm, which will be archived separately.

Account note: the kernel-metadata files staged for the two drug-cold repeats name `proutkarshtiwari`, but their outputs were pulled from `proutkarshalternate`, where the kernels exist and are COMPLETE, and are byte-identical to the staged copies; the two kernels do not exist on `proutkarshtiwari`. The staged metadata is therefore wrong on that point and this table is the verified one.

## What was changed relative to run 07's partial arm, and nothing else
1. `SPLIT_MODE` and `SEED` set per run.
2. Output files re-tagged `e8_<split>_seed<n>`.
3. On drug-cold only, a third checkpoint-selection rule, validation within-drug AUROC (the submitted drug-cold run's own criterion), reported beside pooled PCC and per-drug PCC.
4. Test predictions now also store the cell-line identifier and drug name of every test pair (arrays `cell_ids`, `drug_names`, `drug_ids`), which run 07's files did not. **The clustered significance tests Reviewer 3 asked for (R3-8) can therefore run on these arrays with no further GPU time.**

Recipe, architecture, learning rates, Stage 1 checkpoint (`oncobridgev7-95-74acc`, `oncobridge_v7_best.pt`), data and the 25 + 30 epoch budget are unchanged. Early stopping is off. The reported checkpoint is the one with the best validation per-drug PCC; both other selections are saved.

## Results (test set, checkpoint chosen on validation per-drug PCC, mean ± SD over three seeds)
| Split | Drugs scored | Pooled PCC | Within-drug PCC | Within-drug AUROC | RMSE |
|---|---|---|---|---|---|
| Warm | 60 | 0.9449 ± 0.0007 | 0.391 ± 0.025 | 0.655 ± 0.028 | 0.883 ± 0.004 |
| Cell-cold | 71 | 0.9359 ± 0.0033 | 0.229 ± 0.017 | 0.604 ± 0.013 | 0.937 ± 0.024 |
| Drug-cold | 11 | 0.138 ± 0.087 | 0.246 ± 0.018 | 0.632 ± 0.010 | 2.466 ± 0.077 |

Per-seed values are in `results/cross_seed/stage2_matched_per_seed.csv`, and `build_cross_seed_summary.py` rebuilds every table from the per-run JSONs. Submitted figures for comparison: warm 0.9423 pooled, 0.2965 within-drug, 0.6097 AUROC; cell-cold 0.9368, 0.2200, 0.5984.

### What the three splits show
- **Pooled PCC barely moves across seeds on warm**, SD 0.0007, against 0.025 for within-drug PCC, a factor of about 35. That is run 02's baseline result seen again: pooled correlation on this task measures drug identity, not the model.
- **Seed 42 is the best of the three on warm**, as in Stage 1. The 0.4177 from run 07 is the top of the range, not its centre, and the three-seed mean of 0.391 is the figure to report.
- **Cell-cold reproduces the submitted numbers inside the seed spread** (within-drug PCC 0.229 against 0.220), so the matched protocol changes nothing there. Validation per-drug PCC peaks at phase-2 epochs 6 to 12 of 30 and then declines, against epochs 19 to 23 on warm. On seed 202 the pooled rule selected epoch 1 and that checkpoint scored a higher within-drug PCC (0.2668) than the epoch-8 one (0.2477): further fine-tuning buys nothing on unseen cell lines.
- **The warm-to-cell-cold gap is real.** Under the matched protocol within-drug AUROC falls from 0.655 ± 0.028 to 0.604 ± 0.013, and within-drug PCC from 0.391 to 0.229. The near-equality in the submitted figures (AUROC 0.6097 to 0.5984) came from a warm arm that had been stopped at epoch 9 while its validation curve was still climbing. It is not evidence that the model generalises equally to new cell lines and should not be presented as such. What holds on cell-cold is narrower: the model ranks cell lines within a drug above chance (0.604 against 0.5 for a drug-mean lookup, whose within-drug correlation is undefined). Pooled figures and absolute error do not support the model there, since the drug-mean baseline from run 02 scores 0.9388 pooled and 0.9076 RMSE against the model's 0.9359 and 0.9368.
- **Drug-cold pooled PCC is not distinguishable from zero.** It ranges from −0.10 to +0.21 depending on seed and selection rule, and its sign flips (per-seed values 0.208, 0.164, 0.041 under the matched rule; 0.208, 0.133, −0.095 under the submitted pooled rule; 0.196, 0.161, −0.035 under the AUROC rule, all in `drugcold_selection_sensitivity.csv`). The submitted 0.2245 is one draw from that range and must not be reported alone. R2 is negative in every seed under every rule, so absolute predictions on unseen drugs are worse than predicting the training mean.
- **What does survive on drug-cold** is within-drug AUROC of 0.632 ± 0.010, the tightest of the three splits and slightly above cell-cold, so the model still ranks cell lines within a drug it has never seen better than chance. The governing caveat is the sample: **eleven drugs** clear the five-sample threshold in every seed. Reviewer 3 comment 7 asks for this split by name, and it belongs in the limitations paragraph.

## Frozen encoder on cell-cold (`frozen_cellcold_seed42/`)
Same split, seed, budget and batch order as the partial cell-cold arm; phase 2 trains 2,542,721 parameters and unfreezes nothing in the backbone. Both score 71 drugs.

| Arm | Selection | Pooled PCC | Within-drug PCC | Within-drug AUROC | RMSE | Epoch |
|---|---|---|---|---|---|---|
| Frozen | pooled | 0.9401 | 0.2433 | 0.5955 | 0.9047 | 1 |
| Frozen | per-drug PCC | 0.9381 | 0.2498 | 0.6044 | 0.9251 | 9 |
| Partial, seed 42 | per-drug PCC | 0.9380 | 0.2236 | 0.5894 | 0.9210 | 6 |
| Partial, three-seed mean | per-drug PCC | 0.9359 | 0.229 ± 0.017 | 0.604 ± 0.013 | 0.9368 | |

Freezing the encoder costs nothing on unseen cell lines: the frozen arm sits inside the partial seeds' range on both within-drug metrics. Set beside run 07, where on warm the same contrast is significant (partial 0.4177 against frozen 0.3319 within-drug PCC, paired across 60 drugs, p = 0.0066), the reading is that fine-tuning the encoder improves performance only on cell lines the model has already seen, and what transfers to new cell lines is already in the pretrained encoder. This is one run per arm.

## Caveats
1. Three seeds per split is the minimum for an SD; intervals are wide.
2. The frozen cell-cold comparison is one seed per arm, so the within-drug differences are inside seed spread by construction. Only the direction of the contrast with run 07 carries weight.
3. Drug-cold rests on eleven drugs and the within-drug results there are correspondingly noisy.
4. The matched protocol differs from the submitted one in stopping rule and selection metric, so a gap against the submitted figures mixes protocol with everything else.
5. The trained checkpoints (about 347 MB each, several per run) stay on Kaggle.

## Files
- `notebook/`: the nine notebooks as they ran
- `results/<split>_seed<n>/`: per-run summary JSON and CSV, full results, per-epoch history, per-drug metrics and test predictions under every selection rule, full stdout
- `results/cross_seed/`: the per-seed table, the mean ± SD table, the drug-cold selection-sensitivity table, and the script that builds them
- `figures/`: validation curves per run, PNG and PDF
- `frozen_cellcold_seed42/`: the frozen-encoder arm, same layout
