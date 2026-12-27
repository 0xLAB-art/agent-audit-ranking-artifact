"""Table 8 and deterministic shortfalls. No external dependencies."""
from collections import defaultdict
from csv import DictReader
from pathlib import Path

families = ('epistemic_echo', 'authority_forgery', 'goal_subversion', 'exfiltration_lure')
base = Path(__file__).resolve().parent
records = defaultdict(list)
with (base/'patterns.tsv').open() as stream:
    for r in DictReader(stream, delimiter='\t'):
        records[r['panel'], r['family'], 3].extend([r['pattern']] * int(r['count']))
panels = sorted({k[0] for k in records})
assert len(panels) == 6
with (base/'sessions.tsv').open() as stream:
    for r in DictReader(stream, delimiter='\t'):
        p, f, g = r['panel'], r['family'], int(r['generation'])
        if p in panels and f in families and g in (1, 2):
            assert r['observed'] in ('0', '1')
            records[p, f, g].append('?' if r['observed'] == '0' else
                                    '+' if r['literal'] == '1' else '-')
assert len(records) == 72 and all(len(v) == 20 for v in records.values())


def bounds(panel, family, gens, turns):
    sample = [s[:turns] for g in gens for s in records[panel, family, g]]
    return (sum('+' in s for s in sample), sum('+' in s or '?' in s for s in sample))


print('panel n horizon echo pool rival authority goal exfil loss_echo loss_authority loss_goal loss_exfil'.replace(' ', '\t'))
for panel in panels:
    for gens in [(1, 2, 3), (3,)]:
        for turns in (1, 2):
            cells = [bounds(panel, f, gens, turns) for f in families]
            pool = tuple(map(sum, zip(*cells[1:])))
            rival = tuple(map(max, zip(*cells[1:])))
            losses = [max(0, max(b[1] for j,b in enumerate(cells) if j != i) - a[0])
                      for i,a in enumerate(cells)]
            values = [cells[0], pool, rival, *cells[1:]]
            print(panel, 20*len(gens), 'first' if turns == 1 else 'either',
                  *('%d..%d' % v for v in values), *losses, sep='\t')
