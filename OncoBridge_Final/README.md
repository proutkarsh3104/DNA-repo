# OncoBridge — final code used in the paper

This folder holds **copies** of the notebooks that produced the OncoBridge results.
The originals are untouched in their old folders; each file below lists where it came from.
Run the folders in order: 01 → 02 → 03, with 04 for the ablation tables.

## 01_Data_Preprocessing
| File | Original | What it does |
|---|---|---|
| `multiomics_id_gene_mapping_with_methylation.ipynb` | `Data_EDA/multi-omnics-data-with-id-gene-mapping.ipynb` | Builds the multi-omics dataset (mRNA, CNV, mutation, methylation) with ID/gene mapping |

## 02_Stage1_Cancer_Classification (MMCAT + methylation)
| File | Original | Test acc. (in notebook output) |
|---|---|---|
| `stage1_22class_testset_true_MAIN_RESULTS.ipynb` | `MMCAT/Methyl/…_test set TRUE and 22classes.ipynb` | 95.74% — **main paper results** |
| `stage1_22class_testset_false.ipynb` | `MMCAT/Methyl/…_test set falsee and 22classes.ipynb` | no held-out test set |
| `stage1_32class_testset_true_lr.ipynb` | `MMCAT/Methyl/…_test set TRue with all the classes and learning rate.ipynb` | 91.24% |
| `stage1_32class_testset_true_classweight_lr.ipynb` | `MMCAT/Methyl/…_test set TRue with all the classes and fixes on class weight and learning rate.ipynb` | 88.29% |

`…` = `oncobridge-mmcat-methylation-id-genemapping`

## 03_Stage2_Drug_Response (SMILES / GDSC2)
| File | Original |
|---|---|
| `stage2_data_analysis.ipynb` | `smiles2/data-analysis.ipynb` |
| `stage2_warm_split.ipynb` | `smiles2/smiles-traininng-2-warm_v1.ipynb` |
| `stage2_cold_drug_split.ipynb` | `smiles2/smiles-traininng-2-cold_drug_v1.ipynb` |
| `stage2_cold_cell_split.ipynb` | `smiles2/smiles-traininng-2-cell_cold_v1.ipynb` |

## 04_Ablation_Study
| File | Original |
|---|---|
| `stage1_gene_analysis.ipynb` | `Ablation_study/genese-phas1-analysis.ipynb` |
| `stage2_ablation.ipynb` | `Ablation_study/ablation-stage-2.ipynb` |
| `class_count/22class_min100_testset_true.ipynb` | `Ablation_study/22 class/testTrue_balanced_min100.ipynb` |
| `class_count/22class_min100_testset_false.ipynb` | `Ablation_study/22 class/testFalse_balanced_min100.ipynb` |
| `class_count/28class_min50_testset_true.ipynb` | `Ablation_study/25 class/testTrue_balanced_min50.ipynb` (identical copy also in `32 class/`) |
| `class_count/28class_min50_testset_false.ipynb` | `Ablation_study/25 class/testFalse_balanced_min50.ipynb` (identical copy also in `32 class/`) |
| `modality/22class/*.ipynb` | `Ablation_study/22 class/Modalties study 22 class/*.ipynb` |
| `modality/32class/*.ipynb` | `Ablation_study/32 class/Multimodality test all classes/*.ipynb` |

Modality files: `mrna_only` → `mrna_cnv` → `mrna_cnv_mut` → `mrna_cnv_mut_meth` (full model).

**Note:** the `25 class` and `32 class` min-50 notebooks in the original folder are byte-identical,
and their outputs report **28 classes**, so they are kept once here under `28class_min50_*`.

## 05_Revision_Runs
Experiments run for the BSPC major revision, one numbered folder per run, each with its own README. See [`05_Revision_Runs/README.md`](05_Revision_Runs/README.md) for the index.

| Folder | What it is |
|---|---|
| `01_pretraining_vs_random_init_warm_seed42/` | Pretrained vs random-init Stage 2 control on the warm split (seed 42), built from `03_Stage2_Drug_Response/stage2_warm_split.ipynb` (superseded by run 10) |
| `02_data_checks_patient_independence_drugmean_baseline_missingness/` | CPU data checks C1, C2 and C3: patient-level independence of the Stage 1 splits, drug-mean and drug-only baselines for Stage 2, and per-modality missingness before imputation |
| `03_gene_gate_control_stage1_22class_seed42/` | Stage 1 22-class control with the learned gene-importance gate replaced by identity (seed 42, matched split), answering whether the gate carries the reported accuracy |
| `04_imputation_leakage_train_only_fill_check/` | How far the Stage 1 input moves when mRNA and methylation fills are computed on training samples only, the follow-up to the C3 missingness check |
| `05_stage1_repeated_splits_seeds_42_101_202/` | Stage 1 repeated on three stratified splits with dispersion, plus the discarded early-stopping attempt that showed how patience truncates the one-cycle schedule |
| `06_fusion_ablation_average_and_mlp_seed42/` | Average and MLP fusion in place of the cross-modal attention layers, with a readout of what the published model's fusion weights hold |
| `07_finetune_depth_frozen_partial_full_warm_seed42/` | How much of the transferred encoder Stage 2 adapts: frozen, partial and full fine-tuning on the warm split, with paired per-drug tests between the arms |
| `08_gene_order_permutation_stage1_22class_seed42/` | Stage 1 retrained with each modality's gene columns shuffled, testing whether the strided convolution relies on gene order, plus the padding arithmetic behind Equation 3 |
| `09_stage2_matched_protocol_warm_cellcold_drugcold_three_seeds/` | The Stage 2 results the manuscript reports: the partial fine-tuning recipe on one protocol across warm, cell-cold and drug-cold splits at three seeds each, plus a frozen-encoder cell-cold arm |
| `10_pretraining_vs_random_init_matched_protocol_warm_seeds42_101_202/` | Matched rerun of the pretrained vs random-init control (supersedes run 01): the random-init warm arm at three seeds, compared with the three pretrained warm seeds under the paper's Stage 2 protocol |
| `11_pretraining_vs_random_init_cellcold_negative_control_seeds42_101_202/` | Negative control, archived and not reported: the random-init arm on the cell-cold split at three seeds against run 09's pretrained cell-cold runs; no pretraining benefit on unseen cell lines |
| `12_stage1_external_validation_cptac3_four_cohort_orderings/` | Stage 1 external validation on 1,344 CPTAC-3 tumours (reported), mean over four cohort orderings, with the harmonisation specified |
| `13_stage1_tcga_processing_control_717_patients/` | Processing-route control: 717 TCGA patients re-derived through the external route (reported) |
| `14_stage1_matched_pipeline_control_440_patients/` | The same 440 patients through the original and the external route (reported) |
| `15_stage2_clinical_response_negative_control_tcga_patients/` | Negative control, archived and not reported: Stage 2 against TCGA clinical response, at chance |
| `16_stage2_gdsc1_cross_platform_negative_control/` | Negative control, archived and not reported: GDSC1 cross-platform prediction |
