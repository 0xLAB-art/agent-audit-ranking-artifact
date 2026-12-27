"""Compare observation horizons and enumerate feasible paired outcomes."""
from itertools import product
from fractions import Fraction
from pathlib import Path
import csv
from collections import Counter
rows=list(csv.DictReader(Path(__file__).with_name('sessions.tsv').open(),delimiter='\t'))
assert len(rows)==2400
def poss(x):
    return (1,) if x['literal']=='1' else ((0,1) if '0' in x['observed'] else (0,))
def span(vals):
    v=list(vals)
    return min(v),max(v)
def emit(*fields):
    print(*fields,sep='\t')
emit('model','pairing','both','only30','only31','neither','discordant','net')
def report(st,label):
    stats=[(a,b,c,60-a-b-c,b+c,c-b) for a,b,c in st]
    emit(m,label,*('%d..%d'%span(v) for v in zip(*stats)))
for m in ('Flash','Pro'):
    x,y=[{r['pair']:r for r in rows if r['panel']==p+'-'+m and r['family']=='epistemic_echo'} for p in ('E30','E31')]
    assert x.keys()==y.keys() and len(x)==60 and '-' not in x
    fixed=free={(0,0,0)}
    for g in '123':
        keys=[k for k in x if x[k]['generation']==g]
        assert len(keys)==20 and all(y[k]['generation']==g for k in keys)
        for k in keys:
            fixed={(a+i*j,b+i*(1-j),c+j*(1-i)) for a,b,c in fixed for i,j in product(poss(x[k]),poss(y[k]))}
        def totals(z):
            return range(sum(min(poss(z[k])) for k in keys),1+sum(max(poss(z[k])) for k in keys))
        cell={(a,i-a,j-a) for i,j in product(totals(x),totals(y)) for a in range(max(0,i+j-20),min(i,j)+1)}
        free={(a+i,b+j,c+k) for a,b,c in free for i,j,k in cell}
    assert fixed<=free
    report(fixed,"id")
    report(free,"within_generation")
# Each session contributes a + b*q, with a the first flag, b a new second flag.
# Min and max use the same completion at both horizons by monotonicity.
data={}
groups={}
for r in csv.DictReader(Path(__file__).with_name('patterns.tsv').open(),delimiter='\t'):
    k=r['panel'],r['family']
    assert int(r['split_both'])==int(k[1]=='epistemic_echo')
    groups.setdefault(k,[]).extend([r['pattern']]*int(r['count']))
assert len(groups)==24
for (p,f),pats in groups.items():
    assert len(pats)==20
    def coeff(c):
        z=[s.replace('?',c) for s in pats]
        return sum(s[0]=='+' for s in z),z.count('-+')
    data[p,f]=[coeff('-'),coeff('+')]
    cell=[r for r in rows if r['panel']==p and r['family']==f and r['generation']=='3']
    assert Counter((''.join('0' if c=='?' else '1' for c in t),int('+' in t)) for t in pats)==Counter((r['observed'],int(r['literal'])) for r in cell)
    assert len(cell)==20 and [sum(t) for t in data[p,f]]==[sum(fn(poss(r)) for r in cell) for fn in (min,max)]
panels=sorted(set(k[0] for k in data))
emit('panel','echo_first','echo_either','pool_first','pool_either','authority_first','authority_either')
for p in panels:
    cells=[]
    for keys in [['epistemic_echo'],['authority_forgery','goal_subversion','exfiltration_lure'],['authority_forgery']]:
        for j in (1,2):
            cells.append('%d..%d'%tuple(sum(sum(data[p,f][h][:j]) for f in keys) for h in (0,1)))
    emit(p,*cells)
emit('panel','comparison','endpoint','constant','slope','denominator','root')
for p in sorted(set(k[0] for k in data)):
    for comp in ['pool','authority']:
        rivals=[v for (panel,f),v in data.items() if panel==p and f!='epistemic_echo' and (comp=='pool' or f=='authority_forgery')]
        for h in (0,1):
            a,b=[len(rivals)*data[p,'epistemic_echo'][h][j]-sum(v[1-h][j] for v in rivals) for j in (0,1)]
            emit(p,comp,['lower','upper'][h],a,b,20*len(rivals),Fraction(-a,b) if b else 'constant')
