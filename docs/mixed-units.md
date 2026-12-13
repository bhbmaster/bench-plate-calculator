# Mixed-unit racks

[Back to the README](../README.md)

## Mixed-unit racks

In **My rack**, use the marking on each plate. You can start with the lb, kg or Mixed example and edit it before saving. For example, enter `45lb:2,20kg:2,2.5:2` for one pair each of 45 lb, 20 kg and 2.5 lb plates. Set the bar separately to 20 kg. Switch the display between **lb** (default) and **kg** to change the totals while keeping the plate labels. A 45 lb plate needs another 45 lb plate as its match. A 20 kg plate weighs about 44.09 lb and forms a separate pair.

With that rack, **All Combos** finds eight totals. A few examples, rounded here to two decimals, show why the units matter.

| On each side of a 20 kg bar | Total in lb | Total in kg |
|---|---:|---:|
| Bare bar | 44.09 | 20.00 |
| 20 kg | 132.28 | 60.00 |
| 45 lb | 134.09 | 60.82 |
| 45 lb + 20 kg + 2.5 lb | 227.28 | 103.09 |

**Display and inputs.** Calculator, All Combos, Range Planner, Warm-up, Energy and Dumbbells share the display unit. Training plan and Workout log use the bar's unit. Check your start, goal and jumps after changing the bar unit. Your body weight unit is independent.

**Planning a purchase.** **All Combos / Minimum set** uses your existing rack and checks 5 lb or 2.5 kg steps from the bare bar. [Range Planner](app.md#range-planner) designs a new rack. The display unit selects the plate catalog for the entire purchase, even if your saved rack mixes units or the bar uses another unit.

For example, a 20 kg bar displays as 44.0925 lb. Enter 44.0925 to 49.0925 by 5 lb. The planner uses the exact mass of the bar and adds one pair of 2.5 lb plates to reach the second target. To buy kg plates, switch **Totals** to **kg**.

In the terminal, `--unit kg` sets the output unit and the unit of bare target numbers. Explicit bar and plate inputs without a suffix default to lb. Omitting `--bar` entirely uses a 20 kg bar for `--range` with `--unit kg`, and a 45 lb bar otherwise. Use `20kg` or `45lb` to make the original markings explicit. Plate sizes use increments of 0.25 in the marked unit.

```bash
# Same inventory, totals in lb by default.
python3 bench_plates.py --bar 20kg --plates "45lb:2,20kg:2,2.5:2" --max --all

# Find all setups for 60 kg and export the rack with totals in kg.
python3 bench_plates.py 60 --unit kg --bar 20kg --plates "45lb:2,20kg:2,2.5:2" --all --csv mixed.csv

# Use an explicit kg target while displaying totals in lb.
python3 bench_plates.py --warmup 60kg --bar 20kg --plates "45lb:2,20kg:2,2.5:2"

# Reuse the displayed full-rack total with both lb and kg plates on each side.
python3 bench_plates.py --warmup 103.0913 --unit kg --bar 20kg --plates "45lb:2,20kg:2,2.5:2"

# Buy lb plates for a 20 kg bar using its displayed weight.
python3 bench_plates.py --bar 20kg --unit lb --range 44.0925 49.0925 --increment 5

# Find a subset of the given rack that covers every 2.5 kg step from a 20 kg bar.
python3 bench_plates.py --unit kg --bar 20kg --plates "20kg:2,10kg:2,5kg:2,2.5kg:2,1.25kg:2" --plan --max
```

The terminal prints converted rack totals to four decimal places. Use that displayed number for a lift or warm-up when it identifies one reachable total. The last command covers 20 through 97.5 kg, including every 2.5 kg step.
