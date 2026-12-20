# 05_Revision_Runs

Runs executed for the BSPC major revision, one numbered folder per run. Each folder holds the
notebook exactly as it ran, its result files and figures, and a README saying what the run was,
which reviewer comments it bears on, what it showed and what the caveats are.

Numbering is the order the runs were executed, not the order of the reviewer comments. Run 03 was executed on the second Kaggle account, `proutkarshalternate`; runs 01 and 02 on `proutkarshtiwari`.

| # | Folder | Kaggle kernel | Date | Machine | Bears on | In one line |
|---|---|---|---|---|---|---|
| 01 | [`01_pretraining_vs_random_init_warm_seed42/`](01_pretraining_vs_random_init_warm_seed42/) | [`proutkarshtiwari/oncobridge-pretraining-control`](https://www.kaggle.com/code/proutkarshtiwari/oncobridge-pretraining-control) | 2026-12-18 | 2x Tesla T4, ~2.5 h | R3-2, R3-3, R4-1, editor's control demand | Pretrained vs random-init Stage 2 on the warm split, seed 42: pooled PCC near-identical, per-drug gap not significant on one seed, pretraining roughly halves epochs and wall time |
| 02 | [`02_data_checks_patient_independence_drugmean_baseline_missingness/`](02_data_checks_patient_independence_drugmean_baseline_missingness/) | [`proutkarshtiwari/oncobridge-data-checks-c1-c2-c3`](https://www.kaggle.com/code/proutkarshtiwari/oncobridge-data-checks-c1-c2-c3) | 2026-12-19 | CPU, 3.1 min | R3-1, R3-4, R3-6, R4 technical 3, R5-3, editor's point 1 | Patient independence verified (7,912 samples, 7,912 patients, no patient spans a split), drug-mean baseline matches the model on pooled PCC, pre-imputation missingness measured per modality |
| 03 | [`03_gene_gate_control_stage1_22class_seed42/`](03_gene_gate_control_stage1_22class_seed42/) | [`proutkarshalternate/oncobridge-e4-stage1-nogate`](https://www.kaggle.com/code/proutkarshalternate/oncobridge-e4-stage1-nogate) | 2026-12-20 | 2x Tesla T4, ~6.5 h | R5-1, part of editor comment 2 | Stage 1 with the gene gate replaced by identity: 96.19% test accuracy against 95.74% with the gate, one seed per arm, so the gap is not established and the finding is that accuracy does not depend on the gate. Companion `gate_readout/` (kernel [`...-e4-gate-readout`](https://www.kaggle.com/code/proutkarshtiwari/oncobridge-e4-gate-readout), CPU) shows every trained gate sitting at its 0.8176 initialisation, a near-uniform rescaling rather than selection |
| 04 | [`04_imputation_leakage_train_only_fill_check/`](04_imputation_leakage_train_only_fill_check/) | [`proutkarshtiwari/oncobridge-imputation-leakage-check`](https://www.kaggle.com/code/proutkarshtiwari/oncobridge-imputation-leakage-check) | 2026-12-19 | CPU, 30 min | R3-1, editor's point 1 | Refitting every imputation fill on training samples alone leaves the selected gene sets identical and moves the standardised Stage 1 input by 0.0001 SD on average, no entry past 0.1 SD |
| 05 | [`05_stage1_repeated_splits_seeds_42_101_202/`](05_stage1_repeated_splits_seeds_42_101_202/) | [`...-e3-stage1-seed101-full140`](https://www.kaggle.com/code/proutkarshtiwari/oncobridge-e3-stage1-seed101-full140), [`...-seed202-full140`](https://www.kaggle.com/code/proutkarshtiwari/oncobridge-e3-stage1-seed202-full140) | 2026-12-20 | Tesla T4, ~8 h each | R3's repeated-runs request, editor's dispersion point | Stage 1 on three splits: 95.43% ± 0.45 test accuracy (seeds 42, 101, 202), the published 95.74% is the highest of the three but inside the spread; includes the discarded patience-18 attempt and why |
| 06 | [`06_fusion_ablation_average_and_mlp_seed42/`](06_fusion_ablation_average_and_mlp_seed42/) | [`...-e5-fusion-average`](https://www.kaggle.com/code/proutkarshalternate/oncobridge-e5-fusion-average), [`...-e5-fusion-mlp`](https://www.kaggle.com/code/proutkarshalternate/oncobridge-e5-fusion-mlp), readout [`...-e5-fusion-readout`](https://www.kaggle.com/code/proutkarshtiwari/oncobridge-e5-fusion-readout) | 2026-12-20 | Tesla T4 (two arms) and CPU (readout) | R5-2, part of editor comment 2 | Average fusion 96.10% and MLP fusion 96.01% against the full model's measured 95.83%, McNemar p = 0.73 and 0.86: four fusion designs within 0.9 points with nothing significant. Companion readout shows near one-hot fusion weights that track cancer type, and forcing them uniform costs two patients of 1,102 |

## Conventions

- Folder name describes the run, not the kernel slug or the date.
- `notebook/` the notebook that actually ran; `results/` metrics, per-item CSVs, JSON and run log;
  `figures/` the 300 DPI PNG and PDF pairs where a run produced figures.
- A run is archived here once it has completed on Kaggle, whether or not its finding has been
  folded into the manuscript. The README states findings; claim decisions live in the manuscript
  and the response letter.
