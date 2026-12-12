# Bench plate calculator

Use `--plan` to find the smallest set of plates to buy for every 5 lb step from the empty bar to a goal. For a single lift, omit `--plan` to minimize the plates loaded from a rack. All totals include the bar. Both sides use the same sizes and counts.

## Quick start

Run these commands from the project directory with Python 3.10 or newer. Calculations and CSV exports use only the standard library.

```bash
# Export every balanced setup for the default rack.
python3 bench_plates.py --csv combinations.csv

# List every way to load 225 lb.
python3 bench_plates.py 225 --all

# Find the smallest set to buy for each goal.
python3 bench_plates.py --plan 225 300
```

The default bar weighs 45 lb. These counts cover the entire rack.

| Plate (lb) | 45 | 35 | 25 | 10 | 5 | 2.5 |
|---|---:|---:|---:|---:|---:|---:|
| Plates available | 6 | 2 | 4 | 4 | 6 | 2 |
| Matched pairs | 3 | 1 | 2 | 2 | 3 | 1 |

## Find every combination for a rack

The default rack makes **104 weights from 45 to 560 lb** in 5 lb steps, with **576 balanced setups**. The two ways to load 65 lb, for example, are one 10 or two 5s on each side.

### Print the full range in the terminal

Bash and Zsh expand `{45..560..5}` into a list of targets. The following command spells out the default inventory. In `--plates`, each entry is `weight:quantity` for **both sides combined**.

```bash
python3 bench_plates.py {45..560..5} \
    --bar 45 \
    --plates "45:6,35:2,25:4,10:4,5:6,2.5:2" \
    --all
```

To save the same output and preview the first few weights, use the built-in defaults.

```bash
python3 bench_plates.py {45..560..5} --all > setups.txt
head -n 12 setups.txt
```

![Terminal output showing the first weights in the full range, seven setups for 225 lb, and purchase plans for 225 and 300 lb](examples/terminal-output.png)

### Discover every reachable weight automatically

Use `--csv` when the maximum is unknown or the rack has gaps. In loading mode, the CSV includes every combination for every reachable weight. The `--all` flag prints all setups for the requested targets. If any target is unreachable, the program stops before writing the CSV. Omit the targets to discover the full range.

```bash
python3 bench_plates.py --bar 45 \
    --plates "45:6,35:2,25:4,10:4,5:6,2.5:2" \
    --csv combinations.csv
head -n 6 combinations.csv
```

On systems with `column` and `less`, align the CSV fields for easier reading. Use the arrow keys to scroll and press `q` to exit.

```bash
column -s, -t < combinations.csv | less -S
```

For example, four 45 lb plates and a 45 lb bar give you just three totals. This command exports 45, 135 and 225 lb.

```bash
python3 bench_plates.py --plates "45:4" --csv sparse-rack.csv
```

## Calculate individual lifts

### Find the fewest plates for one or more targets

```bash
python3 bench_plates.py 225
python3 bench_plates.py 135 185 225 275 300 315
```

![Minimum setups for 225 lb and 300 lb](examples/225-and-300.png)

| Total | Weight per side | Plates on each side | Plates on the whole bar |
|---:|---:|---|---:|
| 225 lb | 90 lb | 45 + 45 | 4 |
| 300 lb | 127.5 lb | 45 + 45 + 35 + 2.5 | 8 |

### See every way to load a target

```bash
python3 bench_plates.py 225 300 --all
```

Each target has seven setups on the default rack. The calculator lists the setups with the fewest plates first. The plate count covers the whole bar, and the recipe gives the weights to load on **each side**.

### Change the bar and plate inventory

For a 35 lb bar, the following rack makes 155 lb with a 45, a 10 and a 5 per side.

```bash
python3 bench_plates.py 155 --bar 35 --plates "45:2,25:2,10:4,5:4,2.5:2"
```

With the default rack, running without targets shows 225 and 300 lb. With a custom rack or bar it shows the minimum and maximum attainable totals. Weight inputs support half-pound increments. An odd leftover plate cannot form a pair. Limits reflect plate inventory only.

### Check an unreachable target

```bash
python3 bench_plates.py 227
```

This example intentionally exits with status 2 and reports 225 lb as the nearest attainable total.

## Plan a purchase

### Compare goals and alternative purchases

```bash
# Compare the lightest minimum-count set for each goal.
python3 bench_plates.py --plan 225 300 315 405

# Print all four minimum-count sets for a 300 lb goal.
python3 bench_plates.py --plan 300 --all

# Restrict the choices to a rack without 35 lb plates.
python3 bench_plates.py --plan 300 --plates "45:4,25:2,10:4,5:2,2.5:2"
```

Each goal must be a whole number of 5 lb steps above the bar. Here `--plates` sets the maximum number of each size available to buy. The calculator considers goals independently. For the default rack, the four 14-plate options for a 300 lb goal cover every step through 300, 310, 320 or 330 lb.

### Smallest sets for a 45 lb bar

These are whole-rack counts. Among sets with the fewest plates, the first choice has the lowest total plate weight.

| Goal | 45 lb | 35 lb | 25 lb | 10 lb | 5 lb | 2.5 lb | Plates to buy | Plate weight | Every 5 lb through |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 225 lb | 2 | 0 | 2 | 2 | 4 | 2 | 12 | 185 lb | 230 lb |
| 300 lb | 2 | 2 | 2 | 2 | 4 | 2 | 14 | 255 lb | 300 lb |

