#!/usr/bin/env python3
"""Evaluate within-CV retrieval against positive labelled sentences.

For each (CV, requirement) with a positive label, success means the retrieved
quote exactly matches one of its positive labelled sentences, after masking and
terminal-period normalization. Negative labels cannot define a retrieval target;
they are reported separately as diagnostics, never as proof verdict accuracy.
"""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from find_proof import DEFAULT_MODEL, MODEL_REVISION, Encoder, load_candidates, load_model, mask, read_requirements, screen


def normal(s):
    return ' '.join(mask(s).strip().rstrip('.').split())


def evaluate(folder, encode):
    paths=sorted((folder/'cvs').glob('*.txt'))
    candidates=screen(read_requirements(folder/'job.txt'),load_candidates(paths),encode)
    by_file={c.file:c for c in candidates}
    raw={p.name:p.read_text() for p in paths}
    labels=list(csv.DictReader((folder/'labels.csv').open()))
    targets={}; negatives={}
    for r in labels:
        owners=[n for n,t in raw.items() if r['sentence'].rstrip('.') in t]
        if len(owners)!=1: raise ValueError(f'Nonunique owner: {r}')
        key=(owners[0],r['requirement'])
        group=targets if r['label']=='shown' else negatives
        group.setdefault(key,[]).append(r['sentence'])
    cases=[]
    for (cv,req),sentences in targets.items():
        c=by_file[cv]; m=next(m for m in c.matches if m.requirement==req)
        cases.append({'candidate':c.label,'requirement':req,'expected':list(map(mask,sentences)),'quote':m.sentence,'hit':normal(m.sentence) in list(map(normal,sentences))})
    neg_cases=[]
    for (cv,req),sentences in negatives.items():
        c=by_file[cv];m=next(m for m in c.matches if m.requirement==req)
        neg_cases.append({'candidate':c.label,'requirement':req,'quote':m.sentence,'retrieved_negative_label':normal(m.sentence) in list(map(normal,sentences))})
    q=encode([r['requirement'] for r in labels],'query')
    p=encode([r['sentence'] for r in labels],'passage')
    scores=(q*p).sum(1); pos=np.array([r['label']=='shown' for r in labels])
    comparisons=scores[pos,None]-scores[None,~pos]
    auc=float(((comparisons>0)+.5*(comparisons==0)).mean())
    return {'n_label_pairs':len(labels),'positive_label_pairs':int(pos.sum()),'negative_label_pairs':int((~pos).sum()),'pair_auc':auc,'hits':sum(c['hit'] for c in cases),'n':len(cases),'cases':cases,'negative_diagnostics':neg_cases}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folders',nargs='+',type=Path)
    ap.add_argument('--device',default='cpu')
    ap.add_argument('--out',type=Path,default=Path('output/labels_test.json'))
    a=ap.parse_args();encode=Encoder(load_model(DEFAULT_MODEL,a.device))
    results={f.name:evaluate(f,encode) for f in a.folders}
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps({'revision':MODEL_REVISION,'definition':__doc__,'results':results},indent=2)+'\n')
    for name,r in results.items():
        print(f"{name}: exact positive target retrieved {r['hits']}/{r['n']}; labelled-pair AUC {r['pair_auc']:.3f} ({r['n_label_pairs']} pairs)")

if __name__=='__main__': main()
