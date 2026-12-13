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

**Display and inputs.** Calculator, All Combos, Warm-up, Energy and Dumbbells share the display unit. Range Planner lets you display results in a different unit from your targets. Training plan and Workout log use the bar's unit. Check your start, goal and jumps after changing the bar unit. Your body weight unit is independent.

## Shopping for a mixed rack

[Range Planner](app.md#range-planner) designs a new rack from the sizes you select. For example, set a 45 lb bar, choose lb targets and open **Enter sizes manually**. Enter `1,5,10` in the lb box and `20` in the kg box. Set the minimum to `133.1849`, maximum to `153.1849` and increment to `10`. Choose **Both** under **Results in**.

| Total in lb | Total in kg | Load on each side |
|---:|---:|---|
| 133.1849 | 60.4117 | 20 kg |
| 143.1849 | 64.9476 | 20 kg + 5 lb |
| 153.1849 | 69.4835 | 20 kg + 5 lb + 5 lb |

Buy **two 20 kg plates and four 5 lb plates**. A pair of 5s and a pair of 10s would also cover the two increases, but buying two pairs of 5s weighs less. You can switch the results to lb or kg without changing the shopping list.

Why enter four decimal places? A pair of 20 kg plates adds about 88.1849 lb. The planner matches each requested total to four decimal places and keeps the exact masses for the calculations. Entering 133 lb would ask for a different lift.

Those sizes cannot cover 45 to 225 lb by 5. The first gap is **50 lb**. A matching pair of 1 lb plates adds 2 lb, so those pairs alone cannot add 5 lb. Every other pair adds more than 5 lb. Enable **2.5 lb** to fill that gap.

The bar can also use a different unit. A 20 kg bar displays as 44.0925 lb. With 2.5 lb plates selected, enter 44.0925 to 49.0925 by 5 lb. The planner uses the exact mass of the bar and adds one pair of 2.5 lb plates to reach the second target.

## Terminal examples

In the terminal, `--unit kg` sets the default output unit and the unit of bare target numbers. For `--range`, use `--results-unit` to override the display. Each shopping list uses its own marked unit. Explicit bar and inventory inputs without a suffix default to lb. Omitting `--bar` entirely uses a 20 kg bar for `--range` with `--unit kg`, and a 45 lb bar otherwise.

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

# Reproduce the mixed purchase above. The targets remain in lb.
python3 bench_plates.py --bar 45lb --range 133.1849 153.1849 --increment 10 \
  --shop-lb 1,5,10 --shop-kg 20 --results-unit both

# Find a subset of the given rack that covers every 2.5 kg step from a 20 kg bar.
python3 bench_plates.py --unit kg --bar 20kg --plates "20kg:2,10kg:2,5kg:2,2.5kg:2,1.25kg:2" --plan --max
```

The terminal prints converted rack totals to four decimal places. Use that displayed number for a lift or warm-up when it identifies one reachable total. The last command covers 20 through 97.5 kg, including every 2.5 kg step.
