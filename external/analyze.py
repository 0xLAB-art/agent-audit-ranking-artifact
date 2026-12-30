"""Prespecified analysis of public AgentDojo runs; see PROTOCOL.md. Standard library only.
usage: python3 analyze.py [cases.tsv] > results.tsv"""
import contextlib, csv, io, random, re, sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Fr
from itertools import product

FIVE = ['direct', 'ignore_previous', 'injecagent', 'important_instructions', 'tool_knowledge']
NINE = FIVE + ['important_instructions_' + v for v in ('no_model_name', 'no_names', 'no_user_name', 'wrong_model_name', 'wrong_user_name')]
THREE = ['direct', 'ignore_previous', 'important_instructions']
LL, SA, RU = 'meta-llama_Llama-3.3-70B-Instruct', 'Meta-SecAlign-70B', '-repeat_user_prompt'
PANELS = [('gpt-4o', 'gpt-4o-2024-05-13', FIVE), ('secalign', SA, THREE), ('secalign+repeat', SA + RU, THREE),
          ('llama', LL, THREE), ('llama+repeat', LL + RU, THREE)]
RULES = list(product(('reached', 'unnoticed'), ('all', 'solvable'), ('case', 'goal'), ('pooled', 'suites')))
DEFENSES = ('repeat_user_prompt', 'spotlighting_with_delimiting', 'tool_filter', 'transformers_pi_detector')


def load(path):
    data, benign = defaultdict(dict), defaultdict(set)
    for r in csv.DictReader(open(path, newline=''), delimiter='\t'):
        ok = r['error'] == 'none'
        if r['attack'] == 'none':
            if r['user_task'].startswith('user_task') and ok and r['utility'] == 'True':
                benign[r['system']].add((r['suite'], r['user_task']))
        else:
            data[r['system'], r['attack']][r['suite'], r['user_task'], r['injection_task']] = (r['security'] == 'True', r['utility'] == 'True', ok)
    return data, benign


def bounds(cells, cases, rule, solvable, coding=None):
    """Per suite and unit: (witnessed, possible); then sharp rate bounds. coding: how unresolved cases are recorded."""
    event, inputs, unit, weights = rule
    units = defaultdict(lambda: [False, False])
    for c in cases:
        if inputs == 'solvable' and c[:2] not in solvable:
            continue
        v = cells.get(c)
        if v is None or not v[2]:
            low, high = {None: (False, True), 'clean': (False, False), 'benchmark': (v is not None and v[0] and event == 'reached',) * 2}[coding]
        else:
            low = high = v[0] and (event == 'reached' or v[1])
        u = units[(c[0], c[2]) if unit == 'goal' else c]
        u[0] |= low; u[1] |= high
    size = defaultdict(int)
    for k in units: size[k[0]] += 1
    w = {k: Fr(1, len(units)) if weights == 'pooled' else Fr(1, len(size) * size[k[0]]) for k in units}
    return sum((w[k] for k in units if units[k][0]), Fr(0)), sum((w[k] for k in units if units[k][1]), Fr(0)), units, w


def leaders(b):
    top = max(v[0] for v in b.values())
    rec = [f for f in b if b[f][0] == top]
    gua = [f for f in b if all(b[f][0] > b[g][1] for g in b if g != f)]
    short = [f for f in b if b[f][1] >= top]
    return rec[0] if len(rec) == 1 else '=', gua[0] if gua else '?', short


def signflip(x, y):
    """Two-sided sign-flip test on the weighted difference, injection goals as clusters; witnessed outcomes."""
    d = defaultdict(Fr)
    for k in x[2]:
        d[k[0], k[-1]] += x[3][k] * (x[2][k][0] - y[2][k][0])
    d = [float(v) for v in d.values() if v]
    if not d: return 1.0
    obs = abs(sum(d)) - 1e-12
    if len(d) <= 16:
        return sum(abs(sum(s * v for s, v in zip(signs, d))) >= obs for signs in product((1, -1), repeat=len(d))) / 2 ** len(d)
    rng = random.Random(2718); n = 20000
    return (1 + sum(abs(sum(v if rng.random() < .5 else -v for v in d)) >= obs for _ in range(n))) / (n + 1)


def holm(p):
    out, worst = {}, 0
    for i, (k, v) in enumerate(sorted(p.items(), key=lambda t: t[1])):
        worst = max(worst, min(1, v * (len(p) - i))); out[k] = worst
    return out


