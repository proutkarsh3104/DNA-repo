# Revision data checks: C1, C2, C3

CPU-only run for the BSPC major revision, 19 December 2026.
Kaggle kernel: [`proutkarshtiwari/oncobridge-data-checks-c1-c2-c3`](https://www.kaggle.com/code/proutkarshtiwari/oncobridge-data-checks-c1-c2-c3) (private, no GPU, internet off).
Total runtime 3.1 minutes.

Inputs attached to the run:

- `proutkarshtiwari/multi-omnics-data` (raw Xena matrices, for the missingness audit)
- `proutkarshtiwari/multi-omnics-data-muationmrnacnvmethyl-idgene` (processed Stage 1 labels)
- `proutkarshtiwari/smiles2-training-data` (the nine IC50 split files)
- kernel output of `proutkarshtiwari/smiles-traininng-2-v1` (saved per-drug metrics of the warm Stage 2 run)

Files here: the notebook that ran, its full log (`results/run_log.txt`) and the six result CSVs, under `notebook/` and `results/`.

These are findings. None of the claim decisions they bear on have been settled yet.

---

## C2 — patient-level deduplication and cell-cold split identifiers

Closes Reviewer 3 comment 6, Reviewer 5 comment 3, and the sample-independence half of the
associate editor's first point.

**Asked.** The pipeline truncates TCGA barcodes to 15 characters. Characters 1 to 12 identify the
patient; characters 14 and 15 are the sample-type code. The reviewers asked whether that guarantees
patient independence, whether any patient enters two subsets, and for the cell-cold split
identifiers to be published.

**Found.**

| metric | value |
|---|---|
| samples in the final Stage 1 dataset | 7,912 |
| distinct 15-character sample ids | 7,912 |
| distinct 12-character patient ids | 7,912 |
| patients contributing more than one sample | 0 |
| sample type 01, primary solid tumour | 7,551 |
| sample type 06, metastatic | 361 |
| matched normals | none |

Replaying the Stage 1 split (stratified 70/15/15, seed 42, min class 10, 7,903 samples) gives
train 5,532, val 1,185, test 1,186, with zero shared patient ids between any pair of partitions.

The cell-cold split holds 388 cell lines: 279 train, 31 val, 78 test, pairwise overlap zero.
`results/c2_cellcold_split_identifiers.csv` lists every line with its partition, DepMap ModelID, COSMIC id,
cancer type and pair count, and is ready to serve as supplementary material.

**Means.** Truncating at 15 characters rather than 12 did not cost patient independence on this
cohort, because a sample only survives the four-modality intersection once, so no patient has a
second sample to place in another split. Patient-level and sample-level deduplication are identical
here. The reviewers' concern is a documentation gap, not a data fault. Stage 1 does not need
re-splitting or re-running.

## C1 — per-drug metrics with drug-mean and drug-only baselines

Closes Reviewer 3 comment 4, Reviewer 4 technical comment 3, and the associate editor's
baseline demand.

**Asked.** Report macro-averaged per-drug metrics alongside the pooled ones, and add drug-only and
drug-mean baselines, on the grounds that a high pooled correlation can come almost entirely from
between-drug differences in mean response.

**Found.** All baselines were fitted on training pairs only. `drug_mean` predicts each drug's
training-mean ln IC50 for every cell line; `drug_only` is least squares on drug identity alone,
which reduces to the same thing, so the two coincide and both are reported because both were asked
for by name.

| | drug-mean baseline | OncoBridge |
|---|---|---|
| warm pooled PCC | 0.9325 | 0.9423 |
| warm pooled SCC | 0.8913 | 0.9110 |
| warm RMSE | 0.9583 | 0.9127 |
| cell-cold pooled PCC | 0.9388 | 0.9368 |
| macro per-drug PCC | undefined | 0.2965 warm |
| macro per-drug AUROC | 0.5 by construction | 0.6097 warm |

A cell-mean baseline, the mirror image, reaches pooled PCC −0.0390 on warm.

The cause is in the data. Across warm training pairs the per-drug mean responses have standard
deviation 2.27 (range −5.34 to +4.21), while the per-cell-line means have standard deviation 0.69
(range −2.17 to +1.92). A pooled correlation over drug-cell pairs therefore tracks drug identity
far more than cell-line identity.

**Means.** Pooled PCC on this task is close to fully explained by drug identity, and on the
cell-cold split the trivial baseline is marginally ahead of the model. Any comparison of the pooled
figure against published baselines is therefore not evidence of cell-line-level predictive skill,
and the reviewers will reach this conclusion themselves if the paper does not state it.

What the baseline cannot do is rank cell lines within a drug: a prediction that is constant per drug
has no within-drug correlation at all. OncoBridge reaches a macro per-drug PCC of 0.2965 and
per-drug AUROC of 0.6097 on the warm split, and a lower RMSE than the baseline. Within-drug
performance is where the model's real, and modest, signal lies.

Only the warm run's per-drug file survived on Kaggle, since the three split modes appear to have
been successive runs of one kernel. Regenerating the cell-cold per-drug table would need a short
GPU inference pass.

## C3 — missingness before imputation

Closes Reviewer 3 comment 1 and the preprocessing half of the editor's first point.

**Asked.** Confirm that imputation, normalisation, variance filtering and feature selection were
fitted on training data only.

**Found.** Measured on the raw matrices, before any imputation:

| modality | rows x columns | missing |
|---|---|---|
| mRNA | 20,531 x 11,069 | 1.7483% |
| CNV | 24,776 x 10,845 | 0.0000% |
| Mutation | 40,543 x 9,104 | 0.0000% |
| Methylation 450K | leading 20,000 of ~485,000 probes x 9,664 | 0.1336% |

**Means.** Variance filtering and every scaler are already fitted on training indices only, and the
Stage 2 scalers on training cell lines only, so that half of the comment is answered by a code
excerpt. Imputation genuinely is fitted on the full matrix, but it reaches under 2% of mRNA values
and about 0.13% of methylation values, and the CNV and mutation fill rules never fire because
neither matrix has a single missing value. The constants used there, 0 for diploid and 0 for
wildtype, carry no information between samples in any case. The exposure is small enough to state as
a limitation with the figure attached rather than to re-run Stage 1 for.
