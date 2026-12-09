import unittest,json
from tools.architecture.audit_block_contracts import P
class IntercomponentMappings(unittest.TestCase):
 def test_required_fields(self):
  d=json.loads((P/'alina-core-draft.schema.json').read_text())['$defs']
  rows=json.loads((P/'alina-intercomponent-mappings.json').read_text())['routes']
  self.assertEqual(len(rows),len({(r['source'],r['target']) for r in rows}))
  for r in rows:
   schema=d[r['request']]
   if '$ref' in schema: schema=d[schema['$ref'].split('/')[-1]]
   self.assertEqual(set(schema['required']),set(r['fields']))
   self.assertTrue(all(r['fields'].values()) and r['guard'])
