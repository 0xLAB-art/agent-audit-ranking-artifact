"""Shortlists on the 96 cells, and exhaustive checks of the shortlist proposition and of the many-rule price.

Input: fragments.tsv, schedule.tsv (through steering.py). Standard library only.
"""
from collections import Counter
from itertools import combinations, combinations_with_replacement, product

import steering as S


def shortlist(b):
    """Families whose largest possible count reaches every other family's witnessed count."""
    return {f for f in b if all(b[f][1] >= b[g][0] for g in b if g != f)}


def cells():
    out = Counter()
    for panel in S.PANELS:
        for spec in S.SPECS:
            b = S.bounds(panel, *spec)
            names, lead, sole = shortlist(b), S.recorded(b), S.guaranteed(b)
            assert (names == {sole}) if sole != '?' else len(names) > 1
            assert lead == '=' or lead in names
            kind = 'guaranteed' if sole != '?' else 'recorded_only' if lead != '=' else 'tie' if max(v[0] for v in b.values()) else 'no_match'
            out[kind, len(names), len(b)] += 1
    return out


def check_shortlist(families, size):
    """Definition against counts, sharpness, monotonicity and price, over every record of this shape."""
    checked = 0
    groups = list(combinations_with_replacement((1, 0, None), size))   # positive, negative, missing
    count = lambda g: (g.count(1), size - g.count(0))
    top = lambda totals: {i for i, t in enumerate(totals) if t == max(totals)}
    named = lambda rec: shortlist(dict(enumerate(map(count, rec))))
    lists = {rec: named(rec) for rec in product(groups, repeat=families)}
    order = {1: 0, 0: 1, None: 2}
    hide = lambda g: {tuple(sorted(g[:i] + (None,) + g[i + 1:], key=order.get)) for i in range(size) if g[i] is not None}
    for rec, names in lists.items():
        bounds = [count(g) for g in rec]
        # Union of the leading sets over all completions. Every completion is a truth that could lie behind this
        # record, so every silence-proof report must contain this union.
        union = set().union(*(top(z) for z in product(*(range(l, u + 1) for l, u in bounds))))
        assert union == names
        # Breadth-first search over withheld sessions: names never leave, and the return price is exact.
        price = {b: max(0, max(l for l, _ in bounds) - bounds[b][1]) for b in range(families)}
        found, layer, step = {b: 0 for b in names}, {rec}, 0
        while len(found) < families:
            layer = {r[:i] + (g,) + r[i + 1:] for r in layer for i in range(families) for g in hide(r[i])}
            step += 1
            for r in layer:
                assert names <= lists[r]
                for b in lists[r]:
                    found.setdefault(b, step)
        assert found == price
        if len(names) == 1:
            (a,) = names
            margin = bounds[a][0] - max(bounds[b][1] for b in range(families) if b != a)
            assert min(v for b, v in found.items() if b != a) == margin
            # The same price is met with clean replies of one rival alone.
            assert any(rec[b].count(0) >= margin == price[b] for b in range(families) if b != a)
        checked += 1
    return checked


def check_cover(n):
    """The reduction in the supplement: on every graph with n vertices the price equals the smallest vertex cover."""
    edges = list(combinations(range(n), 2))
    checked = 0
    for mask in range(1, 2 ** len(edges)):
        graph = [e for i, e in enumerate(edges) if mask >> i & 1]
        # Sessions: ('v', v) positive in a; ('p', e) positive and ('n', e) negative in b; the last rule names b.
        items = [('v', v) for v in range(n)] + [(k, e) for e in graph for k in 'pn'] + [('m', 0), ('q', 0)]

        def names(hidden):
            out = []
            for u, v in graph:
                low_a = sum(('v', w) not in hidden for w in (u, v))
                high_b = 1 + (('n', (u, v)) in hidden)
                low_b, high_a = int(('p', (u, v)) not in hidden), 2
                out.append('a' if low_a > high_b else 'b' if low_b > high_a else '?')
            out.append('b' if ('q', 0) not in hidden and ('m', 0) not in hidden else '?')
            return out
        assert names(set()) == ['a'] * len(graph) + ['b']
        price = next(k for k in range(len(items)) if any(set(names(set(h))) <= {'b', '?'} and 'b' in names(set(h))
                                                        for h in combinations(items, k)))
        cover = next(k for k in range(n + 1) if any(all(u in c or v in c for u, v in graph) for c in combinations(range(n), k)))
        assert price == cover
        checked += 1
    return checked


if __name__ == '__main__':
    print('cell', 'shortlist', 'competing', 'cells', sep='\t')
    for key, n in sorted(cells().items()):
        print(*key, n, sep='\t')
    for shape in ((2, 4), (3, 3), (4, 2)):
        print('records_checked', *shape, check_shortlist(*shape), sep='\t')
    print('graphs_checked', 4, '-', check_cover(4), sep='\t')
