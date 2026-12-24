# Stage 2 clinical-response test on real TCGA patients: negative control, not reported

## Status: archived, not reported
Run on 2026-12-24 as a possible Stage 2 external check. It came out at chance, and by the project owner's standing decision it is **kept in this repository as a negative control and is not reported in the manuscript or the response letter**. It also supports the standing rule that the paper makes no therapy-recommendation claim: the model predicts cell-line IC50, not patient response.

## What the run was
Kaggle kernel [`proutkarshalternate/oncobridge-clinical-extval`](https://www.kaggle.com/code/proutkarshalternate/oncobridge-clinical-extval), CPU, 9.3 minutes, last run 2026-12-24 03:06 UTC, account `proutkarshalternate`. Inputs: dataset `proutkarshalternate/tcga-clinical-drug-response-extval`, `proutkarshtiwari/smiles2-training-data`, and the output of the run-07 partial kernel `proutkarshalternate/oncobridge-e6-ft-depth-partial` (kernel source) for the Stage 2 checkpoint. The Stage 2 model scored is the warm seed-42 partial arm, the model run 07 archives (loaded with 0 missing and 0 unexpected keys).

TCGA's clinical drug tables give the drug administered and best recorded response. Restricted to the 74-drug panel and to patients with all four omics layers: **1,059 patient-drug pairs, 827 patients, 13 drugs**. Patient omics were quantile-mapped per gene onto the CCLE distribution the Stage 2 head was trained on. Responder = complete or partial response; non-responder = stable or progressive disease. Metric: within-drug AUROC of predicted sensitivity against clinical response.

## Result
| | within-drug AUROC |
|---|---|
| All pairs, 7 drugs with n at least 20 | 0.493 mean, 0.500 weighted |
| Patients never in Stage 1 (406 pairs) | 0.504 |
| Stage 1 held-out test patients only (129 pairs) | 0.553 |
| Permutation null (2,000 shuffles) | 0.500 ± 0.021, p = 0.50 |

Per drug: cisplatin 0.483 (n = 386), gemcitabine 0.485 (214), paclitaxel 0.526 (209), docetaxel 0.542 (114), epirubicin 0.575 (35), vinorelbine 0.563 (28).

## What it rules out
The model's predicted cell-line sensitivity does not rank real patients by clinical response here: at chance on every drug and subset, including patients the model never saw. So no claim that Stage 2 predicts clinical response, or recommends therapy, can be made from this model. It is not a harness failure: predicted distributions match CCLE to three decimals, the checkpoint loads exactly, and predictions vary across patients (within-drug SD 0.2 to 1.2 ln units).

## Caveats
1. Clinical response labels are coarse and small per drug (the largest drug has 386 pairs, most have far fewer), so the test has limited power for small effects; the null is at chance with a tight permutation interval rather than a small positive.
2. Verified by pulling the kernel's notebook and outputs fresh from Kaggle: the result files match the staged copies byte for byte and the notebook source matches `run_clinical_test.py`. Embeddings (`patient_embeddings_ccle_qmap.npy`, 6 MB) were left on Kaggle.

## Files
- `notebook/oncobridge_clinical_extval.ipynb`, `notebook/kernel-metadata.json`: as pulled from Kaggle
- `results/results_ccle_qmap.json`, `results/predictions_ccle_qmap.npz`, `results/run_log.txt`
- `data/`: the clinical patient-drug pair tables from the project's working folder (`clinical_pairs.json`, `clinical_pairs_usable.json`, `tcga_clinical_pairs.json`). The patient omics matrices (`clinical_matrices.npz`, 39 MB) are not committed.
