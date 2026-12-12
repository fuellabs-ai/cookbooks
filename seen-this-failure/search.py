"""Search maintenance history locally on CPU with public, pinned weights."""
import argparse, csv, json
from pathlib import Path
MODEL='harims95/hobbylm-embed-140m'
REVISION='ea708cee107818fa0c1871eebd26d82a1e3fb1aa'

def load_orders(path):
    with Path(path).open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f,strict=True)
        header=reader.fieldnames
        if not header or len(set(header))!=len(header) or not {'id','symptom','fix'}<=set(header):
            raise ValueError('CSV must have unique id,symptom,fix headers; asset is optional.')
        orders=[];seen=set()
        for i,row in enumerate(reader,2):
            if None in row or any(v is None for v in row.values()):raise ValueError(f'Wrong number of cells on row {i}.')
            o={k:v.strip() for k,v in row.items()}
            if not all(o[k] for k in ['id','symptom','fix']):raise ValueError(f'Missing value on row {i}.')
            if o['id'] in seen:raise ValueError(f'Duplicate ID on row {i}.')
            if len(o['symptom'])>2000 or len(o['fix'])>2000 or len(o['id'])>100 or len(o.get('asset',''))>150:raise ValueError(f'Field too long on row {i}.')
            seen.add(o['id']);o['asset']=o.get('asset') or 'Unspecified asset';orders.append(o)
    if not orders:raise ValueError('CSV has no work orders.')
    return orders

def rank(orders,vectors,query,k=3):
    return sorted(zip(orders,[sum(a*b for a,b in zip(v,query,strict=True)) for v in vectors],strict=True),key=lambda x:-x[1])[:k]

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--csv',type=Path,default=Path(__file__).parent/'samples/orders.csv');p.add_argument('--fault',required=True);p.add_argument('--json',action='store_true');a=p.parse_args()
    if not 3<=len(a.fault.strip())<=1000:p.error('Use a fault description of 3 to 1,000 characters.')
    orders=load_orders(a.csv)
    import torch
    from sentence_transformers import SentenceTransformer
    torch.set_num_threads(4)
    model=SentenceTransformer(MODEL,revision=REVISION,trust_remote_code=True,device='cpu',tokenizer_kwargs={'tokenizer_type':'gpt2'})
    vectors=model.encode([o['asset']+'\n'+o['symptom'] for o in orders],prompt_name='passage',normalize_embeddings=True,batch_size=32,show_progress_bar=False)
    query=model.encode([a.fault],prompt_name='query',normalize_embeddings=True,show_progress_bar=False)[0]
    picks=rank(orders,vectors,query)
    if a.json:
        print(json.dumps([dict(order=o,similarity=float(s)) for o,s in picks],indent=2));return
    print(f'Searched {len(orders)} fictional work orders.' if a.csv==p.get_default('csv') else f'Searched {len(orders)} work orders.')
    for o,s in picks:
        print(f"{o['id']} | {o['asset']} | similarity {s:.3f}\n  Symptom: {o['symptom']}\n  Recorded fix: {o['fix']}")
    print('Similar history does not establish the cause of this fault.')
if __name__=='__main__':main()
