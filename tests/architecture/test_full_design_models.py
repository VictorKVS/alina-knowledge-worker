"""FULL design contract / oracle checks and top-level model coverage; no runtime qualification."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / 'docs/architecture/contracts'
SCHEMA = json.loads((D / 'alina-core-draft.schema.json').read_text(encoding='utf-8'))
MODEL = json.loads((D / 'alina-component-models.json').read_text(encoding='utf-8'))
MVP = json.loads((D / 'alina-domain-ports.json').read_text(encoding='utf-8'))['ports']
FULL = json.loads((D / 'alina-full-ports.json').read_text(encoding='utf-8'))['ports']
DEFS = SCHEMA['$defs']
spec = importlib.util.spec_from_file_location('full_oracle', ROOT / 'tools/architecture/validate_full_oracles.py')
o = importlib.util.module_from_spec(spec)
spec.loader.exec_module(o)


def sample(s):
    if '$ref' in s:
        return sample(DEFS[s['$ref'].split('/')[-1]])
    if 'const' in s: return s['const']
    if 'enum' in s: return s['enum'][0]
    if 'oneOf' in s: return sample(s['oneOf'][0])
    if s['type'] == 'object': return {k: sample(s['properties'][k]) for k in s['required']}
    if s['type'] == 'array': return [sample(s['items']) for _ in range(s.get('minItems',0))]
    if s['type'] == 'integer': return s.get('minimum',0)
    if s['type'] == 'number': return s.get('minimum',0)
    if s['type'] == 'boolean': return False
    if s.get('format') == 'date-time': return '2026-12-08T00:00:00Z'
    if 'pattern' in s: return 'a'*64
    return 'sample'


def valid(name, data):
    return Draft202012Validator({'$schema':SCHEMA['$schema'],'$defs':DEFS,'$ref':'#/$defs/'+name}, format_checker=FormatChecker()).is_valid(data)


class FullDesignTests(unittest.TestCase):
    def test_exact_component_coverage(self):
        rows = MODEL['components']; ports = MVP + FULL
        self.assertEqual([r['id'] for r in rows], [f'CMP-{i:02d}' for i in range(1,23)])
        self.assertEqual(len(MVP),18); self.assertEqual(len(FULL),4)
        self.assertEqual([r['id'] for r in rows], [p['component'] for p in ports])
        doc = (ROOT/'docs/architecture/ALINA_COMPONENT_DETAILED_MODELS_v0.4.md').read_text(encoding='utf-8')
        for r,p in zip(rows,ports):
            with self.subTest(component=r['id']):
                for k in ('caller','input','output','store','key','partition','precondition','adapter','action','commit','failure','erd','calculation'):
                    self.assertTrue(r[k],k)
                for k in ('method','request','result','requirements','tests'):
                    self.assertEqual(r[k],p[k],k)
                self.assertTrue(set(r['sources']) <= set(MODEL['sources']))
                self.assertIn(r['request'],DEFS); self.assertIn(r['result'],DEFS)
                self.assertIn('## '+r['id']+' —',doc)
        self.assertEqual(doc.count('```mermaid\nflowchart TD'),22)
        self.assertEqual(doc.count('```mermaid\nclassDiagram'),22)
        self.assertEqual(doc.count('```mermaid\nsequenceDiagram'),22)
        self.assertEqual(doc.count('```mermaid\nerDiagram'),7)

    def test_full_port_structures(self):
        Draft202012Validator.check_schema(SCHEMA)
        for p in FULL:
            with self.subTest(component=p['component']):
                good = sample(DEFS[p['request']]); self.assertTrue(valid(p['request'],good))
                bad = copy.deepcopy(good); del bad['ctx']; self.assertFalse(valid(p['request'],bad))
                bad = dict(good,untrusted_role='ADMIN'); self.assertFalse(valid(p['request'],bad))
                result = sample(DEFS[p['result']]); self.assertTrue(valid(p['result'],result))
                self.assertTrue(valid(p['result'],{'ok':False,'error':{'code':'DENIED','trace_id':'trace'}}))
                self.assertFalse(valid(p['result'],{'ok':False,'value':result['value']}))

    def test_profile_gap_not_qualification(self):
        methods=[{'method_id':'m','version':'1','competency_id':'c1'}]
        self.assertEqual(o.profile_missing(['c1','c2'],methods),['c2'])
        with self.assertRaises(ValueError): o.profile_missing(['c1'],methods+methods)
        package=sample(DEFS['MethodPackage']); package['status']='QUALIFIED'
        self.assertFalse(valid('MethodPackage',package))

    def test_expert_independence(self):
        m={'expert_id':'a','independence_group':'g1','purpose':'evaluate','expires_at':'2027-01-01T00:00:00Z','conflict_declared':False}
        n=dict(m,expert_id='b',independence_group='g2')
        self.assertTrue(o.independent_mandates([m,n],'author','evaluate','2026-12-08T00:00:00Z'))
        for bad in [dict(n,expert_id='author'),dict(n,independence_group='g1'),dict(n,conflict_declared=True),dict(n,expires_at='2026-01-01T00:00:00Z')]:
            self.assertFalse(o.independent_mandates([m,bad],'author','evaluate','2026-12-08T00:00:00Z'))

    def test_temporal_leakage_and_mae(self):
        t=[{'record_id':'t','event_at':'2026-01-01T00:00:00Z','available_at':'2026-01-02T00:00:00Z'}]
        v=[{'record_id':'v','event_at':'2026-02-01T00:00:00Z','available_at':'2026-02-02T00:00:00Z'}]
        origin='2026-01-15T00:00:00Z'; horizon='2026-02-15T00:00:00Z'
        self.assertTrue(o.temporal_split(origin,horizon,t,v))
        self.assertFalse(o.temporal_split(origin,horizon,[dict(t[0],available_at='2026-02-01T00:00:00Z')],v))
        self.assertFalse(o.temporal_split(origin,horizon,t,[dict(v[0],record_id='t')]))
        pairs=[{'record_id':'v','predicted':3,'baseline_predicted':0,'actual':4}]
        self.assertEqual(o.mae(pairs,'predicted'),1); self.assertEqual(o.mae(pairs,'baseline_predicted'),4)
        with self.assertRaises(ValueError): o.mae([], 'predicted')

    def test_export_scope_license_and_path(self):
        m={'relative_path':'data/a.txt','scope':['public'],'license_ref':'L'}
        self.assertTrue(o.export_members([m],['public'],['public'],{'L'}))
        for bad in [dict(m,relative_path='../secret'),dict(m,relative_path='C:/secret'),dict(m,scope=['secret']),dict(m,license_ref='unknown')]:
            self.assertFalse(o.export_members([bad],['public'],['public'],{'L'}))
        self.assertFalse(o.export_members([m,dict(m,relative_path='DATA/A.TXT')],['public'],['public'],{'L'}))


if __name__ == '__main__': unittest.main()
