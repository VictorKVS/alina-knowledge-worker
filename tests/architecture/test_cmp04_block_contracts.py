"""Structural tests only; no actual parsing or OCR."""
import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
P=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
B=json.loads((P/'cmp04-blocks.schema.json').read_text())
C=json.loads((P/'alina-core-draft.schema.json').read_text())
R=json.loads((P/'cmp04-block-ports.json').read_text())
defs={**C['$defs'],**json.loads(json.dumps(B['$defs']).replace('./alina-core-draft.schema.json#/$defs/','#/$defs/'))}
def valid(n,x): return Draft202012Validator({'$ref':'#/$defs/'+n,'$defs':defs},format_checker=FormatChecker()).is_valid(x)
ctx=dict(principal_id='p',tenant_id='t',purpose='research',policy_revision='r',revocation_epoch=1,trace_id='trace')
source=dict(source_id='s',edition_id='e',sha256='a'*64,classification='internal',policy_revision='r')
verified=dict(request=dict(ctx=ctx,source=source,profile_revision='r'),snapshot_handle='h',actual_digest='a'*64,media_type='application/pdf',size_bytes=1)
session=dict(verified=verified,worker_id='w',profile='r',cpu_budget_ms=1,mem_budget_bytes=1,deadline='2026-12-09T15:00:00Z')
bbox=dict(x0=0,y0=0,x1=1,y1=1)
manifest=dict(session=session,pages_total=1,pages=[dict(page=1,page_id='p',bbox=bbox,rotation=0)])
region=dict(region_id='r',page=1,bbox=bbox,text='text',quality_flags=[])
native=dict(manifest=manifest,regions=[region],ocr_regions=[],defect_codes=[])
ocr=dict(native=native,regions=[dict(region=region,confidence=.5,engine_revision='r',model_digest='a'*64)],defect_codes=[])
layout=dict(candidates=native,regions=[],cells=[],reading_order=[],defect_codes=[])
textsession=dict(session,verified=dict(verified,media_type='text/plain'))
block=dict(block_id='b',source=source,locator='p1',page=1,kind='TEXT',fragment_sha256='a'*64,acl_scope=['s'])
pdf=dict(structured=layout,blocks=[block],pages=[dict(page=1,status='PARSED',block_ids=['b'],defect_codes=[])],defect_codes=[])
class CMP04Contracts(unittest.TestCase):
 def test_registry(self):
  Draft202012Validator.check_schema(B)
  self.assertFalse(set(B['$defs']) & set(C['$defs']))
  self.assertEqual([x['id'] for x in R['blocks']],[f'04.{i:02}' for i in range(1,10)])
  for b in R['blocks']:
   for k in ('input','output','error'): self.assertIn(b[k],defs)
 def test_source(self):
  self.assertTrue(valid('VerifiedSource',verified))
  self.assertFalse(valid('VerifiedSource',dict(verified,actual_digest='bad')))
 def test_sandbox(self):
  self.assertTrue(valid('PDFParseSession',session))
  self.assertFalse(valid('TextParseSession',session))
  self.assertFalse(valid('ParseSession',dict(session,mem_budget_bytes=0)))
 def test_pages(self):
  self.assertTrue(valid('PageManifest',manifest))
  self.assertFalse(valid('PageManifest',dict(manifest,pages_total=1001)))
 def test_native(self):
  self.assertTrue(valid('NativeTextCandidates',native))
  self.assertFalse(valid('ParserRegion',dict(region,text='x'*16385)))
 def test_ocr(self):
  self.assertTrue(valid('OCRCandidates',ocr))
  self.assertFalse(valid('OCRRegion',dict(ocr['regions'][0],confidence=1.1)))
 def test_layout(self):
  self.assertTrue(valid('StructuredCandidates',layout))
  self.assertFalse(valid('LayoutCell',dict(row=1,col=1,row_span=0,col_span=1,region_id='r')))
 def test_text(self):
  self.assertTrue(valid('TextContentBlocks',dict(session=textsession,blocks=[],defect_codes=[])))
  self.assertFalse(valid('TextContentBlocks',dict(session=session,blocks=[],defect_codes=[])))
 def test_blocks(self):
  self.assertTrue(valid('ContentBlocks',pdf))
  self.assertFalse(valid('ContentBlocks',dict(pdf,blocks=[dict(block,acl_scope=[])])))
 def test_release(self):
  self.assertTrue(valid('BlocksAndCoverage',pdf))
  self.assertTrue(valid('BlocksAndCoverage',dict(error=dict(code='BLOCKED',trace_id='trace'),stage='04.01')))
  self.assertFalse(valid('BlocksAndCoverage',dict(pdf,stage='04.01')))
