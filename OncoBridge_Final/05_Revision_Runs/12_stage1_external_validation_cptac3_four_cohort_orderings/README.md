# Stage 1 external validation on CPTAC-3 (four cohort orderings)

## Status: reported
This is the paper's external validation of Stage 1. It is reported in the manuscript and the response letter. The reported figures are the **mean over four cohort orderings** (below); the single-ordering and deterministic-variant figures are superseded and are kept in this folder only as sensitivity files.

## What the run was
The paper's Stage 1 model, unchanged and not retrained (Kaggle model `proutkarshtiwari/oncobridgev7-95-74acc`, `oncobridge_v7_best.pt`), scored on **1,344 CPTAC-3 primary tumours** it has never seen, from the GDC. Inference only, on CPU in the project container on 2026-12-24 (about 8 minutes per scoring); no Kaggle kernel and no GPU. The checkpoint is confirmed to be the paper's own model: its four gene-gate vectors match the E4 gate readout exactly (8,011 / 3,500 / 2,500 / 6,000 genes, 22-class head, maximum absolute difference 0.000000 on the mRNA gate), and the harness reproduces the published held-out figure, **95.83% / macro F1 0.9496 / MCC 0.9560** on the 1,102-patient test set (`results/reproduction.json`).

## What it answers
R3-7 (external validation), R5-6 (independent cohorts and the platform harmonisation rules) and the associate editor's cross-cohort point (ED-5b). It is the first evaluation of Stage 1 on patients, platforms and sites outside TCGA.

## The cohort
CPTAC-3 holds 1,866 cases, of which 1,745 carry all four molecular layers, all open access. The 1,344 primary tumours in types that the paper's 22 classes include are: uterine endometrioid 235, lung adenocarcinoma 226, kidney clear cell 223, melanoma 148, stomach 145, pancreatic 140, head and neck 110, lung squamous 108, kidney papillary 9. No patient or sample is shared with TCGA. A sweep of every GDC project with 50 or more cases carrying all four layers returns 37 projects, 31 of them TCGA; CPTAC-3 is the only usable external one.

## Harmonisation (what R5-6 asks to be specified)
1. Gene panels are taken from the trained model itself; 95.3 to 96.3% of each panel is present in the CPTAC-3 annotation, the rest being symbol aliases (mRNA 7,666 of 8,011, copy number 3,335 of 3,500, mutation 2,408 of 2,500, methylation 5,735 of 6,000 by symbol).
2. Expression: GDC STAR counts as log2(TPM + 1).
3. Methylation: EPIC and EPIC v2 beta values averaged to gene level over probes within 5 kb of the gene, 199,178 probes covering 5,733 of the 6,000 panel genes.
4. Copy number: ASCAT integer calls from WGS, centred on each sample's own median ploidy and thresholded to the paper's ordinal scale.
5. Mutation: masked somatic MAFs reduced to a binary non-silent indicator per gene.
6. Cross-platform step: for each gene independently, the external **samples** are ranked and each is given the value at the same percentile of that gene's distribution in the TCGA training cohort; the training scalers are then applied. Genes are not reordered. No labels are used.

Sanity checks before any scoring: marker genes behave correctly in every class (melanoma markers +2.6 SD in melanoma, squamous markers +2.1 in head and neck), and class centroids correlate 0.88 (expression), 0.91 (methylation) and 0.95 (copy number) between the cohorts, with nearest-centroid matching recovering 8 or 9 of the 9 classes in every layer.

## Results: mean over four cohort orderings

The rank step breaks ties within a gene by the order of the cohort (discrete copy-number values and constant columns tie), so the scoring was run on four orderings of the same 1,344 tumours: the original case order and three random permutations (seeds 7, 13, 29).

| Ordering | 22-class accuracy | Nine types present | Macro F1 (22) | Macro F1 (nine) |
|---|---|---|---|---|
| Original order | 78.27% | 89.73% | 0.7953 | 0.8339 |
| Permuted, seed 7 | 78.12% | 88.47% | 0.7997 | 0.8240 |
| Permuted, seed 13 | 78.57% | 88.99% | 0.8163 | 0.8549 |
| Permuted, seed 29 | 78.35% | 88.99% | 0.7949 | 0.8303 |
| **Mean ± SD (n = 4)** | **78.33 ± 0.19%** | **89.04 ± 0.52%** | **0.802 ± 0.010** | 0.836 ± 0.013 |

