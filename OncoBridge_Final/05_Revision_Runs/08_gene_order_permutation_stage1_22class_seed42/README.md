# Gene-order sensitivity: Stage 1 with permuted gene columns, seed 42

## What the run was
Checklist step E7. Kaggle kernel [`proutkarshtiwari/oncobridge-e7-gene-order-perm`](https://www.kaggle.com/code/proutkarshtiwari/oncobridge-e7-gene-order-perm) (private, first account, Tesla T4), finished 2026-12-21, about 6 h.

It is the main Stage 1 22-class run (seed 42, the same split: train 5,138, val 1,101, test 1,102; gene gate on; 140-epoch budget, patience 18) with one change: each modality's gene columns are shuffled by one fixed random permutation (`PERM_SEED` 20261221) after gene selection and scaling, and the same permutation is applied to train, validation and test. Parameter count is identical to the main model (82,719,813). The main run orders genes by variance rank, so any dependence on that ordering shows up as a loss under the permutation.

## What it answers
Reviewer 3 comment 9, both halves: whether the strided convolution that tokenises each modality exploits the order of the genes, and what the convolution's padding does to Equation 3.

## Results (held-out test set, 22 classes)
| | Main run (variance order) | Permuted order |
|---|---|---|
| Test accuracy | 95.83% | 94.83% |
| Weighted F1 | 0.9581 | 0.9482 |
| Macro F1 | 0.9488 | 0.9425 |
| MCC | 0.9560 | 0.9454 |
| Best validation accuracy | 94.73% | 94.46% (epoch 114, stopped at 132) |

The two runs agree on correctness for all but 53 of the 1,102 test tumours: the main run is right and the permuted run wrong on 32, the reverse on 21, a net of 11. **Exact McNemar p = 0.17, so the difference is not significant.** The permuted run's own bootstrap 95% interval is 93.47 to 96.10 (2,000 resamples). The predicted class differs at all on 61 tumours, which includes those where both runs are wrong in different ways. `results/mcnemar_vs_main_run.py` recomputes the test from the stored predictions and its output is saved beside it.

The 1.00-point drop is larger than the 0.48-point seed-to-seed SD from run 05, but a paired test cannot separate it from that spread, and 94.83% sits inside the three-split interval of 94.27 to 96.66. It is one run per arm. The largest per-class drops are head and neck squamous cell carcinoma (−6.8 points), stomach adenocarcinoma (−5.5) and kidney clear cell carcinoma (−5.3).

The honest reading is that performance is preserved to within roughly the seed-to-seed variation: destroying the gene ordering entirely leaves accuracy inside the range the model already shows across splits. That is not the same as saying the model is insensitive to order. The drop is a full point, larger than the 0.48-point seed SD, and the paired test is simply unable to separate it from noise on one run per arm, so no difference is established in either direction.

## Equation 3 and the padding
The tokenising convolution uses kernel 16, stride 16 and padding 8, so its output length is ⌊G/16⌋ + 1 for G genes, not the ⌈G/16⌉ written in Equation 3. I checked the arithmetic against the table below. The two agree except where G is an exact multiple of 16.

| Modality | Genes | Tokens produced | Eq. 3 gives | Genes outside every window |
|---|---|---|---|---|
| mRNA | 8,011 | 501 | 501 | 3 |
| CNV | 3,500 | 219 | 219 | 4 |
| Mutation | 2,500 | 157 | 157 | 0 |
| Methylation | 6,000 | **376** | **375** | 0 |

Methylation has exactly 6,000 genes, so it yields 376 tokens where the equation gives 375. The padding also shifts every window by 8 genes, so the last 3 mRNA genes and the last 4 CNV genes fall outside every window and are never read. In the main run these are the lowest-variance genes, variance ranks 8008 to 8010 for mRNA and 3496 to 3499 for CNV. Under the permutation they are arbitrary genes (mRNA ranks 769, 3315, 6195; CNV ranks 107, 371, 2574, 2808). The full table, including the correlation between gene position and variance rank, is `results/e7_conv_window_coverage.csv`.

## Caveats
1. One seed, one permutation, one run per arm. A different permutation might land anywhere in the spread.
2. The permuted run early-stopped at epoch 132 of 140 under patience 18, the same rule as the main run, whose stopping point is also an artefact of that rule (run 05 documents how patience 18 can truncate the schedule).
3. The unread genes are unread in both arms, so they cannot explain the difference between them; they matter only for the accuracy of the manuscript's description of the layer.
4. The trained checkpoint (331 MB) stays on Kaggle.

## Files
- `notebook/oncobridge_e7_gene_order_perm.ipynb`: the notebook as it ran
- `results/e7_metrics_geneperm_seed42.json`: full metric set, config and the window coverage block
- `results/e7_per_class_test_geneperm_seed42.csv`: per-class test metrics
- `results/e7_test_predictions_geneperm_seed42.npz`, `results/e7_val_predictions_geneperm_seed42.npz`: labels, predictions and probabilities
- `results/e7_gene_permutation_seed42.npz`: the permutation applied to each modality, so the run is reproducible
- `results/e7_conv_window_coverage.csv`: tokens and unread genes per modality
- `results/mcnemar_vs_main_run.py` and `.txt`: the paired test and its output
- `results/run_log.txt`: complete stdout
- `figures/`: confusion matrix, learning curves and per-class accuracy, 150 DPI as the notebook saved them
