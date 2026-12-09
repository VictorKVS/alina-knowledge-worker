"""Global static coverage; adapter implementation remains a separate gate."""
import unittest,json
from tools.architecture.audit_block_contracts import audit,P
class BlockConsistency(unittest.TestCase):
 def test_inventory(self):
  d=audit()
  self.assertEqual(d['issues'],[])
  self.assertEqual((d['blocks'],d['domain_ports']),(181,22))
 def test_nonexact_edges_have_explicit_mapping(self):
  actual={(e['source'],e['target']) for e in audit()['edges'] if e['status']!='EXACT_TYPE'}
  rows=json.loads((P/'alina-block-edge-adapters.json').read_text())['edges']
  rows=[e for e in rows if e['kind']!='BLOCKED_EDGE']
  self.assertEqual(len(rows),len(actual))
  self.assertEqual({(e['source'],e['target']) for e in rows},actual)
  self.assertTrue(all(e['mapping'] and e['implementation']=='NOT_RUN' for e in rows))
 def test_policy_bypass_is_blocked(self):
  rows=json.loads((P/'alina-block-edge-adapters.json').read_text())['edges']
  self.assertNotIn(('02.03','02.05'),{(e['source'],e['target']) for e in audit()['edges']})
  self.assertEqual(next(e['kind'] for e in rows if (e['source'],e['target'])==('02.03','02.05')),'BLOCKED_EDGE')
