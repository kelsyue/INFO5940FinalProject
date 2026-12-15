from itertools import permutations


def max_count(venues, minutes, cap):
    return max(
        k
        for k in range(cap + 1)
        for seq in permutations(venues, k)
        if sum(v.duration for v in seq)
        + sum(15 if a.zone == b.zone else 45 for a, b in zip(seq, seq[1:]))
        <= minutes
    )
