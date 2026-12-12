"""Search the inbox in Postgres; reuse embed_query() in your application worker."""
import argparse,json
from common import REVISION,connect,embed_query
from sql_queries import vector_search,text_search,keyword_search

def search(conn,query,method='embed',top_k=5):
    if method=='embed':return vector_search(conn,embed_query(query),REVISION,top_k)
    if method=='full-text':return text_search(conn,query,top_k)
    if method=='ilike':return keyword_search(conn,query,top_k)
    raise ValueError('Unknown method')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('query');p.add_argument('--method',choices=['embed','full-text','ilike','all'],default='embed');p.add_argument('--top-k',type=int,default=5);p.add_argument('--json',action='store_true');p.add_argument('--ann',action='store_true',help='Force HNSW for the small fixture, as in the benchmark; leave off for normal planner decisions.');a=p.parse_args()
    if not 1<=a.top_k<=100:p.error('top-k must be between 1 and 100.')
    if not a.query.strip() or len(a.query)>2000:p.error('Use a nonempty query up to 2,000 characters.')
    methods=['embed','full-text','ilike'] if a.method=='all' else [a.method]
    results={}
    with connect() as conn:
        for m in methods:
            with conn.transaction():
                if m=='embed' and a.ann:conn.execute('SET LOCAL enable_seqscan=off')
                rows=search(conn,a.query,m,a.top_k)
            results[m]=[dict(id=r[0],subject=r[1],body=r[2],score=float(r[3])) for r in rows]
    if a.json:print(json.dumps(results,indent=2));return
    print('Query: '+a.query)
    for m,rows in results.items():
        print(f'{m}: {len(rows)} rows')
        for r in rows:print(f"  {r['id']} | {r['score']:.3f} | {r['subject']}")
if __name__=='__main__':main()
