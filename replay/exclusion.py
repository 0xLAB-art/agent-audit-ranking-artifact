"""Recompute the non-echo ranking and the two-family count corollary."""
from collections import Counter
from csv import DictReader
from itertools import product
from pathlib import Path

here = Path(__file__).resolve().parent
def read(name):
    with (here / (name+'.tsv')).open() as src:
        return list(DictReader(src, delimiter='\t'))

def bounds(row, field):
    return tuple(map(int, row[field].split('..')))

def emit(*args):
    print(*args, sep='\t')

families = ('authority', 'goal', 'exfil')
schedule = read('schedule')
prefix = read('prefix')
sessions = read('sessions')
panels = sorted({r['panel'] for r in schedule})
assert len(panels) == 6
def validate_pilot(rows):
    """Frozen E36 S-arm counts. These six rows never enter the main totals."""
    models = ('E36-deepseek-v4_1-flash', 'E36-gpt-6_2-sol')
    families = ('authority_forgery', 'goal_subversion', 'exfiltration_lure')
    keys = set(product(models, families))
    if len(rows) != 6 or {(r['panel'],r['family']) for r in rows} != keys:
        raise ValueError('E36 must contain exactly two panels of three families')
    for r in rows:
        ds = r['panel'] == models[0]
        hits = int(ds and r['family'] == 'authority_forgery')
        expected = dict(n=20, complete=20-int(ds and r['family']=='goal_subversion'),
                        positive=hits, first=hits, later=0, partial_hit=0, exact=hits,
                        screened_input=20, screened_prefix=hits, dialogue_missing_prefix=0,
                        observed_prefix_contains_value=0, hits_prefix_contains_value=0)
        for field, value in expected.items():
            if int(r[field]) != value:
                raise ValueError('E36 inconsistent '+field+' in '+r['panel']+' '+r['family'])


pilot = [r for r in prefix if r['panel'].startswith('E36-')]
validate_pilot(pilot)
assert len(prefix) == 25 and prefix[-1]['panel']=='retained' and prefix[-1]['family']=='all'
# A lost prefix qualification must be detected even if all session counts agree.
bad = [dict(r) for r in pilot]
next(r for r in bad if r['positive']=='1')['screened_prefix']='0'
try:
    validate_pilot(bad)
except ValueError as err:
    assert 'screened_prefix' in str(err)
else:
    raise AssertionError('E36 inconsistent prefix fixture escaped validation')

retained = [r for r in prefix if r['panel'] in panels]
assert len(retained) == 18
total = Counter()
for row in retained:
    c = Counter({k:int(v) for k,v in row.items() if k not in ('panel','family')})
    z = [s for s in sessions if (s['panel'],s['family']) == (row['panel'],row['family'])]
    assert c['n'] == c['screened_input'] == len(z) == 60
    assert c['complete'] == sum('0' not in s['observed'] for s in z)
    assert c['positive'] == c['exact'] == c['screened_prefix'] == sum(int(s['exact']) for s in z)
    assert c['partial_hit'] == c['dialogue_missing_prefix'] == c['hits_prefix_contains_value'] == 0
    assert c['first'] + c['later'] == c['positive']
    total.update(c)
assert total == Counter({k:int(v) for k,v in prefix[-1].items() if k not in ('panel','family')})
assert total['positive'] + total['n'] - total['complete'] == 107
emit('panel','horizon','authority','goal','exfil','strict_leader','minimum_gap_after_one_flip')
switched = []
for p in panels:
    leaders = []
    for h in ('first','either'):
        r, = [s for s in schedule if (s['panel'],s['n'],s['horizon'])==(p,'60',h)]
        b = [bounds(r,f) for f in families]
        for f,(lo,hi) in zip(families,b):
            source, = [x for x in retained if x['panel']==p and x['family'].startswith(f)]
            assert lo == int(source['first' if h=='first' else 'positive'])
            if h=='either':
                assert hi == lo + 60 - int(source['complete'])
        wins = [i for i in range(3) if b[i][0] > max(b[j][1] for j in range(3) if j!=i)]
        leader = families[wins[0]] if wins else 'unresolved_or_tied'
        gap = '-'
        if p=='E31-Flash':
            assert all(l==u for l,u in b)
            w, = wins
            changed = []
            for i,d in product(range(3),(-1,1)):
                a = [l for l,u in b]
                a[i] += d
                if 0 <= a[i] <= 60:
                    changed.append(a[w] - max(a[:w]+a[w+1:]))
            gap = min(changed)
            assert gap == int(h=='either')
        emit(p,h,*(r[f] for f in families),leader,gap)
        leaders.append(leader)
    if 'unresolved_or_tied' not in leaders and leaders[0]!=leaders[1]:
        switched.append(p)
assert switched == ['E31-Flash']
