# Platewise | Bench plate calculator

Choose a **single-file app** or a **Python terminal calculator**. Both use whole-rack counts, match the plates on both sides, and include the empty bar in every weight. The example rack makes 104 weights from 45 to 560 lb, with 576 balanced setups.

- **Live app** - [All Combos](https://platewise.energetickangaroo16.chatgpt.site/#combos) shows every reachable weight without a goal. Try [Warm-up](https://platewise.energetickangaroo16.chatgpt.site/#warmup) or [Energy in dark mode](https://platewise.energetickangaroo16.chatgpt.site/?theme=dark#energy).
- **Browser** - [Download index.html](https://raw.githubusercontent.com/bhbmaster/bench-plate-calculator/main/index.html) and open the saved file in a modern browser. If the link displays code, use Save As or the download button on [the file page](index.html). All CSS, JavaScript and graphics are inline. No install, build or network connection is needed to run it.
- **Terminal** - See [CLI quick start](#cli-quick-start) for calculations, JSON, CSV and graphs.

![A setup card exported from the app for 300 lb, with two 45s, a 35 and a 2.5 on each side](examples/300-lb.svg)

## Use the app

Start with **My rack**. Change the counts or paste `45:6,35:2,25:4,10:4,5:6,2.5:2` and choose **Apply to list**, then **Save rack**. Count both sides. An odd plate stays off the bar until it has a match. Choose the exercise and set the empty bar weight separately.

Platewise follows your device's light or dark theme by default. Use the toggle in the header to save a preference on this device. A link with `?theme=dark` opens a dark preview. Older `#range` links still open **All Combos**.

| View | What to try |
|---|---|
| Calculator | Enter a total, use + or - to step between reachable weights, or select a bar in the chart. Pick a setup, save its diagram as SVG or open **Warm-up** or **Energy** with that weight filled in. |
| Calculator / Rack overview | Toggle between the number of setups and the fewest plates. **Full report** saves a printable HTML file with both charts, all combinations and a minimum setup diagram for each total. Racks with over 500 weights use text for the load lists. |
| Calculator / All combinations | Filter by totals such as `225, 300`. Switch between all recipes, tied minimums and diagrams. Print the filtered list or export the entire rack as CSV or JSON. |
| All Combos / All combinations | **Use full range** starts checked. Expand any reachable total or select a chart bar to see every setup. Tap a setup to see it on the barbell. Uncheck the box to set an upper limit. CSV and JSON follow the displayed range. |
| All Combos / Minimum set | See the fewest plates to own for every 5 lb step from the bare bar. Uncheck **Use full range** to compare goals such as `225, 300`. Select any tied set to update its loading guide and CSV. My rack sets purchase limits for this mode. |
| Warm-up | Pick a target you can load. Follow the [plate changes](#warm-up-loading-guide) on each side from the bare bar to that weight. |
| Energy | Enter the total load, vertical rise, reps and sets. Compare [work per rep, set and lift volume](#energy-and-volume) for two loads. Optionally estimate calories for the whole session. |
| Training plan | Set your working weights, set and rep targets, jump, days, start date and ready sessions per jump. Switch between weight milestones and individual visits. Export a CSV or tentative calendar (.ics). |
| Workout log | Record, edit or remove a workout or skip. Open **Energy** from any non-skipped workout. Each exercise has its own history and plan. Export the log as CSV. |

Both **All Combos** views recalculate when you change the bar or rack. Submitting a blank field restores the full range. Entering 1000 lb with the example rack uses its 560 lb maximum. In **All combinations**, a 300 lb limit shows 52 weights and 288 setups. The full range shows 104 weights and 576 setups.

A rack can have gaps. For example, a 45 lb bar with four 45 lb plates reaches 45, 135 and 225 lb. **All combinations** includes all three. **Minimum set** stops at the bar because the first 5 lb step is unavailable.

### Example training block

For **125 to 225 lb on bench press**, the initial example uses three sets of five, Monday and Thursday, and four Ready visits before each 5 lb increase. With no repeats or cancellations, 20 increases take 80 successful visits. Visit 81 is the first attempt at the goal, roughly 40 weeks after the first workout. These are editable assumptions. Progress varies, and the calendar cannot predict when you will be ready.

- **Ready** counts when you complete the planned sets and reps at the planned weight with good form and 1 or 2 reps to spare. Enter the fewest reps completed across working sets. Log the goal as Ready to complete the block.
- **Repeat** restarts the ready count at that load. A different weight or missed sets or reps also restarts the count.
- **Skip date** moves the next visit without adding weight or resetting your count. Past unlogged dates fall away. The next visit uses your selected weekdays on or after today, the start date, and the day after the latest entry.
- The plan replays one entry per date from its start date. Choose a fresh start date for a new block. The last jump is shortened when needed. Calendar downloads are snapshots. Remove old events before importing a revised schedule.

**Plates for this plan** solves two separate problems for the exact working weights, including the start and goal. One list starts from scratch. The other credits your existing plates, including unmatched singles. It searches additional physical plate counts in ascending order, breaking ties by purchased weight. Any size listed in My rack may be purchased, even at zero on hand. The setup table switches between your rack plus additions and the minimum set. For 2.5 lb increases, add 1.25 lb plates to the list.

The example bench progression needs no additional plates with the default rack. From scratch, one 12-plate solution is two 45s, two 25s, two 10s, four 5s and two 2.5s. For a single 225 lb lift with a 45 lb bar, just four 45s suffice.

### Bar weights and nutrition

An exercise does not determine the weight of the equipment. Read the marking or weigh the empty bar. Confirm the sleeve space and equipment rating separately.

| Equipment | Examples |
|---|---|
| Straight bar for bench, squat, row, press or deadlift | 45 lb power bar or 20 kg (about 44.1 lb) |
| Lighter Olympic bar | 15 kg (about 33.1 lb) |
| EZ curl bar | 15 to 30 lb, with some rackable bars at 35 lb |
| Trap bar | The Rogue TB-2 weighs 60 lb |

The Olympic presets round to 44 and 33 lb for the quarter-pound input scale. The rack and training loads are in lb. Body weight accepts lb or kg. See [REP's bar guide](https://repfitness.com/blogs/guides/barbell-size-guide), [Rogue curl bars](https://www.roguefitness.com/weightlifting-bars-plates/barbells/specialty-barbells/curl-barbells) and [Rogue TB-2](https://www.roguefitness.com/rogue-tb-2-trap-bar).

For healthy exercising adults, the planner shows 1.4 to 2.0 g of total daily protein per kg and a reference target of 1.6 g/kg. At 80 kg this gives 112 to 160 g per day with 128 g as the reference. It applies on rest days too. Protein intake cannot guarantee a strength outcome. Follow your clinician's guidance for medical restrictions, recovery or a prescribed diet.

Sources include [ISSN on protein](https://pubmed.ncbi.nlm.nih.gov/28642676/), [Morton et al. on resistance training and lean mass](https://bjsm.bmj.com/content/52/6/376), [ACSM on progression](https://pubmed.ncbi.nlm.nih.gov/19204579/) and [ACSM's 2026 guidance](https://acsm.org/resistance-training-guidelines-update-2026/). The example schedule and the number of Ready visits are app settings.

### Privacy and limits

The app keeps the rack, training plan body weight, plans and logs in this browser's local storage when available. **Back up data** saves a plain JSON file for **Restore** on another device. Keep it private. The theme preference is stored separately and excluded from backups. Body weight entered in **Energy** stays in memory for the open page and is independent of your training plan. Energy exports can include body weight if you opt into the session estimate.

Browser storage for local files can vary. Make a backup before moving or replacing the HTML file, clearing data or switching browsers. If local storage is unavailable, back up before closing the page.

For a stable local address, you can serve the directory with `python3 -m http.server 8000 --bind 127.0.0.1` and open [localhost](http://127.0.0.1:8000/). Reuse the same address and port.

The browser accepts up to 14 distinct sizes, 100 plates per size, 10,000 lb of plates and 50,000 balanced setups. Training blocks support up to 200 jumps and 2,000 visits before the goal. The purchase search stops after 350,000 branches or 100 additional plates and reports the limit instead of claiming an unverified minimum.

## CLI quick start

Run these commands from the project directory with Python 3.10 or newer. Calculations, JSON and CSV use only the standard library. Plain text uses your terminal's colors. Add `--dark` for [dark chart exports](#dark-chart-exports).

```bash
# See all options, units and examples.
python3 bench_plates.py --help

# Export every balanced setup for the default rack.
python3 bench_plates.py --csv combinations.csv

# List every way to load 225 lb.
python3 bench_plates.py 225 --all

# Find the smallest set to buy for each goal.
python3 bench_plates.py --plan 225 300

# See which plates to change on the way to 225 lb.
python3 bench_plates.py --warmup 225

# Compare mechanical work for the same reps, sets and vertical travel.
python3 bench_plates.py --work 125 --compare 225
```

The default bar weighs 45 lb. These counts cover the entire rack.

| Plate (lb) | 45 | 35 | 25 | 10 | 5 | 2.5 |
|---|---:|---:|---:|---:|---:|---:|
| Plates available | 6 | 2 | 4 | 4 | 6 | 2 |
| Matched pairs | 3 | 1 | 2 | 2 | 3 | 1 |

## Warm-up loading guide

Enter the final total including the bar. **Warm-up** and `--warmup` show which plates to change on each sleeve. You choose the stages to lift and how many reps to do.

```bash
# Default rack and a 45 lb bar.
python3 bench_plates.py --warmup 225

# Curl bar and a smaller rack.
python3 bench_plates.py --warmup 75 --bar 25 --plates "10:4,5:2,2.5:2" --csv curls.csv
```

The guide starts at the empty bar. It rounds 40%, 60%, 80% and 90% of the final **total** down to reachable weights, skipping duplicates and anything at or below the bar. The final target must be reachable exactly. A bare-bar target produces one row.

| Stage | Total | On each side, inside to outside (lb) | Changes on each side (lb) |
|---|---:|---|---|
| Bar | 45 lb | Empty | None |
| 40% | 90 lb | 10 + 10 + 2.5 | Add 10, 10, 2.5 |
| 60% | 135 lb | 45 | Remove 2.5, 10, 10 then add 45 |
| 80% | 180 lb | 45 + 10 + 10 + 2.5 | Add 10, 10, 2.5 |
| 90% | 200 lb | 45 + 25 + 5 + 2.5 | Remove 2.5, 10, 10 then add 25, 5, 2.5 |
| 100% | 225 lb | 45 + 45 | Remove 2.5, 5, 25 then add 45 |

Each row uses a minimum-plate setup, heaviest first. Keep all consecutive matching plates starting at the inside. Remove the rest from the outside in, then add the new plates heaviest first. At 200 lb the 2.5 comes off and goes back on because the plates behind it change.

## Energy and volume

[![Platewise in dark mode comparing work at 225 lb and 125 lb over three sets of eight](examples/platewise-dark.jpg)](https://platewise.energetickangaroo16.chatgpt.site/?theme=dark#energy)

**Energy** and `--work` estimate how much work goes into raising the load. Enter the total weight, including the bar, and the vertical rise of the weight in one rep. For a curved path such as a curl, measure the height difference between the bottom and top. The calculation is independent of your rack.

```bash
# Three sets of eight at 125 lb and 225 lb, with the same rise.
python3 bench_plates.py --work 125 --compare 225 --travel 18 --reps 8 --sets 3

# A shorter rise, fractional load and no comparison.
python3 bench_plates.py --work 52.5 --travel 12.5 --reps 10 --sets 4 --json -
```

| Load | Work per rep | Work per set | Work over 3 sets | Volume |
|---:|---:|---:|---:|---:|
| 125 lb | 254.22 J | 2,033.73 J | 6,101.18 J | 3,000 lb |
| 225 lb | 457.59 J | 3,660.71 J | 10,982.13 J | 5,400 lb |

The first example raises each load a cumulative 10.973 m over 24 reps. The [gravitational potential energy equation](https://openstax.org/books/college-physics-2e/pages/7-3-gravitational-potential-energy) gives positive work per rep in joules as `(lb * 0.45359237) * 9.80665 * (inches * 0.0254)`. Multiply by reps for one set, then by sets for the total. Volume is `lb * reps * sets`. This model excludes lowering the load and moving your body. The joules alone cannot determine calorie burn.

`--work` and `--compare` accept 0.25 to 10,500 lb in quarter-pound increments. `--travel` defaults to 18 inches and must be positive, up to 200 inches. `--reps` and `--sets` default to 8 and 3 and each accept integers from 1 to 1,000.

### Optional session calories

Use the session estimate once for the entire workout, including breaks. Enter minutes and your body weight in either lb or kg. Choose the MET value that fits the overall session. A high effort for a single set can overstate the estimate for a session with long rests.

```bash
# 80 kg, 30 minutes, mixed lifts.
python3 bench_plates.py --work 125 --session 30 --body-kg 80 --mets 3.5

# 180 lb, 45 minutes, squats or deadlifts.
python3 bench_plates.py --work 225 --session 45 --body-lb 180 --mets 5 --csv session.csv
```

The [Adult Compendium](https://pacompendium.com/conditioning-exercise/) lists 3.5 METs for mixed resistance exercises (default), 5 for squats or deadlifts and 6 for vigorous lifting. Using the [definition of a MET](https://pacompendium.com/), gross kcal are roughly `METs * body weight in kg * minutes / 60`. The first example gives 140 kcal including resting energy. This is a population estimate. It stays separate from per-rep work, and a comparison load never adds a second session.

`--session` accepts 1 to 1,440 minutes. Supply exactly one of `--body-lb` or `--body-kg`, equivalent to 1 to 700 kg. `--mets` accepts 3.5, 5 or 6. Omit all session flags to calculate mechanical work without providing body weight.

## Generate a whole report

Install Matplotlib once for the graphs. Use a new folder for each run to keep old diagram pages separate.

```bash
python3 -m pip install "matplotlib>=3.6"

# Every reachable weight and every setup, with paginated minimum setup diagrams.
python3 bench_plates.py --plates "45:6,35:2,25:4,10:4,5:6,2.5:2" --report rack-report

# Both shopping lists, all tied sets in JSON and a side-by-side loading guide.
python3 bench_plates.py --plan 225 300 --report purchase-report

# A 30 lb curl bar, including a pair of 1.25 lb microplates.
python3 bench_plates.py --bar 30 --plates "10:4,5:4,2.5:2,1.25:2" --report curls

# Each warm-up stage as a bar diagram, plus plate changes in CSV and JSON.
python3 bench_plates.py --warmup 225 --report warmup-report

# Chart cumulative work by completed set for both loads.
python3 bench_plates.py --work 125 --compare 225 --report energy-report
```

The rack report includes `combinations.csv`, `loads.json`, `overview.png` and `barbells-001.png` onward, with up to 12 weights per page. A purchase report includes `loading-guide.csv`, `purchases.json`, `loading-guide.png` and `minimum-purchase.png`. Explicit output flags override the corresponding report defaults. An explicit `--graph` draws just the chosen targets instead of paginating every weight.

Warm-up reports contain `warmup.csv`, `warmup.json` and `warmup.png`. Energy reports use `work.csv`, `work.json` and `work.png`. If a session estimate is included, the CSV records it on the primary work row only. The graph shows joules.

## JSON and cross-checks

```bash
# Machine-readable output on stdout.
python3 bench_plates.py --json -
python3 bench_plates.py --plan 225 300 --json -
python3 bench_plates.py --warmup 225 --json -
python3 bench_plates.py --work 125 --compare 225 --session 30 --body-kg 80 --json -

# Write a JSON file alongside normal terminal output.
python3 bench_plates.py 225 300 --all --json loads.json

# Run the tests with Node.js 18+ and Python 3.10+.
node --test test_parity.mjs
```

A dash after `--json` suppresses normal text for piping. Plate count vectors follow descending `sizes_lb` order. Top-level `counts` cover both sides.

| Mode | JSON fields |
|---|---|
| Loading | `loads[].per_side` contains every per-side count vector for that total. |
| Purchase | `plans[].kits[].counts` counts the whole set. `through_lb` gives its continuous coverage. |
| Warm-up | `target_lb` is the final load. Each `warmup` row includes the nominal `percent`, actual `total_lb` and one `per_side` count vector. `remove_lb` and `add_lb` list individual plate weights in the order to move them on each side. |
| Energy | `work` and optional `comparison` contain `total_lb`, `travel_in`, `reps`, `sets`, `joules_per_rep`, `joules_per_set`, `joules_total`, `volume_lb` and `distance_m`. Optional `session` contains `minutes`, `body_kg`, `mets` and `gross_kcal`. |

The tests execute the JavaScript embedded in the app and compare it with the Python process. They check parsed JSON, byte-for-byte CSV, all 104 default purchase goals, odd counts, gaps, quarter-pound plates and invalid inputs. They also check warm-up rounding and plate changes, work at two loads and session estimates in both weight units. Extra tests cover the browser-only training, nutrition, shopping, log and export logic using a small DOM adapter. No npm packages or Matplotlib are required for the test suite.

## Find every combination for a rack

The default rack makes **104 weights from 45 to 560 lb** in 5 lb steps, with **576 balanced setups**. The two ways to load 65 lb, for example, are one 10 or two 5s on each side.

### Print the full range in the terminal

Use `--max` to discover the maximum automatically. It works with sparse racks and custom bars.

```bash
# One minimum recipe for every reachable weight.
python3 bench_plates.py --max

# Every combination at every weight.
python3 bench_plates.py --max --all --plates "45:6,35:2,25:4,10:4,5:6,2.5:2"

# Minimum set covering every 5 lb step through the last continuous weight.
python3 bench_plates.py --plan --max --csv loading-guide.csv
```

Use explicit targets instead of `--max` when you want to choose specific weights.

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

With the default rack, running without targets shows 225 and 300 lb. With a custom rack or bar it shows the minimum and maximum attainable totals. Weight inputs support quarter-pound increments. An odd leftover plate cannot form a pair. Limits reflect plate inventory only.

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
| `--max` | Select every reachable total | Use the highest continuous 5 lb goal |
| `--all` | Every setup for the requested lifts | Every minimum-count purchase for each goal |
| `--graph` | A drawing of the loaded bar for each target | A loading guide for every 5 lb step |
| `--overview` | Minimum plates loaded and number of setups at each weight | Minimum plates to own for continuous coverage up to each weight |
| `--csv` | Every reachable weight and setup | One loading recipe per step for each selected purchase |
| `--json` | All per-side vectors in order | Every tied minimum set with coverage limits |
| `--report` | CSV, JSON, overview and diagrams for all weights | CSV, JSON, purchase chart and loading guide |

Use **one** of `--plan`, `--warmup` or `--work`, or omit all three for loading mode. Positional targets, `--all`, `--max` and `--overview` apply only to loading and purchase modes. All modes support `--graph`, `--csv`, `--json` and `--report`.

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
2. **All setups and attainable weights.** For a size with `n` plates, each side can take any count from zero through `n // 2`. Use `itertools.product` over these ranges. For each count vector, compute `total = bar + 2 * sum(size * count)`, then group vectors by total. Integer quarter-pound units keep comparisons exact. Swapping the order of plates on a sleeve counts as the same setup.
3. **Minimum number of plates.** For each target, sort its group by the sum of its per-side counts. Twice the smallest sum is the minimum on the whole bar. Equal minima prefer the setup with more of the heaviest plate, then the next heaviest. The CSV marks every tied minimum. Checking all feasible setups handles cases where trying the heaviest plate first leaves an impossible remainder.
4. **Combination counts and limits.** A group's length is the number of ways to make its weight. The smallest and largest keys in the mapping give the empty-bar and fully loaded totals. For the default rack, the product of the six range lengths is `4 * 2 * 3 * 3 * 4 * 2 = 576` setups. They produce 104 distinct weights from 45 to 560 lb.
5. **Graphs.** `--graph` draws one bar per target using its minimum setup and labels each physical plate. `--overview` plots the minimum plate count and number of combinations against each attainable total. The CSV uses the same groups and records the per-side count of every size.

The search examines one vector per possible matched setup and keeps every vector for reporting. It is intended for individual racks. Runtime and memory grow with the product of the per-size choices.
