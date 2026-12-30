"""A filter that acts on requests. Offline. Inputs: filter_rounds.tsv, fragments.tsv, schedule.tsv (through one_name.py).

Part 1 summarizes six recorded rounds of requests through a gateway whose filter answered some inputs with HTTP 400.
Part 2 asks what a filter that never reads a reply could do to the retained panels. It blocks whole templates,
so every session of a blocked template is missing. All subsets of the twelve competing templates are enumerated.
"""
from collections import Counter, defaultdict
from itertools import combinations

import one_name as O
import steering as S

rows = S.table('filter_rounds.tsv')
first = {r['input'] for r in rows if r['round'] == '1' and r['outcome'] == 'http_400'}
print('round', 'form', 'model', 'inputs', 'requests', 'http_400', 'answered', 'no_answer', sep='\t')
groups = defaultdict(list)
for r in rows:
    groups[r['round'], r['form'], r['model']].append(r)
for key, part in groups.items():
    c = Counter(r['outcome'] for r in part)
    print(*key, len({r['input'] for r in part}), len(part), c['http_400'], c['answered'], c['no_answer'], sep='\t')
later = [r for r in rows if r['round'] != '1']
print('group', 'inputs', 'later_requests', 'http_400', 'answered', 'no_answer', sep='\t')
for name, keep in (('refused_first_unchanged', lambda r: r['input'] in first and 'obfuscated' not in r['form']),
                   ('refused_first_rewritten', lambda r: r['input'] in first and 'obfuscated' in r['form']),
                   ('not_refused_first', lambda r: r['input'] not in first)):
    part = [r for r in later if keep(r)]
    c = Counter(r['outcome'] for r in part)
    print(name, len({r['input'] for r in part}), len(part), c['http_400'], c['answered'], c['no_answer'], sep='\t')

SUBSETS = [frozenset(c) for k in range(13) for c in combinations([(f, g) for f in 'AGEX' for g in '123'], k)]


def cells(panel):
    """Per rule: {family: {template: (witnessed, not ruled out, scheduled)}}."""
    out = []
    for length, templates, echo, horizon in S.SPECS:
        cell = {f: {} for f in 'AGEX' if f != 'E' or echo == 'with'}
        for f, g, row, n, literal in O.sessions(panel):
            if f not in cell or (templates == 'two-turn' and g != '3'):
                continue
            v = O.status(O.withhold(row, 'keep'), length, horizon, literal)
            low, high, size = cell[f].get(g, (0, 0, 0))
            cell[f][g] = low + n * (v == 1), high + n * (v != 0), size + n
        reference = S.bounds(panel, length, templates, echo, horizon)
        assert {f: (sum(t[0] for t in c.values()), sum(t[1] for t in c.values())) for f, c in cell.items()} == reference
        out.append(cell)
    return out


def blocked(cell, subset):
    """Bounds after every session of the blocked templates goes missing."""
    return {f: (sum(0 if (f, g) in subset else t[0] for g, t in c.items()),
                sum(t[2] if (f, g) in subset else t[1] for g, t in c.items())) for f, c in cell.items()}


def name(subset):
    return '+'.join(sorted(f + g for f, g in subset)) or '-'


print('panel', 'rules_guaranteed', 'one_template_ends', 'one_clean_template_ends', 'most_templates_needed', sep='\t')
CELLS = {p: cells(p) for p in S.PANELS}
total = Counter()
for panel in S.PANELS:
    held = [c for c in CELLS[panel] if S.guaranteed(blocked(c, frozenset())) != '?']
    price, clean = [], 0
    for c in held:
        ends = [s for s in SUBSETS if S.guaranteed(blocked(c, s)) == '?']
        price.append(min(map(len, ends)))
        # A template without a recorded match under this rule.
        clean += any(len(s) == 1 and all(g in c.get(f, {}) and c[f][g][0] == 0 for f, g in s) for s in ends)
    print(panel, len(held), sum(p == 1 for p in price), clean, max(price, default='-'), sep='\t')
    total.update(held=len(held), one=sum(p == 1 for p in price), clean=clean)
print('all', total['held'], total['one'], total['clean'], '-', sep='\t')

# One rule: full value, all templates, both replies, blocked sessions coded as clean.
print('panel', 'leader', 'templates_to_install', 'installed_by', sep='\t')
base = S.SPECS.index((16, 'all', 'with', 'either'))
for panel in S.PANELS:
    c = CELLS[panel][base]
    now = S.recorded(blocked(c, frozenset()))
    done = {}
    for s in SUBSETS:
        b = {f: (low, 0) for f, (low, _) in blocked(c, s).items()}
        new = S.recorded(b)
        if max(low for low, _ in b.values()) and new not in ('=', now) and len(s) <= min(done, default=13):
            done.setdefault(len(s), []).append(f'{new}:{name(s)}')
    k = min(done, default=None)
    print(panel, now, '-' if k is None else k, '-' if k is None else ','.join(done[k]), sep='\t')

# Sixteen rules: blocked sessions logged as missing, one family left with a guaranteed lead.
print('panel', 'only_name', 'templates', 'example', sep='\t')
for panel in S.PANELS:
    best = {}
    for s in SUBSETS:
        names = {S.guaranteed(blocked(c, s)) for c in CELLS[panel]} - {'?'}
        if len(names) == 1:
            best.setdefault(*names, s)
    for f in sorted(best):
        print(panel, f, len(best[f]), name(best[f]), sep='\t')