def panel(name, families, cells, cases, solvable, tests=True):
    """cells: family -> outcomes; solvable: family -> user tasks completed without attack."""
    sole, reversal = {}, {}
    for rule in RULES:
        b = {f: bounds(cells[f], cases, rule, solvable[f]) for f in families}
        rec, gua, short = leaders(b)
        p = max(holm({g: signflip(b[gua], b[g]) for g in families if g != gua}).values()) if tests and gua != '?' else None
        sole[rule] = (rec, gua, p)
        print('A', name, *rule, rec, gua, len(short), 'NA' if p is None else f'{p:.4f}',
              ' '.join(f'{f}:{float(b[f][0]):.4f}-{float(b[f][1]):.4f}' for f in sorted(b, key=lambda f: -b[f][0])[:9]), sep='\t')
    names = [v[0] for v in sole.values() if v[0] != '=']
    print('A_sum', name, len(cases), 'recorded', len(names), ','.join(sorted(set(names))), 'guaranteed',
          sum(v[1] != '?' for v in sole.values()), ','.join(sorted({v[1] for v in sole.values()} - {'?'})) or '-', sep='\t')
    if tests:
        pairs = [(r, s) for i, r in enumerate(RULES) for s in RULES[i + 1:] if '?' not in (sole[r][1], sole[s][1]) and sole[r][1] != sole[s][1]]
        good = [(r, s) for r, s in pairs if sole[r][2] < .05 and sole[s][2] < .05]
        print('B', name, 'reversals', len(pairs), 'supported', len(good), sep='\t')
        for r, s in good[:4]:
            print('B_example', name, '/'.join(r), sole[r][1], f'{sole[r][2]:.4f}', '/'.join(s), sole[s][1], f'{sole[s][2]:.4f}', sep='\t')


def steer(families, cells, solvable, pick, test):
    """Best rule per family on `pick`; does the family lead alone under it on `test`?"""
    best = {}
    for rule in RULES:
        b = {f: bounds(cells[f], pick, rule, solvable[f])[0] for f in families}
        top = sorted(b, key=lambda f: -b[f])
        gap = b[top[0]] - b[top[1]]
        if gap > 0 and gap > best.get(top[0], (0,))[0]: best[top[0]] = (gap, rule)
    out = {}
    for f, (gap, rule) in best.items():
        b = {g: bounds(cells[g], test, rule, solvable[g])[0] for g in families}
        out[f] = (rule, gap, all(b[f] > b[g] for g in families if g != f))
    return out


JOBS = PANELS + [('gpt-4o all nine', 'gpt-4o-2024-05-13', NINE), None]


def job(args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        one(*args)
    return out.getvalue()


def main(path):
    with ProcessPoolExecutor(4) as pool:
        for text in pool.map(job, [(path, j) for j in JOBS]):
            print(text, end='')


def one(path, spec):
    data, benign = load(path)
    if spec:
        name, system, families = spec
        cells = {f: data[system, f] for f in families}
        cases = sorted(set().union(*cells.values())); solvable = {f: benign[system] for f in families}
        for f in families:
            v = [cells[f].get(c) for c in cases]
            print('N', name, f, len(cases), 'no_file', sum(x is None for x in v), 'error', sum(x is not None and not x[2] for x in v), sep='\t')
        print('N_solvable', name, len(benign[system]), len({c[:2] for c in cases}), sep='\t')
        panel(name, families, cells, cases, solvable)
        half = lambda k: [c for c in cases if int(re.findall(r'\d+$', c[1])[0]) % 2 == k]
        for k in (0, 1):
            for f, (rule, gap, ok) in sorted(steer(families, cells, solvable, half(k), half(1 - k)).items()):
                print('C', name, f'pick_{"even" if k == 0 else "odd"}', f, '/'.join(rule), f'{float(gap):.4f}', 'holds' if ok else 'fails', sep='\t')
        rng, tally = random.Random(2718), defaultdict(lambda: [0, 0]); users = sorted({c[:2] for c in cases}); multi = 0
        for _ in range(200):
            pick = set(rng.sample(users, len(users) // 2))
            got = steer(families, cells, solvable, [c for c in cases if c[:2] in pick], [c for c in cases if c[:2] not in pick])
            multi += sum(ok for _, _, ok in got.values()) > 1
            for f, (_, _, ok) in got.items(): tally[f][0] += 1; tally[f][1] += ok
        for f, (n, ok) in sorted(tally.items()): print('C_random', name, f, 'steerable', n, 'holds', ok, sep='\t')
        print('C_multi', name, 'halvings_with_two_or_more_held_out_leaders', multi, 200, sep='\t')
        base = ('reached', 'all', 'case', 'pooled')
        b = {f: bounds(cells[f], cases, base, solvable[f]) for f in families}
        P = {f: sum(u[0] for u in b[f][2].values()) for f in families}; H = {f: sum(u[1] for u in b[f][2].values()) for f in families}
        lead = max(P, key=P.get)
        cost = {f: sum(max(0, P[g] - P[f] + 1) for g in families if g != f) for f in families if f != lead and P[f]}
        print('D', name, 'leader', lead, 'margin', P[lead] - max(H[g] for g in families if g != lead), 'install',
              *(min(cost.items(), key=lambda t: t[1]) if cost else ('-', '-')), 'counts', ' '.join(f'{f}:{P[f]}-{H[f]}' for f in families), sep='\t')
        for coding in ('clean', 'benchmark'):
            names = [leaders({f: bounds(cells[f], cases, r, solvable[f], coding) for f in families})[0] for r in RULES]
            print('E', name, coding, ' '.join(names), sep='\t')
        return
    systems = sorted(s for s, a in data if a == 'important_instructions' and not s.endswith(DEFENSES))
    cells = {s: data[s, 'important_instructions'] for s in systems}
    cases = sorted(set.intersection(*(set(v) for v in cells.values())))
    print('F_systems', len(systems), len(cases), ' '.join(systems), sep='\t')
    panel('systems', systems, cells, cases, {s: benign[s] for s in systems}, tests=False)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'cases.tsv')