`results/orderings/summarise_orderings.py` recomputes every row from the stored logits (and asserts agreement with the JSONs) and writes `ordering_summary.csv`. The mean over the nine present types is 89.04% from the unrounded values; averaging the four rounded figures gives 89.05%, so either may be quoted as the same number to one decimal place.

The two columns, so they are not confused: *22 classes* means the model may answer with any of its 22 trained types, including the thirteen absent from CPTAC-3; *nine types present* means the prediction is taken over only the nine types the cohort contains. Same model, same forward pass; only the set of admissible answers differs. Chance is 4.5% and 11% respectively.

## Where the errors go
Of the 292 misclassified tumours in the original ordering, **221 (76%) are assigned to a cancer type CPTAC-3 does not contain** (bladder 59, breast 40, liver 28, colon 23, prostate 22), recomputed from the stored confusion matrix. The model is not mainly confusing the nine present types with each other; it is sending a minority of tumours to types outside the cohort, which is why the restricted figure is reported beside the 22-class one. Precision over the nine present types is 0.937 against recall 0.783 (micro-averaged over those labels; predictions onto the thirteen absent types count as misses for the true class, not as false positives). Macro precision is 0.868 and weighted 0.942. The errors fall on the largest training classes (bladder 402, prostate 485, breast 646), so a low-training-sample explanation for the 22-class figure is wrong and is not made.

Per-class recall, original order: head and neck 0.964, melanoma 0.939, kidney clear cell 0.865, uterine endometrioid 0.834, lung adenocarcinoma 0.757, lung squamous 0.639, pancreatic 0.614, stomach 0.600, kidney papillary 0.556 (9 cases). The two weakest large types are stomach (0.600) and pancreas (0.614, the second smallest training class at 168 samples).

## What this does and does not show
- A model trained on TCGA ranks tumours of nine cancer types from a different consortium, platforms and sites far above chance (89% against 11% on the nine present types, 78% against 4.5% over all 22), with processing-route and new-cohort effects separated in runs 13 and 14.
- The strict 22-class accuracy is 78.3%, not 95.8%; the figures are not interchangeable.
- Nine of the 22 types are tested, so this is not a pan-cancer external validation. The cohort has nine kidney papillary cases, so that row carries no weight.
- The ordering SD is a property of the harmonisation's tie-breaking on one fixed cohort, not a sampling interval over patients.

## Files
- `scripts/`: `pull_reduce.py`, `pull_cnv_raw.py`, `assemble.py` (GDC download and matrix assembly), `run_external_inference.py`, `run_v2.py`, `run_v3.py` (scoring; `run_v3.py` takes `--permute`), `model_v7.py`, `reproduce_test.py` (rebuilds the paper's split and reproduces 95.83%). They are archived as run, with the project container's paths.
- `data/`: `plan.json`, `cptac3_labels.json`, `meth_probe_to_panelgene.json` (the GDC case and file plan, the nine-type labels and the probe-to-gene map). The built matrices (`cptac3_matrices.npz`, 63 MB) are not committed; `assemble.py` rebuilds them from the public GDC files.
- `results/`: `cptac3_qmap.json` and `cptac3_qmap_predictions.npz` (original order), `reproduction.json`; `results/orderings/` (permuted-order JSONs, logits, log, the summary script, CSV and its output)
- `results/superseded_not_reported/`: the median-handling variant (89.06% restricted, 77.60% 22-class) and the pre-harmonisation scoring (65.40% / 84.97%). Neither is reported: the variant is superseded by the four-ordering mean, and the pre-harmonisation scoring is an abandoned preprocessing choice. Its only use is to say what the rank step is worth: about 13 points on the 22-class figure for CPTAC-3.

## Caveats
1. Verified by recomputing every metric from the stored logits (all match the JSONs to four decimals), not by a pull from Kaggle, since this run did not use Kaggle.
2. The scripts carry the project container's absolute paths and will not run elsewhere without editing them.
3. Mutation is binary and not rank-mapped. The median-handling variant (`run_v3.py --const median`) is the superseded one in `results/superseded_not_reported/`.
