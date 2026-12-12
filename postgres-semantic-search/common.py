"""Shared CPU model and Postgres connection settings."""
import hashlib,json,os
from functools import lru_cache
from pathlib import Path
MODEL='harims95/hobbylm-embed-140m'
REVISION='ea708cee107818fa0c1871eebd26d82a1e3fb1aa'
DIMENSIONS=512

def content_hash(email):
    return hashlib.sha256((email['subject']+'\n'+email['body']).encode()).hexdigest()

def load_emails(path):
    rows=json.loads(Path(path).read_text(encoding='utf-8'))
    if not isinstance(rows,list) or not rows:raise ValueError('Use a nonempty JSON array of emails.')
    seen=set()
    for r in rows:
        if not isinstance(r,dict) or not all(isinstance(r.get(k),str) and r[k].strip() for k in ['id','subject','body']):raise ValueError('Each email needs nonempty string id, subject and body fields.')
        if len(r['id'])>128:raise ValueError('Email IDs must be at most 128 characters.')
        if r['id'] in seen:raise ValueError('Email IDs must be unique.')
        seen.add(r['id'])
    return rows

def connect(init_schema=False):
    import psycopg
    from pgvector.psycopg import register_vector
    c=psycopg.connect(os.environ.get('DATABASE_URL',''),autocommit=True)
    # Fresh databases need schema.sql before registering its vector type.
    if init_schema:
        c.execute(Path(__file__).with_name('schema.sql').read_text())
    register_vector(c)
    c.execute('SET hnsw.ef_search=100')
    return c

@lru_cache(maxsize=1)
def encoder():
    import torch
    from sentence_transformers import SentenceTransformer
    torch.set_num_threads(4)
    return SentenceTransformer(MODEL,revision=REVISION,trust_remote_code=True,device='cpu',tokenizer_kwargs={'tokenizer_type':'gpt2'})

def embed_passages(rows):
    return encoder().encode([r['subject']+'\n'+r['body'] for r in rows],prompt_name='passage',normalize_embeddings=True,batch_size=32,show_progress_bar=False)

def embed_query(query):
    return encoder().encode([query],prompt_name='query',normalize_embeddings=True,show_progress_bar=False)[0]
