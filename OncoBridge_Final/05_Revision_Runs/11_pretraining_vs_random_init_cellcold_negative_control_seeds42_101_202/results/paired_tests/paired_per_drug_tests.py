"""Paired per-drug comparison on the cell-cold split (71 drugs): random-init runs (seeds 42, 101, 202)
against the pretrained partial-fine-tuning runs (seeds 42, 101, 202, run 09). Run from the repository
root. Reads the stored per-drug CSVs (selection on within-drug validation PCC) and writes
paired_per_drug_tests.csv and seed_summary.csv."""
import pandas as pd, numpy as np
from scipy.stats import wilcoxon
R = "OncoBridge_Final/05_Revision_Runs/"
r9 = R + "09_stage2_matched_protocol_warm_cellcold_drugcold_three_seeds/results/"
r11 = R + "11_pretraining_vs_random_init_cellcold_negative_control_seeds42_101_202/results/"
pre = {s: r9 + f"cellcold_seed{s}/e8_per_drug_cell_cold_seed{s}_drugpcc.csv" for s in (42, 101, 202)}
rnd = {s: r11 + f"randinit_cellcold_seed{s}/e8_per_drug_cell_cold_seed{s}_randinit_drugpcc.csv" for s in (42, 101, 202)}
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
                         mean_difference_pretrained_minus_random=d.mean(), pretrained_better_on=int((d > 0).sum()),
                         wilcoxon_p=wilcoxon(df.pre, df.rnd).pvalue))
    for a in P:
        for b in Q:
            cmp(P[a], Q[b], (f"seed {a}", f"seed {b}"))
    cmp(pd.concat(P, axis=1).mean(axis=1), pd.concat(Q, axis=1).mean(axis=1), ("seed mean", "seed mean"))
out = pd.DataFrame(rows); out.to_csv(r11 + "paired_tests/paired_per_drug_tests.csv", index=False)
s = pd.DataFrame(summ); s.to_csv(r11 + "paired_tests/seed_summary.csv", index=False)
pd.set_option("display.width", 220)
print(s.round(4).to_string(index=False)); print(out.round(4).to_string(index=False))
