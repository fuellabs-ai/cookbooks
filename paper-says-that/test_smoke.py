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

class PaperEvidence(unittest.TestCase):
 def test_retrieval_keeps_source(self):
  import numpy as np
  from check_claims import retrieve
  class Model:
   def encode(self,*args,**kwargs):return np.array([[1.,0.]])
  passages=[{'id':'f1:p1','text':'A fictional result'},{'id':'f2:p2','text':'Another result'}]
  top,score=retrieve('A claim',Model(),passages,np.eye(2))
  self.assertEqual(top[0]['id'],'f1:p1');self.assertEqual(score,1.)
