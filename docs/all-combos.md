# Find every combination for a rack (CLI)

[Back to the README](../README.md)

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

![Terminal output showing the first weights in the full range, seven setups for 225 lb, and purchase plans for 225 and 300 lb](../examples/terminal-output.png)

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
