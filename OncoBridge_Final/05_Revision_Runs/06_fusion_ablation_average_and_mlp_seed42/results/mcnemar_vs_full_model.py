# Run from this folder: python3 mcnemar_vs_full_model.py
# Paired McNemar of each fusion arm against the full model, using the full
# model's own test predictions as recorded by the readout kernel.
import numpy as np, csv
from scipy.stats import binomtest
base=csv.DictReader(open('../fusion_readout/results/fusion_gates_per_sample.csv'))
rows=list(base)
cls=list(np.load('average/e5_test_predictions_fusion_average_seed42.npz',allow_pickle=True)['class_names'])
full_true=np.array([cls.index(r['true_label']) for r in rows])
full_pred=np.array([cls.index(r['pred_learned_gates']) for r in rows])
unif_pred=np.array([cls.index(r['pred_uniform_gates']) for r in rows])
print('full acc', (full_true==full_pred).mean()*100, 'uniform acc',(full_true==unif_pred).mean()*100, 'n', len(rows))
for arm,f in [('average','average/e5_test_predictions_fusion_average_seed42.npz'),
              ('mlp','mlp/e5_test_predictions_fusion_mlp_seed42.npz')]:
    d=np.load(f,allow_pickle=True); lab,pr=d['labels'],d['preds']
    same_order=np.array_equal(lab,full_true)
    print(arm,'label order matches readout CSV:',same_order,'| acc',(lab==pr).mean()*100)
    if not same_order: continue
    a=(full_pred==lab); b=(pr==lab)
    n01=int((a&~b).sum()); n10=int((~a&b).sum())
    p=binomtest(min(n01,n10), n01+n10, 0.5).pvalue if n01+n10 else 1.0
    print(f'  McNemar vs full model: full-only-correct {n01}, arm-only-correct {n10}, exact p = {p:.4f}')
# uniform vs learned
a=(full_true==full_pred); b=(full_true==unif_pred)
n01=int((a&~b).sum()); n10=int((~a&b).sum())
print('uniform-gate forcing: learned-only-correct',n01,'uniform-only-correct',n10,'exact p =',round(binomtest(min(n01,n10),n01+n10,0.5).pvalue,4))
