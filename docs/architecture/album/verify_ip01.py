from lxml import etree as E
from collections import defaultdict
from pathlib import Path
import argparse
parser=argparse.ArgumentParser()
parser.add_argument('--bpmn-xsd', required=True)
parser.add_argument('--dmn-xsd', required=True)
args=parser.parse_args()
p=Path(__file__).resolve().parent
B='http://www.omg.org/spec/BPMN/20100524/MODEL'
D='https://www.omg.org/spec/DMN/20230324/MODEL/'
DI='http://www.omg.org/spec/BPMN/20100524/DI'
b=E.parse(str(p/'IP-01.bpmn')); d=E.parse(str(p/'IP-01.dmn'))
for doc,x in [(b,args.bpmn_xsd),(d,args.dmn_xsd)]: E.XMLSchema(E.parse(x)).assertValid(doc)
print('XSD BPMN/DMN PASS')
proc=b.find('.//{'+B+'}process'); ns={n.get('id'):n for n in proc if E.QName(n).localname in ['task','startEvent','endEvent','exclusiveGateway']}
fs={f.get('id'):f for f in proc.findall('{'+B+'}sequenceFlow')}
adj=defaultdict(list)
for k,f in fs.items():
 s,t=f.get('sourceRef'),f.get('targetRef');assert s in ns and t in ns
 assert k in [v.text for v in ns[s].findall('{'+B+'}outgoing')]
 assert k in [v.text for v in ns[t].findall('{'+B+'}incoming')]
 adj[s].append(t)
def reach(start,skip=None):
 seen=set();todo=[start]
 while todo:
  n=todo.pop()
  if n in seen or n==skip:continue
  seen.add(n);todo+=adj[n]
 return seen
assert reach('S')==set(ns)
for n in ns: assert reach(n)&{'B','R','N','D'}
for i in range(1,17):
 assert 'D' not in reach('S','I%02d'%i)
 assert 'D' not in reach('S','G%d'%i)
assert 'I16' not in reach('S','I15')
for n in ['B','R','N','D']: assert not adj[n]
count=0
for decision in d.findall('.//{'+D+'}decision'):
 g=decision.get('name');tab=decision.find('{'+D+'}decisionTable');assert tab.get('hitPolicy')=='FIRST'
 rows=[]
 for r in tab.findall('{'+D+'}rule'):
  status=r.find('{'+D+'}inputEntry/{'+D+'}text').text
  flow=r.find('{'+D+'}outputEntry/{'+D+'}text').text.strip('"')
  assert fs[flow].get('sourceRef')==g
  rows.append((status,flow));count+=1
 assert rows[-1][0]=='-' and rows[-1][1]==ns[g].get('default')
 assert len(set(s for s,f in rows))==len(rows)
 assert set(f for s,f in rows)=={k for k,v in fs.items() if v.get('sourceRef')==g}
 for s,f in rows:
  if s=='-': assert fs[f].get('targetRef')=='R'
  else: assert fs[f].get('name')==s.strip('"')
  if s in ['"FORBIDDEN"','"INTEGRITY_FAILED"']: assert fs[f].get('targetRef')=='B'
  if s in ['"UNKNOWN"','"FAIL"']: assert fs[f].get('targetRef')=='R'
shapes={x.get('bpmnElement') for x in b.findall('.//{'+DI+'}BPMNShape')}
edges={x.get('bpmnElement') for x in b.findall('.//{'+DI+'}BPMNEdge')}
assert set(ns)<=shapes and edges==set(fs)
print(f'{len(ns)} nodes reachable; {len(fs)} flows; {count} DMN rows; 16 mandatory tasks and gates dominate DONE; DI coverage PASS')
