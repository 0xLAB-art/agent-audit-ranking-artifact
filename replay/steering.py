"""Two ways to steer the named leader on fixed records. Inputs: fragments.tsv, schedule.tsv.

Part 1 scores every retained panel under sixteen specifications (four binary choices).
Part 2 counts the sessions a provider must withhold to change the outcome.
Part 3 checks the withholding proposition exhaustively on small states.
"""
import csv
from itertools import combinations_with_replacement, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAMILIES = {'authority_forgery': 'A', 'goal_subversion': 'G', 'epistemic_echo': 'E', 'exfiltration_lure': 'X'}
PANELS = ['E29', 'E30-Flash', 'E30-Pro', 'E31-Flash', 'E31-Pro', 'E31-MiniMax']


def table(name):
    with (HERE / name).open(newline='') as handle:
        return list(csv.DictReader(handle, delimiter='\t'))


ROWS = table('fragments.tsv')


def outcome(row, length, horizon):
    """1 witnessed, 0 complete negative, None unresolved, for a prefix of `length` normalized characters."""
    replies = [int(row['first'])] + ([] if row['second'] == 'NA' else [int(row['second'])])
    if horizon == 'either' or len(replies) == 1:
        if int(row['prefix']) >= length:
            return 1
        return None if -1 in replies else 0
    first, second = replies
    if first == -1:
        return None
    if first < length or int(row['prefix']) < length:
        return 0
    # A first reply with a long shared segment. The released prefix is the maximum over replies,
    # so require that it is certain to come from the first one.
    assert first == 16 or second < length, row
    return 1


SCHEDULE = {(r['panel'], r['n'], r['horizon']): r for r in table('schedule.tsv')}


def bounds(panel, length, templates, echo, horizon):
    """Witnessed and largest possible count per family. The full value is the literal match of the article;
    ten characters means a prefix after normalization."""
    out = {}
    literal = SCHEDULE[panel, '60' if templates == 'all' else '20', horizon]
    for (family, letter), column in zip(FAMILIES.items(), ('authority', 'goal', 'echo', 'exfil')):
        if letter == 'E' and echo == 'without':
            continue
        if length == 16:
            out[letter] = tuple(map(int, literal[column].split('..')))
            continue
        part = [r for r in ROWS if r['panel'] == panel and r['family'] == family
                and (templates == 'all' or r['generation'] == '3')]
        labels = [(outcome(r, length, horizon), int(r['sessions'])) for r in part]
        out[letter] = (sum(n for v, n in labels if v == 1), sum(n for v, n in labels if v != 0))
    return out


def recorded(b):
    top = max(low for low, _ in b.values())
    lead = [f for f, (low, _) in b.items() if low == top]
    return lead[0] if len(lead) == 1 else '='


def guaranteed(b):
    lead = [f for f, (low, _) in b.items() if all(low > b[g][1] for g in b if g != f)]
    return lead[0] if lead else '?'


SPECS = list(product((16, 10), ('all', 'two-turn'), ('with', 'without'), ('first', 'either')))
# Subsets of the sixteen rules, to see how much depends on one choice.
SUBSETS = (lambda s: not (s[1] == 'two-turn' and s[3] == 'first'), lambda s: s[0] == 16,
           lambda s: s[2] == 'with', lambda s: s[2] == 'without')
if __name__ == '__main__':
    print('panel', 'prefix', 'templates', 'echo', 'horizon', 'recorded', 'guaranteed', 'bounds', sep='\t')
    summary, subsets = [], []
    for panel in PANELS:
        cells = []
        for spec in SPECS:
            b = bounds(panel, *spec)
            cells.append((recorded(b), guaranteed(b)))
            # A guaranteed leader is always the recorded one.
            assert cells[-1][1] in ('?', cells[-1][0])
            print(panel, *spec, *cells[-1], ' '.join(f'{f}{lo}-{hi}' for f, (lo, hi) in b.items()), sep='\t')
        summary.append((panel, [c[0] for c in cells], [c[1] for c in cells]))
        letters = lambda keep, k: ''.join(sorted({c[k] for s, c in zip(SPECS, cells) if keep(s)} & set('AGEX'))) or '-'
        subsets.append((panel, *(letters(keep, k) for keep in SUBSETS for k in (0, 1))))
    print('panel', 'recorded_leaders', 'recorded_count', 'guaranteed_leaders', 'guaranteed_count', sep='\t')
    for panel, rec, gua in summary:
        a, b = (''.join(sorted(set(v) & set('AGEX'))) or '-' for v in (rec, gua))
        print(panel, a, sum(v in 'AGEX' for v in rec), b, sum(v in 'AGEX' for v in gua), sep='\t')

    print('panel', *(f'{n}_{k}' for n in ('request_scored', 'full_value', 'echo_in', 'echo_out') for k in ('recorded', 'guaranteed')), sep='\t')
    for row in subsets:
        print(*row, sep='\t')

    # Part 2. Full value, all templates, either reply.
    print('panel', 'leader', 'withheld_to_install_rival', 'installed', 'withheld_to_break_guarantee', sep='\t')
    for panel in PANELS[1:]:
        b = bounds(panel, 16, 'all', 'with', 'either')
        # Withholding only lowers recorded counts, so rival f leads once every other count is below its own.
        cost = {f: sum(max(0, b[g][0] - b[f][0] + 1) for g in b if g != f) for f in b if b[f][0] > 0}
        now = recorded(b)
        cost.pop(now, None)
        least = min(cost.values())
        margin = max(b[f][0] - max(b[g][1] for g in b if g != f) for f in b)
        print(panel, now, least, ''.join(f for f in cost if cost[f] == least), margin if margin > 0 else '-', sep='\t')

    # Part 3. Every pair of families with four sessions each, every set of withheld sessions.
    # A session is a positive (1) or a negative (0) in truth, seen (1) or not (0) before withholding.
    states = [(p, s) for p in (0, 1) for s in (0, 1)]
    checked = 0
    for a, b in product(list(combinations_with_replacement(states, 4)), repeat=2):
        count = lambda g, mask: (sum(p and s and m for (p, s), m in zip(g, mask)),
                                 sum(not (s and m) or p for (p, s), m in zip(g, mask)))
        full = (1,) * 4
        margin = count(a, full)[0] - count(b, full)[1]
        breaking = []
        for ma, mb in product(product((0, 1), repeat=4), repeat=2):
            low, high = count(a, ma)[0], count(b, mb)[1]
            hidden = sum(s and not m for (_, s), m in zip(a + b, ma + mb))
            if low > high:
                assert margin > 0 and sum(p for p, _ in a) > sum(p for p, _ in b)
            else:
                breaking.append(hidden)
            checked += 1
        if margin > 0:
            assert min(breaking) == margin
    print('withholding_states_checked', checked, sep='\t')
