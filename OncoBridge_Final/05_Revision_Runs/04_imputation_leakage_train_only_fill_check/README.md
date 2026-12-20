# Imputation leakage: how far train-only fills move the Stage 1 input

## What the run was
- Kaggle kernel [`proutkarshtiwari/oncobridge-imputation-leakage-check`](https://www.kaggle.com/code/proutkarshtiwari/oncobridge-imputation-leakage-check) (private, CPU, internet on), run 2026-12-19, 30.3 min.
- `notebook/oncobridge_imputation_leakage_check.ipynb` is the notebook as it ran; `results/run_log.txt` is its full stdout. Inputs: the raw Xena matrices (`proutkarshtiwari/multi-omnics-data`) and the processed Stage 1 matrices (`proutkarshtiwari/multi-omnics-data-muationmrnacnvmethyl-idgene`).
- Follow-up to check C3 (run 02). C3 measured how much data is missing; this run measures what difference the leak actually makes, by recomputing every fill value from the 5,138 training samples alone and comparing the resulting Stage 1 input against the published one.

## What it answers
Reviewer 3 comment 1 and the preprocessing half of editor comment 1: imputation, variance filtering and feature selection must be fitted on training data only. The published pipeline computes mRNA gene means and methylation probe medians across all samples, which is the leak. The question is its size.

## Found
The notebook first reproduces the published preprocessing exactly (max absolute error 0.0 at observed entries, and 0.0 against the all-sample fill at the gaps), so the comparison is against the real pipeline rather than a reimplementation.

**mRNA.** 1,330 of 15,816 genes carry missing values, 496,127 entries, 0.396% of the matrix. Changing the fill from all-sample to train-only moves the fill value by a median of 0.0156 log2 units, which is 0.013 training standard deviations; the worst gene, `ATP6V1G3`, moves 0.169 SD. 24 genes move more than 0.05 SD, four more than 0.1 SD, none more than 0.2 SD.

**The standardised input the model sees.** Auto-k selects 7,982 mRNA genes under either fill, and the two selected sets are identical, no gene enters or leaves. Across the 58.6M selected entries the mean absolute difference is 0.00012 SD; 2.16% of entries differ by more than 0.001 SD, 0.25% by more than 0.01 SD, and **none by more than 0.1 SD**. The figures are the same on train, val and test (test mean 0.00012 SD), so the leak does not favour the held-out data.

**Methylation.** 110,406 of 344,034 kept probes have missing values. Train-only medians move the probe value by a median of 0.00125 beta. After gene averaging, 1.15% of final entries change, by a median of 0.00012 beta among those that change, and the mean change over all entries is 6.8e-05 gene SDs. Stage 1 selects the same 6,000 methylation genes under either fill, with zero difference between the sets.

**Variance filter.** Refitting the 10% variance filter on training samples alone keeps 15,816 genes as before, with 128 genes swapping at the boundary, 64 out and 64 in. **None of the 128 is among the 7,982 genes Stage 1 actually uses.**

## Means
The leak is real and should be stated, but it is numerically inert on this dataset: the feature sets are identical under either fitting rule, and the input values move by about 0.0001 standard deviations on average, with no entry moving more than a tenth of a standard deviation. Re-running Stage 1 under train-only fits would not change the model's input in any way that could change its accuracy. This supports stating the exposure as a limitation with these figures attached rather than re-running Stage 1, and the numbers here are strong enough to answer the comment directly.

## Caveats
1. The quantities measured are differences in the model's *input*, not a re-trained model. No arm was trained under train-only fills, so the argument is that the input is unchanged, not that a retrained model scored the same.
2. Auto-k selects 7,982 mRNA genes here against 8,011 in the main run log, a difference that comes from the gene-ordering tie-break, not the fill rule; both fills give the same 7,982 within this run, which is the comparison that matters.
3. CNV and mutation are not examined: C3 established that neither matrix has a single missing value, so no fill rule can fire.

## Files
- `results/imputation_leakage_results.json`: every figure above, machine-readable
- `results/mrna_fill_delta_per_gene.csv`: per-gene fill shift, raw and in training SDs
- `results/meth_fill_delta_per_probe.csv`: per-probe median shift, all 344,034 kept probes
- `results/stage1_mrna_input_difference.csv`: the standardised-input difference table, overall and per partition
- `results/run_log.txt`: complete stdout
- `figures/imputation_fill_shift.{png,pdf}`
