"""One frozen retrieval run against real Postgres; no synthetic SQL timings."""
import argparse,hashlib,json,os,platform,statistics,sys,time
from pathlib import Path
import numpy as np
import psycopg
from pgvector.psycopg import register_vector
import torch
from sentence_transformers import SentenceTransformer
from queries import VECTOR_SQL,vector_search,text_search,keyword_search,rrf
P=Path(__file__).parent
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,default=P/'rerun');args=parser.parse_args();OUT=args.output;OUT.mkdir(parents=True,exist_ok=True)
read=lambda n:json.loads((P/n).read_text())
write=lambda n,d:(OUT/n).write_text(json.dumps(d,indent=2,default=lambda x:float(x))+'\n')
assert not any(OUT.iterdir()),'Use an empty output folder; retain original and partial results'
assert all(hashlib.sha256((P/n).read_bytes()).hexdigest()==h for n,h in read('FREEZE.json').items())
plan=read('plan.json');emails=read('emails.json');queries=read('queries.json');key=read('answer-key.json')
torch.set_num_threads(4)
start=time.perf_counter();model=SentenceTransformer(plan['model'],revision=plan['revision'],trust_remote_code=True,device='cpu',tokenizer_kwargs={'tokenizer_type':'gpt2'});load_ms=(time.perf_counter()-start)*1000
start=time.perf_counter();vectors=model.encode([e['subject']+'\n'+e['body'] for e in emails],prompt_name='passage',normalize_embeddings=True,batch_size=32,show_progress_bar=False);ingest_embedding_ms=(time.perf_counter()-start)*1000
conn=psycopg.connect(os.environ.get('DATABASE_URL',''),autocommit=True)
conn.execute((P/'schema.sql').read_text())
register_vector(conn)
assert conn.execute('SELECT count(*) FROM inbox_emails').fetchone()[0]==0,'Use an empty dedicated test database'
start=time.perf_counter()
with conn.transaction():
 with conn.cursor() as c:
  c.executemany('INSERT INTO inbox_emails(id,subject,body,embedding,embedding_revision,content_sha256) VALUES (%s,%s,%s,%s,%s,%s)',[(e['id'],e['subject'],e['body'],v,plan['revision'],hashlib.sha256((e['subject']+'\n'+e['body']).encode()).hexdigest()) for e,v in zip(emails,vectors,strict=True)])
sql_ingest_ms=(time.perf_counter()-start)*1000;conn.execute('ANALYZE inbox_emails')
vc=psycopg.connect(os.environ.get('DATABASE_URL',''),autocommit=True);register_vector(vc);vc.execute('SET hnsw.ef_search=100');vc.execute('SET enable_seqscan=off')
ec=psycopg.connect(os.environ.get('DATABASE_URL',''),autocommit=True);register_vector(ec);ec.execute('SET enable_indexscan=off');ec.execute('SET enable_bitmapscan=off')
results=[];journal=[]
for qi,q in enumerate(queries):
 timings={m:[] for m in ['embed','full_text','ilike','hybrid']};enc_times=[];saved={}
 for repeat in range(-1,5):
  t=time.perf_counter();v=model.encode([q['query']],prompt_name='query',normalize_embeddings=True,show_progress_bar=False)[0];enc=(time.perf_counter()-t)*1000
  funcs={'embed':lambda:vector_search(vc,v,plan['revision']),'full_text':lambda:text_search(conn,q['query']),'ilike':lambda:keyword_search(conn,q['query']),'hybrid':lambda:rrf(vector_search(vc,v,plan['revision'],50),text_search(conn,q['query'],50))}
  methods=list(funcs);shift=(qi+max(repeat,0))%4;methods=methods[shift:]+methods[:shift]
  for m in methods:
   t=time.perf_counter();rows=funcs[m]();ms=(time.perf_counter()-t)*1000
   if repeat>=0:timings[m].append(ms);journal.append(dict(query_id=q['id'],repeat=repeat,method=m,sql_ms=ms,encoding_ms=enc if m in ['embed','hybrid'] else 0,end_to_end_ms=ms+(enc if m in ['embed','hybrid'] else 0)))
   if repeat==0:saved[m]=[r[0] for r in rows]
  if repeat>=0:enc_times.append(enc)
 exact=[r[0] for r in vector_search(ec,v,plan['revision'])]
 row=dict(**q,rankings=saved,exact_ids=exact,ann_overlap_at10=len(set(exact)&set(saved['embed']))/10,timings={m:dict(sql_median_ms=statistics.median(timings[m]),end_to_end_median_ms=statistics.median([x['end_to_end_ms'] for x in journal if x['query_id']==q['id'] and x['method']==m])) for m in timings},encoding_median_ms=statistics.median(enc_times))
 for m,ids in saved.items():row[m]=dict(hit1=bool(set(ids[:1])&set(key[q['id']])),hit5=bool(set(ids[:5])&set(key[q['id']])),recall10=len(set(ids[:10])&set(key[q['id']]))/len(key[q['id']]))
 results.append(row)
 with (OUT/'raw.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 print(q['id'],q['split'],{m:row[m]['hit5'] for m in saved},flush=True)
 if qi==0:
  explain=vc.execute('EXPLAIN (FORMAT JSON) '+VECTOR_SQL,(v,plan['revision'],v,10)).fetchone()[0]
  assert 'inbox_embedding_hnsw' in json.dumps(explain),'HNSW not used'
  write('hnsw-plan.json',explain)
metrics={}
for split in ['DEV','TEST']:
 rows=[r for r in results if r['split']==split]
 metrics[split]={'n':len(rows)}
 for m in ['embed','full_text','ilike','hybrid']:
  metrics[split][m]={k:sum(r[m][k] for r in rows)/len(rows) for k in ['hit1','hit5','recall10']}
  for k in ['sql_median_ms','end_to_end_median_ms']:
   values=[r['timings'][m][k] for r in rows]
   metrics[split][m][k]=statistics.median(values);metrics[split][m][k.replace('median','p95')]=float(np.percentile(values,95))
 metrics[split]['ann_exact_overlap_at10']=statistics.mean(r['ann_overlap_at10'] for r in rows)
def helps(split):
 e,h=metrics[split]['embed'],metrics[split]['hybrid']
 return h['hit5']>=e['hit5'] and h['recall10']>=e['recall10'] and (h['hit5']>e['hit5'] or h['recall10']>e['recall10'])
metrics['gates']={'headline':metrics['TEST']['embed']['hit5']>=.75,'include_hybrid':helps('DEV') and helps('TEST')}
metrics['runtime']={'python':platform.python_version(),'platform':platform.platform(),'postgres_version':conn.execute('SHOW server_version').fetchone()[0],'pgvector_version':conn.execute("SELECT extversion FROM pg_extension WHERE extname='vector'").fetchone()[0],'model':plan['model'],'revision':plan['revision'],'torch_threads':4,'model_load_ms':load_ms,'corpus_embedding_ms':ingest_embedding_ms,'sql_ingest_ms':sql_ingest_ms,'notes':'Native private PostgreSQL, not Docker; warmed connections, single client, local shared laptop, no connection setup included; ANN plan forced for vector via enable_seqscan=off, settings excluded from query timing; one untimed warmup then 5 repeats per query; encoding is fresh each repeat.'}
write('metrics.json',metrics);write('latencies.json',journal)
write('showcase.json',{'query':queries[0]['query'],'rankings':results[0]['rankings'],'matching_emails':[e for e in emails if e['id'] in results[0]['rankings']['embed'][:3]]})
print(json.dumps(metrics,indent=2));ec.close();vc.close();conn.close()
