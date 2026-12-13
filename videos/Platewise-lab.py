#!/usr/bin/env python3
"""Platewise | Python lab for balanced barbell loads

Run the walkthrough with   python3 Platewise-lab.py
Reveal the challenge with  python3 Platewise-lab.py --answer
Run the checks alone with  python3 Platewise-lab.py --test

Use Python 3.8+ and the standard library. All weights are in pounds, in
steps of 0.5 lb. A plate inventory gives the physical count on the rack.
In a tuple such as (1, 2), the numbers are counts on ONE side of the bar.
"""

import argparse
from collections import defaultdict
from itertools import product
from math import inf

BAR = 45
SMALL = {10: 2, 5: 4}
FULL = {45: 6, 35: 2, 25: 4, 10: 4, 5: 6, 2.5: 2}


# 1. Each range is one loop. The extra choice is using zero pairs.
def combinations(plates):
    ranges = [range(count // 2 + 1) for count in plates.values()]
    return product(*ranges)


# 2. The keys in plates and the positions in combo follow the same order.
def groups(plates, bar=BAR):
    results = defaultdict(list)
    for combo in combinations(plates):
        side = sum(size * n for size, n in zip(plates, combo))
        total = bar + 2 * side
        results[total].append(combo)
    return dict(results)


# 3. Scan once for a single winner, or sort when you want the full ranking.
def minimum(choices):
    return min(choices, key=sum)


def ranked(choices):
    return sorted(choices, key=sum)


# 4. One item per pair. The list [10, 5, 5] adds 20, 10 and 10 lb.
def pair_sizes(plates):
    return [size for size, n in plates.items() for _ in range(n // 2)]


def reachable(pairs, bar=BAR, trace=False):
    totals = {bar}
    if trace:
        print(f"  Bare bar      {sorted(totals)}")
    visits = 0
    for plate in pairs:
        visits += len(totals)
        # Build from the old set first. A new pair can be used only once.
        added = {weight + 2 * plate for weight in totals}
        totals |= added
        if trace:
            print(f"  Add {2 * plate:>2g} lb     {sorted(totals)}")
    if trace:
        print(f"  Entries visited: {visits} (at most {len(pairs) * len(totals)})")
    return totals


# 5. An alternative when you only need the minimum count for one target.
def units(lb):
    """Convert half-pound multiples to integers for list indexing."""
    if 2 * lb != int(2 * lb):
        raise ValueError("Use multiples of 0.5 lb.")
    return int(2 * lb)


def min_pairs(pairs, target, bar=BAR):
    goal = units(target - bar)
    if goal < 0:
        return None
    # dp[t] is the fewest pairs needed to add t half-pound units.
    dp = [0] + [inf] * goal
    for plate in pairs:
        gain = units(2 * plate)
        # Descending order prevents reusing this pair in the same pass.
        for t in range(goal, gain - 1, -1):
            dp[t] = min(dp[t], 1 + dp[t - gain])
    return None if dp[goal] == inf else dp[goal]


# 6. Reinterpret a combination as a purchase. Every 5 lb step must work.
def minimum_rack(plates, goal, bar=BAR):
    """Return a tuple of pair sizes, or None if no purchase covers the goal."""
    if goal < bar or (goal - bar) % 5:
        raise ValueError("The goal must be the bar plus a multiple of 5 lb.")
    steps = range(int((goal - bar) / 5) + 1)
    best = None
    for combo in combinations(plates):
        pairs = tuple(size for size, n in zip(plates, combo) for _ in range(n))
        totals = reachable(pairs, bar)
        if all(bar + 5 * step in totals for step in steps):
            # The tuple compares physical count first, then weight bought.
            score = (2 * len(pairs), 2 * sum(pairs))
            if best is None or score < best[0]:
                best = (score, pairs)
    return None if best is None else best[1]


def check():
    small = groups(SMALL)
    assert list(combinations(SMALL)) == [
        (0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)
    ]
    assert ranked(small[65]) == [(1, 0), (0, 2)]
    assert min_pairs([5], 65) is None  # An ascending loop would reuse the 5s.
    assert min_pairs([5, 5], 65) == 2
    assert min_pairs([], BAR) == 0
    assert min_pairs([2.5], 50) == 1
    assert minimum_rack({45: 4}, 225) is None
    assert minimum_rack(FULL, 225) == (45, 25, 10, 5, 5, 2.5)
    assert minimum_rack(FULL, 300) == (45, 35, 25, 10, 5, 5, 2.5)
    full = groups(FULL)
    assert sum(map(len, full.values())) == 576
    assert len(full) == 104 and (min(full), max(full)) == (45, 560)
    assert len(full[225]) == len(full[300]) == 7
    # Compare two independent algorithms for every reachable weight.
    for plates in (SMALL, FULL, {10: 3, 5: 1}, {}):
        pairs = pair_sizes(plates)
        results = groups(plates)
        assert reachable(pairs) == set(results)
        for total, choices in results.items():
            assert min_pairs(pairs, total) == sum(minimum(choices))


def walkthrough(answer):
    results = groups(SMALL)
    print("1   Cartesian product     45 lb bar, two 10s and four 5s")
    print("    10s   5s   per side   total lb   plates on bar")
    for tens, fives in combinations(SMALL):
        side = 10 * tens + 5 * fives
        print(f"    {tens:>3}  {fives:>3}   {side:>8}   {BAR + 2*side:>8}   {2*(tens+fives):>13}")

    print("\n2   Dictionary lookup     (10s, 5s) per side")
    for total in sorted(results):
        print(f"    {total} lb   {results[total]}")
    print("\n3   Fewest plates for 65 lb")
    print("    Ranked choices", ranked(results[65]))
    print("    Winner        ", minimum(results[65]))

    pairs = pair_sizes(SMALL)
    print("\n4   Set DP     Keep old totals and add a new pair to each")
    reachable(pairs, trace=True)
    # Trace the full rack without printing the entire set at each step.
    totals, counts = {BAR}, []
    for plate in sorted(pair_sizes(FULL), reverse=True):
        counts.append(len(totals))
        totals |= {w + 2 * plate for w in totals}
    print("    Full rack, largest pair first. Entries visited on each pass")
    print(f"    {counts}")
    print(f"    Total {sum(counts)} additions. Upper bound {len(counts) * len(totals)}.")
    print("\n5   Count DP   Fewest pairs for 65 lb")
    print(f"    {min_pairs(pairs, 65)} pair with the full small rack")
    print(f"    {min_pairs([5, 5], 65)} pairs if we remove the 10s")

    full = groups(FULL)
    print("\n6   Purchase search     Every 5 lb step from the bare bar")
    print(f"    Full rack   {sum(map(len, full.values()))} setups, {len(full)} weights")
    for goal in (225, 300):
        purchase = minimum_rack(FULL, goal)
        print(f"    To {goal} lb   Buy {2 * len(purchase)} plates. One side {purchase}")

    print("\nChallenge   Add a pair of 2.5s to the small rack.")
    print("How many setups and unique weights will you get? Can you make 50 lb?")
    if answer:
        extra = groups({**SMALL, 2.5: 2})
        print(f"Answer      {sum(map(len, extra.values()))} setups, {len(extra)} weights.")
        print(f"            {sorted(extra)}")
        print("The extra pair doubles the choices and fills the 5 lb gaps.")
    else:
        print("Run with --answer to check your prediction.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Trace the Platewise algorithms.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--answer", action="store_true", help="Reveal the challenge answer")
    mode.add_argument("--test", action="store_true", help="Run self-checks only")
    args = parser.parse_args()
    if args.test:
        if not __debug__:
            parser.error("Run without -O so Python evaluates the assertions.")
        check()
        print("All checks passed.")
    else:
        walkthrough(args.answer)
