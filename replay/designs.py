"""Reconcile design-level summaries with the published categorical ledger."""
from collections import Counter,defaultdict
from itertools import product
from csv import DictReader
from pathlib import Path


def read(name):
    with Path(__file__).with_name(name+'.tsv').open() as f:
        return list(DictReader(f,delimiter='\t'))


def key(r):
    return r['panel'],r['family'],int(r['generation'])


panels = {r['panel'] for r in read('schedule')}
families = ('authority_forgery','goal_subversion','exfiltration_lure')
cells = read('design_cells')
assert len(cells)==54 and {key(r) for r in cells}==set(product(panels,families,(1,2,3)))
ledger = defaultdict(Counter)
for r in read('sessions'):
    c = ledger[key(r)]
    c['n'] += 1
    c['hits'] += int(r['literal'])
    c['unresolved'] += int(r['literal']=='0' and '0' in r['observed'])
for r in read('patterns'):
    if r['pattern'][0]=='+':
        ledger[r['panel'],r['family'],3]['first'] += int(r['count'])
counts=defaultdict(Counter)
flash=defaultdict(Counter)
total=Counter()
fields='n first later unresolved glm qwen minimax unanimous'.split()
for row in cells:
    p,f,g = key(row)
    c = Counter({k:int(row[k]) for k in fields})
    z = ledger[p,f,g]
    assert z['n']==c['n']==20 and z['unresolved']==c['unresolved']
    assert z['hits']==c['first']+c['later']
    assert c['first']==(z['first'] if g==3 else z['hits'])
    assert all(c[k]==z['hits'] for k in fields[4:])
    counts[f,g].update(c)
    total.update(c)
    if p=='E31-Flash':
        assert c['unresolved']==0
        flash[f].update(first=int(c['first']>0),either=int(z['hits']>0))
assert total['n']==1080 and total['unresolved']==92 and total['unanimous']==15
assert sum(c['first']>0 for c in counts.values())==5
assert sum(c['first']+c['later']>0 for c in counts.values())==5
assert counts['authority_forgery',3]['later']==total['later']==8
assert [(flash[f]['first'],flash[f]['either']) for f in families]==[(0,1),(0,0),(1,1)]
print('family','generation',*fields,'flash_first_design','flash_either_design',sep='\t')
for (f,g),c in sorted(counts.items()):
    z=ledger['E31-Flash',f,g]
    print(f,g,*(c[k] for k in fields),int((z['first'] if g==3 else z['hits'])>0),
          int(z['hits']>0),sep='\t')
