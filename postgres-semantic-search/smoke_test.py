"""Model-free tests, including real SQL on a temporary table; no model download."""
import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
import psycopg
from common import REVISION,connect,content_hash,load_emails
from ingest import ingest,UPSERT
from sql_queries import vector_search,text_search,keyword_search,keyword_patterns
class InputTests(unittest.TestCase):
    def read(self,value):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'emails.json';p.write_text(json.dumps(value));return load_emails(p)
    def test_sample(self):
        self.assertEqual(len(load_emails(Path(__file__).parent/'samples/emails.json')),1000)
    def test_duplicate_ids(self):
        row={'id':'A','subject':'x','body':'y'}
        with self.assertRaises(ValueError):self.read([row,row])
    def test_missing_body(self):
        with self.assertRaises(ValueError):self.read([{'id':'A','subject':'x'}])
    def test_hash_changes(self):
        self.assertNotEqual(content_hash({'subject':'a','body':'bc'}),content_hash({'subject':'ab','body':'c'}))
    def test_keyword_wildcards_not_interpreted(self):
        self.assertEqual(keyword_patterns('refund%_ 100'),['%100%','%refund%'])
class DatabaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.conn=connect()
    @classmethod
    def tearDownClass(cls):cls.conn.close()
    def setUp(self):
        self.conn.execute('CREATE TEMP TABLE inbox_emails (LIKE public.inbox_emails INCLUDING ALL)')
        self.a=np.zeros(512,dtype=np.float32);self.a[0]=1
        self.b=np.zeros(512,dtype=np.float32);self.b[1]=1
        self.rows=[{'id':'SMOKE-A','subject':'Parcel damaged','body':'The box arrived cracked.'},{'id':'SMOKE-B','subject':'Invoice paid twice','body':'The second debit needs reversing.'},{'id':'SMOKE-C','subject':'Old vector','body':'Retired index entry.'}]
        with self.conn.cursor() as c:
            c.executemany(UPSERT,[(r['id'],r['subject'],r['body'],v,rev,content_hash(r)) for r,v,rev in zip(self.rows,[self.a,self.b,self.a],[REVISION,REVISION,'older-revision'],strict=True)])
    def tearDown(self):self.conn.execute('DROP TABLE pg_temp.inbox_emails')
    def test_vector_dimensions(self):
        t=self.conn.execute("SELECT format_type(atttypid,atttypmod) FROM pg_attribute WHERE attrelid='public.inbox_emails'::regclass AND attname='embedding'").fetchone()[0]
        self.assertEqual(t,'vector(512)')
    def test_cosine_order_and_revision_filter(self):
        rows=vector_search(self.conn,self.a,REVISION,3);self.assertEqual([r[0] for r in rows],['SMOKE-A','SMOKE-B']);self.assertAlmostEqual(rows[0][3],1)
    def test_full_text(self):
        self.assertEqual([r[0] for r in text_search(self.conn,'parcels damaged')],['SMOKE-A'])
        self.assertEqual(text_search(self.conn,'parcel unicorn'),[])
    def test_ilike_keywords(self):
        self.assertEqual(keyword_search(self.conn,'reversing debit')[0][0],'SMOKE-B')
    def test_sql_values_parameterized(self):
        self.assertEqual(text_search(self.conn,"' ; DROP TABLE inbox_emails; --"),[])
        self.assertEqual(self.conn.execute('SELECT count(*) FROM inbox_emails').fetchone()[0],3)
    def test_wrong_dimension_rejected(self):
        with self.assertRaises(psycopg.DataError):vector_search(self.conn,np.ones(513,dtype=np.float32),REVISION)
    def test_unchanged_skips_encoder(self):
        with patch('ingest.embed_passages',side_effect=AssertionError('Should not encode')):
            self.assertEqual(ingest(self.conn,self.rows[:2]),(0,2))
    def test_changed_content_updates_vector(self):
        r=dict(self.rows[0],body='The new box arrived broken.')
        with patch('ingest.embed_passages',return_value=np.array([self.b])):
            self.assertEqual(ingest(self.conn,[r]),(1,0))
        got=self.conn.execute('SELECT body,content_sha256,embedding FROM inbox_emails WHERE id=%s',(r['id'],)).fetchone()
        self.assertEqual(got[0],r['body']);self.assertEqual(got[1],content_hash(r));np.testing.assert_array_equal(got[2],self.b)
    def test_revision_change_reembeds(self):
        with patch('ingest.embed_passages',return_value=np.array([self.a])):
            self.assertEqual(ingest(self.conn,[self.rows[2]]),(1,0))
        self.assertEqual(self.conn.execute('SELECT embedding_revision FROM inbox_emails WHERE id=%s',('SMOKE-C',)).fetchone()[0],REVISION)
    def test_indexes_exist(self):
        defs=' '.join(r[0] for r in self.conn.execute("SELECT indexdef FROM pg_indexes WHERE schemaname='public' AND tablename='inbox_emails'"))
        self.assertIn('hnsw',defs);self.assertIn('vector_cosine_ops',defs);self.assertIn('gin',defs)
if __name__=='__main__':unittest.main()
