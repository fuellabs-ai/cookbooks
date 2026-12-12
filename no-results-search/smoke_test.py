"""Model-free CSV, keyword, vector and frozen-source checks."""
import csv,json,tempfile,unittest
from pathlib import Path
import numpy as np
from catalog import load_csv,text,keyword,ranking,load,REVISION
class Smoke(unittest.TestCase):
    def csv(self,source):
        f=tempfile.NamedTemporaryFile(mode='w',suffix='.csv',delete=False);f.write(source);f.close();self.addCleanup(Path(f.name).unlink);return f.name
    def test_sample_matches_frozen_product_text(self):
        p=Path(__file__).parent;products=load_csv(p/'samples/products.csv');original=json.loads((p/'evaluation/catalog.json').read_text());self.assertEqual(len(products),300);self.assertEqual(list(map(text,products)),list(map(text,original)))
    def test_quoted_multiline(self):
        p=load_csv(self.csv('name,description,price\nLamp,"Light, with\na shade",12.5\n'))[0];self.assertEqual(p['description'],'Light, with\na shade');self.assertEqual(p['price'],12.5)
    def test_optional_price(self):self.assertIsNone(load_csv(self.csv('name,description\nLamp,Light\n'))[0]['price'])
    def test_missing_fields(self):
        for s in ['name\nLamp\n','name,description\nLamp,\n','name,description\nLamp,Light,extra\n']:
            with self.assertRaises(ValueError):load_csv(self.csv(s))
    def test_invalid_price(self):
        for s in ['-1','NaN','oops']:
            with self.assertRaises(ValueError):load_csv(self.csv('name,description,price\nLamp,Light,'+s+'\n'))
    def test_keyword_exact_and(self):
        rows=[{'id':'1','name':'Red lamp','description':'Bright light','attributes':{}},{'id':'2','name':'Blue lamp','description':'Low light','attributes':{}}];self.assertEqual([p['id'] for p in keyword('red lamp',rows)],['1']);self.assertEqual(keyword('reddish lamp',rows),[]);self.assertEqual(keyword('the and',rows),[])
    def test_cosine_rank_stable(self):
        rows=[{'id':'A'},{'id':'B'},{'id':'C'}];v=np.array([[1.,0.],[1.,0.],[-1.,0.]]);self.assertEqual([p['id'] for p,s in ranking(rows,v,np.array([1.,0.]),2)],['A','B'])
    def test_index_revision(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.npz';np.savez(p,revision='other',products='[]',vectors=np.zeros((0,512)))
            with self.assertRaises(ValueError):load(p)
if __name__=='__main__':unittest.main()
