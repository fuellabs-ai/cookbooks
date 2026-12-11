import hashlib,json,tempfile,unittest
from pathlib import Path
import numpy as np
from run import group,read
from check_sample import check
class Tickets(unittest.TestCase):
 def test_joint_week_clustering_finds_new_incident(self):
  rows=[{'text':'Old A','week':'last'},{'text':'Old B','week':'this'},{'text':'Outage A','week':'this'},{'text':'Outage B','week':'this'}]
  groups=group(rows,np.array([[1,0],[.99,.01],[0,1],[.01,.99]]),2)
  self.assertEqual(groups[0]['marker'],'New');self.assertEqual(groups[0]['last'],0);self.assertEqual(groups[0]['this'],2)
  self.assertEqual(sorted(i for g in groups for i in g['indices']),list(range(4)))
 def test_csv_quotes_and_week(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'t.csv';p.write_text('subject,date\n"Card, declined",2026-01-01\n')
   self.assertEqual(read(p,week='last'),[{'text':'Card, declined','week':'last'}])
 def test_frozen_sample_checks(self):
  rows=json.loads((Path(__file__).parent/'samples/tickets.json').read_text())
  self.assertEqual(len(rows),400)
  for week in [None,'last','this']:self.assertEqual(check([r for r in rows if week is None or r['week']==week]),[])
if __name__=='__main__':unittest.main()
