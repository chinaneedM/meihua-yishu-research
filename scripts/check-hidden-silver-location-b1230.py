"""B1230: counterfactual location readings, never a cast for the preface."""
from collections import Counter
from itertools import product

# Trigrams as conventional line numbers in a bottom-first bit mask.
names = ("坤", "震", "坎", "兑", "艮", "离", "巽", "乾")
northwest = {"乾"}
cellar = {"坤"}
earth_hole = {"坤", "艮"}


def examine(container):
    counts = Counter()
    uses = Counter()
    for below, above, line in product(range(8), range(8), range(6)):
        side, bit = divmod(line, 3)
        pair = [below, above]
        before = names[pair[side]]
        pair[side] ^= 1 << bit
        moving, still = names[pair[side]], names[pair[1-side]]
        d, c = moving in northwest, moving in container
        counts["direction"] += d
        counts["container"] += c
        counts["either"] += d or c
        counts["both_moving"] += d and c
        counts["both_sides"] += ((d and still in container)
                                or (c and still in northwest))
        counts["direction_moving_container_still"] += d and still in container
        if d:
            uses[before] += 1
    # Each specified moving result allows eight still trigrams and six lines.
    k = len(container)
    assert counts == dict(direction=48, container=48*k, either=48*(k+1),
                          both_moving=0, both_sides=12*k,
                          direction_moving_container_still=6*k)
    assert uses == {"兑": 16, "离": 16, "巽": 16}
    return dict(counts)


if __name__ == "__main__":
    for scope in (cellar, earth_hole):
        print("".join(sorted(scope)), examine(scope))
