import importlib.util, unittest,contextlib,io,json,tempfile
from unittest.mock import patch
from pathlib import Path
import numpy as np
spec=importlib.util.spec_from_file_location('review_themes',Path(__file__).with_name('review-themes.py'))
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class Smoke(unittest.TestCase):
 def test_fixture_edges_are_not_templates(self):
  import json
  from check_sample import check
  rows=json.loads((Path(__file__).with_name('samples')/'reviews.json').read_text())
  self.assertEqual(len(rows),300)
  self.assertEqual(check(rows),[])

 def test_original_reviews_and_count(self):
  rows=[{'text':t} for t in ['Cold food one','Cold food two','Missing fries one','Missing fries two','Rude staff one','Rude staff two']]
  vectors=np.array([[1,0,0],[1,.01,0],[0,1,0],[.01,1,0],[0,0,1],[0,.01,1]])
  groups,_,_=module.run(rows,3,lambda _:vectors,lambda ts:{'name':'Suggested reason','model':'mock','ms':1})
  self.assertEqual(sorted(g['size'] for g in groups),[2,2,2])
  self.assertEqual(sorted(t for g in groups for t in g['reviews']),sorted(r['text'] for r in rows))

 def test_typical_review_is_centroid_nearest(self):
  rows=[{'text':x} for x in ['edge x','center','edge y']]
  vectors=np.array([[1.,0],[.8,.6],[0.,1.]])
  groups,_,_=module.run(rows,1,lambda _:vectors,None)
  self.assertEqual(groups[0]['typical_review'],'center')

 def test_name_cleanup(self):
  for raw,expected in [('Temperature-descriptors','Temperature descriptors'),('Wait_times_misaligned','Wait times misaligned'),('__ -- ...','')]:
   self.assertEqual(module.clean_name(raw),expected)

 def cli(self,*flags):
  with patch.object(module,'embed',side_effect=lambda texts,_:np.array([[1.,float(i%8)/8] for i in range(len(texts))])),contextlib.redirect_stdout(io.StringIO()) as out:
   module.main(['--sample','40',*flags])
  return out.getvalue()

 def test_no_names_loads_no_llm(self):
  with patch.object(module,'name_group',side_effect=AssertionError('No HTTP')),patch.object(module,'HobbyNamer',side_effect=AssertionError('No local LLM')):
   out=self.cli('--no-names')
  self.assertTrue(out.startswith('HobbyLM-Embed 140M\n'))
  self.assertNotIn('Suggested name:',out)
  self.assertEqual(out.count('Most typical review'),8)

 def test_public_1b_routing(self):
  with patch.object(module,'HobbyNamer') as backend,patch.object(module,'name_group',side_effect=AssertionError('No HTTP')):
   backend.return_value.return_value=dict(name='Cold-food',model='hobbylm-1b',ms=0)
   out=self.cli('--llm','hobbylm-1b')
  backend.assert_called_once_with()
  self.assertTrue(out.startswith('HobbyLM-Embed 140M + HobbyLM-1B'))
  self.assertIn('Suggested name: Cold food',out)

 def test_default_from_gate(self):
  self.assertEqual(module.DEFAULT_LLM,json.loads((Path(__file__).parent/'config/gate.json').read_text())['default_llm'])
  with patch.object(module,'name_group',return_value=dict(name='Food-issues',model='qwen2.5-3b',ms=0)) as helper:
   out=self.cli()
  self.assertEqual(helper.call_args.args[2],module.DEFAULT_LLM)
  self.assertIn('HobbyLM-Embed 140M + Qwen2.5-3B',out)

if __name__=='__main__':unittest.main()

