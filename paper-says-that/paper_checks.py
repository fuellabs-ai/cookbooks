"""Numeric comparison only: no semantic verdict or model calls."""
import re
NUM=re.compile(r'(?<![\w.])\d[\d,]*(?:\.\d+)?(?:\s*(?:%|[×xX]|percent\b|times\b|GB\b|MB\b|TB\b|hours?\b|days?\b|tokens?\b|parameters?\b))?',re.I)
def quantities(text):
    out={}
    for m in NUM.finditer(text):
        raw=m.group().strip();v=re.sub(r'[\s,]','',raw.lower()).replace('percent','%').replace('times','×')
        if v.endswith('x'):v=v[:-1]+'×'
        out[v]=raw
    return out

def number_flag(claim,passages):
    own=quantities(claim);near=quantities(' '.join(p['text'] for p in passages[:3]));missing=[raw for key,raw in own.items() if key not in near]
    return dict(flag=bool(missing),missing=missing,nearby=list(near.values()),message=('Your claim says '+', '.join(missing)+'. The closest passages contain '+(', '.join(near.values()) or 'no matching number')+'. Check it.') if missing else '')
