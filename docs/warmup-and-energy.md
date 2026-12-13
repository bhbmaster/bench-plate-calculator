# Warm-up, energy and volume

[Back to the README](../README.md)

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

[![Platewise in dark mode comparing work at 225 lb and 125 lb over three sets of eight](../examples/platewise-dark.jpg)](https://platewise.energetickangaroo16.chatgpt.site/?theme=dark#energy)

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

Use a measured rise for the best estimate. If you leave it blank, Platewise starts with a reference rise for a 70 in (177.8 cm) lifter and scales it with height as `reference rise * height in inches / 70`. Deadlifts and trap bar deadlifts start with the bar at the radius of a 450 mm plate (8.86 in) regardless of height, so only the lockout height scales: `(reference + 8.86) * height / 70 - 8.86`. These are averages. Two people of the same height can have different limb lengths, ranges of motion and lifting techniques.

| Exercise | CLI `--exercise` | Reference rise at 70 in | Basis |
|---|---|---:|---|
| Bench press | `bench` (default) | 15 in | 35-43 cm measured ([1](https://pmc.ncbi.nlm.nih.gov/articles/PMC5400411), [2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6873133), [3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8295374)) |
| Back squat | `squat` | 22 in | 54 cm to parallel at 174 cm ([Martinez-Cava 2019](https://www.fisiologiadelejercicio.com/wp-content/uploads/2019/11/2019_JSS_Mart%C3%ADnez-Cava_Velocity-and-power-load-relationships-in-half-parallel-and-full-SQ_compressed.pdf)) |
| Deadlift | `deadlift` | 21 in | 50-55 cm measured ([1](https://pmc.ncbi.nlm.nih.gov/articles/PMC7918349), [2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5969032)) |
| EZ-bar curl | `curl` | 22 in | Forearm and grip radius, about 15 to 130 degrees of elbow flexion |
| Overhead press | `press` | 24 in | Clavicle to lockout from segment lengths, near a 59 cm [model](https://pmc.ncbi.nlm.nih.gov/articles/PMC12372072) |
| Barbell row | `row` | 14 in | Hanging arms to the abdomen with the torso at 45 degrees |
| Trap bar deadlift | `trap` | 20 in | 50 cm measured ([source](https://pmc.ncbi.nlm.nih.gov/articles/PMC5969032)) |
| Front squat | `front` | 22 in | Same depth as the back squat |
| Hip thrust | `hip` | 14 in | 36 cm measured at 177 cm ([source](https://pmc.ncbi.nlm.nih.gov/articles/PMC8006986)) |
| Custom lift | `custom` | 18 in | Placeholder. Enter your own rise |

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
