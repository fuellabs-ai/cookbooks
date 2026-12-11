#!/usr/bin/env python3
"""Embeddings: HobbyLM-Embed 140M. Language model: HobbyLM-1B (or a small helper model).
https://huggingface.co/harims95/hobbylm-embed-140m
https://huggingface.co/harims95/hobbylm-1B-instruct
"""
import argparse,csv,json,os,re,urllib.request
from pathlib import Path
import numpy as np
from clustering import cluster
from sklearn.feature_extraction.text import TfidfVectorizer
from naming import model_call as name_group, HobbyNamer, clean_name

LLM_CHOICES = ["hobbylm-1b", "qwen2.5-3b", "liquid-1.2b"]
# default = model that passed this demo's live check; switch to hobbylm-1b with --llm hobbylm-1b
DEFAULT_LLM = json.loads((Path(__file__).parent/'config/gate.json').read_text())['default_llm']
MODEL_NAMES = {'hobbylm-1b':'HobbyLM-1B','qwen2.5-3b':'Qwen2.5-3B','liquid-1.2b':'Liquid-1.2B'}
MODEL = 'harims95/hobbylm-embed-140m'
REVISION = 'ea708cee107818fa0c1871eebd26d82a1e3fb1aa'


def embed(texts,url=None):
    if url:
        request=urllib.request.Request(url,json.dumps({'texts':texts,'kind':'plain'}).encode(),{'Content-Type':'application/json'})
        with urllib.request.urlopen(request,timeout=240) as r:return np.asarray(json.load(r)['vectors'])
    import torch
    torch.set_num_threads(4)
    from sentence_transformers import SentenceTransformer
    model=SentenceTransformer('harims95/hobbylm-embed-140m',revision='ea708cee107818fa0c1871eebd26d82a1e3fb1aa',trust_remote_code=True,device='cpu',tokenizer_kwargs={'tokenizer_type':'gpt2'})
    return model.encode(texts,normalize_embeddings=True,show_progress_bar=False)


def run(rows,k,encoder,namer):
    texts=[r['text'] for r in rows]
    vectors=np.asarray(encoder(texts),dtype=np.float64)
    labels=cluster(vectors,k)
    keywords=cluster(TfidfVectorizer().fit_transform(texts).toarray(),k)
    groups=[]
    for label in sorted(set(labels)):
        indices=[i for i,x in enumerate(labels) if x==label]
        examples=[texts[i] for i in indices[:3]]
        reply=namer(examples) if namer and len(examples)>1 else {'name':f'Group {label+1}','model':'none','ms':0}
        unit=vectors[indices]/np.maximum(np.linalg.norm(vectors[indices],axis=1,keepdims=True),1e-30)
        centroid=unit.mean(axis=0)
        typical=indices[int(np.argmax(unit@centroid))]
        groups.append(dict(typical_review=texts[typical],size=len(indices),examples=examples,reviews=[texts[i] for i in indices],**reply))
    return sorted(groups,key=lambda g:-g["size"]),labels,keywords

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,default=Path(__file__).with_name('samples')/'reviews.json')
    p.add_argument('--groups',type=int,default=8,choices=range(3,9))
    p.add_argument('--embed-url',default=os.getenv('EMBED_URL'))
    p.add_argument('--llm-url',default=os.getenv('LLM_URL'))
    p.add_argument('--llm',choices=LLM_CHOICES,default=DEFAULT_LLM)
    p.add_argument('--sample',type=int,help='Take evenly spaced reviews, without shuffling or tuning.')
    p.add_argument('--no-names',action='store_true')
    p.add_argument('--vectors',type=Path,help='Reuse saved vectors for the exact input order; avoids another embedding call.')
    p.add_argument('--text-column',default='review')
    p.add_argument('--rating-column')
    p.add_argument('--low-stars',action='store_true')
    a=p.parse_args(argv)
    if a.input.suffix.lower()=='.csv':
        with a.input.open(newline='',encoding='utf-8-sig') as f:
            data=list(csv.DictReader(f))
        rows=[{'text':r[a.text_column],'rating':r.get(a.rating_column) if a.rating_column else None} for r in data if r[a.text_column].strip()]
    elif a.input.suffix.lower()=='.txt':
        content=a.input.read_text().strip()
        rows=[{'text':r.strip()} for r in re.split(r'\n\s*\n' if re.search(r'\n\s*\n',content) else r'\n',content) if r.strip()]
    else: rows=json.loads(a.input.read_text())
    if a.low_stars:
        def low(r):
            value=str(r.get('rating') or '')
            if re.fullmatch(r'[12](?:\.0)?',value): return True
            value=r['text']
            return bool(re.search(r'(?:[12](?:\.0)?\s*(?:stars?\b|/5)|Rated\s+[12](?:\.0)?\b|★☆☆☆☆|★★☆☆☆)',value,re.I))
        rows=[r for r in rows if low(r)]
    if a.sample is not None:
        if not a.groups <= a.sample <= len(rows): p.error('--sample must be between the group count and input size.')
        rows=[rows[i*len(rows)//a.sample] for i in range(a.sample)]
    cached=np.asarray(json.loads(a.vectors.read_text())['vectors']) if a.vectors else None
    if cached is not None and len(cached)!=len(rows): p.error('Saved vectors must match the selected input exactly.')
    if len(rows)<a.groups: p.error('Use at least as many reviews as groups.')
    print('HobbyLM-Embed 140M'+('' if a.no_names else ' + '+MODEL_NAMES[a.llm]),flush=True)
    if a.no_names: namer=None
    elif a.llm=='hobbylm-1b':
        print('First run downloads ~4.4 GB of public weights; can take several minutes on CPU.',flush=True)
        namer=HobbyNamer()
    else:
        url=a.llm_url or 'http://127.0.0.1:8080/v1/chat/completions'
        namer=lambda texts:name_group(texts,url,a.llm)
    groups,_,_=run(rows,a.groups,lambda ts:cached if cached is not None else embed(ts,a.embed_url),namer)
    for g in groups:
        print('Most typical review (picked by HobbyLM-Embed): '+g['typical_review'])
        name=clean_name(g['name']) if g['model']!='none' else ''
        if name: print('Suggested name: '+name)
        print(f"{g['size']} reviews | {g['model']} | {g['ms']} ms")
        for example in g['examples']: print('  '+example)
if __name__=='__main__':main()
