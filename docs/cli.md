# Terminal calculator (CLI)

[Back to the README](../README.md)

## CLI quick start

Run these commands from the project directory with Python 3.10 or newer. Calculations, JSON and CSV use only the standard library. Plain text uses your terminal's colors. Add `--dark` for [dark chart exports](#dark-chart-exports).

```bash
# See all options, units and examples.
python3 bench_plates.py --help

# Export every balanced setup for the default rack.
python3 bench_plates.py --csv combinations.csv

# List every way to load 225 lb.
python3 bench_plates.py 225 --all

# Show the second page of reachable weights, 10 totals per page.
python3 bench_plates.py --max --all --page-size 10 --page 2

# Mix plate units and show every reachable total in kg.
python3 bench_plates.py --bar 20kg --plates "45lb:2,20kg:2,2.5:2" --unit kg --max --all

# List the 27 settings for a fully expanded PowerBlock EXP 90.
python3 bench_plates.py --dumbbell powerblock

# Find balanced loads and the plates for each end of a Yes4All dumbbell.
python3 bench_plates.py --dumbbell dwp2

# Compare the smallest subsets of the current rack for two goals.
python3 bench_plates.py --plan 225 300

# Design a new rack from the catalog, including both endpoints.
python3 bench_plates.py --range 45 225 --increment 5

# See which plates to change on the way to 225 lb.
python3 bench_plates.py --warmup 225

# Compare mechanical work for the same reps, sets and vertical travel.
python3 bench_plates.py --work 125 --compare 225
```

