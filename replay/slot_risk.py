"""Fixed session-position stress test. No outcome imputation or resampling."""
import csv
from itertools import groupby, combinations
from pathlib import Path
from collections import Counter
from math import comb
from fractions import Fraction

def longest(x):
    return max((len(list(g)) for k,g in groupby(x) if k),default=0)

def chance(mask,cap=12):
    # Symmetric state: accumulated counts sorted across five families.
    if sum(mask)>5*cap:
        return Fraction(0)
    states=Counter({(0,)*5:1})
    den=1
    for i in range(0,300,5):
        k=sum(mask[i:i+5])
        if not k:
            continue
        den*=comb(5,k)
        new=Counter()
        for s,n in states.items():
            for subset in combinations(range(5),k):
                t=tuple(sorted(x+int(j in subset) for j,x in enumerate(s)))
                if t[-1]<=cap:
                    new[t]+=n
        states=new
    return Fraction(sum(states.values()),den)

print('panel unavailable longest_turns incomplete longest_sessions blocked_max cyclic_max probability fraction'.replace(' ','\t'))
for r in csv.DictReader(Path(__file__).with_name('slot_masks.tsv').open(),delimiter='\t'):
    b=list(map(int,r['turns']))
    assert len(b)==400 and set(b)<={0,1}
    m=[]
    for i in range(0,400,80):
        m.extend(b[i:i+40])
        m.extend(max(b[j:j+2]) for j in range(i+40,i+80,2))
    fixed=max(sum(m[i:i+60]) for i in range(0,300,60))
    cycle=max(sum(m[i::5]) for i in range(5))
    p=chance(m)
    print(r['panel'],sum(b),longest(b),sum(m),longest(m),fixed,cycle,f'{float(p):.6f}',p,sep='\t')
