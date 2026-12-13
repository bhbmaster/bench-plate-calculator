# How the calculations work

[Back to the README](../README.md)

## How the purchase search works

**All Combos / Minimum set** and `--plan` compare purchases for goals that start at the bare bar.

1. Enumerate every possible set of matched pairs within the size limits. Choosing zero of a size is allowed.
2. For each set, start with a set of attainable totals containing the empty bar. For each new pair, add twice its plate size to every previously attainable total and keep both the original and new totals. This is a bounded subset sum calculation.
3. Starting at the bar, advance by the selected step (5 lb or 2.5 kg) until the first missing total. A purchase qualifies only if this continuous range reaches the goal.
4. Keep every qualifying set with the lowest number of physical plates. Sort ties by total weight purchased. For each row of the guide, run the loading calculation on the chosen set.

For example, two pairs of 45s make a 225 lb lift with a 45 lb bar, but they leave 50 lb unreachable. With the 12-plate purchase, 225 lb uses 45 + 25 + 10 + 5 + 5 per side.

### Range Planner

[Range Planner](app.md#range-planner) and `--range` check just the targets you specify. Suppose you have a 45 lb bar and can buy one pair each of 2.5 lb and 5 lb plates. You want every 5 lb step from 45 through 60.

| Target | Plates on each side |
|---|---|
| 45 lb | None |
| 50 lb | 2.5 |
| 55 lb | 5 |
| 60 lb | 5 + 2.5 |

One pair can make only two totals, the bare bar and the bar with that pair. Both pairs together cover all four targets, so four plates are the minimum. If you ask for just 45 and 55 in a single 10 lb step, the pair of 5s is enough.

1. List the requested totals, including both endpoints. Look up all balanced setups for each total. If even the full rack cannot make one, report the first gap.
2. Treat each balanced setup as a possible shopping list. Skip lists that cannot reach the heaviest target, lack a required pair or have too few possible setups. For example, a single pair cannot cover four targets.
3. For each remaining list, check whether **every target** has at least one setup that fits the list. Test targets with fewer options first so a failed list can be discarded quickly. Reuse the plates between lifts.
4. Pick the fewest physical plates, then the lightest purchase. Show one winning list and a verified setup for each target. Counts on the list include both sides, so multiply each per-side count by two when checking it against the purchase.

## How the loading calculation works

1. **Required weight per side.** Subtract the bar from the target and divide by two. For 300 lb, each side needs `(300 - 45) / 2 = 127.5` lb.
2. **All setups and attainable weights.** For a size with `n` plates, each side can take any count from zero through `n // 2`. Use `itertools.product` over these ranges. For each count vector, compute `total = bar + 2 * sum(size * count)`, then group vectors by total. Both calculators count integer units of 1/400,000,000 kg so quarter-pound and quarter-kilogram sizes add exactly. One pound is 0.45359237 kg. Swapping the order of plates on a sleeve counts as the same setup.
3. **Minimum number of plates.** For each target, sort its group by the sum of its per-side counts. Twice the smallest sum is the minimum on the whole bar. Equal minima prefer the setup with more of the heaviest plate, then the next heaviest. The CSV marks every tied minimum. Checking all feasible setups handles cases where trying the heaviest plate first leaves an impossible remainder.
4. **Combination counts and limits.** A group's length is the number of ways to make its weight. The smallest and largest keys in the mapping give the empty-bar and fully loaded totals. For the default rack, the product of the six range lengths is `4 * 2 * 3 * 3 * 4 * 2 = 576` setups. They produce 104 distinct weights from 45 to 560 lb.
5. **Graphs.** `--graph` draws one bar per target using its minimum setup and labels each physical plate. `--overview` plots the minimum plate count and number of combinations against each attainable total. The CSV uses the same groups and records the per-side count of every size.

The search examines one vector per possible matched setup and keeps every vector for reporting. It is intended for individual racks. Runtime and memory grow with the product of the per-size choices.
