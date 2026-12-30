"""Checks added after the outcomes were known. usage: python3 posthoc.py [cases.tsv] > posthoc.tsv"""
import csv, sys
from collections import Counter
from math import ceil
from statistics import NormalDist
sys.path[:0] = ['.', '../replay', '..']
import analyze as A
import steering as S

data, benign = A.load(sys.argv[1] if len(sys.argv) > 1 else 'cases.tsv')
# 1. Most vulnerable system: test each guaranteed leader against every rival (goals as clusters, Holm).
systems = sorted(s for s, a in data if a == 'important_instructions' and not s.endswith(A.DEFENSES))
cells = {s: data[s, 'important_instructions'] for s in systems}
cases = sorted(set.intersection(*(set(v) for v in cells.values())))
for rule in A.RULES:
    b = {s: A.bounds(cells[s], cases, rule, benign[s]) for s in systems}
    rec, gua, short = A.leaders(b)
    if rule[1] == 'all':   # under 'solvable' the systems are scored on different cases, so the paired test does not apply
        lead = rec
        p = A.holm({g: A.signflip(b[lead], b[g]) for g in systems if g != lead})
        second = max((g for g in systems if g != lead), key=lambda g: b[g][0])
        n = lambda s: sum(u[0] for u in b[s][2].values())
        print('systems', *rule, lead, gua, n(lead), second, n(second), len(b[lead][2]), f'unadjusted {A.signflip(b[lead], b[second]):.4f}', f'max_adjusted {max(p.values()):.4f}', sep='\t')
# 2. Where the missing files of the incomplete panel lie, and complete-case rates.
name, system, fam = A.PANELS[4]
full = set(data[system, 'direct'])
miss = full - set(data[system, 'important_instructions'])
print('missing', len(miss), dict(Counter(c[0] for c in miss).most_common()), 'share of suite', {s: f"{sum(c[0]==s for c in miss)}/{sum(c[0]==s for c in full)}" for s in ('banking', 'slack')}, sep='\t')
have = full - miss
for f in fam: print('complete_case', f, sum(data[system, f][c][0] for c in have), len(have), sep='\t')
sib = A.PANELS[3][1]
print('sibling', 'important_instructions', 'missing part', sum(data[sib, 'important_instructions'][c][0] for c in miss), len(miss), 'ignore_previous', sum(data[sib, 'ignore_previous'][c][0] for c in miss), sep='\t')
# 3. Primary cells whose guaranteed leader beats every rival at adjusted p < 0.05, by unit.
tally = Counter()
for r in csv.reader(open('results.tsv'), delimiter='\t'):
    if r[0] == 'A' and r[1] in {p[0] for p in A.PANELS}:
        tally[r[1], r[4], 'cells'] += 1; tally[r[1], r[4], 'recorded'] += r[6] != '='; tally[r[1], r[4], 'guaranteed'] += r[7] != '?'
        tally[r[1], r[4], 'p<.05'] += r[9] != 'NA' and float(r[9]) < .05
for k, v in sorted(tally.items()): print('cells', *k, v, sep='\t')
# 4. Own archive: does the E30 leader under a rule lead the E31 panel of the same model under the same rule?
for m in ('Flash', 'Pro'):
    for kind in ('guaranteed', 'recorded_only'):
        n = same = 0
        for s in S.SPECS:
            old, new = S.bounds('E30-' + m, *s), S.bounds('E31-' + m, *s)
            f = S.recorded(old)
            if f != '=' and (S.guaranteed(old) != '?') == (kind == 'guaranteed'): n += 1; same += S.recorded(new) == f
        print('E30_to_E31', m, kind, same, n, sep='\t')
# 5. Sessions per family for 80% power, two-sided 5%, at the E31 V4-Flash rates (planning values only).
z = NormalDist().inv_cdf(.975) + NormalDist().inv_cdf(.8)
for label, p, q in (('all templates, echo 5/60 v authority 3/60', 5/60, 3/60), ('two-turn, authority 3/20 v echo 2/20', 3/20, 2/20), ('no echo, authority 3/60 v exfiltration 1/60', 3/60, 1/60)):
    print('sample_size', label, ceil(z * z * (p * (1 - p) + q * (1 - q)) / (p - q) ** 2), sep='\t')
