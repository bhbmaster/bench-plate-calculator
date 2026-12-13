# Platewise | Bench plate calculator

Use the **single-file app** or **Python terminal calculator** to explore a barbell rack or adjustable dumbbells. Mix [lb and kg plates](docs/mixed-units.md) on one bar or look up [dumbbell settings](docs/dumbbells.md) for one hand and a matched pair. Barbell totals include the empty bar.

## TL;DR

- **See every combination your rack can make.** Open [All Combos](https://platewise.energetickangaroo16.chatgpt.site/#combos), no goal needed. It lists every reachable barbell weight and every balanced way to load it. The example rack makes **104 weights from 45 to 560 lb, with 576 balanced setups**. Tap any setup to see it on the bar, or export the whole list as CSV or JSON.
- **Load one lift.** Calculator gives the fewest plates for any total and saves a setup diagram.
- **Buy a rack from scratch.** In [Range Planner](https://platewise.energetickangaroo16.chatgpt.site/#range-planner), choose the lb and kg sizes you can buy and enter your range and increment. With a 45 lb bar and the default lb sizes, 12 plates cover all 37 totals from 45 to 225 lb in 5 lb steps.
- **Plan and train.** Follow a warm-up plate by plate, estimate the work of a lift and keep a training plan and log.
- **Dumbbells too.** PowerBlock, NUOBELL and Spinlock kits, per hand or as a matched pair.
- **Runs anywhere.** One offline HTML file, or `python3 bench_plates.py` with only the standard library.

```bash
# Every way to load every weight on the default rack, in the terminal.
python3 bench_plates.py --max --all
```

![A setup card exported from the app for 300 lb, with two 45s, a 35 and a 2.5 on each side](examples/300-lb.svg)

## Learn the algorithms in Python

Start with the [step-by-step video lesson and Python lab](videos/). Watch two ways to load 65 lb, follow each loop, and then see how grouping, subset sum and knapsack change the search. The 16-minute walkthrough includes worked examples and pauses to try them. An 8-minute review covers the same ideas at a faster pace.

## Get started

- **Live app** - [All Combos](https://platewise.energetickangaroo16.chatgpt.site/#combos) shows every reachable barbell weight without a goal. Try [Dumbbells](https://platewise.energetickangaroo16.chatgpt.site/#dumbbells), [Spinlock](https://platewise.energetickangaroo16.chatgpt.site/#spinlock), [Warm-up](https://platewise.energetickangaroo16.chatgpt.site/#warmup) or [Energy in dark mode](https://platewise.energetickangaroo16.chatgpt.site/?theme=dark#energy).
- **Browser** - [Download index.html](https://raw.githubusercontent.com/bhbmaster/bench-plate-calculator/main/index.html) and open the saved file in a modern browser. If the link displays code, use Save As or the download button on [the file page](index.html). Calculations, charts, interactive diagrams and selector dumbbell photos work offline. Spinlock photos and source links require an internet connection.
- **Terminal** - See the [CLI guide](docs/cli.md#cli-quick-start) for calculations, JSON, CSV and graphs.

To shop for plates, start with **Range Planner**. To load a bar with plates you already own, start with **My rack**. Enter your plates (count both sides), save the rack and set the bar weight. For adjustable dumbbells, go straight to **Dumbbells**. Each tab explains when to use it, what to enter and how to read the result, with a worked example. The [app guide](docs/app.md) covers each view, personal settings, the training plan, backups and limits.

## All Combos: every combination on your rack

**All Combos** answers "what can I make with what I own?" without asking for a target.

- **All combinations** starts with **Use full range** checked. Expand any reachable total or select a chart bar to see every setup. Uncheck the box to set an upper limit. With the example rack, a 300 lb limit shows 52 weights and 288 setups.
- **Minimum set** finds the smallest subset of your current rack for every 5 lb or 2.5 kg step from the bare bar, and compares goals such as `225, 300`.
- Both views recalculate when you change the bar or rack, and gaps are handled. A 45 lb bar with four 45 lb plates lists 45, 135 and 225 lb.

The terminal does the same with `--max --all`, `--csv` and paging. See [Find every combination for a rack](docs/all-combos.md).

![Terminal output showing the first weights in the full range, seven setups for 225 lb, and purchase plans for 225 and 300 lb](examples/terminal-output.png)

## More features

### Fewest plates for a lift

`python3 bench_plates.py 225 300` gives the minimum setup for each total. Add `--all` for every setup. See [Calculate individual lifts](docs/cli.md#calculate-individual-lifts).

![Minimum setups for 225 lb and 300 lb](examples/225-and-300.png)

### Plan a purchase

Four 45 lb plates and a 45 lb bar give you 225 lb, but how would you load 50 lb? [Range Planner](docs/app.md#range-planner) checks every requested weight. If your store has no 15 lb plates, tap **15** in the lb group to exclude them. You can also type comma-separated lists, [mix lb and kg plates](docs/mixed-units.md#shopping-for-a-mixed-rack) and show totals in either unit or both. **Save as Rack** replaces your inventory with the recommendation.

In the terminal, `--range 45 225 --increment 5` designs a new rack. Add `--shop-lb` or `--shop-kg` to choose sizes. To compare goals using the sizes and quantities in your inventory, use `--plan 225 300`. See [Plan a purchase](docs/cli.md#plan-a-purchase) and [how the search works](docs/how-it-works.md).

![Minimum number of plates needed to cover every 5 lb step](examples/minimum-purchase.png)

![Weight by weight loading guide for both recommended sets](examples/loading-guide.png)

### Warm-up, energy and volume

**Warm-up** shows which plates to change on each side from the bare bar to your working weight. **Energy** estimates the mechanical work of a lift in joules, compares two loads and offers everyday energy equivalents. See [Warm-up, energy and volume](docs/warmup-and-energy.md).

[![Platewise in dark mode comparing work at 225 lb and 125 lb over three sets of eight](examples/platewise-dark.jpg)](https://platewise.energetickangaroo16.chatgpt.site/?theme=dark#energy)

### Dumbbells and mixed units

Look up every setting on a PowerBlock EXP 90 or NUOBELL, or every balanced load on a Spinlock kit. Mix lb and kg plates on one bar and switch the display unit. See [Adjustable dumbbells](docs/dumbbells.md) and [Mixed-unit racks](docs/mixed-units.md).

## CLI quick start

Run these commands from the project directory with Python 3.10 or newer. Calculations, JSON and CSV use only the standard library. Graphs need Matplotlib 3.6 or newer.

```bash
python3 bench_plates.py --help                 # all options, units and examples
python3 bench_plates.py --max --all            # every combination at every weight
python3 bench_plates.py --csv combinations.csv # export every balanced setup
python3 bench_plates.py 225 --all              # every way to load 225 lb
python3 bench_plates.py --range 45 225 --increment 5  # one set for all 37 totals
python3 bench_plates.py --plan 225 300         # smallest subset of the rack for each goal
python3 bench_plates.py --warmup 225           # plate changes on the way to 225 lb
python3 bench_plates.py --dumbbell powerblock  # all 27 PowerBlock EXP 90 settings
python3 bench_plates.py --work 125 --compare 225
```

The example rack has six 45s, two 35s, four 25s, four 10s, six 5s and two 2.5s. Range Planner uses its own catalog. The CLI defaults to a 45 lb bar, or a 20 kg bar for `--range` with `--unit kg`.

## Documentation

| Guide | What it covers |
|---|---|
| [App guide](docs/app.md) | Every view, paging, personal settings, the training plan, bar weights, nutrition, privacy and limits |
| [All combinations (CLI)](docs/all-combos.md) | Paging, the full range in the terminal and CSV export of every reachable weight |
| [CLI guide](docs/cli.md) | Quick start, reports, JSON, single lifts, purchase planning, graphs and CSV |
| [Mixed-unit racks](docs/mixed-units.md) | lb and kg plates on one bar, display units and terminal input |
| [Adjustable dumbbells](docs/dumbbells.md) | Selector presets, PowerBlock chart, Spinlock kits and sources |
| [Warm-up, energy and volume](docs/warmup-and-energy.md) | Warm-up stages, work in joules, vertical rise, equivalents and session calories |
| [How it works](docs/how-it-works.md) | The purchase search and loading calculation |

## Tests

The parity tests run the JavaScript embedded in the app against the Python CLI. They need Node.js 18+ and Python 3.10+ and no npm packages or Matplotlib.

```bash
node --test test_parity.mjs
```

**Missing a dumbbell model?** See [how to request or add a preset](docs/dumbbells.md#component-sources-and-variants). New presets need both implementations and a parity test. See [CONTRIBUTING.md](CONTRIBUTING.md) for the steps.

## License

Platewise is released under the [MIT License](LICENSE).
