"""Stage 1 external evaluation on CPTAC-3.

Loads the trained OncoBridge-CMT v7 checkpoint and scores it on CPTAC-3 tumors
harmonized onto the model's own gene panels. Inference only: no training.
"""
import argparse, json, sys
import numpy as np, torch
sys.path.insert(0, '/home/user/extval')
from model_v7 import OncoBridgeMMCAT_v7

CLASSES = ['bladder urothelial carcinoma','brain lower grade glioma','breast invasive carcinoma',
 'cervical & endocervical cancer','colon adenocarcinoma','esophageal carcinoma',
 'head & neck squamous cell carcinoma','kidney clear cell carcinoma','kidney papillary cell carcinoma',
 'liver hepatocellular carcinoma','lung adenocarcinoma','lung squamous cell carcinoma',
 'pancreatic adenocarcinoma','pheochromocytoma & paraganglioma','prostate adenocarcinoma','sarcoma',
 'skin cutaneous melanoma','stomach adenocarcinoma','testicular germ cell tumor','thymoma',
 'thyroid carcinoma','uterine corpus endometrioid carcinoma']

CFG = dict(embed_dim=384, num_heads=8, num_encoder_layers=6, num_cross_layers=4,
           cnn_kernel=16, cnn_stride=16, ff_dim=1536, dropout=0.20, gate_init=1.5,
           use_grad_ckpt=False, num_classes=22,
           num_mrna_genes=8011, num_cnv_genes=3500, num_mut_genes=2500, num_meth_genes=6000)

def harmonize(d):
    """Apply the modality-specific normalization the model was trained with,
    recomputed inside the external cohort (the training scalers cannot cross platforms)."""
    mrna = d['mrna'].astype(np.float32)                       # log2(TPM+1)
    mu, sd = mrna.mean(0), mrna.std(0)
    mrna = (mrna - mu) / np.where(sd > 0, sd, 1.0)            # mirrors StandardScaler
    cnv = d['cnv'].astype(np.float32) / 2.0                   # mirrors MaxAbsScaler on [-2,2]
    mut = d['mut'].astype(np.float32)                         # binary, unscaled
    meth = d['meth'].astype(np.float32)                       # beta values, unscaled
    gm = np.nanmean(meth, axis=0)
    gm = np.where(np.isnan(gm), 0.5, gm)
    idx = np.isnan(meth)
    meth[idx] = np.take(gm, np.nonzero(idx)[1])
    return [torch.from_numpy(x) for x in (mrna, cnv, mut, meth)]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--checkpoint', required=True)
    ap.add_argument('--matrices', default='/home/user/extval/cptac3_matrices.npz')
    ap.add_argument('--out', default='/home/user/extval/external_results.json')
    ap.add_argument('--random-init', action='store_true',
                    help='smoke test only: run an untrained model, NOT a result')
    a = ap.parse_args()

    d = np.load(a.matrices, allow_pickle=True)
    y_names = [str(s) for s in d['labels']]
    cases = [str(s) for s in d['cases']]
    print(f'External cohort: {len(cases)} tumors')
    for c in sorted(set(y_names)):
        print(f'  {c:<40s} {y_names.count(c)}')
    missing = [c for c in set(y_names) if c not in CLASSES]
    assert not missing, f'labels not in the 22-class panel: {missing}'
    y = np.array([CLASSES.index(c) for c in y_names])

    X = harmonize(d)
    model = OncoBridgeMMCAT_v7(CFG)
    if not a.random_init:
        sd = torch.load(a.checkpoint, map_location='cpu')
        sd = sd.get('state_dict', sd) if isinstance(sd, dict) and 'state_dict' in sd else sd
        sd = { (k[7:] if k.startswith('module.') else k): v for k, v in sd.items() }
        missing_k, unexpected = model.load_state_dict(sd, strict=False)
        print(f'checkpoint loaded | missing={len(missing_k)} unexpected={len(unexpected)}')
        if missing_k[:5]: print('  first missing:', missing_k[:5])
        if unexpected[:5]: print('  first unexpected:', unexpected[:5])
    else:
        print('*** RANDOM INIT SMOKE TEST — output is not a result ***')
    model.eval()

    logits = []
    with torch.no_grad():
        for i in range(0, len(cases), 16):
            batch = [x[i:i+16] for x in X]
            logits.append(model(*batch).float().cpu().numpy())
            if i % 320 == 0: print(f'  scored {i}/{len(cases)}', flush=True)
    logits = np.concatenate(logits)
    pred_all = logits.argmax(1)

    present = sorted(set(y))
    sub = logits[:, present]
    pred_restricted = np.array(present)[sub.argmax(1)]

    from sklearn.metrics import accuracy_score, f1_score, classification_report, confusion_matrix
    res = {
      'n': len(cases),
      'accuracy_22way': float(accuracy_score(y, pred_all)),
      'macro_f1_22way': float(f1_score(y, pred_all, average='macro', labels=present, zero_division=0)),
      'weighted_f1_22way': float(f1_score(y, pred_all, average='weighted', zero_division=0)),
      'accuracy_restricted': float(accuracy_score(y, pred_restricted)),
      'macro_f1_restricted': float(f1_score(y, pred_restricted, average='macro', labels=present, zero_division=0)),
      'per_class': classification_report(y, pred_all, labels=present,
                   target_names=[CLASSES[i] for i in present], output_dict=True, zero_division=0),
      'confusion_22way': confusion_matrix(y, pred_all, labels=list(range(22))).tolist(),
      'checkpoint': a.checkpoint, 'random_init_smoke_test': bool(a.random_init),
    }
    print(f"\n22-way accuracy      {res['accuracy_22way']:.4f}")
    print(f"22-way macro F1      {res['macro_f1_22way']:.4f}")
    print(f"restricted accuracy  {res['accuracy_restricted']:.4f}")
    print(classification_report(y, pred_all, labels=present,
          target_names=[CLASSES[i] for i in present], zero_division=0))
    json.dump(res, open(a.out, 'w'), indent=1)
    np.savez_compressed(a.out.replace('.json', '_predictions.npz'),
                        logits=logits, y=y, cases=np.array(cases))
    print('wrote', a.out)

if __name__ == '__main__':
    main()
