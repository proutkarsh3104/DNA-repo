"""Paired per-drug comparison of the random-init warm run (seed 42) against each pretrained
warm run (seeds 42, 101, 202) on the matched Stage 2 protocol. Run from the repository root.
Reads the stored per-drug CSVs (selection rule: within-drug PCC), writes paired_per_drug_tests.csv."""
import pandas as pd, numpy as np
from scipy.stats import wilcoxon
R = "OncoBridge_Final/05_Revision_Runs/"
r9 = R + "09_stage2_matched_protocol_warm_cellcold_drugcold_three_seeds/results/"
r10 = R + "10_pretraining_vs_random_init_matched_protocol_warm_seeds42_101_202/results/"
pre = {42: R + "07_finetune_depth_frozen_partial_full_warm_seed42/results/partial/e6_per_drug_partial_drugpcc.csv",
       101: r9 + "warm_seed101/e8_per_drug_warm_seed101_drugpcc.csv",
       202: r9 + "warm_seed202/e8_per_drug_warm_seed202_drugpcc.csv"}
rnd = pd.read_csv(r10 + "randinit_warm_seed42/e8_per_drug_warm_seed42_randinit_drugpcc.csv", index_col=0)["pearson"]
rows, allp = [], []
for seed, f in pre.items():
    p = pd.read_csv(f, index_col=0)["pearson"]
    df = pd.concat([p.rename("pre"), rnd.rename("rnd")], axis=1).dropna()
    d = df.pre - df.rnd
    rows.append(dict(pretrained_seed=seed, n_drugs=len(df), mean_pretrained=df.pre.mean(), mean_random_init=df.rnd.mean(),
                     mean_difference=d.mean(), pretrained_wins=int((d > 0).sum()), wilcoxon_p=wilcoxon(df.pre, df.rnd).pvalue))
    allp.append(df.pre.rename(seed))
m = pd.concat(allp, axis=1).dropna().mean(axis=1)
df = pd.concat([m.rename("pre"), rnd.rename("rnd")], axis=1).dropna(); d = df.pre - df.rnd
rows.append(dict(pretrained_seed="mean of 3", n_drugs=len(df), mean_pretrained=df.pre.mean(), mean_random_init=df.rnd.mean(),
                 mean_difference=d.mean(), pretrained_wins=int((d > 0).sum()), wilcoxon_p=wilcoxon(df.pre, df.rnd).pvalue))
out = pd.DataFrame(rows); out.to_csv(r10 + "paired_tests/paired_per_drug_tests.csv", index=False)
print(out.round(4).to_string(index=False))
