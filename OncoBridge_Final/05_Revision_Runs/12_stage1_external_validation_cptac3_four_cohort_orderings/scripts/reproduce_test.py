"""Rebuild the exact Stage 1 inputs (panel from the trained gate vector, scalers fit on the
training split) and score the held-out test set. Validates the inference harness."""
import numpy as np, pandas as pd, torch, sys, csv, json
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler, MaxAbsScaler
from sklearn.metrics import accuracy_score,f1_score,matthews_corrcoef
sys.path.insert(0,'/home/user/extval')
from model_v7 import OncoBridgeMMCAT_v7
from run_external_inference import CFG
B='/home/user/train_data'
panel={'mrna':[],'cnv':[],'meth':[],'mut':[]}
for r in csv.DictReader(open('/mnt/project-files/e4-gate-readout/results/gate_values_per_gene.csv')):
    panel[r['modality']].append(r['gene'])
lb=pd.read_parquet(f'{B}/labels_final.parquet')
le=LabelEncoder(); y=le.fit_transform(lb['_primary_disease'])
counts=np.bincount(y); keep=np.where(counts>=100)[0]; mask=np.isin(y,keep)
classes=le.classes_[keep]; y=LabelEncoder().fit_transform(y[mask])
idx=np.arange(len(y))
tr,tmp=train_test_split(idx,test_size=0.30,stratify=y,random_state=42)
vl,te=train_test_split(tmp,test_size=0.50,stratify=y[tmp],random_state=42)
print('split',len(tr),len(vl),len(te),'classes',len(classes))
FILE={'mrna':'mrna_final.parquet','cnv':'cnv_final.parquet','mut':'mut_final.parquet','meth':'meth_final.parquet'}
SC={'mrna':'standard','cnv':'maxabs','mut':'none','meth':'none'}
ref={}; data={}
for m in ['mrna','cnv','mut','meth']:
    df=pd.read_parquet(f'{B}/{FILE[m]}',columns=panel[m])
    A=df.values[mask].astype(np.float32)
    if m=='mrna':
        s=StandardScaler().fit(A[tr]); ref[m]=(s.mean_,s.scale_); A=s.transform(A).astype(np.float32)
    elif m=='cnv':
        s=MaxAbsScaler().fit(A[tr]); ref[m]=(None,s.scale_); A=s.transform(A).astype(np.float32)
    data[m]=A
    print(' ',m,A.shape)
np.savez_compressed('/home/user/extval/train_reference.npz',
    mrna_mean=ref['mrna'][0],mrna_scale=ref['mrna'][1],cnv_scale=ref['cnv'][1],
    classes=classes,
    **{f'{m}_train_raw_q':np.quantile(pd.read_parquet(f'{B}/{FILE[m]}',columns=panel[m]).values[mask][tr].astype(np.float32),
        np.linspace(0,1,101),axis=0) for m in ['mrna','meth','cnv']},
    test_idx=te,train_idx=tr,
    test_samples=np.array([lb.index[mask][i] for i in te]),
    train_samples=np.array([lb.index[mask][i] for i in tr]))
model=OncoBridgeMMCAT_v7(CFG)
sd=torch.load('/home/user/ckpt/oncobridge_v7_best.pt',map_location='cpu',weights_only=False)
sd={(k[7:] if k.startswith('module.') else k):v for k,v in sd.items()}
model.load_state_dict(sd,strict=True); model.eval(); torch.set_num_threads(8)
Xte=[torch.from_numpy(data[m][te]) for m in ['mrna','cnv','mut','meth']]
preds=[]
with torch.no_grad():
    for i in range(0,len(te),16): preds.append(model(*[x[i:i+16] for x in Xte]).argmax(1).numpy())
p=np.concatenate(preds)
print('TEST accuracy %.4f  macroF1 %.4f  MCC %.4f'%(accuracy_score(y[te],p),
      f1_score(y[te],p,average='macro'),matthews_corrcoef(y[te],p)))
json.dump({'accuracy':float(accuracy_score(y[te],p)),'macro_f1':float(f1_score(y[te],p,average='macro')),
           'mcc':float(matthews_corrcoef(y[te],p)),'n':len(te)},open('/home/user/extval/reproduction.json','w'))
