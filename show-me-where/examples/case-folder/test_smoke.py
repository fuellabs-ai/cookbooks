import io,json,unittest
from unittest.mock import patch
from embedding_client import Encoder
class Smoke(unittest.TestCase):
 def test_api_preserves_prefixes_and_vector_order(self):
  response=io.BytesIO(json.dumps({'vectors':[[1.,0.],[0.,1.]]}).encode())
  with patch('embedding_client.urllib.request.urlopen',return_value=response) as call:
   v=Encoder('http://localhost/embed').encode(['first','second'],prompt_name='query')
   self.assertEqual(v.tolist(),[[1.,0.],[0.,1.]])
   payload=json.loads(call.call_args.args[0].data)
   self.assertEqual(payload,{'texts':['first','second'],'kind':'query'})
if __name__=='__main__':unittest.main()

class CaseEvidence(unittest.TestCase):
 def test_clause_ids_remain_file_qualified(self):
  from case_folder import split,citation_ok
  clauses=split('1. Terms\n1.1 First term.\n1.2 Second term.\n1.3 Third term.')
  self.assertEqual(len(clauses),3)
  for c in clauses:c['id']='f1:'+c['id']
  self.assertTrue(citation_ok('(f1:1.1)',clauses))
  self.assertFalse(citation_ok('(f2:1.1)',clauses))
