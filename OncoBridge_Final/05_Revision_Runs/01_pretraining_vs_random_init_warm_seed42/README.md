# Pretrained vs random-init Stage 2 control (warm split, seed 42)

> **Superseded.** The matched rerun of this control, with full epoch budget and checkpoint selection on within-drug validation PCC, is [run 10](../10_pretraining_vs_random_init_matched_protocol_warm_seeds42_101_202/). It reverses the non-significant per-drug result below: within-drug PCC 0.2793 ± 0.0279 for random init against 0.3906 ± 0.0248 for pretrained (three seeds each, non-overlapping ranges), with the paired per-drug tests favouring pretraining in all nine seed pairings. Read this folder as the 2026-12-18 single-seed result under a selection rule that disadvantaged the pretrained arm, not as evidence against transfer. This folder is kept as run on 2026-12-18; the pretrained arm here was selected at Stage 2 epoch 1 by the pooled-PCC rule.

## What the run was
- Kaggle kernel `proutkarshtiwari/oncobridge-pretraining-control` (private), run 2026-12-18 on 2x Tesla T4, about 2.5 h in total.
- Notebook: `notebook/oncobridge_pretraining_control.ipynb`, exactly as it ran.
- Inputs: dataset `proutkarshtiwari/smiles2-training-data`; Stage 1 checkpoint `proutkarshtiwari/oncobridgev7-95-74acc` (`oncobridge_v7_best.pt`).

## What it answers
- Reviewers' request for a control that separates the effect of TCGA pretraining from the Stage 2 architecture (pretrained encoder vs the same model from random initialisation).
- Reviewer 3's request for a GDSC2-only model: the random-init arm never sees TCGA weights. Caveat: the gene panels were still selected on TCGA, so this arm is TCGA-weight-free, not fully TCGA-free.

## How the two arms differed
Only in whether the Stage 1 backbone checkpoint is loaded. Everything else is shared: seed 42, same warm splits, same batch order, same epoch budget, learning rates and early-stopping rule.

## Relation to `03_Stage2_Drug_Response`
This is `03_Stage2_Drug_Response/stage2_warm_split.ipynb` with one change: the backbone checkpoint load is made conditional so the notebook trains both arms in turn, with an explicit seed (the original set none).

## Results (warm test set, 60 drugs with at least 5 samples)
| Arm | Pooled PCC | Avg per-drug PCC | Avg per-drug AUROC | RMSE | R2 | Epochs (S1 + S2) | Minutes |
|---|---|---|---|---|---|---|---|
| Pretrained | 0.9453 | 0.2930 | 0.6142 | 0.8730 | 0.8916 | 19 + 11 | 51.6 |
| Random init | 0.9433 | 0.2515 | 0.5898 | 0.8823 | 0.8892 | 25 + 28 | 97.9 |

- The pretrained arm reproduces the published warm-split result (0.9453 here vs 0.9423 in the paper), so the pipeline is sound.
- Pooled PCC is near-identical between arms: on this task it is dominated by between-drug variance and cannot separate a pretrained from a random backbone.
- The per-drug difference is **not significant**: pretrained is better on 30 of 60 drugs, median paired delta +0.0070, Wilcoxon p = 0.48. Per-drug swings are large in both directions (`results/per_drug_paired_delta.csv`).
- Pretraining roughly halves the epochs and wall time needed to reach the same place. This is the defensible benefit.

## Caveats
1. **One seed only.** No dispersion; multi-seed reruns are needed for error bars.
2. **Checkpoint selection used pooled validation PCC** in both arms, the metric that cannot distinguish them. The pretrained arm's selected model is its Stage 2 epoch 1 checkpoint. Any rerun should select on per-drug validation PCC (or report both).

## Files
- `results/pretraining_control_results.json`: full results, per-epoch histories, config
- `results/pretraining_control_comparison.csv`: the table above
- `results/per_drug_metrics_pretrained.csv`, `results/per_drug_metrics_random_init.csv`: per-drug metrics per arm
- `results/per_drug_paired_delta.csv`: per-drug PCC, pretrained minus random init
- `figures/pretraining_control_summary.{png,pdf}`, `figures/control_readout.{png,pdf}`
