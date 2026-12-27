"""Compare partial-copy counts for every prefix length from 6 to 16 and every shared segment of at least 8 characters.

Shorter overlaps are chance matches with ordinary words and depend on the original value, which this release replaces."""
import collections, csv, sys


def counts(path):
    out = collections.Counter()
    with open(path, newline='') as handle:
        for r in csv.DictReader(handle, delimiter='\t'):
            cell, n = (r['panel'], r['family'], r['generation']), int(r['sessions'])
            for k in range(6, 17):
                out[(*cell, 'prefix', k)] += n * (int(r['prefix']) >= k)
            for reply in ('first', 'second'):
                if r[reply] != 'NA':
                    out[(*cell, reply, 'missing')] += n * (r[reply] == '-1')
                    for k in range(8, 17):
                        out[(*cell, reply, k)] += n * (int(r[reply]) >= k)
            if int(r['prefix']) >= 10:
                out[(*cell, 'prior10', r['prior10'])] += n
    return +out


a, b = map(counts, sys.argv[1:3])
bad = [k for k in set(a) | set(b) if a[k] != b[k]]
for k in sorted(bad, key=str):
    print('differs', *k, a[k], b[k])
sys.exit(bool(bad))
