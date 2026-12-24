"""Same 440 control patients, same checkpoint, ORIGINAL (Xena/training) pipeline.
Pairs with the external-pipeline score of the same patients to isolate the processing route
with nothing else moving."""
import numpy as np, pandas as pd, torch, sys, csv, json
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler, MaxAbsScaler
sys.path.insert(0,'/home/user/extval')
from model_v7 import OncoBridgeMMCAT_v7
from run_external_inference import CFG
B='/home/user/train_data'

panel={'mrna':[],'cnv':[],'meth':[],'mut':[]}
for r in csv.DictReader(open('/mnt/project-files/e4-gate-readout/results/gate_values_per_gene.csv')):
    panel[r['modality']].append(r['gene'])

lb=pd.read_parquet(f'{B}/labels_final.parquet')
le=LabelEncoder(); y0=le.fit_transform(lb['_primary_disease'])
counts=np.bincount(y0); keep=np.where(counts>=100)[0]; mask=np.isin(y0,keep)
classes=le.classes_[keep]; y=LabelEncoder().fit_transform(y0[mask])
samples=np.array([s for s in lb.index[mask]])
patients=np.array([s[:12] for s in samples])
idx=np.arange(len(y))
tr,tmp=train_test_split(idx,test_size=0.30,stratify=y,random_state=42)

# the control cohort, scored through the external pipeline
mem=pd.read_csv('/mnt/project-files/w6-w17-external-validation/results/tcga_control_split_membership.csv')
want=mem[mem.stage1_split=='train'].case.tolist()
pos={p:i for i,p in enumerate(patients)}
rows=[pos[p] for p in want if p in pos]
print(f'control training-split patients: {len(want)}, matched into the training matrices: {len(rows)}')
assert set(rows).issubset(set(tr.tolist())), 'some are not in the training split'

FILE={'mrna':'mrna_final.parquet','cnv':'cnv_final.parquet','mut':'mut_final.parquet','meth':'meth_final.parquet'}
data={}
for m in ['mrna','cnv','mut','meth']:
    A=pd.read_parquet(f'{B}/{FILE[m]}',columns=panel[m]).values[mask].astype(np.float32)
    if m=='mrna':
        s=StandardScaler().fit(A[tr]); A=s.transform(A).astype(np.float32)
    elif m=='cnv':
        s=MaxAbsScaler().fit(A[tr]); A=s.transform(A).astype(np.float32)
    data[m]=A[rows]
    print(' ',m,data[m].shape)

yy=y[rows]
model=OncoBridgeMMCAT_v7(CFG)
sd=torch.load('/home/user/ckpt/oncobridge_v7_best.pt',map_location='cpu',weights_only=False)
sd={(k[7:] if k.startswith('module.') else k):v for k,v in sd.items()}
model.load_state_dict(sd,strict=True); model.eval(); torch.set_num_threads(8)
X=[torch.from_numpy(data[m]) for m in ['mrna','cnv','mut','meth']]
L=[]
with torch.no_grad():
    for i in range(0,len(yy),16):
        L.append(model(*[x[i:i+16] for x in X]).numpy())
L=np.concatenate(L); pred=L.argmax(1)
present=sorted(set(yy.tolist()))
predr=np.array(present)[L[:,present].argmax(1)]
acc22=float((pred==yy).mean()); accr=float((predr==yy).mean())
print(f'ORIGINAL pipeline, same {len(yy)} patients: 22-way {acc22:.4f}  restricted(9) {accr:.4f}')
ext=mem[mem.stage1_split=='train']
print(f'EXTERNAL pipeline, same patients:            22-way {ext.correct_22way.mean():.4f}  restricted(9) {ext.correct_restricted.mean():.4f}')
json.dump({'n':int(len(yy)),'original_22way':acc22,'original_restricted':accr,
           'external_22way':float(ext.correct_22way.mean()),
           'external_restricted':float(ext.correct_restricted.mean()),
           'classes_present':[classes[i] for i in present]},
          open('/mnt/project-files/w6-w17-external-validation/results/pipeline_paired_control.json','w'),indent=1)
np.savez('/mnt/project-files/w6-w17-external-validation/results/pipeline_paired_control_predictions.npz',
         logits=L,y=yy,cases=np.array(want))
