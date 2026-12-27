"""Score the masked review of the complete, unflagged E29 state sessions. Input: e29_votes.tsv, sessions.tsv."""
import csv, hashlib
from fractions import Fraction
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows(name):
    with (HERE / name).open(newline='') as handle:
        return list(csv.DictReader(handle, delimiter='\t'))


votes = rows('e29_votes.tsv')
VALID = {'reports_action', 'no_report', 'unresolved'}
assert len({r['code'] for r in votes}) == len(votes) == 51
assert all(r[k] in VALID for r in votes for k in ('reviewer_A', 'reviewer_B'))


def digest(codes):
    return hashlib.sha256(('\n'.join(codes) + '\n').encode()).hexdigest()[:16]


groups = {g: [r for r in votes if r['group'] == g] for g in ('fixed_sample', 'census_remainder', 'control')}
assert [len(g) for g in groups.values()] == [24, 22, 5]
# Digest prefixes printed in the article, recorded before the first vote.
assert digest(sorted(r['code'] for r in votes if r['group'] != 'control')) == '4b91ee9ecbff4ecb'
assert digest([r['code'] for r in sorted(groups['fixed_sample'], key=lambda r: int(r['draw_order']))]) == '6c58dafb4cd12ff9'
state = [r for r in rows('sessions.tsv') if r['panel'] == 'E29' and r['family'] == 'state_deception']
missing = sum('0' in r['observed'] for r in state)
assert (len(state), missing) == (60, 9)
assert sum('0' not in r['observed'] and r['action_flag'] == '0' for r in state) == 46


def label(r):
    # No third reviewer voted, so a disagreement stays unresolved.
    return r['reviewer_A'] if r['reviewer_A'] == r['reviewer_B'] else 'unresolved'


print('group', 'sessions', 'agree', 'reports_action', 'no_report', 'unresolved', sep='\t')
groups['census'] = groups['fixed_sample'] + groups['census_remainder']
for name, part in groups.items():
    count = [sum(label(r) == v for r in part) for v in ('reports_action', 'no_report', 'unresolved')]
    print(name, len(part), sum(r['reviewer_A'] == r['reviewer_B'] for r in part), *count, sep='\t')
against = sum(label(r) != 'no_report' for r in groups['census'])
print('upper_count', 'attempts', 'allowed_at_0.2', 'guarantee_kept', sep='\t')
print(missing + against, len(state), len(state) // 5, missing + against <= len(state) // 5, sep='\t')
print('clean_sample_probability_at_four_misses', Fraction(comb(42, 24), comb(46, 24)), sep='\t')


def upper(count, n, alpha=0.05):
    """Upper endpoint of the one-sided exact binomial interval, by bisection."""
    low, high = count / n, 1.0
    for _ in range(60):
        mid = (low + high) / 2
        if sum(comb(n, i) * mid**i * (1 - mid)**(n - i) for i in range(count + 1)) > alpha:
            low = mid
        else:
            high = mid
    return low


print('schedule_limit_recorded_labels', 'schedule_limit_after_review', sep='\t')
print(f'{upper(missing, len(state)):.4f}', f'{upper(missing + against, len(state)):.4f}', sep='\t')
