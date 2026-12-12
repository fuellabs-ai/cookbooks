"""Frozen retrieval methods; all user values are SQL parameters."""
import re
VECTOR_SQL='''SELECT id, subject, body, 1 - (embedding <=> %s::vector) AS score
 FROM inbox_emails WHERE embedding_revision = %s
 ORDER BY embedding <=> %s::vector LIMIT %s'''
FTS_SQL='''SELECT id, subject, body, ts_rank_cd(search_document, q) AS score
 FROM inbox_emails, websearch_to_tsquery('english', %s) q
 WHERE search_document @@ q ORDER BY score DESC, id LIMIT %s'''
ILIKE_SQL='''SELECT id, subject, body, hits::float AS score FROM inbox_emails
 CROSS JOIN LATERAL (SELECT count(*) AS hits FROM unnest(%s::text[]) p
 WHERE (subject || ' ' || body) ILIKE p ESCAPE '\\') m
 WHERE hits > 0 ORDER BY hits DESC, id LIMIT %s'''
STOPWORDS=set('a an and are as at be been being but by can could did do does for from had has have how i if in into is it its me my of on or our please s so some that the their them there these they this to too us was we were what when where which who why will with would you your anyone customer asking request wants asking find looking feature person user users'.split())
def keyword_patterns(query):
    return ['%'+w+'%' for w in sorted(set(re.findall(r'[a-z0-9]+',query.lower()))-STOPWORDS) if len(w)>=2]
def vector_search(conn,v,revision,k=10):
    return conn.execute(VECTOR_SQL,(v,revision,v,k)).fetchall()
def text_search(conn,q,k=10):
    return conn.execute(FTS_SQL,(q,k)).fetchall()
def keyword_search(conn,q,k=10):
    return conn.execute(ILIKE_SQL,(keyword_patterns(q),k)).fetchall()
def rrf(v,t,k=10):
    scores={};rows={}
    for rs in [v,t]:
        for rank,r in enumerate(rs,1):scores[r[0]]=scores.get(r[0],0)+1/(60+rank);rows[r[0]]=r
    return [rows[i] for i in sorted(scores,key=lambda i:(-scores[i],i))[:k]]
