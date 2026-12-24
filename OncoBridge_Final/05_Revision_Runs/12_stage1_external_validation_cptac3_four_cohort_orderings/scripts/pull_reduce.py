import json,csv,gzip,io,os,sys,urllib.request,time,threading
import numpy as np
DATA=os.environ.get('OUTDIR','/home/user/cptac_data')
PROBE_DIR='/home/user/cptac_probe'
UA={'User-Agent':'research-client'}
NONSILENT={'Missense_Mutation','Nonsense_Mutation','Frame_Shift_Del','Frame_Shift_Ins',
 'In_Frame_Del','In_Frame_Ins','Splice_Site','Translation_Start_Site','Nonstop_Mutation',
 'Nonsense','Splice_Region'}

panel={'mrna':[],'cnv':[],'meth':[],'mut':[]}
for r in csv.DictReader(open('/mnt/project-files/e4-gate-readout/results/gate_values_per_gene.csv')):
    panel[r['modality']].append(r['gene'])
probe_map=json.load(open(f'{PROBE_DIR}/meth_probe_to_panelgene.json'))
PROBES=sorted(probe_map)
PIDX={p:i for i,p in enumerate(PROBES)}
MIDX={g:i for i,g in enumerate(panel['mrna'])}
CIDX={g:i for i,g in enumerate(panel['cnv'])}
UIDX={g:i for i,g in enumerate(panel['mut'])}

def fetch(fid,tries=4):
    for t in range(tries):
        try:
            req=urllib.request.Request('https://api.gdc.cancer.gov/data/'+fid,headers=UA)
            with urllib.request.urlopen(req,timeout=300) as r: return r.read()
        except Exception as e:
            if t==tries-1: raise
            time.sleep(2*(t+1))

def parse_expr(b):
    v=np.zeros(len(MIDX),dtype=np.float32)
    f=io.StringIO(b.decode()); next(f)
    for r in csv.DictReader(f,delimiter='\t'):
        g=r.get('gene_name'); i=MIDX.get(g)
        if i is None or not r.get('tpm_unstranded'): continue
        try: x=float(r['tpm_unstranded'])
        except: continue
        if x>v[i]: v[i]=x
    return np.log2(v+1.0)

CNMAP=lambda n: -2 if n==0 else (-1 if n==1 else (0 if n==2 else (1 if n<=4 else 2)))
def parse_cnv(b):
    v=np.zeros(len(CIDX),dtype=np.int8)
    for r in csv.DictReader(io.StringIO(b.decode()),delimiter='\t'):
        i=CIDX.get(r.get('gene_name'))
        if i is None: continue
        cn=r.get('copy_number')
        if cn in (None,'','NA'): continue
        try: v[i]=CNMAP(int(float(cn)))
        except: pass
    return v

def parse_mut(b):
    v=np.zeros(len(UIDX),dtype=np.int8)
    txt=gzip.decompress(b).decode(errors='replace')
    f=io.StringIO('\n'.join(l for l in txt.split('\n') if not l.startswith('#')))
    for r in csv.DictReader(f,delimiter='\t'):
        if r.get('Variant_Classification') not in NONSILENT: continue
        i=UIDX.get(r.get('Hugo_Symbol'))
        if i is not None: v[i]=1
    return v

def parse_meth(b):
    v=np.full(len(PROBES),np.nan,dtype=np.float32)
    for line in b.decode().split('\n'):
        if not line: continue
        p,_,rest=line.partition('\t')
        i=PIDX.get(p)
        if i is None: continue
        if rest and rest!='NA':
            try: v[i]=float(rest)
            except: pass
    return v

PARSE={'expr':parse_expr,'cnv':parse_cnv,'mut':parse_mut,'meth':parse_meth}

def do_case(case,files):
    out=f'{DATA}/{case}.npz'
    if os.path.exists(out): return 'skip'
    res={}
    for layer,fid in files.items():
        b=fetch(fid)
        if layer!='mut' and b[:2]==b'\x1f\x8b': b=gzip.decompress(b)
        res[layer]=PARSE[layer](b)
    np.savez_compressed(out,**{k:(v.astype(np.float16) if k=='meth' else v) for k,v in res.items()})
    return 'ok'

if __name__=='__main__':
    plan=json.load(open(os.environ.get('PLAN','/home/user/extval/plan.json')))
    items=list(plan.items())
    if len(sys.argv)>1: items=items[:int(sys.argv[1])]
    lock=threading.Lock(); stats={'ok':0,'skip':0,'err':0}; t0=time.time()
    def worker(chunk):
        for case,files in chunk:
            try: r=do_case(case,files)
            except Exception as e:
                r='err'; print('ERR',case,repr(e)[:120],flush=True)
            with lock:
                stats[r]+=1
                n=stats['ok']+stats['skip']+stats['err']
                if n%25==0: print(f'{n}/{len(items)} ok={stats["ok"]} err={stats["err"]} {time.time()-t0:.0f}s',flush=True)
    NW=16
    chunks=[items[i::NW] for i in range(NW)]
    ths=[threading.Thread(target=worker,args=(c,)) for c in chunks]
    [t.start() for t in ths]; [t.join() for t in ths]
    print('DONE',stats,f'{time.time()-t0:.0f}s',flush=True)
