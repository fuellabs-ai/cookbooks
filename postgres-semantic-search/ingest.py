"""Embed a JSON inbox in batches and upsert it into the same Postgres table."""
import argparse
from pathlib import Path
from common import REVISION,connect,content_hash,embed_passages,load_emails
UPSERT='''INSERT INTO inbox_emails(id,subject,body,embedding,embedding_revision,content_sha256)
 VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT(id) DO UPDATE SET
 subject=EXCLUDED.subject, body=EXCLUDED.body, embedding=EXCLUDED.embedding,
 embedding_revision=EXCLUDED.embedding_revision, content_sha256=EXCLUDED.content_sha256'''
def ingest(conn,rows,batch_size=32):
    count=0
    for start in range(0,len(rows),batch_size):
        source=rows[start:start+batch_size]
        existing={i:(r,h) for i,r,h in conn.execute('SELECT id,embedding_revision,content_sha256 FROM inbox_emails WHERE id = ANY(%s)',([r['id'] for r in source],))}
        batch=[r for r in source if existing.get(r['id'])!=(REVISION,content_hash(r))]
        if not batch:continue
        vectors=embed_passages(batch)
        with conn.transaction():
            with conn.cursor() as cur:
                cur.executemany(UPSERT,[(r['id'],r['subject'],r['body'],v,REVISION,content_hash(r)) for r,v in zip(batch,vectors,strict=True)])
        count+=len(batch)
    conn.execute('ANALYZE inbox_emails')
    return count,len(rows)-count

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',type=Path,default=Path(__file__).parent/'samples/emails.json');p.add_argument('--batch-size',type=int,default=32);a=p.parse_args()
    if not 1<=a.batch_size<=128:p.error('Batch size must be between 1 and 128.')
    rows=load_emails(a.input)
    with connect(init_schema=True) as conn:
        updated,skipped=ingest(conn,rows,a.batch_size)
    print(f'Ingested {updated} emails; skipped {skipped} unchanged emails.')
    print(f'CPU model: {REVISION}; vector(512), passage mode.')
if __name__=='__main__':main()
