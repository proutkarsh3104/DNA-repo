"""Paired per-drug comparison of the random-init warm runs (seeds 42, 101, 202) against the
pretrained warm runs (seeds 42, 101, 202) on the matched Stage 2 protocol. Run from the repository
root. Reads the stored per-drug CSVs (selection rule: within-drug validation PCC) and writes
paired_per_drug_tests.csv (nine seed pairings plus seed-mean against seed-mean, for PCC and AUROC)
and seed_summary.csv."""
import pandas as pd, numpy as np
from scipy.stats import wilcoxon
R = "OncoBridge_Final/05_Revision_Runs/"
r9 = R + "09_stage2_matched_protocol_warm_cellcold_drugcold_three_seeds/results/"
r10 = R + "10_pretraining_vs_random_init_matched_protocol_warm_seeds42_101_202/results/"
pre = {42: R + "07_finetune_depth_frozen_partial_full_warm_seed42/results/partial/e6_per_drug_partial_drugpcc.csv",
       101: r9 + "warm_seed101/e8_per_drug_warm_seed101_drugpcc.csv",
       202: r9 + "warm_seed202/e8_per_drug_warm_seed202_drugpcc.csv"}
rnd = {s: r10 + f"randinit_warm_seed{s}/e8_per_drug_warm_seed{s}_randinit_drugpcc.csv" for s in (42, 101, 202)}
rows, summ = [], []
for metric, col in (("within-drug PCC", "pearson"), ("within-drug AUROC", "auroc")):
    P = {s: pd.read_csv(f, index_col=0)[col] for s, f in pre.items()}
    Q = {s: pd.read_csv(f, index_col=0)[col] for s, f in rnd.items()}
    for arm, X in (("pretrained", P), ("random_init", Q)):
        v = [X[s].mean() for s in X]
        summ.append(dict(metric=metric, arm=arm, seed42=v[0], seed101=v[1], seed202=v[2], mean=np.mean(v), sd=np.std(v, ddof=1)))
    def cmp(a, b, label):
        df = pd.concat([a.rename("pre"), b.rename("rnd")], axis=1).dropna(); d = df.pre - df.rnd
        rows.append(dict(metric=metric, pretrained=label[0], random_init=label[1], n_drugs=len(df),
                         mean_difference=d.mean(), pretrained_better_on=int((d > 0).sum()), wilcoxon_p=wilcoxon(df.pre, df.rnd).pvalue))
    for a in P:
        for b in Q:
            cmp(P[a], Q[b], (f"seed {a}", f"seed {b}"))
    cmp(pd.concat(P, axis=1).mean(axis=1), pd.concat(Q, axis=1).mean(axis=1), ("seed mean", "seed mean"))
out = pd.DataFrame(rows); out.to_csv(r10 + "paired_tests/paired_per_drug_tests.csv", index=False)
s = pd.DataFrame(summ); s.to_csv(r10 + "paired_tests/seed_summary.csv", index=False)
pd.set_option("display.width", 200)
print(s.round(4).to_string(index=False)); print(out.round(4).to_string(index=False))
