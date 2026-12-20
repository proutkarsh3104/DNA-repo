# Companion: what the trained gene gates actually hold

## What the run was
- Kaggle kernel [`proutkarshtiwari/oncobridge-e4-gate-readout`](https://www.kaggle.com/code/proutkarshtiwari/oncobridge-e4-gate-readout) (private, CPU, about 3 min), run 2026-12-20, first account.
- Reads the four gene-gate vectors straight out of the published Stage 1 checkpoint (`oncobridge_v7_best.pt`, the published 95.83% Stage 1 model) and replays gene selection so each gate can be attached to a gene name.
- Companion to the no-gate control in the parent folder: that run asks whether the gate changes accuracy, this one asks what the gate learned.

## Found
| Modality | Genes | Gate mean | Gate SD | Gate range | Largest logit move from init | Gates below 0.5 | Spearman gate vs gene variance |
|---|---|---|---|---|---|---|---|
| mRNA | 8,011 | 0.8175 | 0.0049 | 0.8019–0.8335 | 0.111 | 0 | +0.017 (p = 0.12) |
| CNV | 3,500 | 0.8175 | 0.0035 | 0.8051–0.8292 | 0.081 | 0 | +0.009 (p = 0.60) |
| Mutation | 2,500 | 0.8176 | 0.0021 | 0.8113–0.8283 | 0.073 | 0 | +0.038 (p = 0.058) |
| Methylation | 6,000 | 0.8175 | 0.0028 | 0.8072–0.8267 | 0.068 | 0 | +0.027 (p = 0.039) |

Gates initialise at logit 1.5, gate 0.8176. **Not one gate in any modality fell below 0.75, let alone 0.5.** The sum of learning rates over the 870 optimiser steps to the best epoch is 0.1264, so a gate logit could move by about 0.13 at most, confining any gate to roughly 0.798–0.836; closing a gene to 0.5 would need a logit move of 1.5, about twelve times what the schedule makes available. Observed moves are within that bound.

Gate value is essentially uncorrelated with gene variance in every modality (|rho| ≤ 0.04).

Replaying selection reproduces the model's gene counts in all four modalities (8,011 / 3,500 / 2,500 / 6,000). The log notes this is a necessary check, not proof that every gene identity lines up, so the named genes in `results/gate_top_bottom_genes.csv` should be read as indicative.

## Means
The gate never acts as a gate in the trained model. It applies a near-uniform multiplier of about 0.8176 to every gene, and the learning-rate schedule makes closing a gene arithmetically unreachable. That explains the no-gate control in the parent folder: replacing the gate with identity changes accuracy by about the amount a rescaling would, because that is all the gate was doing. It also means the gate cannot support any claim about the model identifying important genes.

This is a limitation of the gate as implemented, not evidence that gating is a bad idea. Reaching a gate of 0.5 would need either a far longer schedule, a higher learning rate on the gate parameters, or an initialisation closer to the decision boundary.

## Caveats
1. A readout of one checkpoint, the seed-42 run. Gates from other seeds were not inspected.
2. The maximum-movement bound uses the summed learning rate and is approximate: Adam can briefly exceed the nominal step early in training.
3. Gene identity alignment between the replayed selection and the checkpoint's column order is checked by count only.

## Files
- `notebook/oncobridge_e4_gate_readout.ipynb`: the notebook as it ran
- `results/gate_summary.json`: the table above plus the movement bound
- `results/gate_values_per_gene.csv`: every gate value with its gene and training variance
- `results/gate_top_bottom_genes.csv`: the highest and lowest gates per modality
- `results/run_log.txt`: complete stdout
- `figures/gate_distribution.{png,pdf}`
