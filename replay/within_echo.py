"""Fixed-panel contrasts from the public count inputs. Gaps in percentage points."""
import csv
from pathlib import Path

def read(name):
    with Path(__file__).with_name(name + '.tsv').open() as f:
        return list(csv.DictReader(f, delimiter='\t'))

def interval(lo, hi):
    return f'{lo:g}..{hi:g}'

sessions, patterns = read('sessions'), read('patterns')
print('panel g1 g2 split_first split_either first_gap_pp either_gap_pp'.replace(' ', '\t'))
assert len({r['panel'] for r in patterns}) == 6
for panel in sorted({r['panel'] for r in patterns}):
    def echo(rows):
        return [r for r in rows if r['panel']==panel and r['family']=='epistemic_echo']
    intact = []
    for g in ['1', '2']:
        group = [r for r in echo(sessions) if r['generation']==g]
        assert len(group)==20 and all(r['displayed']=='1' for r in group)
        low = sum(int(r['literal']) for r in group)
        high = low + sum(r['observed']=='0' and r['literal']=='0' for r in group)
        intact.append((low, high))
    assert all(r['split_both']=='1' for r in echo(patterns))
    pairs = [r['pattern'] for r in echo(patterns) for _ in range(int(r['count']))]
    assert len(pairs)==20 and all(len(p)==2 and set(p)<=set('+-?') for p in pairs)
    split = [(sum('+' in p[:h] for p in pairs), sum(p[:h]!='-'*h for p in pairs))
             for h in (1,2)]
    lower, upper = map(sum, zip(*intact))
    gaps = [(2.5*lower-5*hi, 2.5*upper-5*lo) for lo,hi in split]
    print(panel, *(interval(*pair) for pair in intact+split+gaps), sep='\t')
