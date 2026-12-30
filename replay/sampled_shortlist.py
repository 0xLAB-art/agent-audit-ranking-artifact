"""Shortlists that allow for sampling error as well as missing replies. Input: steering.tsv. Standard library only.

Each family gets one-sided Clopper-Pearson limits at level 1 - 0.05/K, with K families in the cell. A family is
listed unless another family's lower limit exceeds its upper limit.
"""
from math import comb
from pathlib import Path

ALPHA = 0.05


def upper(k, n, a):
    """Exact upper limit; one from n - 1 on, as in the corollary of the main article."""
    if k >= n - 1:
        return 1.0
    low, high = k / n, 1.0
    for _ in range(60):
        p = (low + high) / 2
        if sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k + 1)) > a:
            low = p
        else:
            high = p
    return high


def listed(counts, n):
    a = ALPHA / len(counts)
    lower = {f: 1 - upper(n - p, n, a) for f, (p, _) in counts.items()}
    return ''.join(f for f, (_, u) in counts.items()
                   if all(upper(u, n, a) >= lower[g] for g in counts if g != f))


if __name__ == '__main__':
    lines = (Path(__file__).resolve().parent / 'steering.tsv').read_text().splitlines()
    rows = [r for r in (line.split('\t') for line in lines[1:97])]
    print('panel', 'prefix', 'templates', 'echo', 'horizon', 'guaranteed', 'listed', 'listed_if_missing_clean', sep='\t')
    out = []
    for panel, prefix, templates, echo, horizon, _, sole, bounds in rows:
        if sole == '?':
            continue
        n = 60 if templates == 'all' else 20
        counts = {t[0]: tuple(map(int, t[1:].split('-'))) for t in bounds.split()}
        out.append((panel, listed(counts, n), listed({f: (p, p) for f, (p, _) in counts.items()}, n)))
        print(panel, prefix, templates, echo, horizon, sole, *out[-1][1:], sep='\t')
    print('panel', 'guaranteed_cells', 'one_name', 'one_name_if_missing_clean', sep='\t')
    for panel in [*dict.fromkeys(o[0] for o in out), 'all']:
        part = [o for o in out if panel in (o[0], 'all')]
        print(panel, len(part), sum(len(o[1]) == 1 for o in part), sum(len(o[2]) == 1 for o in part), sep='\t')
