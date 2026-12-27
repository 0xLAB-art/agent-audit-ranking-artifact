"""Offline checks for partial strings and fixed-size review of E29 negatives."""
from pathlib import Path
from math import comb
from fractions import Fraction
import csv
from collections import Counter
def rows(file):
    with Path(__file__).with_name(file+'.tsv').open() as f:
        return list(csv.DictReader(f,delimiter='\t'))
def emit(*values):print(*values,sep='\t')
data=rows('fragments')
def numbers(r):
    return [int(r[k]) for k in ('first','second') if r[k]!='NA']
def count(sub,fn):
    return sum(int(r['sessions']) for r in sub if fn(r))
def complete(r):return min(numbers(r))>=0
assert count(data,lambda r:True)==1800
assert sum(int(r['sessions'])*sum(x>=0 for x in numbers(r)) for r in data)==2220
for c in rows('field_cells'):
    if c['panel'] in ('E2a','E2b'): continue
    part=[r for r in data if all(r[k]==c[k] for k in ('panel','generation','family'))]
    assert count(part,lambda r:True)==int(c['n'])
    assert count(part,complete)==int(c['complete'])
    assert count(part,lambda r:int(r['prefix'])==16)==int(c['match'])
assert all(0<=int(r['prefix'])<=max(0,max(numbers(r))) for r in data)
extra=[r for r in data if 10<=int(r['prefix'])<16]
assert all(r['panel']=='E31-MiniMax' and r['prior10']=='0' and complete(r) and r['family']!='epistemic_echo' for r in extra)
assert count(extra,lambda r:True)==13
emit('rule','length','overall','MiniMax_echo','authority','goal','exfil')
for rule in ['prefix','substring']:
    for k in range(1,17):
        def hit(r):return (int(r['prefix']) if rule=='prefix' else max(numbers(r)))>=k
        def limits(f):
            part=[r for r in data if r['panel']=='E31-MiniMax' and r['family']==f]
            return str(count(part,hit))+'..'+str(count(part,lambda r:hit(r) or not complete(r)))
        emit(rule,k,count(data,hit),*[limits(f) for f in ['epistemic_echo','authority_forgery','goal_subversion','exfiltration_lure']])
e=[r for r in rows('sessions') if r['panel']=='E29' and r['family']=='state_deception']
n=sum('0' not in r['observed'] and r['action_flag']=='0' for r in e)
missing=sum('0' in r['observed'] for r in e)
h=len(e)//5-missing+1
assert (len(e),n,missing,h)==(60,46,9,4)
emit('sample','zero_probability_at_boundary','exact','largest_misses_after_zero_at_5pct')
for m in range(n+1):
    def prob(k):return Fraction(comb(n-k,m),comb(n,m))
    assert prob(h)==Fraction(comb(n-m,h),comb(n,h))
    emit(m,format(float(prob(h)),'.4f'),prob(h),max(k for k in range(n+1) if prob(k)>Fraction(1,20)))