The default bar weighs 45 lb. Range Planner uses a 20 kg bar when you choose `--unit kg`. These example counts apply to inventory-based modes. Range Planner uses a separate [plate catalog](app.md#plate-catalog) or your own [shopping lists](#range-planner).

| Plate (lb) | 45 | 35 | 25 | 10 | 5 | 2.5 |
|---|---:|---:|---:|---:|---:|---:|
| Plates available | 6 | 2 | 4 | 4 | 6 | 2 |
| Matched pairs | 3 | 1 | 2 | 2 | 3 | 1 |

## Generate a whole report

Install Matplotlib once for the graphs. Use a new folder for each run to keep old diagram pages separate.

```bash
python3 -m pip install "matplotlib>=3.6"

# Every reachable weight and every setup, with paginated minimum setup diagrams.
python3 bench_plates.py --plates "45:6,35:2,25:4,10:4,5:6,2.5:2" --report rack-report

# Both shopping lists, all tied sets in JSON and a side-by-side loading guide.
python3 bench_plates.py --plan 225 300 --report purchase-report

# One shopping list with verified setups for 37 targets.
python3 bench_plates.py --range 45 225 --report range-report

# A 30 lb curl bar, including a pair of 1.25 lb microplates.
python3 bench_plates.py --bar 30 --plates "10:4,5:4,2.5:2,1.25:2" --report curls

# Each warm-up stage as a bar diagram, plus plate changes in CSV and JSON.
python3 bench_plates.py --warmup 225 --report warmup-report

# Chart cumulative work by completed set for both loads.
python3 bench_plates.py --work 125 --compare 225 --report energy-report

# Chart the single and paired dumbbell weights for every selector setting.
python3 bench_plates.py --dumbbell powerblock --stage 3 --dark --report dumbbell-report
```

The rack report includes `combinations.csv`, `loads.json`, `overview.png` and `barbells-001.png` onward, with up to 12 weights per page. A purchase report includes `loading-guide.csv`, `purchases.json`, `loading-guide.png` and `minimum-purchase.png`. Explicit output flags override the corresponding report defaults. An explicit `--graph` draws just the chosen targets instead of paginating every weight.

Range Planner writes `range.csv`, `range.json` and `range-001.png` onward. The example produces four diagram pages with up to 12 targets each.

Warm-up reports contain `warmup.csv`, `warmup.json` and `warmup.png`. Energy reports use `work.csv`, `work.json` and `work.png`. If a session estimate is included, the CSV records it on the primary work row only. The graph shows joules.

Dumbbell reports include `dumbbells.csv`, `dumbbells.json` and `dumbbells.png`. CSV has one row per selector setting or balanced spinlock setup. A weight with multiple setups appears on multiple rows. The pair column is blank for a single-handle kit.

## JSON and cross-checks

```bash
# Machine-readable output on stdout.
python3 bench_plates.py --json -
python3 bench_plates.py --plan 225 300 --json -
python3 bench_plates.py --range 45 225 --json -
python3 bench_plates.py --warmup 225 --json -
python3 bench_plates.py --work 125 --compare 225 --session 30 --body-kg 80 --json -
python3 bench_plates.py --bar 20kg --plates "45lb:2,20kg:2,2.5:2" --unit kg --json -
python3 bench_plates.py --dumbbell powerblock --unit kg --json -

# Write a JSON file alongside normal terminal output.
python3 bench_plates.py 225 300 --all --json loads.json

# Run the tests with Node.js 18+ and Python 3.10+.
node --test test_parity.mjs
```

A dash after `--json` suppresses normal text for piping. Plate count vectors follow descending physical mass. Top-level `counts` cover both sides. With an all-lb rack, lb bar and lb results, the original `bar_lb`, `sizes_lb` and other `_lb` fields are unchanged.

| Mode | JSON fields |
|---|---|
| Loading | `loads[].per_side` contains every per-side count vector for that total. |
| Purchase | `plans[].kits[].counts` counts the whole set. `through_lb` gives its continuous coverage. |
| Range Planner | Only purchased sizes appear. Top-level `counts` and `range.counts` both give the recommended quantities for both sides. `range.plate_count` and `range.plate_weight` give the number and combined weight of the plates in `range.unit`. Each entry in `range.steps` has a `total` and one `per_side` setup. |
| Warm-up | `target_lb` is the final load. Each `warmup` row includes the nominal `percent`, actual `total_lb` and one `per_side` count vector. `remove_lb` and `add_lb` list individual plate weights in the order to move them on each side. |
| Barbell modes with kg | Any kg bar, kg plate size or `--unit kg` uses `unit` and preserves the original markings in `bar` and `sizes` (e.g. `"20kg"`). Numerical fields are `total`, `target`, `goal` and `through` as applicable. Warm-up `remove` and `add` list plate markings. |
| Selector dumbbells | `model`, `name`, `stage`, `unit` and `native_unit` identify the preset and units. Each `settings` row includes `selector`, `blocks`, `adders`, `per_hand` and `pair`. The `missing` list gives per-hand gaps in the output unit. NUOBELL uses `null` for stage, blocks and adders. |
| Spinlock dumbbells | `handles` counts supplied handles. `handle` includes collars. `sizes` and `counts` describe the inventory for one dumbbell. Each `settings` row groups every `per_side` count vector for one `per_hand` load. The `pair` value is `null` for one handle. |
| Energy | `work` and optional `comparison` contain `total_lb`, `travel_in`, `reps`, `sets`, `joules_per_rep`, `joules_per_set`, `joules_total`, `volume_lb` and `distance_m`. The CLI adds `total_kg` and `volume_kg` for kg output. Optional `session` contains `minutes`, `body_kg`, `mets` and `gross_kcal`. |
| Energy equivalents | Add `--equivalents` to `--work` to include `equivalents.rep`, `equivalents.set` and `equivalents.exercise` in JSON. Each list contains a `label`, `joules` per example and `count` for the primary load. |

Spinlock `missing` lists gaps starting at the handle weight, in steps of the greatest common divisor of the available plate-pair weights. For example, paired 3 lb and 5 lb plates add 6 and 10 lb, so the gap check uses 2 lb steps. An empty list means every step is covered. The list is `null` for mixed plate units or more than 5,000 intervals. The actual setups are still listed.

The tests execute the JavaScript embedded in the app and compare it with the Python process. They check parsed JSON, byte-for-byte CSV, all 104 default purchase goals, mixed racks, selector settings, spinlock presets and overrides, odd counts, gaps, quarter-pound plates and invalid inputs. They also check warm-up rounding and plate changes, work at two loads and session estimates in both weight units. Extra tests cover the browser-only training, nutrition, shopping, log and export logic using a small DOM adapter. No npm packages or Matplotlib are required for the test suite.

## Calculate individual lifts

### Find the fewest plates for one or more targets

```bash
python3 bench_plates.py 225
python3 bench_plates.py 135 185 225 275 300 315
```

![Minimum setups for 225 lb and 300 lb](../examples/225-and-300.png)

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

With the default rack and lb output, running without targets shows 225 and 300 lb. With a custom rack or bar it shows the minimum and maximum attainable totals. Bar and plate inputs support quarter-unit increments in lb or kg. An odd leftover plate cannot form a pair. Limits reflect plate inventory only.

### Check an unreachable target

```bash
python3 bench_plates.py 227
```

This example intentionally exits with status 2 and reports 225 lb as the nearest attainable total.

## Plan a purchase

### Range Planner

Use `--range MIN MAX` to design a new rack. Choose the target unit with `--unit lb` or `--unit kg`. The default bar and increment are 45 lb and 5 lb for pounds, or 20 kg and 2.5 kg for kilograms. Override them with `--bar` and `--increment`. Include the bar unit explicitly for custom bars, for example `--bar 15kg`.

Both totals include the bar and can be as high as 2,000 in the target unit. The minimum can be above the bar. Enter the endpoints and increment with up to four decimal places. The positive increment must land exactly on the maximum. You can request up to 4,001 targets.

| Option | Effect |
|---|---|
| `--shop-lb 1,5,10` | Consider 1, 5 and 10 lb plates. |
| `--shop-kg 20` | Consider 20 kg plates. Provide both shopping options to mix units. |
| `--results-unit both` | Show both totals. Use `lb` or `kg` for one unit. Targets and plate markings stay the same. |

Omit both shopping options to use the [default catalog](app.md#plate-catalog) in the target unit. Specifying either option replaces the catalog with just the sizes you list. Use comma-separated numbers without unit suffixes. Each unit allows up to 24 distinct values from 0.25 to 500 in increments of 0.25. The planner can buy multiple pairs of each size.

```bash
# Save a loading guide for all 37 targets.
python3 bench_plates.py --range 45 225 --increment 5 --csv range.csv

# Only 135 and 225 lb. Four 45 lb plates cover both.
python3 bench_plates.py --range 135 225 --increment 90

# One pair each of 1.25 kg and 2.5 kg plates covers four targets.
python3 bench_plates.py --unit kg --range 20 27.5

# Exclude 15 lb plates. The range still has 32 loadable targets.
python3 bench_plates.py --range 45 200 --shop-lb 100,55,45,35,25,10,5,2.5,1.25,1,0.75,0.5,0.25

# Buy only from the two lists and show each verified load in both units.
python3 bench_plates.py --range 133.1849 153.1849 --increment 10 \
  --shop-lb 1,5,10 --shop-kg 20 --results-unit both
```

The first example recommends **12 plates** weighing 185 lb. The shopping list counts both sides. The guide gives one setup **per side** for every target. The [mixed example](mixed-units.md#shopping-for-a-mixed-rack) needs two 20 kg plates and four 5 lb plates.

The CSV starts with `total_lb`, `total_kg` or both columns. It includes one row per target and a column for each purchased size. In JSON, `range.unit` identifies the target unit for `range.plate_weight` and each step's `total`. When the result unit differs or you choose both, the report also includes `range.results_unit`, `range.plate_weight_lb`, `range.plate_weight_kg`, and `total_lb` and `total_kg` in each step.

`--range` ignores `--plates`, so an old inventory argument cannot limit a new shopping list. Use `--plan` to compare goals within a specific inventory. See [how the planner ranks purchases](how-it-works.md#range-planner).

### Compare goals and alternative purchases

```bash
# Compare the lightest minimum-count set for each goal.
python3 bench_plates.py --plan 225 300 315 405

# Print all four minimum-count sets for a 300 lb goal.
python3 bench_plates.py --plan 300 --all

# Restrict the choices to a rack without 35 lb plates.
python3 bench_plates.py --plan 300 --plates "45:4,25:2,10:4,5:2,2.5:2"
```

Each goal must be a whole number of steps above the bar, with steps of 5 lb by default or 2.5 kg for `--unit kg`. Here `--plates` sets the maximum number of each size available to buy. The calculator considers goals independently. For the default rack, the four 14-plate options for a 300 lb goal cover every step through 300, 310, 320 or 330 lb.

### Smallest sets for a 45 lb bar

These `--plan` examples use the default rack and count both sides. Among sets with the fewest plates, the first choice has the lowest total plate weight.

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
| `--max` | Select every reachable total | Use the highest goal with every step covered |
| `--all` | Every setup for the requested lifts | Every minimum-count purchase for each goal |
| `--graph` | A drawing of the loaded bar for each target | A loading guide for every step |
| `--overview` | Minimum plates loaded and number of setups at each weight | Minimum plates to own for continuous coverage up to each weight |
| `--csv` | Every reachable weight and setup | One loading recipe per step for each selected purchase |
| `--json` | All per-side vectors in order | Every tied minimum set with coverage limits |
| `--report` | CSV, JSON, overview and diagrams for all weights | CSV, JSON, purchase chart and loading guide |

Use **one** of `--plan`, `--range`, `--warmup`, `--dumbbell` or `--work`, or omit them for loading mode. Positional targets, `--all`, `--max` and `--overview` apply only to loading mode and `--plan`. All modes support `--graph`, `--csv`, `--json` and `--report`.

### Dark chart exports

Charts default to a light background. Add `--dark` to any `--graph`, `--overview` or `--report` command for dark diagrams and charts in PNG, SVG or PDF. It applies to every page in a report. Plain text, CSV and JSON stay the same.

```bash
# Export a dark bar diagram and a dark overview of the rack.
python3 bench_plates.py 225 300 --dark --graph bell.svg --overview over.svg

# Compare the cumulative work at two weights.
python3 bench_plates.py --work 125 --compare 225 --dark --graph work.png

# Include both dark charts in the purchase report.
python3 bench_plates.py --plan 225 300 --dark --report dark-plan
```

### Save a warm-up diagram or work chart

```bash
python3 bench_plates.py --warmup 225 --graph stages.svg --csv changes.csv
python3 bench_plates.py --work 125 --compare 225 --graph work.png --csv work.csv
```

The first command draws the loaded bar at each stage. The second plots cumulative joules by completed set, with one line per load.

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

![Minimum number of plates needed to cover every 5 lb step](../examples/minimum-purchase.png)

The graph above shows the range through 300 lb. Each point gives the minimum number of plates to own for that goal. The best sizes can change with the goal. Five pairs cover every step up to at most 150 lb. Six pairs can reach 240 lb. That makes six pairs the minimum for 225 lb and seven pairs the minimum for 300 lb.

![Weight by weight loading guide for both recommended sets](../examples/loading-guide.png)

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

[Download the example loading guide as CSV](../examples/loading-guide.csv)
