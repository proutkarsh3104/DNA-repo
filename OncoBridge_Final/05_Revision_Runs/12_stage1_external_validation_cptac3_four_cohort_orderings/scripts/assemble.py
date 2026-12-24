import json,glob,os,csv
import numpy as np
import os
D=os.environ.get('DATA','/home/user/cptac_data'); C=os.environ.get('CNV','/home/user/cptac_cnv_raw')
labels=json.load(open(os.environ.get('LABELS','/home/user/extval/labels.json')))
probe_map=json.load(open('/home/user/cptac_probe/meth_probe_to_panelgene.json'))
panel={'mrna':[],'cnv':[],'meth':[],'mut':[]}
for r in csv.DictReader(open('/mnt/project-files/e4-gate-readout/results/gate_values_per_gene.csv')):
    panel[r['modality']].append(r['gene'])
PROBES=sorted(probe_map)
# probe -> panel-gene index lists
gidx={g:i for i,g in enumerate(panel['meth'])}
cols=[[gidx[g] for g in probe_map[p] if g in gidx] for p in PROBES]
cases=sorted(c for c in labels if os.path.exists(f'{D}/{c}.npz') and os.path.exists(f'{C}/{c}.npy'))
print('cases',len(cases))
n=len(cases)
MR=np.zeros((n,len(panel['mrna'])),dtype=np.float32)
CN=np.zeros((n,len(panel['cnv'])),dtype=np.float32)
MU=np.zeros((n,len(panel['mut'])),dtype=np.float32)
ME=np.zeros((n,len(panel['meth'])),dtype=np.float32)
ploidy=[]
for k,c in enumerate(cases):
    d=np.load(f'{D}/{c}.npz')
    MR[k]=d['expr']; MU[k]=d['mut']
    raw=np.load(f'{C}/{c}.npy').astype(np.float32)
    obs=raw[raw>=0]
    pl=np.median(obs) if obs.size else 2.0
    ploidy.append(pl)
    rel=np.where(raw>=0, raw-pl, 0.0)
    # GISTIC-like thresholds relative to sample ploidy
    CN[k]=np.clip(np.round(rel/max(1.0,pl/2.0)),-2,2)
    m=d['meth'].astype(np.float32)
    s=np.zeros(len(panel['meth']),dtype=np.float32); cnt=np.zeros_like(s)
    ok=~np.isnan(m)
    for pi in np.nonzero(ok)[0]:
        for gi in cols[pi]:
            s[gi]+=m[pi]; cnt[gi]+=1
    ME[k]=np.where(cnt>0,s/np.maximum(cnt,1),np.nan)
    if (k+1)%200==0: print(k+1,flush=True)
np.savez_compressed(os.environ.get('OUT','/home/user/extval/cptac3_matrices.npz'),
    mrna=MR,cnv=CN,mut=MU,meth=ME,cases=np.array(cases),
    labels=np.array([labels[c] for c in cases]),ploidy=np.array(ploidy),
    mrna_genes=np.array(panel['mrna']),cnv_genes=np.array(panel['cnv']),
    mut_genes=np.array(panel['mut']),meth_genes=np.array(panel['meth']))
print('ploidy median',float(np.median(ploidy)),'range',float(np.min(ploidy)),float(np.max(ploidy)))
print('meth NaN share',float(np.isnan(ME).mean()))
print('saved')
