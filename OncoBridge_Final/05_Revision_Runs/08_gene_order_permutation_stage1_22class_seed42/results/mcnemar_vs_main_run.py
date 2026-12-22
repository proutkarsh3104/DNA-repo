# Run from this folder: python3 mcnemar_vs_main_run.py
# Paired exact McNemar of the permuted-order run against the main run, using the
# main model's own test predictions as recorded by the run 06 fusion readout.
import numpy as np, csv
from scipy.stats import binomtest
rows = list(csv.DictReader(open('../../06_fusion_ablation_average_and_mlp_seed42/fusion_readout/results/fusion_gates_per_sample.csv')))
d = np.load('e7_test_predictions_geneperm_seed42.npz', allow_pickle=True)
cls = list(d['class_names'])
t = np.array([cls.index(r['true_label']) for r in rows])
p = np.array([cls.index(r['pred_learned_gates']) for r in rows])
lab, pr = d['labels'], d['preds']
assert np.array_equal(lab, t), 'label order differs'
a, b = (p == t), (pr == lab)
n01, n10 = int((a & ~b).sum()), int((~a & b).sum())
print(f'main accuracy {a.mean()*100:.2f}%, permuted accuracy {b.mean()*100:.2f}%')
print(f'main right / permuted wrong: {n01}; main wrong / permuted right: {n10}; net {n01-n10}')
print(f'exact McNemar p = {binomtest(min(n01,n10), n01+n10, 0.5).pvalue:.4f}')
print(f'patients whose predicted class differs at all: {int((p != pr).sum())}')
