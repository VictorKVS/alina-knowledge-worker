"""Static inventory and edge audit; not a runtime qualification."""
import json,re
from pathlib import Path
from jsonschema import Draft202012Validator
P=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
def load(n): return json.loads((P/n).read_text())
def audit():
 core=load('alina-core-draft.schema.json'); names=set(core['$defs'])
 ports=load('alina-domain-ports.json')['ports']+load('alina-full-ports.json')['ports']
 issues=[]; edges=[]; ids=[]; definitions=0
 Draft202012Validator.check_schema(core)
 for i in range(1,23):
  n=f'{i:02}'; reg=load(f'cmp{n}-block-ports.json'); schema=load(f'cmp{n}-blocks.schema.json')
  Draft202012Validator.check_schema(schema); local=set(schema['$defs']); definitions+=len(local)
  if local & names: issues.append((n,'canonical collision',sorted(local & names)))
  blocks=reg['blocks']; ids.extend(b['id'] for b in blocks); byid={b['id']:b for b in blocks}
  if reg['component']!=f'CMP-{n}': issues.append((n,'component mismatch'))
  def refs(x):
   if isinstance(x,dict):
    if '$ref' in x:
     ref=x['$ref']; prefix,sep,key=ref.partition('#/$defs/')
     if not sep or prefix not in ('','./alina-core-draft.schema.json') or key not in (local if not prefix else names): issues.append((n,'unresolved ref',ref))
    for v in x.values(): refs(v)
   elif isinstance(x,list):
    for v in x: refs(v)
  refs(schema)
  for b in blocks:
   for fld in ('input','output','error'):
    for typ in b[fld].split(' or '):
     if typ not in names|local and typ!='transport failure': issues.append((b['id'],fld,typ))
   for dest in re.findall(r'(?<!\d)\d{2}\.\d{2}(?!\d)',b['receiver']):
    if dest not in byid: issues.append((b['id'],'unknown receiver',dest)); continue
    target=byid[dest]; edges.append(dict(source=b['id'],target=dest,output=b['output'],input=target['input'],status='EXACT_TYPE' if b['output']==target['input'] else 'ADAPTER_OR_BRANCH_REQUIRED'))
 for p in ports:
  for field in ('request','result'):
   if p[field] not in names: issues.append((p['component'],field,p[field]))
 if len(ids)!=181 or len(set(ids))!=181: issues.append(('inventory','missing or duplicate blocks'))
 if len(ports)!=22 or len({p['component'] for p in ports})!=22: issues.append(('domain','missing or duplicate ports'))
 return dict(components=22,blocks=len(ids),canonical_definitions=len(names),local_definitions=definitions,domain_ports=len(ports),issues=issues,edges=edges)
if __name__=='__main__':
 result=audit(); print(json.dumps(result,ensure_ascii=False,indent=2)); raise SystemExit(bool(result['issues']))
