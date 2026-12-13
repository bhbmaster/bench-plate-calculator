# Using the Platewise app

[Back to the README](../README.md)

## Use the app

Every tab starts with a guide explaining when to use it, what to enter and how to read the result. Each includes an example. For barbells, start with **My rack**. Change the sizes, units and counts or paste `45:6,35:2,25:4,10:4,5:6,2.5:2` and choose **Apply to list**, then **Save rack**. Count both sides. An odd plate stays off the bar until it has a match. Choose the exercise and set the empty bar weight and unit separately. For adjustable dumbbells, go straight to **Dumbbells**.

Platewise follows your device's light or dark theme by default. Use the toggle in the header to save a preference on this device. A link with `?theme=dark` opens a dark preview. Older `#range` links still open **All Combos**.

| View | What to try |
|---|---|
| Calculator | Enter a total, use + or - to step between reachable weights, or select a bar in the chart. Pick a setup, save its diagram as SVG or open **Warm-up** or **Energy** with that weight filled in. |
| Calculator / Rack overview | Toggle between the number of setups and the fewest plates. **Full report** saves a printable HTML file with both charts, all combinations and a minimum setup diagram for each total. Racks with over 500 weights use text for the load lists. |
| Calculator / All combinations | Filter by totals such as `225, 300`. Switch between all recipes, tied minimums and diagrams. Change the page size or show **All**. Print the filtered list or export the entire rack as CSV or JSON. |
| All Combos / All combinations | **Use full range** starts checked. Expand any reachable total or select a chart bar to see every setup. Tap a setup to see it on the barbell. Uncheck the box to set an upper limit. CSV and JSON follow the displayed range. |
| All Combos / Minimum set | See the fewest plates to own for every 5 lb or 2.5 kg step from the bare bar. Uncheck **Use full range** to compare goals such as `225, 300` in lb. Select any tied set to update its loading guide and CSV. My rack sets purchase limits for this mode. |
| [Range Planner](#range-planner) | Choose your own first weight, last weight and increment. Find one minimum purchase that covers every target in that range, check each setup and optionally save the plates to My rack. |
| Warm-up | Pick a target you can load. Follow the [plate changes](warmup-and-energy.md#warm-up-loading-guide) on each side from the bare bar to that weight. |
| Dumbbells | Choose a selector model or [Spinlock](dumbbells.md#spinlock-dumbbells). Select a weight to see its dial, block setting or plates per end. View weights per hand, matched pairs where available and gaps between loads. |
| Energy | Enter the total load, vertical rise, reps and sets. Compare [work for two loads](warmup-and-energy.md#energy-and-volume) and browse [energy equivalents](warmup-and-energy.md#energy-equivalents) for one rep, one set or the whole exercise. Optionally estimate calories for the whole session. |
| Training plan | Set your working weights, set and rep targets, jump, days, start date and ready sessions per jump. Switch between weight milestones and individual visits. Export a CSV or tentative calendar (.ics). |
| Workout log | Record, edit or remove a workout or skip. Open **Energy** from any non-skipped workout. Each exercise has its own history and plan. Export the log as CSV. |

Both **All Combos** views recalculate when you change the bar or rack. Submitting a blank field restores the full range. Entering 1000 lb with the example rack uses its 560 lb maximum. In **All combinations**, a 300 lb limit shows 52 weights and 288 setups. The full range shows 104 weights and 576 setups.

A rack can have gaps. For example, a 45 lb bar with four 45 lb plates reaches 45, 135 and 225 lb. **All combinations** includes all three. **Minimum set** stops at the bar because the first 5 lb step is unavailable.

### Range Planner

Use [Range Planner](https://platewise.energetickangaroo16.chatgpt.site/#range-planner) if you know which weights you want to lift. For example, entering 135 to 225 lb in 90 lb steps asks for exactly two totals, 135 and 225. With a 45 lb bar, use one 45 on each side for the first lift and two per side for the second. This plan works even though 140 lb is unreachable.

1. Set the empty bar weight. In **My rack**, specify the sizes you can buy and the maximum number of each, counting both sides. The planner starts from scratch and minimizes the number of plates. To find only the additions to an existing rack for a workout schedule, use **Training plan**.
2. Enter the minimum and maximum totals, including the bar, and a positive increment in the displayed unit. The increment must land exactly on the maximum. For example, 45 to 55 by 5 gives 45, 50 and 55. A maximum of 57 would leave a partial step.
3. Review the shopping list and check the loading guide. The list counts both sides. The guide shows what goes on **one side** at each weight. Repeat that setup on the other side. If a target is missing, adjust the available plates or the range.
4. **Save as Rack** replaces the shared barbell inventory with the recommended quantities. This also changes the limits for your next search. **Reset to Default Rack** restores the original example inventory. To keep a custom inventory for later, use **Back up data** before replacing it.

With the default rack and a 45 lb bar, **45 to 225 lb by 5 lb** gives `(225 - 45) / 5 + 1 = 37` targets. The smallest purchase has **12 plates** weighing 185 lb in total.

| Size in lb | 45 | 25 | 10 | 5 | 2.5 |
|---|---:|---:|---:|---:|---:|
| Plates to buy | 2 | 2 | 2 | 4 | 2 |

For 50 lb, use one 2.5 lb plate per side. For 225 lb, use 45 + 25 + 10 + 5 + 5 per side. You can reuse the same plates at different weights. See [how the planner verifies the set](how-it-works.md#range-planner) or [run it in the terminal](cli.md#range-planner).

### Browsing long lists

In Calculator, All Combos, Spinlock, the loading guide, Training plan and Workout log, look for **Per page** above a long list. Choose 10, 25, 50, 100 or **All**. Some views also offer their original page size. Use the arrows to move between pages. Changing page size keeps filters, weight limits, charts and exports intact. See [terminal paging](all-combos.md#terminal-paging) for the command-line version.

### Personal settings

Open **Energy settings** from Calculator, Energy or Dumbbells. Save the starting values for **Energy** once and edit them as needed for individual calculations. The training plan and log keep their own set and rep counts.

| Field | How Platewise uses it |
|---|---|
| Height in inches or cm | Scales the example vertical rise for each exercise. The reference height is 70 in (177.8 cm). |
| Body weight in lb or kg | Shared with the training plan's protein calculation. Your saved weight also pre-fills the session estimate. Choose its unit independently of the plate display. |
| Reps and sets | Energy starts with 8 reps per set and 3 sets. Opening a logged workout uses the sets and reps you recorded. |
| Measured rise in inches | Replaces the height estimate for that exercise only. Measure the vertical change in the weight's height between the bottom and top of one rep. |

For example, set your height once, then enter the actual rise for bench press. Squat and curl still use their own [estimated rises](warmup-and-energy.md#vertical-rise-by-exercise).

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

The browser accepts up to 14 distinct sizes, 100 plates per size, 10,000 lb of plates and 50,000 balanced setups. Training blocks support up to 200 jumps and 2,000 visits before the goal. The Training plan purchase search stops after 350,000 branches or 100 additional plates and reports the limit instead of claiming an unverified minimum.
