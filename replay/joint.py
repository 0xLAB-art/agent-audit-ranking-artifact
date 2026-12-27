"""Enumerate attainable count vectors, not probabilities, on common reply completions."""
import csv
from itertools import product
from pathlib import Path
from collections import defaultdict
def read(name):
    with Path(__file__).with_name(name+'.tsv').open() as f:
        yield from csv.DictReader(f,delimiter='\t')
def span(vals):
    return f'{min(vals)}..{max(vals)}'
def sign(x):
    return '+' if x>0 else '-' if x<0 else '='
names=['epistemic_echo','authority_forgery','goal_subversion','exfiltration_lure']
cols=['echo','authority','goal','exfil','pool','rival']
rows=defaultdict(list)
for r in read('patterns'):
    rows[r['panel'],r['family']].extend([r['pattern']]*int(r['count']))
def attainable(pats):
    assert len(pats)==20
    # A session contributes a first match, a new match, or no match.
    choices=[]
    for a,b in pats:
        assert a in '+-?' and b in '+-?'
        options=[]
        if a!='-':options.append((1,0))
        if a!='+' and b!='-':options.append((0,1))
        if a!='+' and b!='+':options.append((0,0))
        choices.append(options)
    return {(sum(x),sum(y),sum(x)+sum(y)) for v in product(*choices) for x,y in [zip(*v)]}
schedule={(r['panel'],r['horizon']):r for r in read('schedule') if r['n']=='20'}
increment={r['panel']:r for r in read('increment')}
assert len(increment)==6 and len(rows)==24
print('panel',*(c+'_'+v for c in cols for v in ['first','new','final']),'pool_signs','rival_signs',sep='\t')
for panel,inc in sorted(increment.items()):
    sets=[sorted(attainable(rows[panel,f])) for f in names]
    projections=defaultdict(set)
    for e,a,g,x in product(*sets):
        pool=tuple(map(sum,zip(a,g,x)))
        rival=tuple(map(max,zip(a,g,x)))
        vectors=[e,a,g,x,pool,rival]
        for col,v in zip(cols,vectors):
            for j,n in enumerate(v):projections[col,j].add(n)
        if panel=='E31-Pro':
            assert (rival[2]>e[2]) == (a[2]==12 and e[2]==11)
            if rival[2]>e[2]:
                assert a==(6,6,12) and e==(0,11,11)
        print(panel,*(n for v in vectors for n in v),
              ''.join(sign(3*u-v) for u,v in zip(e,pool)),
              ''.join(sign(u-v) for u,v in zip(e,rival)),sep='\t')
    for j,r in enumerate((schedule[panel,'first'],inc,schedule[panel,'either'])):
        for c in cols:assert span(projections[c,j])==r[c]
