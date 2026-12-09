"""Structural tests, not actual embedding, search or authorization."""
import unittest
import json
from pathlib import Path
from jsonschema import Draft202012Validator
P=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
B=json.loads((P/'cmp07-blocks.schema.json').read_text())
C=json.loads((P/'alina-core-draft.schema.json').read_text())
R=json.loads((P/'cmp07-block-ports.json').read_text())
defs={**C['$defs'],**json.loads(json.dumps(B['$defs']).replace('./alina-core-draft.schema.json#/$defs/','#/$defs/'))}
def valid(n,x): return Draft202012Validator({'$ref':'#/$defs/'+n,'$defs':defs}).is_valid(x)
ctx=dict(principal_id='p',tenant_id='t',purpose='research',policy_revision='r',revocation_epoch=1,trace_id='trace')
source=dict(source_id='s',edition_id='e',sha256='a'*64,classification='internal',policy_revision='r')
job=dict(request=dict(ctx=ctx,block_ids=['b'],graph_revision='g',model_revision='m'),authorization_handle='cap',profile_revision='r',graph_digest='a'*64)
entry=dict(block_id='b',fragment_sha256='a'*64,source=source,canonical_handle='h',acl_scope=['s'])
corpus=dict(job=job,entries=[entry],expected_count=1)
pinned=dict(corpus=corpus,weights_digest='a'*64,tokenizer_digest='b'*64,dimension=2,metric='COSINE',dtype='FLOAT32',max_tokens=8,batch_size=1)
vector=dict(block_id='b',vector=[1,0],token_count=1)
raw=dict(job=pinned,vectors=[vector])
v=dict(block_id='b',vector_key='a'*64,vector_digest='b'*64,norm=1,acl_scope=['s'])
validated=dict(raw=raw,validated=[v])
stage=dict(vectors=validated,namespace='ns',stage_handle='stage',algorithm='EXACT',index_params_revision='r')
manifest=dict(revision='i',graph_revision='g',tenant_id='t',model_revision='m',expected_count=1,indexed_count=1,digest='a'*64,status='READY',policy_revision='r')
verified=dict(staged=stage,expected_keys=['a'*64],actual_keys=['a'*64],manifest=manifest,inventory_receipt='r')
class CMP07Contracts(unittest.TestCase):
 def test_registry(self):
  Draft202012Validator.check_schema(B)
  self.assertFalse(set(B['$defs']) & set(C['$defs']))
  self.assertEqual([x['id'] for x in R['blocks']],[f'07.{i:02}' for i in range(1,9)])
  for b in R['blocks']:
   for k in ('input','output','error'): self.assertIn(b[k],defs)
 def test_admit(self):
  self.assertTrue(valid('AuthorizedIndexJob',job))
  self.assertFalse(valid('AuthorizedIndexJob',dict(job,graph_digest='bad')))
 def test_corpus(self):
  self.assertTrue(valid('ResolvedCorpus',corpus))
  self.assertFalse(valid('IndexCorpusEntry',dict(entry,acl_scope=[])))
 def test_profile(self):
  self.assertTrue(valid('PinnedEmbeddingJob',pinned))
  self.assertFalse(valid('PinnedEmbeddingJob',dict(pinned,dimension=0)))
 def test_vectors(self):
  self.assertTrue(valid('RawVectors',raw))
  self.assertFalse(valid('RawIndexVector',dict(vector,vector=[])))
 def test_validation(self):
  self.assertTrue(valid('ValidatedVectors',validated))
  self.assertFalse(valid('ValidatedIndexVector',dict(v,norm=-1)))
 def test_stage(self):
  self.assertTrue(valid('StagedIndex',stage))
  self.assertFalse(valid('StagedIndex',dict(stage,algorithm='UNKNOWN')))
 def test_manifest(self):
  self.assertTrue(valid('VerifiedManifest',verified))
  self.assertFalse(valid('VerifiedManifest',dict(verified,actual_keys=['a'*64,'a'*64])))
  self.assertFalse(valid('VerifiedManifest',dict(verified,manifest=dict(manifest,status='REVIEW_REQUIRED'))))
 def test_result(self):
  self.assertTrue(valid('CMP07Result',dict(ok=True,value=manifest)))
  self.assertFalse(valid('CMP07Result',dict(ok=True,value=dict(manifest,indexed_count=-1))))
