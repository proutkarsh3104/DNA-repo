"""Mean and SD of the CPTAC-3 external-validation metrics over the four cohort orderings.
Run from the repository root. The four orderings are the original case order (results/cptac3_qmap.json)
and three random permutations of the cohort (seeds 7, 13, 29). Each JSON is also re-derived here
from its stored logits, so the table does not rest on the JSON alone."""
import json, numpy as np
from sklearn.metrics import f1_score
D = "OncoBridge_Final/05_Revision_Runs/12_stage1_external_validation_cptac3_four_cohort_orderings/results/"
RUNS = [("original order", D + "cptac3_qmap"), ("permuted, seed 7", D + "orderings/cptac3_perm7"),
        ("permuted, seed 13", D + "orderings/cptac3_perm13"), ("permuted, seed 29", D + "orderings/cptac3_perm29")]
rows = []
for name, stem in RUNS:
    J = json.load(open(stem + ".json")); P = np.load(stem + "_predictions.npz", allow_pickle=True)
    L, y = P["logits"], P["y"]; present = sorted(set(y.tolist()))
    pred = L.argmax(1); predr = np.array(present)[L[:, present].argmax(1)]
    r = dict(ordering=name, acc22=(pred == y).mean(), acc9=(predr == y).mean(),
             f1_22=f1_score(y, pred, average="macro", labels=present, zero_division=0),
             f1_9=f1_score(y, predr, average="macro", labels=present, zero_division=0))
    assert abs(r["acc22"] - J["accuracy_22way"]) < 1e-9 and abs(r["acc9"] - J["accuracy_restricted"]) < 1e-9
    assert abs(r["f1_22"] - J["macro_f1_22way"]) < 1e-9 and abs(r["f1_9"] - J["macro_f1_restricted"]) < 1e-9
    rows.append(r)
print(f"{'ordering':20s} {'22-class':>9s} {'9 types':>9s} {'F1 (22)':>8s} {'F1 (9)':>8s}")
for r in rows:
    print(f"{r['ordering']:20s} {100*r['acc22']:9.2f} {100*r['acc9']:9.2f} {r['f1_22']:8.4f} {r['f1_9']:8.4f}")
m = lambda k: np.mean([r[k] for r in rows]); s = lambda k: np.std([r[k] for r in rows], ddof=1)
print(f"{'mean':20s} {100*m('acc22'):9.2f} {100*m('acc9'):9.2f} {m('f1_22'):8.4f} {m('f1_9'):8.4f}")
print(f"{'SD (n=4, ddof=1)':20s} {100*s('acc22'):9.2f} {100*s('acc9'):9.2f} {s('f1_22'):8.4f} {s('f1_9'):8.4f}")
import csv
with open(D + "orderings/ordering_summary.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["ordering", "accuracy_22class", "accuracy_nine_types", "macro_f1_22class", "macro_f1_nine_types"])
    for r in rows: w.writerow([r["ordering"], r["acc22"], r["acc9"], r["f1_22"], r["f1_9"]])
    w.writerow(["mean", m("acc22"), m("acc9"), m("f1_22"), m("f1_9")]); w.writerow(["sd_n4", s("acc22"), s("acc9"), s("f1_22"), s("f1_9")])
