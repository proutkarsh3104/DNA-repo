# Run from this folder: python3 build_cross_seed_summary.py
# Rebuilds the cross-seed tables from the per-run summary JSONs in ../<split>_seed<n>/.
# Warm seed 42 is not re-run here: it is the 'partial' arm of run 07 (same recipe, same split,
# same seed), read from that run's results.
import json, os, statistics as st, csv
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(HERE, '..')
E6 = os.path.join(HERE, '../../../07_finetune_depth_frozen_partial_full_warm_seed42/results/partial/e6_summary_partial.json')
SPLITS = [('warm', 'warm'), ('cell_cold', 'cellcold'), ('drug_cold', 'drugcold')]
rows = []
for split, dirtag in SPLITS:
    for seed in (42, 101, 202):
        if split == 'warm' and seed == 42:
            j = json.load(open(E6)); src = 'run 07, partial arm'
            ep = j['phase2_selection']['drugpcc']['epoch']
        else:
            j = json.load(open(os.path.join(RES, f'{dirtag}_seed{seed}', f'e8_summary_{split}_seed{seed}.json')))
            src = f'this run, {dirtag}_seed{seed}'; ep = j['phase2_selection']['drugpcc']['epoch']
        m = j['test']['drugpcc']
        rows.append(dict(split=split, seed=seed, source=src, selection='per-drug validation PCC',
                         pooled_PCC=m['pearson'], within_drug_PCC=m['avg_drug_pearson'],
                         within_drug_AUROC=m['avg_drug_auroc'], RMSE=m['rmse'], R2=m['r2'],
                         n_drugs=m['n_drugs_evaluated'], best_phase2_epoch=ep))
cols = ['split','seed','source','selection','pooled_PCC','within_drug_PCC','within_drug_AUROC','RMSE','R2','n_drugs','best_phase2_epoch']
with open(os.path.join(HERE, 'stage2_matched_per_seed.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(rows)
agg = []
for split, _ in SPLITS:
    r = [x for x in rows if x['split'] == split]
    a = dict(split=split, n_seeds=len(r), n_drugs=r[0]['n_drugs'])
    for k in ('pooled_PCC','within_drug_PCC','within_drug_AUROC','RMSE','R2'):
        v = [x[k] for x in r]; a[k+'_mean'] = st.mean(v); a[k+'_sd'] = st.stdev(v)
    agg.append(a)
with open(os.path.join(HERE, 'stage2_matched_mean_sd.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, list(agg[0].keys())); w.writeheader(); w.writerows(agg)
# drug-cold under all three selection rules
sel_rows = []
for seed in (42, 101, 202):
    j = json.load(open(os.path.join(RES, f'drugcold_seed{seed}', f'e8_summary_drug_cold_seed{seed}.json')))
    for sel, label in (('pooled','pooled validation PCC (submitted rule)'),('drugpcc','per-drug validation PCC (matched rule)'),('drugauroc','per-drug validation AUROC')):
        m = j['test'][sel]
        sel_rows.append(dict(seed=seed, selection=label, pooled_PCC=m['pearson'], within_drug_PCC=m['avg_drug_pearson'],
                             within_drug_AUROC=m['avg_drug_auroc'], RMSE=m['rmse'], R2=m['r2'], n_drugs=m['n_drugs_evaluated'],
                             best_phase2_epoch=j['phase2_selection'][sel]['epoch']))
with open(os.path.join(HERE, 'drugcold_selection_sensitivity.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, list(sel_rows[0].keys())); w.writeheader(); w.writerows(sel_rows)
print('wrote stage2_matched_per_seed.csv, stage2_matched_mean_sd.csv, drugcold_selection_sensitivity.csv')
for a in agg:
    print(a['split'], f"n={a['n_seeds']} drugs={a['n_drugs']}",
          f"pooled {a['pooled_PCC_mean']:.4f}±{a['pooled_PCC_sd']:.4f}",
          f"within-drug PCC {a['within_drug_PCC_mean']:.4f}±{a['within_drug_PCC_sd']:.4f}",
          f"AUROC {a['within_drug_AUROC_mean']:.4f}±{a['within_drug_AUROC_sd']:.4f}",
          f"RMSE {a['RMSE_mean']:.4f}±{a['RMSE_sd']:.4f}")
