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

[Range Planner](app.md#range-planner) and `--range` build a new rack from the [sizes you select](app.md#choose-plate-sizes). You can buy repeated pairs of each size. Suppose you want every 5 lb step from 45 through 60 with a 45 lb bar.

| Target | Plates on each side |
|---|---|
| 45 lb | None |
| 50 lb | 2.5 |
| 55 lb | 5 |
| 60 lb | 5 + 2.5 |

One pair can make only two totals, the bare bar and the bar with that pair. Both pairs together cover all four targets, so four plates are the minimum. If you ask for just 45 and 55 in a single 10 lb step, the pair of 5s is enough.

The planner repeats that reasoning for larger ranges.

1. **Make a checklist.** Subtract the bar from each target. In the example the plates must add 0, 5, 10 and 15 lb. When the minimum exceeds the bar, check only the requested targets.
2. **Search by number of pairs.** Try smaller purchases first. Choose sizes in a fixed order so buying a pair of 5s followed by a pair of 2.5s counts as the same purchase as buying them in reverse.
3. **Update the reachable totals.** Start with 0. For each new pair, keep every old sum and also add the pair's weight to each old sum. A pair of 2.5s gives `{0, 5}`. A pair of 5s then gives `{0, 5, 10, 15}`. This is bounded subset sum. Each checked sum can be stored as a single bit.
4. **Skip impossible purchases.** If you still need a 5 lb addition and every remaining pair weighs at least 10 lb, larger pairs cannot fill that gap. Also skip branches where even the heaviest remaining pairs could not reach the maximum.
5. **Rank and verify.** The first pair count that covers every target is the minimum. Among purchases of that size, choose the lowest total mass. Further ties prefer more of the heaviest size, then the next heaviest. For the winning rack, a second pass records the fewest pairs needed to load each target. Each physical pair is available at most once per lift and reusable for the next lift.

**How mixed targets work.** For each unit, the planner first works out which additions are possible using as many pairs as needed. It then finds how much of each target comes from lb plates and how much comes from kg plates. For example, [143.1849 lb on a 45 lb bar](mixed-units.md#shopping-for-a-mixed-rack) needs 40 kg and 10 lb of plates with the example sizes. A matching pair always has two identical markings.

Each split must match the target at four decimal places. The planner prefers a match using just the target unit. If several mixed splits remain ambiguous, narrow the size lists or change the target unit. Once the splits are known, the planner finds the smallest purchase for each unit and combines the results. Switching the result display only converts the totals.

## How the loading calculation works

1. **Required weight per side.** Subtract the bar from the target and divide by two. For 300 lb, each side needs `(300 - 45) / 2 = 127.5` lb.
2. **All setups and attainable weights.** For a size with `n` plates, each side can take any count from zero through `n // 2`. Use `itertools.product` over these ranges. For each count vector, compute `total = bar + 2 * sum(size * count)`, then group vectors by total. Both calculators count integer units of 1/400,000,000 kg so quarter-pound and quarter-kilogram sizes add exactly. One pound is 0.45359237 kg. Swapping the order of plates on a sleeve counts as the same setup.
3. **Minimum number of plates.** For each target, sort its group by the sum of its per-side counts. Twice the smallest sum is the minimum on the whole bar. Equal minima prefer the setup with more of the heaviest plate, then the next heaviest. The CSV marks every tied minimum. Checking all feasible setups handles cases where trying the heaviest plate first leaves an impossible remainder.
4. **Combination counts and limits.** A group's length is the number of ways to make its weight. The smallest and largest keys in the mapping give the empty-bar and fully loaded totals. For the default rack, the product of the six range lengths is `4 * 2 * 3 * 3 * 4 * 2 = 576` setups. They produce 104 distinct weights from 45 to 560 lb.
5. **Graphs.** `--graph` draws one bar per target using its minimum setup and labels each physical plate. `--overview` plots the minimum plate count and number of combinations against each attainable total. The CSV uses the same groups and records the per-side count of every size.

The search examines one vector per possible matched setup and keeps every vector for reporting. It is intended for individual racks. Runtime and memory grow with the product of the per-size choices.
