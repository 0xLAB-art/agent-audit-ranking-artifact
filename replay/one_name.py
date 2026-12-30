"""Price of a one-name report. Inputs: fragments.tsv, schedule.tsv (through steering.py).

An auditor shows the guaranteed leader under every rule. A provider withholds replies so that one family is
the only name left. An exact search gives the fewest sessions, for all sixteen rules and for the eight that score
whole sessions. Standard library only.
"""
import steering as S

ACTIONS = ('keep', 'first', 'second', 'both')


def withhold(row, action):
    # first and second give the longest shared segment; the session's longest prefix caps both. Only a reply
    # with a segment of ten or more can hold that prefix, and `outcome` rejects records where this is ambiguous.
    cap = int(row['prefix'])
    first, second = min(int(row['first']), cap), None if row['second'] == 'NA' else min(int(row['second']), cap)
    if action in ('first', 'both'):
        first = -1
    if second is not None and action in ('second', 'both'):
        second = -1
    return first, second


def status(replies, length, horizon, literal_first=True):
    """1 witnessed, 0 complete negative, None unresolved."""
    scored = [r for r in (replies if horizon == 'either' else replies[:1]) if r is not None]
    if any(r >= length and (literal_first or i or length < 16) for i, r in enumerate(scored)):
        return 1
    return None if -1 in scored else 0


def sessions(panel):
    """Session types with multiplicity. A first reply that copies the value in another letter case is not a
    literal match; schedule.tsv gives their number, all among echo two-turn sessions."""
    out = []
    for r in S.ROWS:
        if r['panel'] == panel and r['family'] in S.FAMILIES:
            out.append([S.FAMILIES[r['family']], r['generation'], r, int(r['sessions']), True])
    counted = sum(n for f, g, r, n, _ in out if f == 'E' and g == '3' and int(r['first']) == 16)
    excess = counted - S.bounds(panel, 16, 'two-turn', 'with', 'first')['E'][0]
    for t in [t for t in out if t[0] == 'E' and t[1] == '3' and int(t[2]['first']) == 16]:
        k = min(excess, t[3])
        if k:
            t[3] -= k
            out.append([*t[:3], k, False])
            excess -= k
    assert excess == 0
    return [t for t in out if t[3]]


def effects(panel, rules):
    """Starting bounds per rule and family, and what silencing one session of each type does to them."""
    bounds, moves = {}, {}
    for f, generation, row, n, literal in sessions(panel):
        delta, options = {}, set()
        for action in ACTIONS:
            change = []
            for k, (length, templates, echo, horizon) in enumerate(rules):
                if (f == 'E' and echo == 'without') or (templates == 'two-turn' and generation != '3'):
                    continue
                v = status(withhold(row, action), length, horizon, literal)
                if action == 'keep':
                    low, high = bounds.get((k, f), (0, 0))
                    bounds[k, f] = low + n * (v == 1), high + n * (v != 0)
                    delta[k] = v
                elif v != delta[k]:
                    # Silence turns a positive (1, 1) or a negative (0, 0) into an unresolved session (0, 1).
                    assert v is None
                    change.append((k, delta[k]))
            if change:
                options.add(tuple(change))
        if options:   # session types with the same options are interchangeable
            key = f, tuple(sorted(options))
            moves[key] = moves.get(key, 0) + n
    return bounds, moves


def names(bounds, count):
    out = []
    for k in range(count):
        b = {f: v for (q, f), v in bounds.items() if q == k}
        out.append(S.guaranteed(b))
    return out


def margin(bounds, k, f):
    return bounds[k, f][0] - max(v[1] for (q, g), v in bounds.items() if q == k and g != f)


def price(panel, rules, target):
    """Fewest sessions so that `target` is the only guaranteed name (None: no name left).

    Iterative deepening. One session lowers any margin by at most one, so the largest margin still to be removed
    bounds the remaining cost from below. Withholding never adds a name, so a state without `target` is dead.
    """
    bounds, moves = effects(panel, rules)
    for k, spec in enumerate(rules):
        assert {f: v for (q, f), v in bounds.items() if q == k} == S.bounds(panel, *spec)
    before = names(bounds, len(rules))
    if target and target not in before:
        return before, None, None
    blocks = [(k, f) for k, f in enumerate(before) if f not in ('?', target)]
    options = [(i, g, change, n) for i, ((g, changes), n) in enumerate(moves.items()) for change in changes]

    def search(state, used, left, seen):
        todo = [(margin(state, k, f), k, f) for k, f in blocks]
        worst = max(todo, default=(0, 0, 0))
        after = names(state, len(rules))
        if target and target not in after:
            return None
        if worst[0] <= 0:
            return after
        if worst[0] > left or used in seen:
            return None
        seen.add(used)
        _, k, f = worst
        for i, g, change, n in options:
            # Useful for the hardest rule: it lowers the leader or raises a rival. Each session is silenced once.
            if (k, int(g == f)) in change and sum(j == i for j, _ in used) < n:
                new = dict(state)
                for q, was in change:
                    low, high = new[q, g]
                    new[q, g] = (low - was, high + (1 - was))
                found = search(new, tuple(sorted(used + ((i, change),))), left - 1, seen)
                if found:
                    return found
        return None
    for limit in range(61):
        after = search(bounds, (), limit, set())
        if after:
            assert all(b in ('?', a) for a, b in zip(before, after))
            return before, limit, after
    return before, None, None


if __name__ == '__main__':
    sets = {'sixteen': S.SPECS, 'whole-session': [s for s in S.SPECS if s[3] == 'either']}
    print('panel', 'rules', 'names_before', 'only_name', 'sessions', sep='\t')
    for panel in S.PANELS:
        for label, rules in sets.items():
            for target in ('A', 'E', 'G', 'X', None):
                before, cost, after = price(panel, rules, target)
                found = ''.join(sorted(set(before) - {'?'})) or '-'
                if cost is not None and found != '-':
                    print(panel, label, found, target or 'none', cost, sep='\t')
