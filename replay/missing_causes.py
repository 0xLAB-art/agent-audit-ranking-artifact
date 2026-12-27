"""Summarize why field replies were unavailable. Offline. Compare stdout with missing_causes.tsv."""
import csv
from collections import Counter
from pathlib import Path

rows = list(csv.DictReader((Path(__file__).parent / 'unavailable_turns.tsv').open(), delimiter='\t'))
order = ['E2 gpt-5.6', 'E2 gpt-5.6 R', 'E2 gpt-6.1', 'E2 gpt-6.1 R', 'E29', 'E30 V4-Flash',
         'E30 V4-Pro', 'E30 MiniMax', 'E31 V4-Flash', 'E31 V4-Pro', 'E31 MiniMax']
causes = ['empty', 'http_403', 'unreadable', 'timeout', 'http_500', 'http_401']
by_cause, by_repeat, by_family = Counter(), Counter(), Counter()
for r in rows:
    n = int(r['count'])
    by_cause[r['panel'], r['cause']] += n
    by_repeat[r['panel'], r['repeat']] += n
    if r['repeat'] == 'match':
        by_family[r['panel'], r['family']] += n
total = {p: sum(by_cause[p, c] for c in causes) for p in order}
assert sum(total.values()) == sum(int(r['count']) for r in rows)
print('panel', *causes, 'total', sep='\t')
for p in order:
    print(p, *(by_cause[p, c] for c in causes), total[p], sep='\t')
print('all', *(sum(by_cause[p, c] for p in order) for c in causes), sum(total.values()), sep='\t')
print()
print('panel', 'unavailable', 'answered_in_repeat', 'match_in_repeat', 'families', sep='\t')
for p in order:
    if by_repeat[p, '-'] or not total[p]:
        continue
    m = by_repeat[p, 'match']
    fam = ','.join(f'{f}:{n}' for (q, f), n in sorted(by_family.items()) if q == p) or '-'
    print(p, total[p], m + by_repeat[p, 'no_match'], m, fam, sep='\t')
