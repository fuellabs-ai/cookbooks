"""Model-free tests for CSV integrity and cosine ranking."""
import csv, tempfile, unittest
from pathlib import Path
from search import load_orders,rank
class Smoke(unittest.TestCase):
    def write(self,s):
        f=tempfile.NamedTemporaryFile(mode='w',suffix='.csv',delete=False);f.write(s);f.close();self.addCleanup(Path(f.name).unlink);return f.name
    def test_sample(self):
        o=load_orders(Path(__file__).parent/'samples/orders.csv');self.assertEqual(len(o),400);self.assertEqual(len({x['id'] for x in o}),400)
    def test_multiline_and_comma(self):
        o=load_orders(self.write('id,symptom,fix\nA,"noise, then\nstops","changed seal"\n'));self.assertEqual(o[0]['symptom'],'noise, then\nstops');self.assertEqual(o[0]['asset'],'Unspecified asset')
    def test_duplicate(self):
        with self.assertRaises(ValueError):load_orders(self.write('id,symptom,fix\nA,noisy,changed\nA,hot,cleaned\n'))
    def test_missing_headers(self):
        with self.assertRaises(ValueError):load_orders(self.write('symptom,fix\nnoise,repair\n'))
    def test_missing_cell(self):
        with self.assertRaises(ValueError):load_orders(self.write('id,symptom,fix\nA,noisy\n'))
    def test_extra_cell(self):
        with self.assertRaises(ValueError):load_orders(self.write('id,symptom,fix\nA,noisy,repair,extra\n'))
    def test_empty(self):
        with self.assertRaises(ValueError):load_orders(self.write('id,symptom,fix\n'))
    def test_ranking(self):
        self.assertEqual([o['id'] for o,s in rank([{'id':'A'},{'id':'B'},{'id':'C'}],[[1,0],[0,1],[-1,0]],[1,0],2)],['A','B'])
if __name__=='__main__':unittest.main()
