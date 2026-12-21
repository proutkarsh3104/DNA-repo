# Fine-tuning depth: frozen, partial and full, warm split, seed 42

## What the run was
Checklist step E6. Three GPU kernels, one per arm, split across both Kaggle accounts:

| Arm | Kernel | Account |
|---|---|---|
| Frozen | [`oncobridge-e6-ft-depth-frozen`](https://www.kaggle.com/code/proutkarshalternate/oncobridge-e6-ft-depth-frozen) | `proutkarshalternate` |
| Partial | [`oncobridge-e6-ft-depth-partial`](https://www.kaggle.com/code/proutkarshalternate/oncobridge-e6-ft-depth-partial) | `proutkarshalternate` |
| Full | [`oncobridge-e6-ft-depth-full`](https://www.kaggle.com/code/proutkarshtiwari/oncobridge-e6-ft-depth-full) | `proutkarshtiwari` |

All three share the warm split, seed 42, the same Stage 1 checkpoint (Kaggle model `proutkarshtiwari/oncobridgev7-95-74acc`, file `oncobridge_v7_best.pt`, the published Stage 1 model) and the same budget of 25 phase-1 plus 30 phase-2 epochs with **early stopping off**, so every arm runs its schedule to the end. They differ only in how much of the encoder phase 2 unfreezes. Each arm was checkpoint-selected two ways and both selections were scored on test: pooled validation PCC, as the submitted run used, and per-drug validation PCC, the metric that can actually distinguish arms.

## What it answers
Reviewer 3 comment 3 and Reviewer 4 technical comment 1: how much of the transferred encoder is adapted, and whether the depth of adaptation matters. It also bears on the "frozen encoder" wording, which the parameter counts contradict.

## Results (warm test set, 60 drugs, per-drug validation PCC selection)
| Arm | Phase-2 trainable params | Backbone trained | Per-drug PCC | Per-drug AUROC | Pooled PCC | RMSE | Minutes |
|---|---|---|---|---|---|---|---|
| Frozen | 2,542,721 | 0 | 0.3319 | 0.6334 | 0.9454 | 0.8775 | 81.6 |
| **Partial** | **45,139,077** | 42,596,356 | **0.4177** | **0.6842** | 0.9457 | 0.8787 | 99.2 |
| Full | 83,479,600 | 80,936,879 | 0.3498 | 0.6361 | 0.9438 | 0.8897 | 115.9 |
| Submitted run (partial, early stop, pooled selection) | — | — | 0.2965 | 0.6097 | 0.9423 | 0.9127 | — |

Under pooled selection the same ordering holds, more weakly: frozen 0.2921, partial 0.3679, full 0.3097 per-drug PCC (`results/cross_arm/e6_depth_comparison.csv` carries both selections in full).

Partial unfreezing is ahead of both neighbours on within-drug metrics, and the paired per-drug tests support it: partial against frozen gives a mean per-drug PCC difference of +0.086 (95% CI 0.029 to 0.149, 39 of 60 drugs, Wilcoxon p = 0.0066) and partial against full +0.068 (CI 0.018 to 0.122, p = 0.0090), while full against frozen is indistinguishable (+0.018, CI −0.040 to 0.075, p = 0.35). Per-drug AUROC behaves the same way. All twelve tests are in `results/cross_arm/e6_paired_per_drug_tests.csv`.

Pooled PCC separates nothing: the three arms sit at 0.9454, 0.9457 and 0.9438. That is the same point run 02 made, that pooled correlation on this task is dominated by between-drug variance.

**The 45.1M figure is confirmed.** The partial arm trains 45,139,077 parameters in phase 2, which matches the 45.1M the paper reports, so the manuscript's "frozen encoder" wording describes an arm that was not run: the submitted model unfroze most of the encoder.

## Caveats
1. **One seed per arm.** The paired tests above are across the 60 drugs within one run per arm, not across seeds. They establish that the gap is consistent across drugs in this run, not that it would survive a reseed, and this distinction must survive into any sentence written from them.
2. **The protocol differs from the submitted run**, which used early stopping and pooled selection. The submitted row is a reference point, not a fourth arm of this experiment, and the gap between it and this run's partial arm mixes protocol with everything else.
3. Warm split only. Nothing here speaks to cell-cold or drug-cold behaviour.
4. The six trained checkpoints (347 MB each) stay on Kaggle.

## Files
- `notebook/`: the three notebooks as they ran
- `results/<arm>/`: per-arm summary CSV and JSON, full results JSON, per-epoch history, per-drug metrics under both selections, test prediction arrays under both selections, full stdout
- `results/cross_arm/e6_depth_comparison.csv`: the comparison table, both selections, plus the submitted reference row
- `results/cross_arm/e6_paired_per_drug_tests.csv`: paired per-drug tests between every pair of arms, for PCC and AUROC, under both selections
- `figures/e6_val_curves_<arm>.{png,pdf}`: validation curves per arm
