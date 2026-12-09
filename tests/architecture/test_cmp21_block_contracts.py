"""Structural checks; temporal leakage and real forecasting are runtime concerns."""
import unittest,json
from pathlib import Path
from jsonschema import Draft202012Validator
P=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
B=json.loads((P/'cmp21-blocks.schema.json').read_text())
C=json.loads((P/'alina-core-draft.schema.json').read_text())
R=json.loads((P/'cmp21-block-ports.json').read_text())
defs={**C['$defs'],**json.loads(json.dumps(B['$defs']).replace('./alina-core-draft.schema.json#/$defs/','#/$defs/'))}
def valid(n,x): return Draft202012Validator({'$ref':'#/$defs/'+n,'$defs':defs},format_checker=Draft202012Validator.FORMAT_CHECKER).is_valid(x)
ctx=dict(principal_id='p',tenant_id='t',purpose='backtest',policy_revision='r',revocation_epoch=1,trace_id='trace')
origin='2026-01-02T00:00:00Z'; end='2026-01-03T00:00:00Z'
train=dict(record_id='a',event_at=origin,available_at=origin,value=2)
test=dict(record_id='b',event_at=end,available_at=end,value=3)
req=dict(ctx=ctx,run_id='r',dataset_sha256='a'*64,algorithm_sha256='b'*64,baseline_sha256='c'*64,split_sha256='d'*64,origin=origin,horizon_end=end,train=[train],test=[test])
auth=dict(request=req,authorization_handle='h')
pinned=dict(authorized=auth,preprocessing_sha256='e'*64,model_revision='m',index_revision='i',manifest_handle='h')
grid=[dict(target_ref='opaque',event_at=end)]
split=dict(pinned=pinned,train_handle='a',truth_handle='b',grid=grid,split_receipt='r')
isolated=dict(train=[train],grid=grid,origin=origin,algorithm_sha256='b'*64,baseline_sha256='c'*64,transform_sha256='e'*64,sandbox_handle='h')
point=dict(target_ref='opaque',predicted=3,baseline_predicted=2)
sealed=dict(run_id='r',split_sha256='d'*64,points=[point],prediction_sha256='f'*64,seal_receipt='r')
match=dict(predictions=sealed,split_handle='s',evaluator_handle='e')
pair=dict(record_id='b',event_at=end,predicted=3,baseline_predicted=2,actual=3)
matched=dict(matched=match,pairs=[pair],coverage_receipt='r')
scored=dict(matched=matched,mae=0,baseline_mae=1,sample_count=1,metric_revision='v')
result={k:req[k] for k in ('run_id','dataset_sha256','split_sha256','algorithm_sha256','baseline_sha256','origin','horizon_end')}
result.update(pairs=[pair],mae=0,baseline_mae=1,status='CANDIDATE')
class CMP21Contracts(unittest.TestCase):
 def test_registry(self):
  Draft202012Validator.check_schema(B)
  self.assertFalse(set(B['$defs']) & set(C['$defs']))
  self.assertEqual([x['id'] for x in R['blocks']],[f'21.{i:02}' for i in range(1,9)])
  for b in R['blocks']:
   for k in ('input','output','error'): self.assertIn(b[k],defs)
 def test_admit(self):
  self.assertTrue(valid('AuthorizedBacktest',auth))
  self.assertFalse(valid('AuthorizedBacktest',dict(auth,request=dict(req,origin='bad'))))
 def test_versions(self):
  self.assertTrue(valid('PinnedBacktestInputs',pinned))
  self.assertFalse(valid('PinnedBacktestInputs',dict(pinned,index_revision='')))
 def test_split(self):
  self.assertTrue(valid('SealedTemporalSplit',split))
  self.assertFalse(valid('SealedTemporalSplit',dict(split,grid=[])))
 def test_isolation(self):
  self.assertTrue(valid('IsolatedPredictorInput',isolated))
  self.assertFalse(valid('IsolatedPredictorInput',dict(isolated,test=[test])))
  self.assertFalse(valid('IsolatedPredictorInput',dict(isolated,truth_handle='b')))
 def test_seal(self):
  self.assertTrue(valid('SealedPredictions',sealed))
  self.assertFalse(valid('SealedPredictions',dict(sealed,seal_receipt='')))
 def test_match(self):
  self.assertTrue(valid('MatchedForecastPairs',matched))
  self.assertFalse(valid('MatchedForecastPairs',dict(matched,pairs=[])))
 def test_metrics(self):
  self.assertTrue(valid('ScoredBacktest',scored))
  self.assertFalse(valid('ScoredBacktest',dict(scored,mae=-1)))
  self.assertFalse(valid('ScoredBacktest',dict(scored,sample_count=0)))
 def test_release(self):
  self.assertTrue(valid('CMP21Result',dict(ok=True,value=result)))
  self.assertFalse(valid('CMP21Result',dict(ok=True,value=dict(result,status='QUALIFIED'))))
