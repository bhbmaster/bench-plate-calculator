# Adjustable dumbbells

[Back to the README](../README.md)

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

**Missing a model?** Email [bhbmaster@gmail.com](mailto:bhbmaster@gmail.com?subject=Platewise%20preset%20request) with the model, units and a link to its weight chart or parts list, or [submit a pull request](https://github.com/bhbmaster/bench-plate-calculator/compare) to the [GitHub repository](https://github.com/bhbmaster/bench-plate-calculator). See [CONTRIBUTING.md](../CONTRIBUTING.md) for how to add a preset.
