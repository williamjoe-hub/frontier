"""Check the graph in graph.md with exact integer arithmetic (Python 3.11+)."""
from collections import Counter
from itertools import combinations, permutations

VERTICES = "sabcdefgh"


def edge(a, b):
    return "".join(sorted((a, b)))


def cycle(vertices):
    return [edge(a, b) for a, b in zip(vertices, vertices[1:] + vertices[:1])]


EDGES = cycle("abcd") + cycle("efgh") + ["as", "bs", "ds", "es"]
COVER = cycle("sabcd") + cycle("efgh")
BITS = {e: 1 << i for i, e in enumerate(EDGES)}
N = len(VERTICES)


def matchings():
    """Coefficient of x^(n-2k) from k disjoint edges, independent of the determinant."""
    coefficients = [0] * (N + 1)
    for k in range(N // 2 + 1):
        count = sum(len(set("".join(m))) == 2 * k for m in combinations(EDGES, k))
        coefficients[N - 2 * k] = (-1) ** k * count
    return coefficients


def determinant():
    """Collect terms of det(xI-M) by power of x and subset of signs of odd multiplicity."""
    terms = Counter()
    for perm in permutations(range(N)):
        degree = mask = 0
        for i, j in enumerate(perm):
            if i == j:
                degree += 1
            else:
                bit = BITS.get(edge(VERTICES[i], VERTICES[j]))
                if bit is None:
                    break
                mask ^= bit  # The two factors from a transposition cancel.
        else:
            inversions = sum(a > b for a, b in combinations(perm, 2))
            terms[degree, mask] += (-1) ** (inversions + N - degree)
    return terms


def average(terms, assignments):
    coefficients = [0] * (N + 1)
    for (degree, mask), weight in terms.items():
        coefficients[degree] += weight * sum(
            (-1) ** (mask & bits).bit_count() for bits in assignments)
    size = len(assignments)
    assert all(c % size == 0 for c in coefficients)
    return [c // size for c in coefficients]


def main():
    if not __debug__:
        raise RuntimeError("Run without -O to enable the mathematical checks.")
    assert len(BITS) == 12 and len(set(COVER)) == N and set(COVER) <= BITS.keys()
    assert Counter("".join(COVER)) == Counter(VERTICES * 2)
    crossings = [sum("s" in e and any(v in e for v in part) for e in COVER)
                 for part in ("abcd", "efgh")]
    assert crossings == [2, 0]
    print("Cover edges to s:", crossings)

    terms = determinant()
    mu = matchings()
    all_signs = range(1 << len(EDGES))
    assert mu == [0, 20, 0, -56, 0, 44, 0, -12, 0, 1]
    assert average(terms, all_signs) == mu
    print("Matching polynomial, constant term first:", mu)

    # A set bit marks a negative sign. Condition on the product along the cover.
    mask = sum(BITS[e] for e in COVER)
    for sigma in (1, -1):
        law = [b for b in all_signs if (-1) ** (b & mask).bit_count() == sigma]
        assert len(law) == 2048
        for v in VERTICES:
            kept = sum(bit for e, bit in BITS.items() if v not in e)
            counts = Counter(b & kept for b in law)
            assert len(counts) == 1 << kept.bit_count() and len(set(counts.values())) == 1
        delta = [a - b for a, b in zip(average(terms, law), mu, strict=True)]
        assert delta == [4 * sigma] + [0] * N
        print(f"Product {sigma:+d}: all {N} deletions uniform, P - mu = {delta[0]:+d}")


if __name__ == "__main__":
    main()