Start with the 12 plates and add two 35s to cover 300 lb. Two 45s instead of the 35s extend the range to 320 lb. On either plan, swapping one pair of 5s for a second pair of 10s extends the range by another 10 lb.

## Generate graphs and CSV files

Install Matplotlib 3.6 or newer for graphs. Choose a `.png`, `.pdf` or `.svg` filename and create any output directories first.

```bash
python3 -m pip install "matplotlib>=3.6"
```

| Option | Loading mode | Purchase mode (`--plan`) |
|---|---|---|
| `--all` | Every setup for the requested lifts | Every minimum-count purchase for each goal |
| `--graph` | A drawing of the loaded bar for each target | A loading guide for every 5 lb step |
| `--overview` | Minimum plates loaded and number of setups at each weight | Minimum plates to own for continuous coverage up to each weight |
| `--csv` | Every reachable weight and setup | One loading recipe per step for each selected purchase |

### Draw the bar and chart an existing rack

```bash
python3 bench_plates.py 135 185 225 275 315 --graph barbells.png
python3 bench_plates.py --overview rack-overview.png --csv combinations.csv
```

To generate both files for a specific rack, supply the bar weight and inventory in the same command.

```bash
python3 bench_plates.py --bar 45 \
    --plates "45:6,35:2,25:4,10:4,5:6,2.5:2" \
    --csv combinations.csv \
    --overview graph.png
```

### Chart purchase requirements and save a loading guide

```bash
python3 bench_plates.py --plan 405 --overview purchase.png
python3 bench_plates.py --plan 225 300 --graph loading-guide.png
```

![Minimum number of plates needed to cover every 5 lb step](examples/minimum-purchase.png)

The graph above shows the range through 300 lb. Each point gives the minimum number of plates to own for that goal. The best sizes can change with the goal. Five pairs cover every step up to at most 150 lb. Six pairs can reach 240 lb. That makes six pairs the minimum for 225 lb and seven pairs the minimum for 300 lb.

![Weight by weight loading guide for both recommended sets](examples/loading-guide.png)

### Generate several outputs in one run

```bash
python3 bench_plates.py --plan 225 300 405 --all \
    --graph loading.png \
    --overview minimum.png \
    --csv results.csv
```

The terminal lists all minimum-count purchases. The guide and CSV use the lightest one for each goal. The CSV stops at each goal. A shorter column in a side-by-side guide also shows any extra weights that set covers.

### Reproduce the examples in this repository

```bash
python3 bench_plates.py 225 300 --graph examples/225-and-300.png
python3 bench_plates.py --plan 225 300 \
    --graph examples/loading-guide.png \
    --overview examples/minimum-purchase.png \
    --csv examples/loading-guide.csv
```

[Download the example loading guide as CSV](examples/loading-guide.csv)

## How the purchase search works

1. Enumerate every possible set of matched pairs within the size limits. Choosing zero of a size is allowed.
2. For each set, start with a set of attainable totals containing the empty bar. For each new pair, add twice its plate size to every previously attainable total and keep both the original and new totals. This is a bounded subset sum calculation.
3. Starting at the bar, advance 5 lb at a time until the first missing total. A purchase qualifies only if this continuous range reaches the goal.
4. Keep every qualifying set with the lowest number of physical plates. Sort ties by total weight purchased. For each row of the guide, run the loading calculation on the chosen set.

For example, two pairs of 45s make a 225 lb lift with a 45 lb bar, but they leave 50 lb unreachable. With the 12-plate purchase, 225 lb uses 45 + 25 + 10 + 5 + 5 per side.

## How the loading calculation works

1. **Required weight per side.** Subtract the bar from the target and divide by two. For 300 lb, each side needs `(300 - 45) / 2 = 127.5` lb.
2. **All setups and attainable weights.** For a size with `n` plates, each side can take any count from zero through `n // 2`. Use `itertools.product` over these ranges. For each count vector, compute `total = bar + 2 * sum(size * count)`, then group vectors by total. Integer half-pound units keep comparisons exact. Swapping the order of plates on a sleeve counts as the same setup.
3. **Minimum number of plates.** For each target, sort its group by the sum of its per-side counts. Twice the smallest sum is the minimum on the whole bar. Equal minima prefer the setup with more of the heaviest plate, then the next heaviest. The CSV marks every tied minimum. Checking all feasible setups handles cases where trying the heaviest plate first leaves an impossible remainder.
4. **Combination counts and limits.** A group's length is the number of ways to make its weight. The smallest and largest keys in the mapping give the empty-bar and fully loaded totals. For the default rack, the product of the six range lengths is `4 * 2 * 3 * 3 * 4 * 2 = 576` setups. They produce 104 distinct weights from 45 to 560 lb.
5. **Graphs.** `--graph` draws one bar per target using its minimum setup and labels each physical plate. `--overview` plots the minimum plate count and number of combinations against each attainable total. The CSV uses the same groups and records the per-side count of every size.

The search examines one vector per possible matched setup and keeps every vector for reporting. It is intended for individual racks. Runtime and memory grow with the product of the per-size choices.
