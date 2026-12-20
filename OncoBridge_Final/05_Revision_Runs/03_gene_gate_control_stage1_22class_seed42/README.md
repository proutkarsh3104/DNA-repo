# Gene-gate control: Stage 1, 22 classes, seed 42

## What the run was
- Kaggle kernel [`proutkarshalternate/oncobridge-e4-stage1-nogate`](https://www.kaggle.com/code/proutkarshalternate/oncobridge-e4-stage1-nogate) (private, 2x Tesla T4, internet on), run 2026-12-19 22:51 to 2026-12-20 05:25 UTC, about 6.5 h. Executed on the second Kaggle account (`proutkarshalternate`); the input dataset is still `proutkarshtiwari/multi-omnics-data-muationmrnacnvmethyl-idgene`.
- Checklist step E4.
- `notebook/oncobridge_e4_stage1_nogate.ipynb` is the notebook as it ran. It is the Stage 1 22-class classifier of `02_Stage1_Cancer_Classification/stage1_22class_testset_true_MAIN_RESULTS.ipynb` with one change: the learned gene-importance gate is replaced by identity (`use_gene_gate = False`). Seed 42, so the stratified 70/15/15 split is the same one the main run used (train 5,138, val 1,101, test 1,102).
- Kaggle keeps no output log beyond the kernel page, so `results/run_log.txt` is the full stdout, extracted from the kernel log. The notebook is stored without outputs, as Kaggle serves it.

## What it answers
Reviewer 5 comment 1 and part of editor comment 2: whether the gene-importance gate earns its place, or whether the reported accuracy would stand without it. The two arms differ in that component alone; every other setting, the data, the split and the seed are shared.

## Results (held-out test set, 22 classes)
| Arm | Test accuracy | Weighted F1 | Macro F1 | MCC | Epochs run | Trainable params |
|---|---|---|---|---|---|---|
| Gate (main run) | 95.83% | 0.9581 | 0.9488 | 0.9560 | 105, early stop | 82.7M |
| No gate (this run) | 96.19% | 0.9612 | 0.9550 | 0.9598 | 140, no early stop | 82,699,802 |

Validation for this arm: accuracy 95.46%, weighted F1 0.9537, macro F1 0.9489, MCC 0.9521.
Per-class precision, recall and F1 are in `results/e4_per_class_test_nogate_seed42.csv`; raw probabilities and labels for both val and test are in the two `.npz` files, so any further metric can be recomputed without the GPU.

The gated figures are the project's standing Stage 1 numbers for the published checkpoint. That checkpoint has been scored more than once: its training log prints 95.74% and the later readout kernel scored the same file on the same split at 95.826% with macro F1 0.9496. Those are not separate trainings, only non-deterministic inference, mixed precision over two GPUs, which moves Stage 1 accuracy by about 0.1 points. Read every gap below against that noise floor as well as against the seed-to-seed spread.

Removing the gate is slightly ahead on every metric reported here. **This does not establish that removing the gate is better.** Each arm is a single run at one seed, and a gap of 0.36 points of accuracy, four test tumours out of 1,102, is well inside both the 0.48-point seed-to-seed standard deviation measured in run 05 and the roughly 0.1-point evaluation noise. The finding is that the gate is not carrying the result: accuracy does not depend on it. Whether identity is genuinely better cannot be answered without repeated seeds per arm.

Esophageal carcinoma is the only class below 85% accuracy in this arm, against two in the gated main run (esophageal and cervical).

## Companion run: what the gates hold
`gate_readout/` reads the gene gates out of the published checkpoint. Every gate in all four modalities sits at about 0.8176, the initialisation value; none falls below 0.75, and the learning-rate schedule allows a logit move of only about 0.13, where closing a gene to 0.5 would need 1.5. The gate therefore applies a near-uniform rescaling rather than selecting genes, which is the likely reason replacing it with identity costs nothing. See `gate_readout/README.md`.

## Caveats
1. **One seed per arm.** No dispersion, no significance, no error bars.
2. The no-gate arm ran all 140 epochs without triggering early stopping, while the gated main run stopped at 105. The two arms therefore had different training lengths, which is a consequence of the same early-stopping rule rather than a choice, but it is a difference beyond the gate itself.
3. The trained checkpoint (`oncobridge_v7_e4_nogate_seed42_best.pt`, 331 MB) stays on Kaggle; it is too large for the repository.

## Files
- `results/e4_metrics_nogate_seed42.json`: full metric set, config and class list
- `results/e4_per_class_test_nogate_seed42.csv`: per-class test metrics
- `results/e4_test_predictions_nogate_seed42.npz`, `results/e4_val_predictions_nogate_seed42.npz`: probabilities and labels
- `results/run_log.txt`: complete stdout of the run
- `figures/confusion_matrix_v7.png`, `figures/learning_curves_v7.png`, `figures/per_class_accuracy_v7.png`: the run's own figures, 150 DPI as the notebook saved them, not the 300 DPI manuscript pair
