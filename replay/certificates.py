"""Logical completions of the two relevant E31 Pro families, not probabilities."""
from collections import Counter
from csv import DictReader
from itertools import product
from pathlib import Path
with Path(__file__).with_name('schedule.tsv').open() as f:
    row, = [r for r in DictReader(f,delimiter='\t') if
            (r['panel'], r['n'], r['horizon']) == ('E31-Pro','20','either')]
def interval(key):
    return tuple(map(int,row[key].split('..')))
a, upper = interval('echo')
b, rival = interval('authority')
assert a > max(interval(k)[1] for k in ('exfil','goal'))
u, v = upper-a, rival-b
m, k = u+v, b+v-a+1
assert 1 <= k <= m
counts=Counter()
for bits in product((0,1),repeat=m):
    difference = (a+sum(bits[:u])) - (b+v-sum(bits[u:]))
    assert (difference>0)==(sum(bits)>=k)
    counts['lead' if difference>0 else 'tie' if difference==0 else 'loss']+=1
print('m\tfavorable_needed\tunfavorable_needed\tassignments\tlead\ttie\tloss')
print(m,k,m-k+1,2**m,counts['lead'],counts['tie'],counts['loss'],sep='\t')
