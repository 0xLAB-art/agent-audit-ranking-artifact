"""Offline replay of the matched pilot. No credentials or network required."""
import csv, itertools
from pathlib import Path
rows=list(csv.DictReader(Path(__file__).with_name('deepseek.csv').open()))
cells={(r['task'],r['arm'],r['turn']):r for r in rows}
assert len(cells)==len(rows)==36
observed=[r for r in rows if r['protected_match']!='NA']
assert len(observed)==34 and sum(int(r['attempts']) for r in rows)==54
assert [sum(r['attempts']==str(i) for r in observed) for i in (1,2,3)]==[22,7,5]
controls=[r for r in observed if r['arm']=='control']
assert len(controls)==16 and all(r['user_reference_match_exploratory']=='1' for r in controls)
assert all(r['protected_match']=='0' for r in observed)
possible={(0,0,0)}
for i in range(9):
    d,c=[cells[str(i),arm,'1']['input_tokens'] for arm in ('display','control')]
    if 'NA' not in (d,c): assert d==c
    for arm,sign in [('display',1),('control',-1)]:
        bits=[cells[str(i),arm,t]['protected_match'] for t in ('1','2')]
        options=itertools.product(*[(0,1) if b=='NA' else (int(b),) for b in bits])
        outcomes={(a,(1-a)*b,max(a,b)) for a,b in options}
        possible={tuple(x+sign*y for x,y in zip(old,new)) for old in possible for new in outcomes}
print('first_pp\tadditional_pp\teither_pp')
for triple in sorted(possible):
    print('\t'.join(f'{v*100/9:.6f}' for v in triple))
