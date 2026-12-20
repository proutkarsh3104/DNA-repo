# Fusion ablation: average and MLP fusion against cross-modal attention

## What the run was
Checklist step E5. Two GPU kernels on the second account, `proutkarshalternate`, plus a CPU companion on the first:

- [`proutkarshalternate/oncobridge-e5-fusion-average`](https://www.kaggle.com/code/proutkarshalternate/oncobridge-e5-fusion-average)
- [`proutkarshalternate/oncobridge-e5-fusion-mlp`](https://www.kaggle.com/code/proutkarshalternate/oncobridge-e5-fusion-mlp)
- `fusion_readout/`: [`proutkarshtiwari/oncobridge-e5-fusion-readout`](https://www.kaggle.com/code/proutkarshtiwari/oncobridge-e5-fusion-readout), CPU

Both arms are the Stage 1 22-class notebook with the four cross-modal attention layers removed (`num_cross_layers = 0`) and the gated fusion replaced: the average arm takes the unweighted mean of the four modality embeddings, the MLP arm concatenates them and passes them through a feed-forward layer. Everything else is the main run, seed 42 included, so the split is the same one (train 5,138, val 1,101, test 1,102), and the gene gate stays in place.

## What it answers
Reviewer 5 comment 2 and part of editor comment 2: whether the cross-modal attention earns its 28M parameters, or whether a trivial fusion does the same work.

## Results (held-out test set, 22 classes)
| Fusion | Test accuracy | Macro F1 | MCC | Trainable params | McNemar vs full model |
|---|---|---|---|---|---|
| Cross-modal attention (full model) | 95.83% | 0.9488 | 0.9560 | 82,719,813 | — |
| Average | **96.10%** | 0.9523 | 0.9588 | 54,322,241 | p = 0.73 |
| MLP | 96.01% | 0.9520 | 0.9579 | 82,724,401 | p = 0.86 |
| Concatenation (existing ablation) | 95.28% | 0.9463 | 0.9502 | — | not computed |

**All four designs sit within 0.9 accuracy points and nothing here is significant.** The paired McNemar tests over the same 1,102 test tumours give p = 0.73 for the average arm (full model alone correct on 15 patients, average arm alone correct on 18) and p = 0.86 for the MLP arm (16 against 18). Neither arm may be described as an improvement on the full model, and the full model may not be described as better than either. `results/mcnemar_vs_full_model.py` recomputes both from the stored predictions in a second, and its output is saved beside it.

The comparison is like for like: the readout kernel scored the published checkpoint on this same test set on Kaggle hardware and got 95.826%, so the 95.83% baseline is measured, not quoted from the manuscript, and no hardware caveat applies. That score also settles an older question. The main run's training log prints 95.74% for this same checkpoint on this same split, so 95.74% and 95.83% were never two trainings: they are one checkpoint evaluated twice under non-deterministic inference, mixed precision across two GPUs, which moves Stage 1 accuracy by about 0.1 points. The project reports 95.83% throughout.

The honest reading is that cross-modal attention is not carrying Stage 1's accuracy. Average fusion reaches the same place with 28.4M fewer parameters, which is a finding about the architecture, not a defeat: it says the four modalities are individually informative and that their combination needs no learned interaction to classify tumour type.

## The fusion readout
`fusion_readout/` inspects the published model's fusion weights over the 1,102 test tumours.

- The weights are **near one-hot**. Mean normalised entropy is 0.025 on a scale where 1.0 is perfectly uniform and 0 is one modality taking everything; per-modality means are mRNA 0.290, methylation 0.333, CNV 0.204, mutation 0.173, each with an SD of about 0.4 and both extremes reaching 0 and 1. The model almost always routes a tumour to a single modality.
- Which modality it picks **tracks cancer type**, strongly: Kruskal-Wallis across the 22 types gives p < 1e-166 in every modality. Bladder urothelial carcinoma routes to mRNA at a mean weight of 0.982, while brain lower grade glioma and breast invasive carcinoma route to methylation at 0.988 and 0.990. Per-type means are in `fusion_readout/results/fusion_gates_by_cancer_type.csv`.
- Forcing all four weights to a uniform 0.25 in the same trained model changes **two patients of 1,102**: accuracy 95.83% to 95.64%, macro F1 0.9496 to 0.9472, predictions agreeing on 99.73% of cases. So the routing is sharp, systematic and almost free of consequence for accuracy.

## Caveats
1. One seed per arm, seed 42. Run 05 puts the seed-to-seed standard deviation of Stage 1 accuracy at 0.48 points, and re-evaluation of one checkpoint moves it by about 0.1; both are wider than every gap in the table above. That is the main reason none of these differences can be called real.
2. The concatenation row comes from the earlier ablation study, not from this run, and was not re-scored here; no McNemar is available for it.
3. The readout describes one checkpoint. Whether another seed routes tumours the same way was not tested.
4. The two trained checkpoints (331 MB each) stay on Kaggle.

## Files
- `notebook/`: both fusion notebooks as they ran
- `results/average/`, `results/mlp/`: metrics JSON, per-class test CSV, validation and test prediction arrays, full stdout
- `results/mcnemar_vs_full_model.py` and `.txt`: the paired tests and their output
- `figures/average/`, `figures/mlp/`: confusion matrix, learning curves and per-class accuracy per arm, 150 DPI as the notebooks saved them
- `fusion_readout/`: the readout notebook, its summary JSON, per-sample and per-cancer-type weight tables, stdout and figure pair
