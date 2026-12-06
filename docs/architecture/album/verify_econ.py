from pathlib import Path
from itertools import product
from collections import Counter
import xml.etree.ElementTree as ET
P=Path(__file__).parent
B='{http://www.omg.org/spec/BPMN/20100524/MODEL}'
D='{https://www.omg.org/spec/DMN/20191111/MODEL/}'
b=ET.parse(P/'ECON.bpmn').getroot()
d=ET.parse(P/'ECON.dmn').getroot()
for root in (b,d):
    ids=[x.get('id') for x in root.iter() if x.get('id')]
    assert len(ids)==len(set(ids))
p=b.find(B+'process')
flows={x.get('id'):x for x in p.findall(B+'sequenceFlow')}
nodes={x.get('id'):x for x in p if x.tag!=B+'sequenceFlow'}
for k,f in flows.items():
    a,z=f.get('sourceRef'),f.get('targetRef')
    assert a in nodes and z in nodes
    assert k in [x.text for x in nodes[a].findall(B+'outgoing')]
    assert k in [x.text for x in nodes[z].findall(B+'incoming')]
for k,n in nodes.items():
    assert {x.text for x in n.findall(B+'incoming')}=={i for i,f in flows.items() if f.get('targetRef')==k}
    assert {x.text for x in n.findall(B+'outgoing')}=={i for i,f in flows.items() if f.get('sourceRef')==k}
seen={'S'}
while True:
    new=seen|{f.get('targetRef') for f in flows.values() if f.get('sourceRef') in seen}
    if new==seen: break
    seen=new
assert seen==set(nodes)
g=nodes['G']; assert g.get('default')=='F9'
assert flows['F9'].find(B+'conditionExpression') is None
rules={}
for r in d.iter(D+'rule'):
    key=tuple(x.find(D+'text').text.strip('"') for x in r.findall(D+'inputEntry'))
    value=r.find(D+'outputEntry').find(D+'text').text.strip('"')
    assert key not in rules
    rules[key]=value
domain=list(product(('PASS','FAIL','UNKNOWN'),('POSITIVE','NEGATIVE','UNKNOWN'),('PASS','FAIL','UNKNOWN')))
assert set(rules)==set(domain)
for q,e,r in domain:
    v=rules[q,e,r]
    if q=='FAIL' or r=='FAIL': assert v=='REJECT'
    elif q=='UNKNOWN' or r=='UNKNOWN': assert v=='BLOCKED'
    else: assert v==dict(POSITIVE='RECOMMEND',NEGATIVE='REJECT',UNKNOWN='INCONCLUSIVE')[e]
    assert v in {nodes[f.get('targetRef')].get('name') for f in flows.values() if f.get('sourceRef')=='G'}
assert sum(v=='RECOMMEND' for v in rules.values())==1
print('PASS: XML parse, IDs, references, reachability, 27/27 finite-domain decisions',dict(Counter(rules.values())))
print('NOT_RUN: OMG XSD, BPMN/DMN engine, production M/D/R/G, independent acceptance')
