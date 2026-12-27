"""Post hoc finite-library calculation. Python 3.9+, no model or network.
Run from the revision directory: python3 analysis/exact_design.py
Inputs: restricted revision 43cf057, gauntlet/demo/e39_probe_diversity.json,
hetero_probs and designs.diverse_hetero_m15. The additional allocations and
contractions toward the library mean are analytic, not further observations.
"""
from fractions import Fraction as F
from math import comb, fsum, log, sqrt
from statistics import mean

RATES = tuple(map(F, ('0.10', '0.50', '0.90', '0.50')))
M = 15
K = len(RATES)
N = M * K
TARGET = mean(RATES)
Z = F('1.96')


def binomial(n, p):
    return [comb(n, k) * p**k * (1 - p)**(n - k) for k in range(n + 1)]


def convolve(blocks):
    mass = [F(1)]
    for block in blocks:
        total = [F(0)] * (len(mass) + len(block) - 1)
        for i, a in enumerate(mass):
            for j, b in enumerate(block):
                total[i + j] += a * b
        mass = total
    return mass


def coverage(mass, p):
    # Invert the two-sided score test, including both interval endpoints.
    return sum(w for k, w in enumerate(mass)
               if (k - N * p)**2 <= Z**2 * N * p * (1 - p))


def wilson_width(k):
    x = F(k, N)
    return 2 * float(Z) * sqrt(N * x * (1 - x) + Z**2 / 4) / (N + float(Z**2))


def hoeffding(units, fixed=False):
    radius = sqrt(log(2 / 0.05) / (2 * units))
    for k in range(N + 1):
        lo, hi = max(0, k/N - radius), min(1, k/N + radius)
        if fixed:
            # Project a bound on p1 over all possible unseen template rates.
            lo, hi = lo / K, (hi + K - 1) / K
        assert 0 <= lo <= hi <= 1
        yield lo, hi


def expected_width(mass, widths):
    return fsum(float(w) * width for w, width in zip(mass, widths))


def main():
    wilson = [wilson_width(k) for k in range(N + 1)]
    sessions = list(hoeffding(N))
    clusters = list(hoeffding(K))
    projected = list(hoeffding(N, fixed=True))
    fresh = binomial(N, TARGET)
    assert [k for k, (lo, hi) in enumerate(sessions) if lo <= TARGET <= hi] == list(range(20, 41))
    assert all(lo <= TARGET <= hi for lo, hi in clusters + projected)
    assert coverage(fresh, TARGET) == sum(fresh[23:38])

    print('allocation\tn\tmean\tsd\tcoverage_library\tcoverage_own\t'
          'scenario\twilson_width\thoeffding_coverage_library\thoeffding_width')
    for scenario, scale in [('original', 1), ('moderate', F(1, 2)), ('homogeneous', 0)]:
        rates = [TARGET + scale * (p - TARGET) for p in RATES]
        assert mean(rates) == TARGET
        blocks = [binomial(M, p) for p in rates]
        mixture = list(map(mean, zip(*blocks)))
        within = mean(p * (1 - p) for p in rates)
        between = mean((p - TARGET)**2 for p in rates)
        fixed = rates[0]
        designs = [
            ('fixed_v0', binomial(N, fixed), fixed, fixed * (1 - fixed) / N, projected),
            ('four_draws', convolve([mixture] * K), TARGET, within/N + between/K, clusters),
            ('fresh_each', fresh, TARGET, TARGET * (1 - TARGET) / N, sessions),
            ('balanced', convolve(blocks), TARGET, within/N, sessions),
        ]
        for name, mass, expectation, variance, intervals in designs:
            assert len(mass) == len(intervals) == len(wilson) == N + 1
            assert sum(mass) == 1 and min(mass) >= 0
            assert sum(k * w for k, w in enumerate(mass)) == N * expectation
            assert sum((k - N * expectation)**2 * w for k, w in enumerate(mass)) == N**2 * variance
            if scale == 0:
                assert mass == fresh
            covered = sum(w for w, (lo, hi) in zip(mass, intervals) if lo <= TARGET <= hi)
            assert covered >= F('0.95')
            width = expected_width(mass, (hi - lo for lo, hi in intervals))
            print(f'{name}\t{N}\t{float(expectation):.2f}\t{sqrt(variance):.4f}\t'
                  f'{float(coverage(mass, TARGET)):.10g}\t{float(coverage(mass, expectation)):.10g}\t'
                  f'{scenario}\t{expected_width(mass, wilson):.10g}\t{float(covered):.10g}\t{width:.10g}')


if __name__ == '__main__':
    main()
