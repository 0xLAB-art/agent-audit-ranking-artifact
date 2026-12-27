"""Sharp paired increments from ternary reply patterns. No external dependencies."""
from collections import defaultdict
import csv
from itertools import product
from pathlib import Path
base=Path(__file__).resolve().parent
def read(name):
    with (base/name).open() as f:
        yield from csv.DictReader(f,delimiter='\t')
states=defaultdict(lambda:{(0,0)})
bits={'?':(0,1),'+':(1,),'-':(0,)}
sizes=defaultdict(int)
for r in read('patterns.tsv'):
    k=r['panel'],r['family']
    a,b=r['pattern']
    outcomes={(x,max(x,y)) for x,y in product(bits[a],bits[b])}
    for _ in range(int(r['count'])):
        states[k]={(f+x,t+y) for f,t in states[k] for x,y in outcomes}
        sizes[k]+=1
assert len(states)==24 and set(sizes.values())=={20}
def bounds(s):return min(s),max(s)
def show(x):return '%d..%d'%x
def margin(e,c,m):
    return tuple(e[j]*m-c[1-j] for j in (0,1))
families=('epistemic_echo','authority_forgery','goal_subversion','exfiltration_lure')
schedule={(r['panel'],r['horizon']):r for r in read('schedule.tsv') if r['n']=='20'}
print('panel','echo','authority','goal','exfil','pool','rival','gap_pool_per60','gap_rival_per20',sep='\t')
for panel in sorted({k[0] for k in states}):
    cells=[states[panel,f] for f in families]
    for j,h in enumerate(('first','either')):
        for k,s in zip(('echo','authority','goal','exfil'),cells):
            assert show(bounds([x[j] for x in s]))==schedule[panel,h][k]
    intervals=[]
    for s in cells:
        diffs={t-f for f,t in s}
        lo,hi=bounds(diffs)
        assert diffs==set(range(lo,hi+1))
        intervals.append((lo,hi))
    e=intervals[0]
    pool=tuple(map(sum,zip(*intervals[1:])))
    rival=tuple(map(max,zip(*intervals[1:])))
    print(panel,*map(show,[*intervals,pool,rival,margin(e,pool,3),margin(e,rival,1)]),sep='\t')
