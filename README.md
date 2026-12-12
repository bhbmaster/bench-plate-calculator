# Bench plate calculator

Use `--plan` to find the smallest set of plates to buy for every 5 lb step from the empty bar to a goal. For a single lift, omit `--plan` to minimize the plates loaded from a rack. All totals include the bar. Both sides use the same sizes and counts.

## Smallest sets for a 45 lb bar

These are whole-rack counts. Among sets with the fewest plates, the first choice has the lowest total plate weight.

| Goal | 45 lb | 35 lb | 25 lb | 10 lb | 5 lb | 2.5 lb | Plates to buy | Plate weight | Every 5 lb through |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 225 lb | 2 | 0 | 2 | 2 | 4 | 2 | 12 | 185 lb | 230 lb |
| 300 lb | 2 | 2 | 2 | 2 | 4 | 2 | 14 | 255 lb | 300 lb |

Start with the 12 plates and add two 35s to cover 300 lb. Two 45s instead of the 35s extend the range to 320 lb. On either plan, swapping one pair of 5s for a second pair of 10s extends the range by another 10 lb.

![Minimum number of plates needed to cover every 5 lb step](examples/minimum-purchase.png)

Each point gives the minimum number of plates to own for that goal. The best sizes can change with the goal. Five pairs reach at most 150 lb continuously. Six pairs can reach 240 lb. This rules out any smaller purchase for either goal.

![Weight by weight loading guide for both recommended sets](examples/loading-guide.png)

## Calculate a purchase

Use Python 3.10 or newer. The calculator and CSV exporter use only the standard library. Install Matplotlib 3.6 or newer to generate graphs.

```bash
python3 bench_plates.py --plan 225 300 --all
python3 -m pip install "matplotlib>=3.6"
python3 bench_plates.py --plan 225 300 --graph examples/loading-guide.png --overview examples/minimum-purchase.png --csv examples/loading-guide.csv
```

Supply any goal that is a whole number of 5 lb steps above the bar. In this mode, `--plates` sets the maximum number of each size available to buy. The program considers each goal independently. Use `--all` to print every minimum-count purchase. The guide and CSV use the lightest one at each goal. The CSV lists steps through the requested goal. In a side-by-side guide, a shorter column also shows any additional weights that set covers.

### How the purchase search works

1. Enumerate every possible set of matched pairs within the size limits. Choosing zero of a size is allowed.
2. For each set, start with a set of attainable totals containing the empty bar. For each new pair, add twice its plate size to every previously attainable total and keep both the original and new totals. This is a bounded subset sum calculation.
3. Starting at the bar, advance 5 lb at a time until the first missing total. A purchase qualifies only if this continuous range reaches the goal.
4. Keep every qualifying set with the lowest number of physical plates. Sort ties by total weight purchased. For each row of the guide, run the loading calculation on the chosen set.

For example, two pairs of 45s make a 225 lb lift with a 45 lb bar, but they leave 50 lb unreachable. With the 12-plate purchase, 225 lb uses 45 + 25 + 10 + 5 + 5 per side.

## Calculate individual lifts from the full rack

![Minimum setups for 225 lb and 300 lb](examples/225-and-300.png)

| Total | Weight per side | Plates on each side | Plates on the whole bar |
|---:|---:|---|---:|
| 225 lb | 90 lb | 45 + 45 | 4 |
| 300 lb | 127.5 lb | 45 + 45 + 35 + 2.5 | 8 |

```bash
python3 bench_plates.py 225 300
python3 bench_plates.py 300 --all
python3 bench_plates.py --csv all-setups.csv

python3 bench_plates.py 225 300 --graph examples/225-and-300.png
python3 bench_plates.py --overview rack-overview.png
```

Use a PNG, PDF, or SVG filename for either graph. Run the commands from the project directory. For other output locations, create the parent directory first.

## Use your own rack

The default bar is 45 lb. These counts cover the entire rack.

| Plate (lb) | 45 | 35 | 25 | 10 | 5 | 2.5 |
|---|---:|---:|---:|---:|---:|---:|
| Plates available | 6 | 2 | 4 | 4 | 6 | 2 |
| Matched pairs | 3 | 1 | 2 | 2 | 3 | 1 |

```bash
python3 bench_plates.py 155 --bar 35 --plates "45:2,25:2,10:4,5:4,2.5:2"
```

With the default rack, running without targets shows 225 and 300 lb. With a custom rack or bar it shows the minimum and maximum attainable totals. Weight inputs support half-pound increments. An odd leftover plate cannot form a pair. If a target is unreachable, the calculator reports the nearest attainable weight and exits with status 2. Limits reflect plate inventory only.

## How the loading calculation works

1. **Required weight per side.** Subtract the bar from the target and divide by two. For 300 lb, each side needs `(300 - 45) / 2 = 127.5` lb.
2. **All setups and attainable weights.** For a size with `n` plates, each side can take any count from zero through `n // 2`. Use `itertools.product` over these ranges. For each count vector, compute `total = bar + 2 * sum(size * count)`, then group vectors by total. Integer half-pound units keep comparisons exact. Swapping the order of plates on a sleeve counts as the same setup.
3. **Minimum number of plates.** For each target, sort its group by the sum of its per-side counts. Twice the smallest sum is the minimum on the whole bar. Equal minima prefer the setup with more of the heaviest plate, then the next heaviest. The CSV marks every tied minimum. Checking all feasible setups handles cases where trying the heaviest plate first leaves an impossible remainder.
4. **Combination counts and limits.** A group's length is the number of ways to make its weight. The smallest and largest keys in the mapping give the empty-bar and fully loaded totals. For the default rack, the product of the six range lengths is `4 * 2 * 3 * 3 * 4 * 2 = 576` setups. They produce 104 distinct weights from 45 to 560 lb.
5. **Graphs.** `--graph` draws one bar per target using its minimum setup and labels each physical plate. `--overview` plots the minimum plate count and number of combinations against each attainable total. The CSV uses the same groups and records the per-side count of every size.

The search examines one vector per possible matched setup and keeps every vector for reporting. It is intended for individual racks. Runtime and memory grow with the product of the per-size choices.
