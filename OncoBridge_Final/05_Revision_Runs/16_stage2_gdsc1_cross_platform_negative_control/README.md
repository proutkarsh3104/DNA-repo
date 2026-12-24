# Stage 2 cross-platform prediction on GDSC1: negative control, not reported

## Status: archived, not reported
Run on 2026-12-24 as a possible Stage 2 external check. It adds no claimable result, and by the project owner's standing decision it is **kept in this repository as a negative control and is not reported in the manuscript or the response letter**.

## What the run was
Kaggle kernel [`proutkarshalternate/oncobridge-gdsc1-extval`](https://www.kaggle.com/code/proutkarshalternate/oncobridge-gdsc1-extval), CPU, 5.5 minutes, last run 2026-12-24 03:11 UTC, account `proutkarshalternate`. Inputs: dataset `proutkarshalternate/gdsc1-external-eval`, `proutkarshtiwari/smiles2-training-data`, and the run-07 partial kernel `proutkarshalternate/oncobridge-e6-ft-depth-partial` for the Stage 2 checkpoint (the warm seed-42 partial arm, as in run 07).

The model, trained on GDSC2 only, was asked to predict GDSC1 ln(IC50) for 4,641 measurements over 386 cell lines and 36 drugs. GDSC1 is an earlier screening version of the same resource on the same CCLE cell lines, so it tests the assay, not new biological material.

## Result
| Stratum | n pairs | drugs | within-drug PCC | within-drug AUROC |
|---|---|---|---|---|
| All GDSC1 measurements | 4,641 | 33 | 0.273 | 0.606 |
| Cell-line/drug pairs absent from GDSC2 | 1,948 | 27 | 0.067 | 0.529 |
| Absent pairs on cell-cold test cell lines | 390 | 6 | -0.125 | 0.408 |
| *Experiment-to-experiment ceiling on the shared pairs* | *2,693* | *28* | *0.390* | *0.658* |

## What it rules out
Across all GDSC1 measurements the model reaches about 70% of the experiment-to-experiment ceiling, but that figure is carried by pairs whose GDSC2 counterpart was in training. Where the exact cell-line/drug combination was never measured in GDSC2 the signal is gone (0.067, AUROC 0.529). That repeats what the cell-cold runs ([run 09](../09_stage2_matched_protocol_warm_cellcold_drugcold_three_seeds/), [run 11](../11_pretraining_vs_random_init_cellcold_negative_control_seeds42_101_202/)) showed about unseen cell lines and adds no new claim. It therefore cannot be used as independent external validation of Stage 2.

## The reproducibility yardstick (also not reported)
`results/per_drug_experiment_ceiling.csv` holds the GDSC1-versus-GDSC2 agreement of the same cell line and drug (within-drug PCC 0.3725 and AUROC 0.6462 over 2,555 shared pairs and 26 drugs, against the model's own 0.3958 ± 0.0322 and 0.6822 ± 0.0186 on the same drugs). It is a property of two public datasets rather than a model result and was dropped from the paper by the project owner's decision; it is archived here only because it is an output of the run.

## Caveats
1. Verified by pulling the kernel's notebook and outputs fresh from Kaggle: the five result files match the staged copies byte for byte and the notebook source matches `run_gdsc1_test.py`. The cell-line embeddings (`cellline_embeddings.npy`, 3 MB) were left on Kaggle.
2. `data/gdsc1_eval.parquet` is the evaluation table the kernel read from the dataset `proutkarshalternate/gdsc1-external-eval`.

## Files
- `notebook/oncobridge_gdsc1_extval.ipynb`, `notebook/kernel-metadata.json`: as pulled from Kaggle
- `results/`: `results_gdsc1.json`, `gdsc1_predictions.csv`, `per_drug_gdsc1_all.csv`, `per_drug_gdsc1_unseen_pairs.csv`, `per_drug_experiment_ceiling.csv`, `run_log.txt`
- `data/gdsc1_eval.parquet`
