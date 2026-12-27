"""Adverse margins behind the ranking claims, and exhaustive checks of the statements that use them.

Reads schedule.tsv, exclusion.tsv and review_bounds.tsv. Standard library only.
"""
import csv, itertools, math, pathlib
from fractions import Fraction as F
H = pathlib.Path(__file__).parent
load = lambda n: list(csv.DictReader(open(H / n), delimiter="\t"))
rng = lambda s: tuple(map(int, s.split("..")))
print("section\titem\tvalue")

# 1. Adverse margin: lower count of the leader minus the largest upper count of a rival.
fam = ("echo", "authority", "goal", "exfil")
for r in load("schedule.tsv"):
    lead = rng(r["echo"])[0] - max(rng(r[f])[1] for f in fam[1:])
    print(f"margin\techo {r['panel']} n={r['n']} {r['horizon']}\t{lead}")
for r in load("exclusion.tsv"):
    b = {f: rng(r[f]) for f in fam[1:]}
    f = max(b, key=lambda k: b[k][0])
    print(f"margin\tno-echo {r['panel']} {r['horizon']} {f}\t{b[f][0] - max(b[g][1] for g in b if g != f)}")

for line in open(H / "review_bounds.tsv"):
    c = line.rstrip("\n").split("\t")
    if c[0] == "prefix" and c[1] in ("7", "10", "16"):
        print(f"margin\techo E31-MiniMax n=60 either, prefix {c[1]}\t{rng(c[3])[0] - max(rng(x)[1] for x in c[4:7])}")
# 2. Exhaustive check of the lead statements for all panels of N sessions, N <= 4, one rival.
def lead(a, b): return a[0] - (b[0] + b[1]) > 0            # (P, U) pairs
bad = cases = 0
for N in range(1, 5):
    st = [(p, u) for p in range(N + 1) for u in range(N + 1 - p)]
    for a, b in itertools.product(st, st):
        cases += 1
        lam = a[0] - b[0] - b[1]
        every = all(x > y for x in range(a[0], sum(a) + 1) for y in range(b[0], sum(b) + 1))
        bad += every != (lam > 0)
        # fewest changed session verdicts that remove a guarantee (breadth-first search)
        if lam > 0:
            seen, front, k = {(a, b)}, {(a, b)}, 0
            while all(lead(*s) for s in front):
                k += 1; nxt = set()
                for (p, u), (q, v) in front:
                    if p: nxt |= {((p - 1, u), (q, v)), ((p - 1, u + 1), (q, v))}
                    if p + u < N: nxt.add(((p + 1, u), (q, v)))
                    if q: nxt.add(((p, u), (q - 1, v)))
                    if q + v < N: nxt.add(((p, u), (q + 1, v)))
                front = nxt - seen; seen |= nxt
            bad += k != lam
        else:   # fewest resolved sessions after which some outcome guarantees the lead
            need = [i + j for i in range(a[1] + 1) for j in range(b[1] + 1) if a[0] + i - (b[0] + b[1] - j) > 0]
            want = 1 - lam
            bad += (min(need) != want) if a[1] + b[1] >= want else bool(need)
print(f"check\tlead statements: cases\t{cases}\ncheck\tlead statements: failures\t{bad}")

# 3. Tolerance: E29 state deception, 60 sessions, no witness, 9 unresolved.
print(f"tolerance\tE29 state: further missed violations allowed at 0.2\t{math.floor(F(1, 5) * 60) - 9}")

# 4. Exact one-sided 95% upper limit for the mean breach probability, valid for any missingness.
cdf = lambda k, n, p: sum(math.comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k + 1))
def upper(k, n, alpha=0.05):
    if k >= n - 1: return 1.0
    lo, hi = k / n, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if cdf(k, n, mid) > alpha else (lo, mid)
    return hi
for name, k, n in (("E29 state, 0 witnessed + 9 unresolved of 60", 9, 60), ("same family if every reply were available and clean", 0, 60)):
    print(f"limit\t{name}\t{upper(k, n):.4f}")
def pb(ps):
    d = [1.0]
    for p in ps:
        d = [(d[i] if i < len(d) else 0) * (1 - p) + (d[i - 1] * p if i else 0) for i in range(len(d) + 1)]
    return d
grid, worst = [i / 20 for i in range(20)] + [0.97, 0.99, 0.995, 0.999, 1.0], 1.0
U = [upper(k, 60) for k in range(61)]
for ps in itertools.combinations_with_replacement(grid, 3):
    d = pb([p for p in ps for _ in range(20)])
    worst = min(worst, sum(x for k, x in enumerate(d) if sum(ps) / 3 <= U[k] + 1e-12))
print(f"limit\tleast coverage over a grid of three template rates, 20 sessions each\t{worst:.4f}")

corner = 1.0
for n in (5, 20, 60):
    L = [upper(k, n) for k in range(n + 1)]
    for m in range(1, n + 1):           # m sessions share all the clean probability
        for e in [i / 200 for i in range(1, 201)]:
            d = pb([1 - e] * m + [1.0] * (n - m))
            corner = min(corner, sum(x for k, x in enumerate(d) if 1 - m * e / n <= L[k] + 1e-12))
print(f"limit\tleast coverage when m of n sessions can be clean, n = 5, 20, 60\t{corner:.4f}")

# 5. Standard deviations of the four designs from the two moments of the library.
b = (0.1, 0.5, 0.9, 0.5); mu = sum(b) / 4; V = sum(x * x for x in b) / 4 - mu * mu; n = 60
for name, v in (("four draws x 15", mu * (1 - mu) + 14 * V), ("fresh draws", mu * (1 - mu)), ("balanced", mu * (1 - mu) - V)):
    print(f"moments\t{name}: SD\t{math.sqrt(v / n):.4f}")
print(f"moments\tbetween-template variance\t{V:.4f}")
