import json,csv,io,os,gzip,urllib.request,time,threading
import numpy as np
panel=[]
for r in csv.DictReader(open('/mnt/project-files/e4-gate-readout/results/gate_values_per_gene.csv')):
    if r['modality']=='cnv': panel.append(r['gene'])
IDX={g:i for i,g in enumerate(panel)}
OUT=os.environ.get('CNVOUT','/home/user/cptac_cnv_raw'); os.makedirs(OUT,exist_ok=True)
UA={'User-Agent':'research-client'}
def fetch(fid,tries=4):
    for t in range(tries):
        try:
            req=urllib.request.Request('https://api.gdc.cancer.gov/data/'+fid,headers=UA)
            with urllib.request.urlopen(req,timeout=300) as r: return r.read()
        except Exception:
            if t==tries-1: raise
            time.sleep(2*(t+1))
def do(case,fid):
    p=f'{OUT}/{case}.npy'
    if os.path.exists(p): return 'skip'
    b=fetch(fid)
    if b[:2]==b'\x1f\x8b': b=gzip.decompress(b)
    v=np.full(len(IDX),-1,dtype=np.int16)   # -1 = missing
    for r in csv.DictReader(io.StringIO(b.decode()),delimiter='\t'):
        i=IDX.get(r.get('gene_name'))
        if i is None: continue
        cn=r.get('copy_number')
        if cn in (None,'','NA'): continue
        try: v[i]=min(int(float(cn)),500)
        except: pass
    np.save(p,v); return 'ok'
plan=json.load(open(os.environ.get('PLAN','plan.json')))
items=[(c,f['cnv']) for c,f in plan.items()]
lock=threading.Lock(); st={'ok':0,'skip':0,'err':0}; t0=time.time()
def w(chunk):
    for c,fid in chunk:
        try: r=do(c,fid)
        except Exception as e: r='err'; print('ERR',c,repr(e)[:90],flush=True)
        with lock:
            st[r]+=1; n=sum(st.values())
            if n%100==0: print(n,st,f'{time.time()-t0:.0f}s',flush=True)
NW=16; chunks=[items[i::NW] for i in range(NW)]
ths=[threading.Thread(target=w,args=(c,)) for c in chunks]
[t.start() for t in ths]; [t.join() for t in ths]
print('DONE',st,f'{time.time()-t0:.0f}s')
