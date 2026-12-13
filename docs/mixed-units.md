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

**Planning a purchase.** For **Minimum set**, the required step is 5 lb when displaying lb and 2.5 kg when displaying kg. In [Range Planner](app.md#range-planner), enter both endpoints and your own increment in the displayed unit. A converted minimum can use the displayed four-decimal value if it identifies a single load. The planner adds each increment to the exact mass. For example, a 20 kg bar displays as 44.0925 lb. Adding one pair of 2.5 lb plates gives 49.0925 lb.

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
