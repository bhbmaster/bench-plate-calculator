# Platewise | Bench plate calculator

Use the **single-file app** or **Python terminal calculator** to explore a barbell rack or adjustable dumbbells. Mix [lb and kg plates](#mixed-unit-racks) on one bar or look up [dumbbell settings](#adjustable-dumbbells) for one hand and a matched pair. Barbell totals include the empty bar. The example rack makes 104 weights from 45 to 560 lb, with 576 balanced setups.

- **Live app** - [All Combos](https://platewise.energetickangaroo16.chatgpt.site/#combos) shows every reachable barbell weight without a goal. Try [Dumbbells](https://platewise.energetickangaroo16.chatgpt.site/#dumbbells), [Spinlock](https://platewise.energetickangaroo16.chatgpt.site/#spinlock), [Warm-up](https://platewise.energetickangaroo16.chatgpt.site/#warmup) or [Energy in dark mode](https://platewise.energetickangaroo16.chatgpt.site/?theme=dark#energy).
- **Browser** - [Download index.html](https://raw.githubusercontent.com/bhbmaster/bench-plate-calculator/main/index.html) and open the saved file in a modern browser. If the link displays code, use Save As or the download button on [the file page](index.html). Calculations, charts, interactive diagrams and selector dumbbell photos work offline. Spinlock photos and source links require an internet connection.
- **Terminal** - See [CLI quick start](#cli-quick-start) for calculations, JSON, CSV and graphs.

![A setup card exported from the app for 300 lb, with two 45s, a 35 and a 2.5 on each side](examples/300-lb.svg)

## Use the app

Every tab starts with a short guide to its inputs and results. For barbells, start with **My rack**. Change the sizes, units and counts or paste `45:6,35:2,25:4,10:4,5:6,2.5:2` and choose **Apply to list**, then **Save rack**. Count both sides. An odd plate stays off the bar until it has a match. Choose the exercise and set the empty bar weight and unit separately. For adjustable dumbbells, go straight to **Dumbbells**.

Platewise follows your device's light or dark theme by default. Use the toggle in the header to save a preference on this device. A link with `?theme=dark` opens a dark preview. Older `#range` links still open **All Combos**.

| View | What to try |
|---|---|
| Calculator | Enter a total, use + or - to step between reachable weights, or select a bar in the chart. Pick a setup, save its diagram as SVG or open **Warm-up** or **Energy** with that weight filled in. |
| Calculator / Rack overview | Toggle between the number of setups and the fewest plates. **Full report** saves a printable HTML file with both charts, all combinations and a minimum setup diagram for each total. Racks with over 500 weights use text for the load lists. |
| Calculator / All combinations | Filter by totals such as `225, 300`. Switch between all recipes, tied minimums and diagrams. Change the page size or show **All**. Print the filtered list or export the entire rack as CSV or JSON. |
| All Combos / All combinations | **Use full range** starts checked. Expand any reachable total or select a chart bar to see every setup. Tap a setup to see it on the barbell. Uncheck the box to set an upper limit. CSV and JSON follow the displayed range. |
| All Combos / Minimum set | See the fewest plates to own for every 5 lb or 2.5 kg step from the bare bar. Uncheck **Use full range** to compare goals such as `225, 300` in lb. Select any tied set to update its loading guide and CSV. My rack sets purchase limits for this mode. |
| Warm-up | Pick a target you can load. Follow the [plate changes](#warm-up-loading-guide) on each side from the bare bar to that weight. |
| Dumbbells | Choose a selector model or [Spinlock](#spinlock-dumbbells). Select a weight to see its dial, block setting or plates per end. View weights per hand, matched pairs where available and gaps between loads. |
| Energy | Enter the total load, vertical rise, reps and sets. Compare [work for two loads](#energy-and-volume) and browse [energy equivalents](#energy-equivalents) for one rep, one set or the whole exercise. Optionally estimate calories for the whole session. |
| Training plan | Set your working weights, set and rep targets, jump, days, start date and ready sessions per jump. Switch between weight milestones and individual visits. Export a CSV or tentative calendar (.ics). |
| Workout log | Record, edit or remove a workout or skip. Open **Energy** from any non-skipped workout. Each exercise has its own history and plan. Export the log as CSV. |

Both **All Combos** views recalculate when you change the bar or rack. Submitting a blank field restores the full range. Entering 1000 lb with the example rack uses its 560 lb maximum. In **All combinations**, a 300 lb limit shows 52 weights and 288 setups. The full range shows 104 weights and 576 setups.

A rack can have gaps. For example, a 45 lb bar with four 45 lb plates reaches 45, 135 and 225 lb. **All combinations** includes all three. **Minimum set** stops at the bar because the first 5 lb step is unavailable.

### Browsing long lists

In Calculator, All Combos, Spinlock, the loading guide, Training plan and Workout log, look for **Per page** above a long list. Choose 10, 25, 50, 100 or **All**. Some views also offer their original page size. Use the arrows to move between pages. Changing page size keeps filters, weight limits, charts and exports intact. See [terminal paging](#terminal-paging) for the command-line version.

### Personal settings

Open **Energy settings** from Calculator, Energy or Dumbbells. Save the starting values for **Energy** once and edit them as needed for individual calculations. The training plan and log keep their own set and rep counts.

| Field | How Platewise uses it |
|---|---|
| Height in inches or cm | Scales the example vertical rise for each exercise. The reference height is 70 in (177.8 cm). |
| Body weight in lb or kg | Shared with the training plan's protein calculation. Your saved weight also pre-fills the session estimate. Choose its unit independently of the plate display. |
| Reps and sets | Energy starts with 8 reps per set and 3 sets. Opening a logged workout uses the sets and reps you recorded. |
| Measured rise in inches | Replaces the height estimate for that exercise only. Measure the vertical change in the weight's height between the bottom and top of one rep. |

For example, set your height once, then enter the actual rise for bench press. Squat and curl still use their own [estimated rises](#vertical-rise-by-exercise).

Barbell and dumbbell bench presses share one saved rise. When opening an older profile, Platewise first looks for a measurement for your last selected barbell bench angle, then the original bench measurement, then any other saved bench rise. If you saved several measurements, your backup retains them.

The profile displays approximate shoulder-to-wrist and hip-to-ankle distances using [human segment proportions, Table 6-1](https://doras.dcu.ie/19487/1/Shaw_Voon_Wong_20130725140222.pdf#page=305). These are rough estimates. The height-based rise uses the separate example values below.

Choose **1 rep**, **1 set** or **Exercise** beside the comparison. Use **JSON with comparisons** on Energy for the same extra fields as `--equivalents --json -`. On Dumbbells, the exercise picker starts with curls. **Matching pair** counts both dumbbells moving once per rep.

### Example training block

For **125 to 225 lb on bench press**, the initial example uses three sets of five, Monday and Thursday, and four Ready visits before each 5 lb increase. With no repeats or cancellations, 20 increases take 80 successful visits. Visit 81 is the first attempt at the goal, roughly 40 weeks after the first workout. These are editable assumptions. Progress varies, and the calendar cannot predict when you will be ready.

- **Ready** counts when you complete the planned sets and reps at the planned weight with good form and 1 or 2 reps to spare. Enter the fewest reps completed across working sets. Log the goal as Ready to complete the block.
- **Repeat** restarts the ready count at that load. A different weight or missed sets or reps also restarts the count.
- **Skip date** moves the next visit without adding weight or resetting your count. Past unlogged dates fall away. The next visit uses your selected weekdays on or after today, the start date, and the day after the latest entry.
- The plan replays one entry per date from its start date. Choose a fresh start date for a new block. The last jump is shortened when needed. Calendar downloads are snapshots. Remove old events before importing a revised schedule.

**Plates for this plan** solves two separate problems for the exact working weights, including the start and goal. One list starts from scratch. The other credits your existing plates, including unmatched singles. It searches additional physical plate counts in ascending order, breaking ties by purchased weight. For this plan, any size in the bar unit listed in My rack may be purchased, even at zero on hand. The setup table switches between your rack plus additions and the minimum set. For 2.5 lb increases, add 1.25 lb plates to the list.

The example bench progression needs no additional plates with the default rack. From scratch, one 12-plate solution is two 45s, two 25s, two 10s, four 5s and two 2.5s. For a single 225 lb lift with a 45 lb bar, just four 45s suffice.

### Bar weights and nutrition

An exercise does not determine the weight of the equipment. Read the marking or weigh the empty bar. Confirm the sleeve space and equipment rating separately.

| Equipment | Examples |
|---|---|
| Straight bar for bench, squat, row, press or deadlift | 45 lb power bar or 20 kg (about 44.1 lb) |
| Lighter Olympic bar | 15 kg (about 33.1 lb) |
| EZ curl bar | 15 to 30 lb, with some rackable bars at 35 lb |
| Trap bar | The Rogue TB-2 weighs 60 lb |

Enter a 20 kg or 15 kg bar directly in kg to keep its exact nominal weight. Body weight accepts lb or kg. See [REP's bar guide](https://repfitness.com/blogs/guides/barbell-size-guide), [Rogue curl bars](https://www.roguefitness.com/weightlifting-bars-plates/barbells/specialty-barbells/curl-barbells) and [Rogue TB-2](https://www.roguefitness.com/rogue-tb-2-trap-bar).

For healthy exercising adults, the planner shows 1.4 to 2.0 g of total daily protein per kg and a reference target of 1.6 g/kg. At 80 kg this gives 112 to 160 g per day with 128 g as the reference. It applies on rest days too. Protein intake cannot guarantee a strength outcome. Follow your clinician's guidance for medical restrictions, recovery or a prescribed diet.

Sources include [ISSN on protein](https://pubmed.ncbi.nlm.nih.gov/28642676/), [Morton et al. on resistance training and lean mass](https://bjsm.bmj.com/content/52/6/376), [ACSM on progression](https://pubmed.ncbi.nlm.nih.gov/19204579/) and [ACSM's 2026 guidance](https://acsm.org/resistance-training-guidelines-update-2026/). The example schedule and the number of Ready visits are app settings.

### Privacy and limits

The app keeps your rack, personal settings, plans and logs in this browser's local storage when available. **Back up data** saves a plain JSON file for **Restore** on another device. This includes your profile, such as height, body weight and exercise defaults. Keep backups private. The theme preference is stored separately and excluded from backups. Energy exports can include body weight when you use the session estimate.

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

# Show the second page of reachable weights, 10 totals per page.
python3 bench_plates.py --max --all --page-size 10 --page 2

# Mix plate units and show every reachable total in kg.
python3 bench_plates.py --bar 20kg --plates "45lb:2,20kg:2,2.5:2" --unit kg --max --all

# List the 27 settings for a fully expanded PowerBlock EXP 90.
python3 bench_plates.py --dumbbell powerblock

# Find balanced loads and the plates for each end of a Yes4All dumbbell.
python3 bench_plates.py --dumbbell dwp2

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

## Mixed-unit racks

In **My rack**, use the marking on each plate. You can start with the lb, kg or Mixed example and edit it before saving. For example, enter `45lb:2,20kg:2,2.5:2` for one pair each of 45 lb, 20 kg and 2.5 lb plates. Set the bar separately to 20 kg. Switch the display between **lb** (default) and **kg** to change the totals while keeping the plate labels. A 45 lb plate needs another 45 lb plate as its match. A 20 kg plate weighs about 44.09 lb and forms a separate pair.

With that rack, **All Combos** finds eight totals. A few examples, rounded here to two decimals, show why the units matter.

| On each side of a 20 kg bar | Total in lb | Total in kg |
|---|---:|---:|
| Bare bar | 44.09 | 20.00 |
| 20 kg | 132.28 | 60.00 |
| 45 lb | 134.09 | 60.82 |
| 45 lb + 20 kg + 2.5 lb | 227.28 | 103.09 |

**Display and inputs.** Calculator, All Combos, Warm-up, Energy and Dumbbells share the display unit. For **Minimum set**, the required step is 5 lb when displaying lb and 2.5 kg when displaying kg. Training plan and Workout log use the bar's unit. Check your start, goal and jumps after changing the bar unit. Energy accepts loads in the selected display unit. Your body weight unit is independent.

In the terminal, `--unit kg` sets the output unit and the unit of bare target numbers. The bar and plate list always default to lb when a suffix is missing. Use `20kg` or `45lb` to make the original markings explicit. Plate sizes use increments of 0.25 in the marked unit.

```bash
# Same inventory, totals in lb by default.
python3 bench_plates.py --bar 20kg --plates "45lb:2,20kg:2,2.5:2" --max --all

# Find all setups for 60 kg and export the rack with totals in kg.
python3 bench_plates.py 60 --unit kg --bar 20kg --plates "45lb:2,20kg:2,2.5:2" --all --csv mixed.csv

# Use an explicit kg target while displaying totals in lb.
python3 bench_plates.py --warmup 60kg --bar 20kg --plates "45lb:2,20kg:2,2.5:2"

# Reuse the displayed full-rack total with both lb and kg plates on each side.
python3 bench_plates.py --warmup 103.0913 --unit kg --bar 20kg --plates "45lb:2,20kg:2,2.5:2"

# Find a set that covers every 2.5 kg step from a 20 kg bar.
python3 bench_plates.py --unit kg --bar 20kg --plates "20kg:2,10kg:2,5kg:2,2.5kg:2,1.25kg:2" --plan --max
```

The terminal prints converted rack totals to four decimal places. Use that displayed number for a lift or warm-up when it identifies one reachable total. The last command covers 20 through 97.5 kg, including every 2.5 kg step.

## Adjustable dumbbells

Choose [Dumbbells](https://platewise.energetickangaroo16.chatgpt.site/#dumbbells) or use `--dumbbell`. For loose plates with threaded collars, jump to [Spinlock dumbbells](#spinlock-dumbbells). For a pin or dial, choose one of the three selector presets below. Switch between **Per hand** and **Matching pair** to see a single dumbbell or two dumbbells at the same setting. Switching units converts the result and leaves the physical selector unchanged. The app converts the pair before rounding, so doubling the rounded per-hand value can differ by 0.01.

| Preset and manufacturer's guide | CLI name | Per hand | Settings | Maximum pair |
|---|---|---:|---:|---:|
| [PowerBlock EXP 90, Elite EXP weight chart](https://powerblock.com/pages/elite-exp-weight-range-guide/) | `powerblock` | 5-90 lb at Stage 3 | 27 | 180 lb |
| [SMRTFT NUOBELL 80](https://smrtft.com/products/nuobell-80lb-tactical) | `nuobell80` | 5-80 lb by 5 lb | 16 | 160 lb |
| [NUOBELL 232](https://global.nuoathletics.com/products/nuobell-232) | `nuobell32` | 2-32 kg by 2 kg | 16 | 64 kg |

Choose **View photo** to enlarge the selected model. The app includes product photos from [PowerBlock (Elite EXP 90)](https://powerblock.com/products/elite-exp-adjustable-dumbbells), [SMRTFT (NUOBELL 80 lb)](https://smrtft.com/products/nuobell-80lb-matt-black) and [NUO Athletics (NUOBELL 32 kg)](https://global.nuoathletics.com/products/nuobell-232).

```bash
# PowerBlock defaults to Stage 3. Select an earlier expansion as needed.
python3 bench_plates.py --dumbbell powerblock --stage 1
python3 bench_plates.py --dumbbell powerblock --stage 2 --unit kg
python3 bench_plates.py --dumbbell powerblock --stage 3 --csv powerblock.csv

# Fixed selectors have no expansion stage.
python3 bench_plates.py --dumbbell nuobell80 --json -
python3 bench_plates.py --dumbbell nuobell32 --unit kg
```

### PowerBlock EXP 90

This preset uses the Elite EXP weight chart. Check the model and chart on your handle, since PowerBlock sells several different EXP lines. Each fully expanded dumbbell has a 5 lb handle, two removable 2.5 lb adders and eight 10 lb blocks. Calculate the load per hand as `5 + 10 * blocks + 2.5 * adders`.

| Stage | Blocks available | Per hand | Unique weights |
|---|---:|---:|---:|
| 1 | 0-4 | 5-50 lb | 15 |
| 2 | 0-6 | 5-70 lb | 21 |
| 3 | 0-8 | 5-90 lb | 27 |

Find the selected block row and the number of adders in the handle. Each cell is **lb per hand**.

| Selector | 0 adders | 1 adder | 2 adders |
|---|---:|---:|---:|
| Handle only | 5 | 7.5 | 10 |
| Block 1 | 15 | 17.5 | 20 |
| Block 2 | 25 | 27.5 | 30 |
| Block 3 | 35 | 37.5 | 40 |
| Block 4 | 45 | 47.5 | 50 |
| Block 5 | 55 | 57.5 | 60 |
| Block 6 | 65 | 67.5 | 70 |
| Block 7 | 75 | 77.5 | 80 |
| Block 8 | 85 | 87.5 | 90 |

For example, Block 4 with one adder gives **47.5 lb per hand** and **95 lb for the pair**. At Stage 3, the eight missing 2.5 lb steps per hand are **12.5, 22.5, 32.5, 42.5, 52.5, 62.5, 72.5 and 82.5 lb**. The two adders together add 5 lb, so there is a 5 lb jump to the next block with no adders.

### Spinlock dumbbells

Open [Dumbbells > Spinlock](https://platewise.energetickangaroo16.chatgpt.site/#spinlock) to start with the Yes4All DWP2. Choose a kit and a weight. The interactive diagram shows how to load one dumbbell. Product photos are linked where available. Use the plate markings and handle weight on your own kit if they differ from the example.

1. **Handle** is the weight of one empty handle with both collars. Weigh these three pieces together to replace the nominal value.
2. **Plates** counts every loose plate allocated to **one dumbbell, both ends combined**. For a matched pair, split your kit evenly between the two handles first. For example, 16 five-pound plates in the box become `5lb:8` per handle, giving up to four on each end. This list is independent of **My rack**.
3. **Results** show every balanced setup. Repeat the displayed recipe on both ends. A leftover single of any size stays off the handle. Pair totals assume the same setup on each dumbbell. The single DL2Z has no pair total.

All numbers in this table are in **lb**. Plate entries give **count x size** for one handle. The handle column includes the nominal allowance for both collars.

| Kit | CLI name | Handles | Handle | Plates per handle | Reachable per hand |
|---|---|---:|---:|---|---|
| Yes4All D2CL, 40 lb | `d2cl` | 2 | 4 | 2 x 5, 2 x 3 | 4, 10, 14, 20 |
| Yes4All 40 lb, alternate | `d2cl-alt` | 2 | 5 | 2 x 5, 2 x 2.5 | 5, 10, 15, 20 |
| Yes4All D8UJ, 50 lb | `d8uj` | 2 | 4 | 2 x 7.5, 2 x 3 | 4, 10, 19, 25 |
| Yes4All D1IB, 60 lb | `d1ib` | 2 | 4 | 2 x 8, 2 x 5 | 4, 14, 20, 30 |
| Yes4All DL2Z, 52.5 lb | `dl2z` | 1 | 5 | 8 x 5, 2 x 2.5, 2 x 1.25 | 5-52.5 by 2.5 |
| Yes4All DWP2, 105 lb | `dwp2` | 2 | 5 | 8 x 5, 2 x 2.5, 2 x 1.25 | 5-52.5 by 2.5 |
| Yes4All 5ZWZ, 105 lb | `5zwz` | 2 | 5 | 8 x 5, 2 x 2.5, 2 x 1.25 | 5-52.5 by 2.5 |
| Yes4All 200 lb | `yes4all200` | 2 | 5 | 8 x 10, 2 x 5, 2 x 2.5 | 5-100 by 5 |
| Gold's Gym cast 40 lb | `golds40` | 2 | 3 | 2 x 6, 2 x 2.5 | 3, 8, 15, 20 |

For **37.5 lb per hand** on the DWP2, put three 5 lb plates and one 1.25 lb plate on each end. The calculation is `5 + 2 * (3 * 5 + 1.25) = 37.5` lb. Both dumbbells together weigh 75 lb.

```bash
# Compare the two 40 lb Yes4All kits and the Gold's Gym cast kit.
python3 bench_plates.py --dumbbell d2cl
python3 bench_plates.py --dumbbell d2cl-alt
python3 bench_plates.py --dumbbell golds40

# Some 50 lb kits shipped with 8 lb plates in place of 7.5 lb plates.
python3 bench_plates.py --dumbbell d8uj --plates "8lb:2,3lb:2"

# Use a measured handle with collars and keep the preset plate counts.
python3 bench_plates.py --dumbbell d1ib --handle 3.85lb --unit kg

# Compare the single 52.5 lb kit with a pair and export all plate recipes.
python3 bench_plates.py --dumbbell dl2z --json -
python3 bench_plates.py --dumbbell 5zwz --csv pair.csv

# Replace the plates for one handle and mix units.
python3 bench_plates.py --dumbbell dwp2 --handle 2kg --plates "5kg:2,5lb:2,1.25kg:2" --unit kg

# Save a dark chart, CSV and JSON for the 200 lb kit. Requires Matplotlib.
python3 bench_plates.py --dumbbell yes4all200 --dark --report spinlock-report
```

`--handle` accepts up to four decimal places. `--plates` replaces the entire list for one handle. Use `size:count` with sizes in quarter-unit steps. Both options default to lb without a suffix. The display unit does not change the physical equipment. Spinlocks list every setup automatically. Check plate fit, available sleeve length and the manufacturer's limits separately.

#### Component sources and variants

- [Yes4All kit contents](https://www.walmart.com/ip/162392017) and [handle weights with collars](https://www.upexercise.com/yes4all-adjustable-dumbbells-50-00-pounds/) cover the classic kits. The [model list](https://manuals.plus/m/038f5d11a95d0c2d1829504a743480310fc018c805d5d6036d7b284660f73177) identifies the older product codes. The D8UJ with 8 lb plates reaches 26 lb per hand if the handle and collars weigh 4 lb.
- [Yes4All's alternate 40 lb configuration](https://sportinggoods.yes4all.com/dumbbell) lists 2.5 lb and 5 lb plates. Its 5 lb base is inferred from the kit total. `d2cl-alt` is a Platewise label for this variant.
- [Yes4All 5ZWZ](https://www.lowes.com/pd/Yes4All-105-lb-Cast-Iron-Adjustable-Dumbbell-Set-with-Connectors-and-Weight-Plates/105706504) uses the standard 105 lb pair as its starting inventory. Any connector for joining the dumbbells is excluded.
- The [Gold's Gym cast set box](https://i.ebayimg.com/images/g/kxgAAeSwJr1pYWTS/s-l1600.webp) for [RSWB-GG040T-2](https://simaro.co/gold-s-gym-ajustable-elenco-conjunto-de-mancuernas-40-lbs) lists two 3 lb handles, four spin-lock collars, four 6 lb plates and four 2.5 lb plates. Those handles and plates already total 40 lb. The preset uses 3 lb as the base because the package gives no separate collar mass. The vinyl set uses different components.

**Missing a model?** Email [bhbmaster@gmail.com](mailto:bhbmaster@gmail.com?subject=Platewise%20preset%20request) with the model, units and a link to its weight chart or parts list, or [submit a pull request](https://github.com/bhbmaster/bench-plate-calculator/compare) to the [GitHub repository](https://github.com/bhbmaster/bench-plate-calculator). See [CONTRIBUTING.md](CONTRIBUTING.md) for how to add a preset.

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

**Energy** and `--work` estimate the mechanical work of raising the load in joules (J). Enter the total weight, including the bar, and the vertical rise of the weight in one rep. For a curved path such as a curl, measure the height difference between the bottom and top. The calculation is independent of your rack. For an estimate of the energy your body uses over a full workout, see [Optional session calories](#optional-session-calories).

```bash
# Three sets of eight at 125 lb and 225 lb, with the same rise.
python3 bench_plates.py --work 125 --compare 225 --travel 18 --reps 8 --sets 3

# A shorter rise, fractional load and no comparison.
python3 bench_plates.py --work 52.5 --travel 12.5 --reps 10 --sets 4 --json -

# Compare an 80 kg lift with a 125 lb lift and display both loads in kg.
python3 bench_plates.py --work 80kg --compare 125lb --unit kg
```

| Load | Work per rep | Work per set | Work over 3 sets | Volume |
|---:|---:|---:|---:|---:|
| 125 lb | 254.22 J | 2,033.73 J | 6,101.18 J | 3,000 lb |
| 225 lb | 457.59 J | 3,660.71 J | 10,982.13 J | 5,400 lb |

The first example raises each load a cumulative 10.973 m over 24 reps. The [gravitational potential energy equation](https://openstax.org/books/college-physics-2e/pages/7-3-gravitational-potential-energy) gives positive work per rep in joules as `(lb * 0.45359237) * 9.80665 * (inches * 0.0254)`. Multiply by reps for one set, then by sets for the total. Volume is `lb * reps * sets`. This model excludes lowering the load and moving your body. The joules alone cannot determine calorie burn.

`--work` and `--compare` accept total loads up to the equivalent of 10,500 lb. `--reps` and `--sets` default to 8 and 3 and each accept integers from 1 to 1,000. The terminal takes settings from the command line each time. It has no access to the browser profile.

### Vertical rise by exercise

Use a measured rise for the best estimate. If you leave it blank, Platewise starts with an example for the exercise and scales it using `reference rise * height in inches / 70`. This is a rough illustration. Two people of the same height can have different limb lengths, ranges of motion and lifting techniques.

| Exercise | CLI `--exercise` | Reference rise at 70 in |
|---|---|---:|
| Bench press | `bench` (default) | 18 in |
| Back squat | `squat` | 22 in |
| Deadlift | `deadlift` | 22 in |
| EZ-bar curl | `curl` | 16 in |
| Overhead press | `press` | 22 in |
| Barbell row | `row` | 14 in |
| Trap bar deadlift | `trap` | 20 in |
| Front squat | `front` | 22 in |
| Hip thrust | `hip` | 12 in |
| Custom lift | `custom` | 18 in |

**Bench press** uses one calculation for every bench angle. Raising the same load the same vertical distance gives the same upward work per rep. The angle can [change which muscles work hardest](https://pubmed.ncbi.nlm.nih.gov/36026487/), and calories burned can vary. If your range of motion changes, enter your measured vertical rise.

```bash
# At 72 inches tall, the example squat rise is about 22.63 inches.
python3 bench_plates.py --work 100kg --unit kg --exercise squat --height-in 72 --reps 6 --sets 4

# Specify height in centimeters instead.
python3 bench_plates.py --work 50 --exercise curl --height-cm 180 --reps 10

# A measured 15.5-inch rise takes precedence over the height estimate.
python3 bench_plates.py --work 50 --exercise curl --height-cm 180 --travel 15.5 --reps 10

# Use a measured bench press rise of 17.5 inches.
python3 bench_plates.py --work 125 --exercise bench --travel 17.5
```

Use either `--height-in` (24-120 inches) or `--height-cm` (60.96-304.8 cm), or omit both for the 70-inch reference height. `--travel` is always in inches, must be positive and can be up to 200 inches.

### Energy equivalents

Use the arrows to browse comparisons for **one rep**, **one set** and **the whole exercise** (all sets of the selected lift). Each comparison divides the mechanical work in joules by the energy of one example. Platewise skips comparisons below one whole example and shows the largest qualifying energy per example first. Terminal text shows the top match in each category by default.

```bash
# List all qualifying equivalents for the primary load.
python3 bench_plates.py --work 225 --reps 8 --sets 3 --equivalents

# Include the equivalent values in JSON.
python3 bench_plates.py --work 225 --equivalents --json -
```

For example, a 10 W light uses 600 J in one minute. At 225 lb with an 18-inch rise, one rep takes 457.59 J of mechanical work, so that comparison stays hidden. Eight reps take 3,660.71 J, so the light appears at **6.10 minutes** per set. The comparisons use rated input power for appliances. They do not estimate calories burned or include the energy of lowering the weight.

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

# Chart the single and paired dumbbell weights for every selector setting.
python3 bench_plates.py --dumbbell powerblock --stage 3 --dark --report dumbbell-report
```

The rack report includes `combinations.csv`, `loads.json`, `overview.png` and `barbells-001.png` onward, with up to 12 weights per page. A purchase report includes `loading-guide.csv`, `purchases.json`, `loading-guide.png` and `minimum-purchase.png`. Explicit output flags override the corresponding report defaults. An explicit `--graph` draws just the chosen targets instead of paginating every weight.

Warm-up reports contain `warmup.csv`, `warmup.json` and `warmup.png`. Energy reports use `work.csv`, `work.json` and `work.png`. If a session estimate is included, the CSV records it on the primary work row only. The graph shows joules.

Dumbbell reports include `dumbbells.csv`, `dumbbells.json` and `dumbbells.png`. CSV has one row per selector setting or balanced spinlock setup. A weight with multiple setups appears on multiple rows. The pair column is blank for a single-handle kit.

## JSON and cross-checks

```bash
# Machine-readable output on stdout.
python3 bench_plates.py --json -
python3 bench_plates.py --plan 225 300 --json -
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
| Warm-up | `target_lb` is the final load. Each `warmup` row includes the nominal `percent`, actual `total_lb` and one `per_side` count vector. `remove_lb` and `add_lb` list individual plate weights in the order to move them on each side. |
| Barbell modes with kg | Any kg bar, kg plate size or kg output uses `unit` for results and preserves the original markings in `bar` and `sizes` (e.g. `"20kg"`). Numerical fields are `total`, `target`, `goal` and `through` as applicable. Warm-up `remove` and `add` list plate markings. |
| Selector dumbbells | `model`, `name`, `stage`, `unit` and `native_unit` identify the preset and units. Each `settings` row includes `selector`, `blocks`, `adders`, `per_hand` and `pair`. The `missing` list gives per-hand gaps in the output unit. NUOBELL uses `null` for stage, blocks and adders. |
| Spinlock dumbbells | `handles` counts supplied handles. `handle` includes collars. `sizes` and `counts` describe the inventory for one dumbbell. Each `settings` row groups every `per_side` count vector for one `per_hand` load. The `pair` value is `null` for one handle. |
| Energy | `work` and optional `comparison` contain `total_lb`, `travel_in`, `reps`, `sets`, `joules_per_rep`, `joules_per_set`, `joules_total`, `volume_lb` and `distance_m`. The CLI adds `total_kg` and `volume_kg` for kg output. Optional `session` contains `minutes`, `body_kg`, `mets` and `gross_kcal`. |
| Energy equivalents | Add `--equivalents` to `--work` to include `equivalents.rep`, `equivalents.set` and `equivalents.exercise` in JSON. Each list contains a `label`, `joules` per example and `count` for the primary load. |

Spinlock `missing` lists gaps starting at the handle weight, in steps of the greatest common divisor of the available plate-pair weights. For example, paired 3 lb and 5 lb plates add 6 and 10 lb, so the gap check uses 2 lb steps. An empty list means every step is covered. The list is `null` for mixed plate units or more than 5,000 intervals. The actual setups are still listed.

The tests execute the JavaScript embedded in the app and compare it with the Python process. They check parsed JSON, byte-for-byte CSV, all 104 default purchase goals, mixed racks, selector settings, spinlock presets and overrides, odd counts, gaps, quarter-pound plates and invalid inputs. They also check warm-up rounding and plate changes, work at two loads and session estimates in both weight units. Extra tests cover the browser-only training, nutrition, shopping, log and export logic using a small DOM adapter. No npm packages or Matplotlib are required for the test suite.

## Find every combination for a rack

The default rack makes **104 weights from 45 to 560 lb** in 5 lb steps, with **576 balanced setups**. The two ways to load 65 lb, for example, are one 10 or two 5s on each side.

### Terminal paging

Terminal text shows all selected results by default. Use `--page-size N` to show the first page, then add `--page N` to select another page, starting at 1. `--page-size all` restores the full list. Paging applies only to terminal text. CSV, graphs, reports and JSON, including `--json -`, still cover the full selection.

```bash
# Weights 11-20 of the 104 default totals, including every matching setup.
python3 bench_plates.py --max --all --page-size 10 --page 2

# The first five dumbbell loads, with the complete inventory exported to CSV.
python3 bench_plates.py --dumbbell dwp2 --page-size 5 --csv dumbbells.csv

# Show all warm-up steps.
python3 bench_plates.py --warmup 225 --page-size all
```

For barbell and spinlock loads, each weight counts once even if it has several plate setups. The other lists count purchase goals, warm-up steps or dumbbell selector settings. Use `--all` in barbell mode to expand every matching setup, and `--max` to include every reachable weight.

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

With the default rack and lb output, running without targets shows 225 and 300 lb. With a custom rack or bar it shows the minimum and maximum attainable totals. Bar and plate inputs support quarter-unit increments in lb or kg. An odd leftover plate cannot form a pair. Limits reflect plate inventory only.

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

Each goal must be a whole number of steps above the bar, with steps of 5 lb by default or 2.5 kg for `--unit kg`. Here `--plates` sets the maximum number of each size available to buy. The calculator considers goals independently. For the default rack, the four 14-plate options for a 300 lb goal cover every step through 300, 310, 320 or 330 lb.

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
| `--max` | Select every reachable total | Use the highest goal with every step covered |
| `--all` | Every setup for the requested lifts | Every minimum-count purchase for each goal |
| `--graph` | A drawing of the loaded bar for each target | A loading guide for every step |
| `--overview` | Minimum plates loaded and number of setups at each weight | Minimum plates to own for continuous coverage up to each weight |
| `--csv` | Every reachable weight and setup | One loading recipe per step for each selected purchase |
| `--json` | All per-side vectors in order | Every tied minimum set with coverage limits |
| `--report` | CSV, JSON, overview and diagrams for all weights | CSV, JSON, purchase chart and loading guide |

Use **one** of `--plan`, `--warmup`, `--dumbbell` or `--work`, or omit all four for loading mode. Positional targets, `--all`, `--max` and `--overview` apply only to loading and purchase modes. All modes support `--graph`, `--csv`, `--json` and `--report`.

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
3. Starting at the bar, advance by the selected step (5 lb or 2.5 kg) until the first missing total. A purchase qualifies only if this continuous range reaches the goal.
4. Keep every qualifying set with the lowest number of physical plates. Sort ties by total weight purchased. For each row of the guide, run the loading calculation on the chosen set.

For example, two pairs of 45s make a 225 lb lift with a 45 lb bar, but they leave 50 lb unreachable. With the 12-plate purchase, 225 lb uses 45 + 25 + 10 + 5 + 5 per side.

## How the loading calculation works

1. **Required weight per side.** Subtract the bar from the target and divide by two. For 300 lb, each side needs `(300 - 45) / 2 = 127.5` lb.
2. **All setups and attainable weights.** For a size with `n` plates, each side can take any count from zero through `n // 2`. Use `itertools.product` over these ranges. For each count vector, compute `total = bar + 2 * sum(size * count)`, then group vectors by total. Both calculators count integer units of 1/400,000,000 kg so quarter-pound and quarter-kilogram sizes add exactly. One pound is 0.45359237 kg. Swapping the order of plates on a sleeve counts as the same setup.
3. **Minimum number of plates.** For each target, sort its group by the sum of its per-side counts. Twice the smallest sum is the minimum on the whole bar. Equal minima prefer the setup with more of the heaviest plate, then the next heaviest. The CSV marks every tied minimum. Checking all feasible setups handles cases where trying the heaviest plate first leaves an impossible remainder.
4. **Combination counts and limits.** A group's length is the number of ways to make its weight. The smallest and largest keys in the mapping give the empty-bar and fully loaded totals. For the default rack, the product of the six range lengths is `4 * 2 * 3 * 3 * 4 * 2 = 576` setups. They produce 104 distinct weights from 45 to 560 lb.
5. **Graphs.** `--graph` draws one bar per target using its minimum setup and labels each physical plate. `--overview` plots the minimum plate count and number of combinations against each attainable total. The CSV uses the same groups and records the per-side count of every size.

The search examines one vector per possible matched setup and keeps every vector for reporting. It is intended for individual racks. Runtime and memory grow with the product of the per-size choices.

## License

Platewise is released under the [MIT License](LICENSE). See [CONTRIBUTING.md](CONTRIBUTING.md) to contribute.
