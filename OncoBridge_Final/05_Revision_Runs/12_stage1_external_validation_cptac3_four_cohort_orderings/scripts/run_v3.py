"""External scoring with cross-platform quantile harmonisation onto the training distribution."""
import argparse,json,sys
import numpy as np, torch
sys.path.insert(0,'/home/user/extval')
from model_v7 import OncoBridgeMMCAT_v7
from run_external_inference import CFG, CLASSES
from sklearn.metrics import accuracy_score,f1_score,classification_report,confusion_matrix

def qmap(X, trainq, const='spread'):
    """Map each column of X onto the training cohort's distribution for that gene,
    by rank. trainq: (101, G) quantiles of the raw training values."""
    n,G=X.shape
    out=np.empty_like(X,dtype=np.float32)
    grid=np.linspace(0,1,101)
    order=np.argsort(X,axis=0,kind='stable')
    ranks=np.empty_like(order)
    ar=np.arange(n)
    for g in range(G):
        ranks[order[:,g],g]=ar
    p=(ranks+0.5)/n
    constcols=(X.max(0)==X.min(0))
    for g in range(G):
        if const=='median' and constcols[g]:
            out[:,g]=np.float32(trainq[50,g]); continue
        out[:,g]=np.interp(p[:,g],grid,trainq[:,g])
    return out

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--matrices',required=True); ap.add_argument('--out',required=True)
    ap.add_argument('--checkpoint',default='/home/user/ckpt/oncobridge_v7_best.pt')
    ap.add_argument('--mode',default='quantile',choices=['quantile','cohort'])
    ap.add_argument('--const',default='spread',choices=['spread','median'])
    ap.add_argument('--permute',type=int,default=0)
    a=ap.parse_args()
    d=np.load(a.matrices,allow_pickle=True); R=np.load('/home/user/extval/train_reference.npz',allow_pickle=True)
    y_names=[str(s) for s in d['labels']]; y=np.array([CLASSES.index(c) for c in y_names])
    mrna=d['mrna'].astype(np.float32); meth=d['meth'].astype(np.float32)
    cnv=d['cnv'].astype(np.float32); mut=d['mut'].astype(np.float32)
    cases=d['cases']
    if a.permute:
        rng=np.random.default_rng(a.permute); o=rng.permutation(len(y))
        mrna,meth,cnv,mut,y,cases=mrna[o],meth[o],cnv[o],mut[o],y[o],cases[o]
        print('case order permuted with seed',a.permute)
    gm=np.nanmean(meth,axis=0); gm=np.where(np.isnan(gm),0.5,gm)
    bad=np.isnan(meth); meth[bad]=np.take(gm,np.nonzero(bad)[1])
    if a.mode=='quantile':
        mrna=qmap(mrna,R['mrna_train_raw_q'],a.const); meth=qmap(meth,R['meth_train_raw_q'],a.const)
        cnv=qmap(cnv,R['cnv_train_raw_q'],a.const)
        mrna=(mrna-R['mrna_mean'])/R['mrna_scale']
        cnv=cnv/R['cnv_scale']
    else:
        mrna=(mrna-mrna.mean(0))/np.where(mrna.std(0)>0,mrna.std(0),1); cnv=cnv/2.0
    X=[torch.from_numpy(np.ascontiguousarray(x,dtype=np.float32)) for x in (mrna,cnv,mut,meth)]
    model=OncoBridgeMMCAT_v7(CFG)
    sd=torch.load(a.checkpoint,map_location='cpu',weights_only=False)
    sd={(k[7:] if k.startswith('module.') else k):v for k,v in sd.items()}
    model.load_state_dict(sd,strict=True); model.eval(); torch.set_num_threads(8)
    L=[]
    with torch.no_grad():
        for i in range(0,len(y),16): L.append(model(*[x[i:i+16] for x in X]).numpy())
    L=np.concatenate(L); pred=L.argmax(1)
    present=sorted(set(y)); predr=np.array(present)[L[:,present].argmax(1)]
    res={'mode':a.mode,'const':a.const,'permute':a.permute,'n':len(y),
      'accuracy_22way':float(accuracy_score(y,pred)),
      'macro_f1_22way':float(f1_score(y,pred,average='macro',labels=present,zero_division=0)),
      'accuracy_restricted':float(accuracy_score(y,predr)),
      'macro_f1_restricted':float(f1_score(y,predr,average='macro',labels=present,zero_division=0)),
      'per_class':classification_report(y,pred,labels=present,target_names=[CLASSES[i] for i in present],
                   output_dict=True,zero_division=0),
      'confusion_22way':confusion_matrix(y,pred,labels=list(range(22))).tolist()}
    print(f"[{a.mode}] n={len(y)}  22-way {res['accuracy_22way']:.4f}  macroF1 {res['macro_f1_22way']:.4f}  restricted {res['accuracy_restricted']:.4f}")
    print(classification_report(y,pred,labels=present,target_names=[CLASSES[i] for i in present],zero_division=0))
    json.dump(res,open(a.out,'w'),indent=1)
    np.savez_compressed(a.out.replace('.json','_predictions.npz'),logits=L,y=y,cases=cases)
main()
