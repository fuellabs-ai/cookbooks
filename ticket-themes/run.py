#!/usr/bin/env python3
"""Embeddings: HobbyLM-Embed 140M. Language model: HobbyLM-1B (or a small helper model).
https://huggingface.co/harims95/hobbylm-embed-140m
https://huggingface.co/harims95/hobbylm-1B-instruct
"""
import argparse,csv,hashlib,json,re
from pathlib import Path
import numpy as np
from sklearn.cluster import AgglomerativeClustering
from sklearn.preprocessing import normalize
from naming import HobbyNamer,model_call,clean_name
LLM_CHOICES = ['hobbylm-1b','qwen2.5-3b','liquid-1.2b']
# Default is configured in gate.json; no naming-quality pass is claimed.
# Switch to experimental public weights with --llm hobbylm-1b; --no-names skips naming.
GATE=json.loads((Path(__file__).parent/'config/gate.json').read_text())
DEFAULT_LLM=GATE['default_llm']
MODEL='harims95/hobbylm-embed-140m'
REVISION='ea708cee107818fa0c1871eebd26d82a1e3fb1aa'

def embed(texts):
 import torch
 from sentence_transformers import SentenceTransformer
 torch.set_num_threads(4)
 model=SentenceTransformer(MODEL,revision=REVISION,trust_remote_code=True,device='cpu',tokenizer_kwargs={'tokenizer_type':'gpt2'})
 return model.encode(texts,normalize_embeddings=True,show_progress_bar=False)

def read(path,column='subject',week=None):
 if path.suffix.lower()=='.csv':
  with path.open(encoding='utf-8-sig',newline='') as f:rows=[{'text':r[column]} for r in csv.DictReader(f) if r[column].strip()]
 elif path.suffix.lower()=='.json':rows=json.loads(path.read_text())
 else:
  s=path.read_text().strip();rows=[{'text':t.strip()} for t in re.split(r'\n\s*\n' if re.search(r'\n\s*\n',s) else r'\n',s) if t.strip()]
 return [{**r,'week':week or r.get('week','this')} for r in rows]

def group(rows,vectors,k):
 if not 1<=k<=len(rows):raise ValueError('Use a group count between one and the ticket count.')
 x=normalize(vectors);labels=AgglomerativeClustering(n_clusters=k,linkage='ward',metric='euclidean').fit_predict(x) if len(rows)>1 else np.array([0])
 groups=[]
 for c in sorted(set(labels)):
  ids=np.where(labels==c)[0].tolist();order=np.argsort(-(x[ids]@x[ids].mean(axis=0)),kind='stable');central=[ids[j] for j in order[:3]]
  last=sum(rows[i]['week']=='last' for i in ids);this=len(ids)-last
  marker='New' if not last else 'Growing' if this>=last*2 and this>=10 else 'Shrinking' if this<last else 'Steady'
  groups.append(dict(indices=ids,central=central,typical=rows[central[0]]['text'],last=last,this=this,marker=marker))
 return sorted(groups,key=lambda g:({'New':0,'Growing':1,'Steady':2,'Shrinking':3}[g['marker']],-g['this'],g['indices'][0]))

def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--input',type=Path,default=Path(__file__).parent/'samples/tickets.json');p.add_argument('--last-week',type=Path);p.add_argument('--this-week',type=Path);p.add_argument('--text-column',default='subject');p.add_argument('--groups',type=int,default=6)
 p.add_argument('--no-names',action='store_true');p.add_argument('--llm',choices=LLM_CHOICES,default=None);p.add_argument('--llm-url',default='http://127.0.0.1:8080/v1/chat/completions');p.add_argument('--vectors',type=Path,help='Saved vectors with SHA-256 of exact text sequence; no model rerun.')
 a=p.parse_args(argv)
 if bool(a.last_week)!=bool(a.this_week):p.error('Provide both --last-week and --this-week.')
 rows=read(a.last_week,a.text_column,'last')+read(a.this_week,a.text_column,'this') if a.last_week else read(a.input,a.text_column)
 if not rows:p.error('Input is empty.')
 texts=[r['text'] for r in rows];llm=a.llm or DEFAULT_LLM;names=not a.no_names and (a.llm is not None or GATE['naming_enabled'])
 print('HobbyLM-Embed 140M'+(' + '+llm if names else ' | source ticket headings'),flush=True)
 if a.vectors:
  cached=json.loads(a.vectors.read_text());digest=hashlib.sha256(json.dumps(texts,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
  if cached['texts_sha256']!=digest:p.error('Saved vectors do not match input text and order.')
  vectors=np.asarray(cached['vectors'])
 else:vectors=embed(texts)
 namer=None
 if names:
  if llm=='hobbylm-1b':
   print('Public HobbyLM-1B weights; this can take a minute on CPU. Experimental output follows.',flush=True);namer=HobbyNamer()
  else:namer=lambda ts:model_call(ts,a.llm_url,llm)
 for g in group(rows,vectors,a.groups):
  print('Most typical ticket: '+g['typical'],flush=True)
  print(f"{g['marker']} | {g['last']} last week -> {g['this']} this week | {len(g['indices'])} tickets",flush=True)
  if namer and len(g['central'])>1:
   try:
    result=namer([rows[i]['text'] for i in g['central']]);print(f"Suggested name: {clean_name(result['name'])} | {result['model']} | {result['ms']} ms",flush=True)
   except Exception as exc:print('Name unavailable: '+str(exc),flush=True)
  for i in g['central']:print('  '+rows[i]['text'],flush=True)
if __name__=='__main__':main()
