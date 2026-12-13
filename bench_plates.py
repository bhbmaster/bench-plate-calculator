#!/usr/bin/env python3
"""Platewise | Explore barbell loads and dumbbell settings, plan plate sets and estimate lifting work."""
import argparse
import csv
import itertools
import json
import math
import re
import os
import sys
from bisect import bisect_right
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from pathlib import Path

# One tick is 1/400,000,000 kg. Quarter-pound and quarter-kilogram
# increments both have exact integer representations, even on the same bar.
SCALE = 181_436_948
SCALES = {"lb": SCALE, "kg": 400_000_000}
DEFAULT_PLATES = "45:6,35:2,25:4,10:4,5:6,2.5:2"
STEP = 5 * SCALE
KG_PER_LB = 0.45359237
METERS_PER_INCH = 0.0254
GRAVITY = 9.80665


def parse_mass(value, default="lb", quarter=True):
    """Convert a tagged mass to exact ticks without rounding plate sizes."""
    text = value.lower().strip()
    unit = text[-2:] if text.endswith(("lb", "kg")) else default
    number = text.removesuffix(unit).strip() if text.endswith(("lb", "kg")) else text
    try:
        # Plain decimals only, as in the app. Fraction() alone would also take
        # 1/4, 1e1 and 4_5 (read as 45), which the browser rejects.
        if not re.fullmatch(r"\d+\.?\d*|\.\d+", number):
            raise ValueError
        amount = Fraction(number)
        if amount < 0 or (quarter and (amount * 4).denominator != 1):
            raise ValueError
    except (ValueError, ZeroDivisionError):
        rule = " in 0.25 increments" if quarter else ""
        raise argparse.ArgumentTypeError(f"Use a nonnegative lb or kg weight{rule}.") from None
    ticks = amount * SCALES[unit]
    return (int(ticks) if ticks.denominator == 1 else ticks), unit


def units(value):
    return parse_mass(value)[0]


def native_label(ticks, unit):
    return f"{ticks / SCALES[unit]:.2f}".rstrip("0").rstrip(".") + unit


def inventory(spec, labels=None):
    """Read whole-rack counts, ordered by physical mass, heaviest first."""
    result = {}
    try:
        for entry in spec.split(","):
            weight, count = entry.split(":")
            size, unit = parse_mass(weight)
            count = int(count)
            if size <= 0 or count < 0 or size in result:
                raise ValueError
            result[size] = count
            if labels is not None:
                labels[size] = native_label(size, unit)
    except (ValueError, argparse.ArgumentTypeError):
        raise argparse.ArgumentTypeError(
            "Use unique positive sizes in 0.25 lb or kg steps and whole counts, e.g. 45lb:6,20kg:2.") from None
    return dict(sorted(result.items(), reverse=True))


class LoadFormat:
    """Keep the markings on physical plates independent of the total's unit."""

    def __init__(self, unit, bar_label, labels):
        self.unit = unit
        self.scale = SCALES[unit]
        self.bar_label = bar_label
        self.labels = labels
        self.tagged = unit == "kg" or bar_label.endswith("kg") or any(
            label.endswith("kg") for label in labels.values())
        self.step = STEP if unit == "lb" else 5 * self.scale // 2
        self.interval = self.show(self.step) + " " + unit

    def show(self, ticks):
        return f"{float(ticks / self.scale):.4f}".rstrip("0").rstrip(".")

    def label(self, size):
        return self.labels[size] if self.tagged else self.labels[size][:-2]

    def columns(self, sizes):
        for size in sizes:
            label = self.labels[size]
            yield f"{label[:-2]}_{label[-2:]}_count_per_side"

    def key(self, name):
        return name if self.tagged else name + "_lb"

    def describe(self, sizes, vector):
        parts = []
        for size, n in zip(sizes, vector):
            if n:
                label = self.label(size)
                parts.append(f"{n} x {label}" if n > 1 else label)
        return " + ".join(parts) or "bare bar"


def pair_counts(plates):
    """Enumerate available subsets, treating each pair as a single choice."""
    ranges = [range(count // 2 + 1) for count in plates.values()]
    return itertools.product(*ranges)


def enumerate_loads(bar, plates):
    """Map each attainable total to all count vectors, in fewest-plates order."""
    groups = defaultdict(list)
    for vector in pair_counts(plates):
        per_side = sum(size * count for size, count in zip(plates, vector))
        groups[bar + 2 * per_side].append(vector)
    for choices in groups.values():
        # Reverse lexicographic counts break ties in favor of heavier plates.
        choices.sort(key=lambda v: (sum(v), tuple(-n for n in v)))
    return dict(sorted(groups.items()))


def coverage(bar, rack, step=STEP):
    """Return the last total before the first missing step."""
    reachable = {bar}
    for size, count in rack.items():
        for _ in range(count // 2):
            # Only totals from the previous iteration can use the new pair.
            reachable |= {weight + 2 * size for weight in reachable}
    limit = bar
    while limit + step in reachable:
        limit += step
    return limit


def minimum_racks(bar, plates, goals, step=STEP):
    """Find every minimum-count purchase for each goal and rank by weight."""
    best = {goal: [] for goal in goals}
    fewest = {goal: float("inf") for goal in goals}
    for vector in pair_counts(plates):
        count = 2 * sum(vector)
        rack = {size: 2 * n for size, n in zip(plates, vector) if n}
        limit = coverage(bar, rack, step)
        for goal in goals:
            if goal > limit or count > fewest[goal]:
                continue
            if count < fewest[goal]:
                best[goal].clear()
                fewest[goal] = count
            best[goal].append(rack)
    for options in best.values():
        options.sort(key=lambda rack: sum(size * n for size, n in rack.items()))
    return best


# The Range Planner buys complete pairs from the selected catalog. The
# source links for these Olympic, change and fractional sizes are in docs.
RANGE_PLATES = {
    "lb": (100, 55, 45, 35, 25, 15, 10, 5, 2.5, 1.25, 1, .75, .5, .25),
    "kg": (50, 25, 20, 15, 10, 5, 2.5, 2, 1.5, 1.25, 1, .5, .25),
}


def shop_sizes(text, unit, parser):
    """Return the pair weights in half-units, sorted from lightest to heaviest."""
    if not text or not text.strip():
        return []
    sizes = set()
    for token in text.split(","):
        value = token.strip()
        if re.fullmatch(r"[0-9]+(?:\.[0-9]*)?|\.[0-9]+", value):
            try:
                quarters = Fraction(value) * 4
            except ValueError:
                parser.error(f"Check the number of digits in --shop-{unit}.")
            if quarters.denominator == 1 and 1 <= quarters <= 2000:
                sizes.add(int(quarters))
                continue
        parser.error(f"Use comma-separated sizes from 0.25 to 500 in 0.25 steps for --shop-{unit}.")
    if len(sizes) > 24:
        parser.error(f"Use up to 24 different sizes for --shop-{unit}.")
    return sorted(sizes)


def min_pairs(sizes, high):
    """Unbounded coin change. A size can be purchased as often as needed."""
    best = [0] + [math.inf] * high
    for size in sizes:
        for n in range(size, high + 1):
            best[n] = min(best[n], best[n - size] + 1)
    return best


def range_offsets(bar, targets, unit, sizes, parser):
    """Resolve typed totals to exact half-pound and half-kilogram additions."""
    other = "kg" if unit == "lb" else "lb"
    scale = SCALES[unit]

    def displayed(ticks):
        return (ticks * 10000 + scale // 2) // scale

    origin = displayed(bar)
    if targets[0] < origin:
        parser.error(f"Start at or above the empty bar ({numeric(origin / 10000)} {unit}).")
    if not any(sizes.values()) and targets[-1] != origin:
        parser.error("Choose at least one plate size for this range.")
    if not sizes[other] and ((targets[0] - origin) % 5000 or
                             (len(targets) > 1 and targets.step % 5000)):
        parser.error(f"Use offsets from the bar and increments in multiples of 0.5 {unit}.")

    # Allow for rounding the last printed target, keeping actual masses in ticks.
    limit = (targets[-1] + 1) * scale // 10000 - bar
    best = {u: min_pairs(sizes[u], limit // (SCALES[u] // 2)) for u in SCALES}
    # Each native half-unit adds exactly 5000 at four decimals. Index feasible
    # additions in the other unit by remainder instead of checking every mix.
    by_remainder = defaultdict(list)
    for j, cost in enumerate(best[other]):
        if cost != math.inf:
            base = displayed(bar + j * (SCALES[other] // 2))
            by_remainder[base % 5000].append((base, j))

    offsets = []
    for target in targets:
        match = None
        for base, j in by_remainder[target % 5000]:
            if base > target:
                break
            i = (target - base) // 5000
            if best[unit][i] == math.inf:
                continue
            if match is not None:
                parser.error(f"Several mixed loads round to {target / 10000} {unit}. "
                             "Choose fewer plate sizes or use the other target unit.")
            match = {unit: i, other: j}
            if j == 0:
                break  # Prefer the native load to an alias caused by conversion.
        if match is None:
            amount = numeric(target / 10000)
            parser.error(f"{amount} {unit} is unavailable with the selected sizes. "
                         "Change the range or include another plate size.")
        offsets.append(match)
    return offsets, best


def solve_range(unit, offsets, available, best, parser):
    """Choose pairs by count, then mass, then preference for heavier sizes."""
    # One bit per half-unit of load. A pair of 2.5s adds 5, shifting by 10.
    high = offsets[-1]
    if not high:
        return {}
    sizes = [s for s in available if s <= high]
    required = sum(1 << n for n in offsets)

    def kit(vector):
        return {size * SCALES[unit] // 4: 2 * n
                for size, n in zip(reversed(sizes), vector) if n}

    # Try the optimal loading of the heaviest target first. If it covers
    # everything, no smaller or lighter kit can possibly do better.
    remaining, reachable = high, 1
    candidate = [0] * len(sizes)
    while remaining:
        for i, size in enumerate(reversed(sizes)):
            if size <= remaining and best[remaining - size] + 1 == best[remaining]:
                candidate[i] += 1
                remaining -= size
                reachable |= reachable << size
                break
    if (required & ~reachable) == 0:
        return kit(candidate)

    def residues(bits, modulus):
        """Fold the set of sums into a bit for each remainder."""
        shift = modulus
        while shift < bits.bit_length():
            bits |= bits >> shift
            shift *= 2
        return bits & ((1 << modulus) - 1)

    divisors = [math.gcd(*sizes[i:]) for i in range(len(sizes))]
    needed = {g: residues(required, g) for g in set(divisors)}
    counts = [0] * len(sizes)
    winner = None
    lightest = math.inf
    visits = 0

    def search(start, left, total, reachable):
        nonlocal winner, lightest, visits
        visits += 1
        if visits > 1_000_000:
            parser.error("The purchase search is too large. Choose fewer sizes or a smaller range.")
        missing = required & ~reachable
        if not missing:
            # Counts start with the smallest size. Compare from the largest.
            candidate = tuple(reversed(counts))
            if total < lightest or (total == lightest and candidate > winner):
                winner, lightest = candidate, total
            return
        if not left or total + left * sizes[start] > lightest:
            return
        # Each new pair at most doubles the number of distinct totals.
        if reachable.bit_count() << left < len(offsets):
            return
        gap = (missing & -missing).bit_length() - 1
        for i in range(start, len(sizes)):
            size = sizes[i]
            # Pick nondecreasing sizes. Nothing later could fill this gap.
            if size > gap or total + left * size > lightest:
                break
            if total + size + (left - 1) * sizes[-1] < high:
                continue
            # If all further pairs are multiples of g, this purchase must
            # already cover every requested remainder modulo g.
            g = divisors[i]
            if g > divisors[start] and needed[g] & ~residues(reachable, g):
                break
            counts[i] += 1
            search(i, left - 1, total + size, reachable | (reachable << size))
            counts[i] -= 1

    # Trying each pair budget in turn proves the first winning count minimal.
    budget = max(max(best[n] for n in offsets), (len(offsets) - 1).bit_length())
    while winner is None:
        if budget > 500:
            parser.error("The search exceeds 500 pairs. Include larger sizes or lower the maximum.")
        search(0, budget, 0, 1)
        budget += 1
    return kit(winner)


def range_recipes(plates, bar, high):
    """Keep the best recipe per total while adding each purchased pair once."""
    best = {bar: (0,) * len(plates)}
    for i, (size, count) in enumerate(plates.items()):
        # Binary bundles still permit every pair count from zero to count/2.
        # They avoid thousands of identical passes for a tiny-only catalog.
        remaining, bundle = count // 2, 1
        while remaining:
            n = min(bundle, remaining)
            remaining -= n
            bundle *= 2
            for w, recipe in list(best.items()):
                total = w + 2 * n * size
                if total > high:
                    continue
                new = recipe[:i] + (recipe[i] + n,) + recipe[i+1:]
                old = best.get(total)
                if old is None or sum(new) < sum(old) or (sum(new) == sum(old) and new > old):
                    best[total] = new
    return best


def numeric(value):
    """Match JavaScript number spelling for whole values in CSV files."""
    return int(value) if value == int(value) else value


def write_csv(path, sizes, groups, fmt):
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        writer.writerow([f"total_{fmt.unit}", "plates_total", "is_minimum",
                         fmt.key("per_side"), *fmt.columns(sizes)])
        for weight, vectors in groups.items():
            minimum = sum(vectors[0])
            for v in vectors:
                writer.writerow([numeric(weight / fmt.scale), 2 * sum(v), sum(v) == minimum,
                                 fmt.describe(sizes, v), *v])


def json_report(bar, plates, fmt, *, groups=None, options=None):
    """Use the same size order for all vectors, including tied purchase choices."""
    if fmt.tagged:
        report = {"unit": fmt.unit, "bar": fmt.bar_label, "sizes": [fmt.label(s) for s in plates]}
    else:
        report = {"bar_lb": bar / SCALE, "sizes_lb": [s / SCALE for s in plates]}
    report["counts"] = list(plates.values())
    if groups is not None:
        report["loads"] = [{fmt.key("total"): w / fmt.scale, "per_side": choices}
                           for w, choices in groups.items()]
    if options is not None:
        report["plans"] = [
            {fmt.key("goal"): goal / fmt.scale,
             "kits": [{"counts": [rack.get(size, 0) for size in plates],
                       fmt.key("through"): coverage(bar, rack, fmt.step) / fmt.scale}
                      for rack in kits]}
            for goal, kits in options.items()]
    return report


def emit_json(path, report):
    data = json.dumps(report, separators=(",", ":"))
    if str(path) == "-":
        print(data)
    else:
        path.write_text(data + "\n", encoding="utf-8")


def lifting_work(weight, travel, reps, sets, unit):
    """Compute the gain in the load's gravitational potential energy on each ascent."""
    lb = float(weight / SCALE)
    height = travel * METERS_PER_INCH
    per_rep = lb * KG_PER_LB * GRAVITY * height
    per_set = per_rep * reps
    result = {"total_lb": lb, "travel_in": travel, "reps": reps, "sets": sets,
              "joules_per_rep": per_rep, "joules_per_set": per_set,
              "joules_total": per_set * sets, "volume_lb": lb * reps * sets,
              "distance_m": height * reps * sets}
    if unit == "kg":
        result["total_kg"] = float(weight / SCALES["kg"])
        result["volume_kg"] = result["total_kg"] * reps * sets
    return result


# Vertical rises in inches for a 70 in (177.8 cm) lifter. A measured rise
# takes precedence. Sources, scaled to 70 in where needed:
#   bench 15: 35-43 cm concentric (PMC5400411, PMC6873133, PMC8295374)
#   squat/front 22: 54 cm parallel back squat at 174 cm (Martinez-Cava 2019)
#   deadlift 21: 50-55 cm conventional (PMC7918349, PMC5969032)
#   trap 20: 50 cm hexagonal bar (PMC5969032)
#   hip 14: 36 cm barbell hip thrust at 177 cm (PMC8006986)
#   curl 22, press 24, row 14: Drillis-Contini segment lengths (curl from
#   about 15 to 130 degrees of elbow flexion; press from the clavicle to
#   lockout, near the 59 cm model in PMC12372072; row at a 45 degree torso)
BASE_RISE = {"bench": 15, "squat": 22, "deadlift": 21,
             "curl": 22, "press": 24, "row": 14, "trap": 20, "front": 22, "hip": 14, "custom": 18}
# Floor pulls start with the bar at the radius of a 450 mm plate whatever
# the lifter's height, so only the lockout height scales with stature.
FLOOR_START = 225 / 25.4
FROM_FLOOR = {"deadlift", "trap"}


def height_inches(args):
    if args.height_cm is not None:
        return args.height_cm / 2.54
    return args.height_in if args.height_in is not None else 70


def estimated_rise(exercise, height):
    base = BASE_RISE[exercise]
    if exercise in FROM_FLOOR:
        rise = (base + FLOOR_START) * height / 70 - FLOOR_START
    else:
        rise = base * height / 70
    # Match JavaScript's toFixed(4), including exact half-way cases.
    return numeric(float(Decimal.from_float(rise).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)))


# Descending joules. Electric examples assume the stated input power.
EQUIVALENTS = (
    ("lifting a 1,500 kg car 10 m", 1500 * GRAVITY * 10),
    ("running a 1 kW microwave for a minute", 60000),
    ("lifting a 1,500 kg car 1 m", 1500 * GRAVITY),
    ("running a 1 kW kettle for 5 seconds", 5000),
    ("lifting a 1,500 kg car 10 cm", 1500 * GRAVITY * .1),
    ("running a 10 W light for a minute", 600),
    ("lifting a 20 kg suitcase 1 m", 20 * GRAVITY),
    ("lifting a 5 kg bag 1 m", 5 * GRAVITY),
    ("lifting 1 kg 1 m", GRAVITY),
    ("running a 1 W light for a second", 1),
    ("lifting a 5 g coin 10 cm", .005 * GRAVITY * .1),
)


def work_equivalents(work):
    """Each example must fit at least once in the primary load's mechanical work."""
    values = {"rep": work["joules_per_rep"], "set": work["joules_per_set"],
              "exercise": work["joules_total"]}
    return {key: [{"label": label, "joules": j, "count": total / j}
                  for label, j in EQUIVALENTS if total >= j] for key, total in values.items()}


def work_report(args, parser):
    if any(w is not None and not (SCALE // 4 <= w <= 10500 * SCALE) for w in (args.work, args.compare)):
        parser.error("Use a total weight from 0.25 to 10500 lb.")
    height = height_inches(args)
    if not 24 <= height <= 120:
        parser.error("Use a height from 24 to 120 inches or 60.96 to 304.8 cm.")
    travel = args.travel if args.travel is not None else estimated_rise(args.exercise or "bench", height)
    reps = 8 if args.reps is None else args.reps
    sets = 3 if args.sets is None else args.sets
    if not 0 < travel <= 200:
        parser.error("--travel must be greater than 0 and at most 200 inches.")
    if not (1 <= reps <= 1000 and 1 <= sets <= 1000):
        parser.error("--reps and --sets must each be integers from 1 to 1000.")
    report = {"work": lifting_work(args.work, travel, reps, sets, args.unit)}
    if args.compare is not None:
        report["comparison"] = lifting_work(args.compare, travel, reps, sets, args.unit)
    if args.equivalents:
        report["equivalents"] = work_equivalents(report["work"])
    if args.session is not None:
        if not 1 <= args.session <= 1440:
            parser.error("--session must be from 1 to 1440 minutes.")
        if args.body_lb is None and args.body_kg is None:
            parser.error("--session requires --body-lb or --body-kg.")
        kg = args.body_kg if args.body_kg is not None else args.body_lb * KG_PER_LB
        if not 1 <= kg <= 700:
            parser.error("Use a body weight equivalent to 1 to 700 kg.")
        # Adult Compendium, https://pacompendium.com/conditioning-exercise/
        mets = 3.5 if args.mets is None else args.mets
        report["session"] = {"minutes": args.session, "body_kg": kg, "mets": mets,
                             "gross_kcal": mets * kg * (args.session / 60)}
    elif any(v is not None for v in (args.body_lb, args.body_kg, args.mets)):
        parser.error("Provide --session MINUTES with body weight or --mets.")
    return report


def print_work(report, args):
    work, unit = report["work"], args.unit
    print("Positive work on the load during the upward movement (joules).")
    exercise = args.exercise or "bench"
    if exercise == "bench":
        print("Bench angle can change which muscles work hardest. "
              "The same load and vertical rise give the same upward work per rep.")
    if args.travel is None:
        label = "bench press" if exercise == "bench" else exercise
        print(f"Rough {label} estimate using a height of {height_inches(args):g} in. "
              "Use --travel for your measured vertical rise.")
    print(f"{work['sets']} sets x {work['reps']} reps, {work['travel_in']:.12g} in of vertical travel per rep.")
    for key in ("work", "comparison"):
        if key in report:
            row = report[key]
            print(f"{row['total_' + unit]:.12g} {unit}: {row['joules_per_rep']:,.2f} J per rep, "
                  f"{row['joules_per_set']:,.2f} J per set, {row['joules_total']:,.2f} J total.")
            print(f"  Volume: {row['volume_' + unit]:,.14g} {unit}. Total upward travel: {row['distance_m']:,.3f} m.")
    examples = report.get("equivalents") or work_equivalents(work)
    if any(examples.values()):
        print("Energy comparisons for the primary load (appliances use rated input power).")
        for period, matches in examples.items():
            for item in (matches if args.equivalents else matches[:1]):
                print(f"  {period.capitalize():>8}  {item['count']:,.2f} x {item['label']}")
    print("Mechanical work alone cannot tell you how many calories you burned.")
    if "session" in report:
        s = report["session"]
        print(f"Whole-session estimate: {s['gross_kcal']:,.1f} kcal including resting energy "
              f"({s['minutes']:g} min, {s['body_kg']:.2f} kg, {s['mets']:g} METs).")
        print("This rough estimate depends on the average effort over the whole session, including breaks.")


def write_work_csv(path, report):
    session = report.get("session", {})
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=["role", *report["work"], *session])
        writer.writeheader()
        for role in ("work", "comparison"):
            if role in report:
                values = {**report[role], **session} if role == "work" else report[role]
                numbers = {k: int(v) if v == int(v) else v for k, v in values.items()}
                writer.writerow({"role": role, **numbers})


def warmup_report(bar, plates, groups, target, fmt):
    """Round nominal percentages down to available loads. Keep the shared inner plates."""
    weights = list(groups)
    stages = [(0, bar)] if target > bar else []
    for pct in (40, 60, 80, 90):
        idx = bisect_right(weights, target * pct // 100) - 1
        if idx > 0 and stages and weights[idx] > stages[-1][1]:
            stages.append((pct, weights[idx]))
    stages.append((100, target))
    steps = []
    previous = []
    for pct, total in stages:
        vector = groups[total][0]
        sleeve = [fmt.label(s) if fmt.tagged else s / SCALE
                  for s, n in zip(plates, vector) for _ in range(n)]
        keep = 0
        for old, new in zip(previous, sleeve):
            if old != new:
                break
            keep += 1
        steps.append({"percent": pct, fmt.key("total"): total / fmt.scale, "per_side": vector,
                      fmt.key("remove"): previous[keep:][::-1], fmt.key("add"): sleeve[keep:]})
        previous = sleeve
    return {**json_report(bar, plates, fmt), fmt.key("target"): target / fmt.scale, "warmup": steps}


def size_list(weights):
    return " ".join(w if isinstance(w, str) else f"{w:g}" for w in weights)


def print_warmup(plates, steps, fmt):
    print("Warm-up loading guide. Percentages of the total target round down to available weights.")
    print("Changes apply to each side in the order shown.",
          "Plate labels use their original units." if fmt.tagged else "All weights are in lb.")
    for row in steps:
        stage = f"{row['percent']}%" if row["percent"] else "Bar"
        changes = []
        for action in ("remove", "add"):
            weights = row[fmt.key(action)]
            if weights:
                changes.append(action + " " + size_list(weights))
        suffix = "  |  " + " then ".join(changes) if changes else ""
        total = fmt.show(row[fmt.key("total")] * fmt.scale)
        print(f"{stage:>4}  {total:>8} {fmt.unit}  |  {fmt.describe(plates, row['per_side'])}{suffix}")


def write_warmup_csv(path, plates, steps, fmt):
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        writer.writerow(["percent", f"total_{fmt.unit}", fmt.key("per_side"), fmt.key("remove"),
                         fmt.key("add"), *fmt.columns(plates)])
        for row in steps:
            writer.writerow([row["percent"], numeric(row[fmt.key("total")]),
                             fmt.describe(plates, row["per_side"]), size_list(row[fmt.key("remove")]),
                             size_list(row[fmt.key("add")]), *row["per_side"]])


def plotting():
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        raise SystemExit("Graphing requires matplotlib. Run: python -m pip install matplotlib") from None
    return plt


DARK_BG, DARK_PANEL = "#09161c", "#11252d"
DARK_INK, DARK_MUTED = "#edf7f6", "#abc3cb"
DARK_SERIES = ("#6ce6bd", "#93b6ff")


def save_chart(plt, fig, path, dark, dpi=180):
    """Style only this figure, leaving Matplotlib defaults unchanged."""
    if dark:
        for ax in fig.axes:
            ax.set_facecolor(DARK_PANEL)
            ax.tick_params(colors=DARK_MUTED)
            for spine in ax.spines.values():
                spine.set_color("#56757f")
            for axis in (ax.xaxis, ax.yaxis):
                axis.label.set_color(DARK_INK)
                axis.get_offset_text().set_color(DARK_MUTED)
            legend = ax.get_legend()
            if legend:
                legend.get_frame().set(facecolor=DARK_PANEL, edgecolor="#56757f")
                for text in legend.get_texts():
                    text.set_color(DARK_INK)
    fig.savefig(path, dpi=dpi, facecolor=DARK_BG if dark else "white")
    plt.close(fig)


def work_graph(path, report, unit, dark=False):
    plt = plotting()
    fig, ax = plt.subplots(figsize=(8, 4.4), layout="constrained")
    sets = report["work"]["sets"]
    xs = range(sets + 1)
    colors = DARK_SERIES if dark else ("#146d67", "#975d32")
    for key, color in zip(("work", "comparison"), colors):
        if key in report:
            row = report[key]
            ax.plot(xs, [n * row["joules_per_set"] for n in xs], color=color,
                    marker="o" if sets <= 24 else None, lw=2, label=f"{row['total_' + unit]:.12g} {unit}")
    ax.set_title("Cumulative positive work on the load", loc="left", weight="bold",
                 color=DARK_INK if dark else "black")
    ax.set_xlabel("Completed sets")
    ax.set_ylabel("Mechanical work (J)")
    if sets <= 12:
        ax.set_xticks(xs)
    ax.grid(axis="y", alpha=.2)
    ax.legend()
    save_chart(plt, fig, path, dark)


def target_graph(path, bar, sizes, groups, targets, fmt, dark=False, title="Minimum plates for each lift", display=None):
    """Draw the two sleeves of the bar for the minimum setup of each target."""
    plt = plotting()
    from matplotlib.patches import FancyBboxPatch, Rectangle
    colors = ["#246875", "#377f69", "#566897", "#975d32", "#904e69", "#895a24"]
    if dark:
        colors = ["#237c87", "#287e61", "#526fa8", "#a05d2d", "#a24c72", "#92611e"]
    ink, dim = (DARK_INK, DARK_MUTED) if dark else ("#172f38", "#465e68")
    colors_by_size = {size: colors[i % len(colors)] for i, size in enumerate(sizes)}
    longest = max(sum(groups[w][0]) for w in targets)
    half_width = 3.1 + max(2, longest)
    fig, axes = plt.subplots(len(targets), 1, figsize=(max(7.6, half_width*1.02), 1.0+1.65*len(targets)), squeeze=False)
    fig.subplots_adjust(top=1-.77/fig.get_figheight(), bottom=.07, left=.06, right=.94, hspace=.22)
    fig.suptitle(title, x=.06, y=.97, ha="left", weight="bold", fontsize=17, color=ink)
    fig.text(.06, 1-.56/fig.get_figheight(), f"{fmt.bar_label} bar included in each total. " +
             ("Plate labels use their original units." if fmt.tagged else "Plate labels are in pounds."), color=dim, fontsize=10)
    for ax, weight in zip(axes[:, 0], targets):
        v = groups[weight][0]
        side = [size for size, n in zip(sizes, v) for _ in range(n)]
        ax.set(xlim=(-half_width, half_width), ylim=(-.66, 1))
        ax.axis("off")
        total = display(weight) if display else f"{fmt.show(weight)} {fmt.unit}"
        ax.text(0,.99, total, transform=ax.transAxes, va="top", fontsize=15, weight="bold", color=ink)
        ax.text(1,.99, f"{2*len(side)} plates total  /  {len(side)} per side", transform=ax.transAxes, ha="right", va="top", fontsize=10, color=dim)
        ax.add_patch(Rectangle((-half_width+.17,-.115), 2*half_width-.34,.12, color="#b7c5ca", linewidth=0))
        for sign in (-1, 1):
            ax.add_patch(Rectangle((sign*1.90-.055,-.25), .11,.38, color="#5a707b", linewidth=0))
        for i, size in enumerate(side):
            height = .39+.61*(size/max(sizes))**.5
            for sign in (-1, 1):
                x = sign*(2.45+i)
                ax.add_patch(FancyBboxPatch((x-.44,-.05-height/2),.88,height,
                    boxstyle="round,pad=0.01,rounding_size=0.085", linewidth=0, facecolor=colors_by_size[size]))
                ax.text(x,-.05,fmt.label(size),ha="center",va="center",color="white",weight="bold",fontsize=8 if fmt.tagged else 10)
    save_chart(plt, fig, path, dark)


def overview_graph(path, groups, fmt, dark=False):
    """Chart minimum physical plate count and number of setups for every total."""
    plt = plotting()
    xs = [w/fmt.scale for w in groups]
    series = ([2*sum(vectors[0]) for vectors in groups.values()],
              [len(vectors) for vectors in groups.values()])
    fig, axes = plt.subplots(2, 1, figsize=(9.2,5.8), sharex=True, layout="constrained")
    colors = DARK_SERIES if dark else ("#246875", "#975d32")
    for ax, ys, label, color in zip(axes, series, ("Minimum plates on both sides", "Balanced combinations"), colors):
        ax.scatter(xs,ys,s=15,color=color)
        ax.set_title(label, loc="left", weight="bold", fontsize=12, color=DARK_INK if dark else "black")
        ax.set_ylim(bottom=-.7)
        ax.grid(axis="y",alpha=.2)
        ax.spines[["right","top"]].set_visible(False)
    axes[-1].set_xlabel(f"Total weight including bar ({fmt.unit})")
    save_chart(plt, fig, path, dark)


def plan_graph(path, bar, plans, fmt, dark=False):
    """Display the fewest plates to load at each step for each selected rack."""
    plt = plotting()
    from matplotlib.patches import Rectangle

    rows = (max(plans) - bar) // fmt.step + 1
    column = 5.7 if fmt.tagged else 3.75
    width = 1.7 + column * len(plans)
    height = 2.0 + rows * 0.245
    fig = plt.figure(figsize=(width, height), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(0, width), ylim=(height, 0))
    ax.axis("off")
    ink, dim = (DARK_INK, DARK_MUTED) if dark else ("#142f43", "#435b6c")
    colors = DARK_SERIES if dark else ("#11675f", "#284f86")
    goal_bg, even, odd = ("#1b4146", DARK_PANEL, DARK_BG) if dark else ("#e4eff5", "#f2f6f8", "white")
    ax.text(.28, .39, "Barbell loading guide", fontsize=18, color=ink, weight="bold")
    ax.text(.28, .71, f"Totals include a {fmt.bar_label} bar. Match both sides.",
            fontsize=10.5, color=dim)
    ax.text(.28, 1.65, f"Total ({fmt.unit})", fontsize=10, weight="bold", color=ink)
    for i in range(rows):
        weight = bar + i * fmt.step
        y = 1.91 + i * .245
        bg = goal_bg if weight in plans else (even if i % 2 == 0 else odd)
        ax.add_patch(Rectangle((.20, y-.12), width-.40, .24, color=bg, lw=0))
        ax.text(.69, y, fmt.show(weight), va="center", ha="center", weight="bold",
                fontsize=10.3, color=ink)
    for index, (goal, rack) in enumerate(plans.items()):
        x = 1.58 + index * column
        color = colors[index % 2]
        label = f"{fmt.show(goal)} {fmt.unit} goal (buy {sum(rack.values())} plates)"
        ax.text(x, 1.10, label, fontsize=12, weight="bold", color=color)
        shopping = "   ".join(f"{count}x{fmt.label(size)}" for size, count in rack.items())
        ax.text(x, 1.36, shopping or "Bare bar", fontsize=9.4, color=dim)
        ax.text(x, 1.65, "Load on each side" if fmt.tagged else "Load on each side (lb)", fontsize=10, weight="bold", color=color)
        groups = enumerate_loads(bar, rack)
        limit = coverage(bar, rack, fmt.step)
        for i in range(rows):
            weight = bar + i * fmt.step
            if weight > limit:
                break
            y = 1.91 + i * .245
            recipe = fmt.describe(rack, groups[weight][0])
            ax.text(x, y, recipe, fontsize=10.2, va="center", color=color,
                    weight="bold" if weight in plans else "normal")
    save_chart(plt, fig, path, dark, dpi=190)


def purchase_graph(path, bar, choices, goals, fmt, dark=False):
    """Show the smallest number to own for continuous coverage to each goal."""
    plt = plotting()
    weights = list(choices)
    counts = [sum(options[0].values()) for options in choices.values()]
    fig, ax = plt.subplots(figsize=(8.6, 4.1), layout="constrained")
    ax.set_title(f"Minimum plates to buy for every {fmt.interval} step", loc="left",
                 color=DARK_INK if dark else "#142f43", fontsize=15, weight="bold", pad=14)
    line, point = DARK_SERIES if dark else ("#146d67", "#b44b16")
    ax.step([w/fmt.scale for w in weights], counts, where="post", color=line, lw=2)
    ax.scatter([w/fmt.scale for w in weights], counts, s=16, color=line)
    for goal in goals:
        n = sum(choices[goal][0].values())
        ax.scatter(goal/fmt.scale, n, s=52, color=point, zorder=3)
        near_start = goal < bar + (weights[-1] - bar) / 3
        ax.annotate(f"{fmt.show(goal)} {fmt.unit}, {n} plates", (goal/fmt.scale, n),
                    xytext=(5 if near_start else -5, 10), textcoords="offset points",
                    ha="left" if near_start else "right",
                    weight="bold", color=point if dark else "#953b12")
    ax.set_ylim(-.55, max(counts)+2)
    ax.set_yticks(sorted(set(counts)))
    ax.grid(axis="y", color="#314951" if dark else "#dbe6e9")
    ax.set_axisbelow(True)
    ax.spines[["right","top"]].set_visible(False)
    ax.set_ylabel("Plates to own, both sides")
    ax.set_xlabel(f"Target including the {fmt.bar_label} bar ({fmt.unit})")
    save_chart(plt, fig, path, dark, dpi=190)


def positive_int(value):
    if not value.isdecimal() or int(value) < 1:
        raise argparse.ArgumentTypeError("Use a positive whole number.")
    return int(value)


def page_size(value):
    return None if value.lower() == "all" else positive_int(value)


def text_page(items, args, parser, kind="weights"):
    """Slice only the terminal listing. Preserve all rows for graphs and exports."""
    if args.page_size is None:
        return items
    size, total = args.page_size, len(items)
    pages = (total + size - 1) // size
    if args.page > pages:
        parser.error(f"Select a page from 1 to {pages} for these {kind}.")
    start = (args.page - 1) * size
    stop = min(start + size, total)
    if args.json != Path("-"):
        print(f"Page {args.page} of {pages} ({kind} {start + 1}-{stop} of {total})")
    return items[start:stop]


def plan_purchases(args, parser, fmt):
    limit = coverage(args.bar, args.plates, fmt.step)
    if args.max_range or (fmt.tagged and not args.targets):
        goals = [limit]
    else:
        goals = sorted(set(args.targets or [units("225"), units("300")]))
    for i, goal in enumerate(goals):
        nearest = args.bar + round((goal - args.bar) / fmt.step) * fmt.step
        if nearest < args.bar or (goal != nearest and
                                  (not fmt.tagged or fmt.show(goal) != fmt.show(nearest))):
            parser.error(f"Each goal must be the bar weight plus a multiple of {fmt.interval}.")
        goals[i] = nearest
    goals = sorted(set(goals))
    if goals[-1] > limit:
        parser.error(f"This inventory covers every {fmt.interval} step only through {fmt.show(limit)} {fmt.unit}.")
    shown = text_page(goals, args, parser, "goals")
    steps = range(args.bar, goals[-1] + fmt.step, fmt.step)
    options = minimum_racks(args.bar, args.plates, steps if args.overview else goals, fmt.step)
    plans = {goal: options[goal][0] for goal in goals}
    if args.json:
        emit_json(args.json, json_report(args.bar, args.plates, fmt,
                                         options={g: options[g] for g in goals}))
    if args.json != Path("-"):
        if limit == args.bar:
            print(f"The first {fmt.interval} jump is unavailable. Use --max without --plan for all attainable loads.")
        for goal in shown:
            rack = plans[goal]
            print(f"{fmt.show(args.bar)} to {fmt.show(goal)} {fmt.unit}: {sum(rack.values())} plates minimum.")
            kits = options[goal] if args.all else [rack]
            for kit in kits:
                if not kit:
                    print("  Bare bar.")
                    continue
                suffix = "" if fmt.tagged else " lb"
                through = coverage(args.bar, kit, fmt.step)
                print(f"  Buy {fmt.describe(kit, kit.values())}{suffix} (both sides combined). "
                      f"Full coverage through {fmt.show(through)} {fmt.unit}.")
    if args.csv:
        with args.csv.open("w", newline="", encoding="utf-8") as output:
            writer = csv.writer(output)
            writer.writerow([f"goal_{fmt.unit}", "plates_owned", f"total_{fmt.unit}",
                             fmt.key("per_side"), "plates_loaded"])
            for goal, rack in plans.items():
                groups = enumerate_loads(args.bar, rack)
                for weight in range(args.bar, goal + fmt.step, fmt.step):
                    vector = groups[weight][0]
                    writer.writerow([numeric(goal / fmt.scale), sum(rack.values()), numeric(weight / fmt.scale),
                                     fmt.describe(rack, vector), 2 * sum(vector)])
    if args.graph:
        plan_graph(args.graph, args.bar, plans, fmt, args.dark)
    if args.overview:
        purchase_graph(args.overview, args.bar, options, goals, fmt, args.dark)


def plan_range(args, parser, fmt):
    def value(text):
        try:
            mass, unit = parse_mass(text, fmt.unit, quarter=False)
        except argparse.ArgumentTypeError as exc:
            parser.error(str(exc))
        if unit != fmt.unit or mass * 10000 % fmt.scale or mass > 2**53 - 1:
            parser.error(f"Enter range values in {fmt.unit} with up to four decimal places.")
        return int(mass * 10000 // fmt.scale)

    low, high = map(value, args.range)
    step = fmt.step * 10000 // fmt.scale if args.increment is None else value(args.increment)
    if high < low or step <= 0:
        parser.error("The maximum must be at least the minimum and the increment must be positive.")
    if (high - low) % step:
        parser.error("Choose an increment that lands exactly on the maximum.")
    if high > 2000 * 10000:
        parser.error(f"Use a maximum of 2000 {fmt.unit}.")
    targets = range(low, high + 1, step)
    if len(targets) > 4001:
        parser.error("Use at most 4001 targets. Choose a larger increment or a smaller range.")
    if args.shop_lb is None and args.shop_kg is None:
        sizes = {"lb": [], "kg": []}
        sizes[fmt.unit] = [int(s * 4) for s in reversed(RANGE_PLATES[fmt.unit])]
    else:
        sizes = {"lb": shop_sizes(args.shop_lb, "lb", parser), "kg": shop_sizes(args.shop_kg, "kg", parser)}
    offsets, best = range_offsets(args.bar, targets, fmt.unit, sizes, parser)

    # Each target now specifies a unique pair of lb and kg additions. A
    # purchase must cover both lists. Solve separately to avoid multiplying
    # the state spaces, then merge by physical mass rather than face value.
    purchased, columns = {}, {}
    for unit, scale in SCALES.items():
        half = scale // 2
        needs = sorted({row[unit] for row in offsets})
        kit = solve_range(unit, needs, sizes[unit], best[unit], parser)
        recipes = range_recipes(kit, 0, needs[-1] * half)
        for i, size in enumerate(kit):
            fmt.labels[size] = native_label(size, unit)
            columns[size] = [recipes[row[unit] * half][i] for row in offsets]
        purchased.update(kit)
    plates = dict(sorted(purchased.items(), reverse=True))
    fmt.tagged = fmt.tagged or any(label.endswith("kg") for label in fmt.labels.values())
    steps = {}
    for i, row in enumerate(offsets):
        weight = args.bar + sum(n * (SCALES[u] // 2) for u, n in row.items())
        v = tuple(columns[size][i] for size in plates)
        if (args.bar + 2 * sum(s * n for s, n in zip(plates, v)) != weight or
                any(2 * n > count for n, count in zip(v, plates.values()))):
            parser.error("Could not verify every target.")
        steps[weight] = v
    weights = list(steps)
    counts = list(plates.values())
    mass = sum(size * count for size, count in plates.items())
    shown = text_page(weights, args, parser)
    view = args.results_unit or fmt.unit
    results = ("lb", "kg") if view == "both" else (view,)

    def display(ticks):
        return " / ".join(f"{ticks / SCALES[u]:.4f}".rstrip("0").rstrip(".") + " " + u for u in results)

    if args.json:
        report = json_report(args.bar, plates, fmt)
        plan = report["range"] = {
            "min": low / 10000, "max": high / 10000, "increment": step / 10000,
            "unit": fmt.unit, "counts": counts, "plate_count": sum(counts), "plate_weight": mass / fmt.scale,
            "steps": [{"total": w / fmt.scale, "per_side": v} for w, v in steps.items()]}
        if view != fmt.unit:
            plan["results_unit"] = view
            for unit, scale in SCALES.items():
                plan["plate_weight_" + unit] = mass / scale
                for row, w in zip(plan["steps"], weights):
                    row["total_" + unit] = w / scale
        emit_json(args.json, report)
    if args.json != Path("-"):
        print(f"{sum(counts)} plates minimum ({display(mass)} of plates). Verified all {len(weights)} targets.")
        # Make the physical plate unit explicit when totals are converted.
        suffix = " (lb)" if not fmt.tagged and view != "lb" else ""
        print(f"Both sides combined{suffix}: " + (fmt.describe(plates, counts) if any(counts) else "No plates"))
        for w in shown:
            print(f"{display(w)} | each side{suffix}: {fmt.describe(plates, steps[w])}")
    if args.csv:
        with args.csv.open("w", newline="", encoding="utf-8") as output:
            writer = csv.writer(output)
            writer.writerow([*("total_" + u for u in results), "plates_loaded", fmt.key("per_side"), *fmt.columns(plates)])
            for w, v in steps.items():
                writer.writerow([*(numeric(w / SCALES[u]) for u in results), 2 * sum(v), fmt.describe(plates, v), *v])
    if args.graph or args.report:
        recipes = {w: [v] for w, v in steps.items()}
        title = "Range Planner - loads with the recommended set"
        if args.graph:
            target_graph(args.graph, args.bar, plates, recipes, weights, fmt, args.dark, title, display)
        else:
            for i in range(0, len(weights), 12):
                path = args.report / f"range-{1 + i // 12:03}.png"
                target_graph(path, args.bar, plates, recipes, weights[i:i+12], fmt, args.dark, title, display)


def set_report_paths(args, parser):
    """Choose predictable report names without changing explicit output paths."""
    if not args.report:
        return
    try:
        args.report.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        parser.error(f"Cannot create report directory: {exc}")
    if args.range:
        args.csv = args.csv or args.report / "range.csv"
        args.json = args.json or args.report / "range.json"
        return
    if args.work is not None or args.warmup is not None:
        name = "work" if args.work is not None else "warmup"
        args.csv = args.csv or args.report / f"{name}.csv"
        args.json = args.json or args.report / f"{name}.json"
        args.graph = args.graph or args.report / f"{name}.png"
        return
    args.csv = args.csv or args.report / ("loading-guide.csv" if args.plan else "combinations.csv")
    args.json = args.json or args.report / ("purchases.json" if args.plan else "loads.json")
    args.overview = args.overview or args.report / ("minimum-purchase.png" if args.plan else "overview.png")
    if args.plan:
        args.graph = args.graph or args.report / "loading-guide.png"


# Native selector markings are retained even when the output unit changes.
DUMBBELLS = {
    "powerblock": ("PowerBlock EXP 90", "lb", 2.5),
    "nuobell80": ("SMRTFT NUOBELL 80", "lb", 5),
    "nuobell32": ("NUOBELL 232", "kg", 2),
}


# Name, supplied handles, nominal handle with both collars, and plate counts
# available on ONE dumbbell. Pair kits are split evenly between their handles.
SPINLOCKS = {
    "d2cl": ("Yes4All D2CL", 2, "4lb", "5:2,3:2"),
    "d2cl-alt": ("Yes4All 40 lb (2.5 lb plates)", 2, "5lb", "5:2,2.5:2"),
    "d8uj": ("Yes4All D8UJ", 2, "4lb", "7.5:2,3:2"),
    "d1ib": ("Yes4All D1IB", 2, "4lb", "8:2,5:2"),
    "dl2z": ("Yes4All DL2Z", 1, "5lb", "5:8,2.5:2,1.25:2"),
    "dwp2": ("Yes4All DWP2", 2, "5lb", "5:8,2.5:2,1.25:2"),
    "5zwz": ("Yes4All 5ZWZ", 2, "5lb", "5:8,2.5:2,1.25:2"),
    "yes4all200": ("Yes4All 200 lb", 2, "5lb", "10:8,5:2,2.5:2"),
    "golds40": ("Gold's Gym 40 lb", 2, "3lb", "6:2,2.5:2"),
}


def spinlock_report(model, unit, handle=None, plates=None):
    """Enumerate balanced loads on one handle before converting or doubling."""
    name, handles, base, spec = SPINLOCKS[model]
    handle = base if handle is None else str(handle)
    if not re.fullmatch(r"\s*(?:\d+\.?\d{0,4}|\.\d{1,4})\s*(?:lb|kg)?\s*", handle, re.I):
        raise ValueError("Give the handle and collars in lb or kg with up to four decimal places.")
    mass, native = parse_mass(handle, quarter=False)
    if not 0 < mass <= 500 * SCALES[native]:
        raise ValueError("Use a positive handle weight up to 500 in its marked unit.")
    handle_label = f"{float(mass / SCALES[native]):.4f}".rstrip("0").rstrip(".") + native
    labels = {}
    rack = inventory(spec if plates is None else plates, labels)
    if (len(rack) > 14 or any(n > 100 for n in rack.values())
            or any(s > 500 * SCALES[labels[s][-2:]] for s in rack)
            or sum(s * n for s, n in rack.items()) > 10000 * SCALE
            or math.prod(n // 2 + 1 for n in rack.values()) > 50000):
        raise ValueError("Use up to 14 sizes, 500 lb or kg each, 100 per size, "
                         "10,000 lb of plates and 50,000 balanced setups per handle.")

    def display(ticks):
        return numeric(round(float(ticks / SCALES[unit]), 4))

    groups = enumerate_loads(mass, rack)
    settings = [{"per_hand": display(w), "pair": display(2 * w) if handles == 2 else None,
                 "per_side": vectors} for w, vectors in groups.items()]
    # Unmatched plates contribute neither to paired loads nor to their increment.
    paired = [s for s, n in rack.items() if n >= 2]
    missing = []
    if paired:
        step = 2 * math.gcd(*paired)
        span = (max(groups) - mass) // step
        if len({labels[s][-2:] for s in paired}) > 1 or span > 5000:
            missing = None
        else:
            missing = [display(mass + i * step) for i in range(1, span) if mass + i * step not in groups]
    return {"model": model, "name": name, "unit": unit, "handles": handles, "handle": handle_label,
            "sizes": [labels[s] for s in rack], "counts": list(rack.values()),
            "settings": settings, "missing": missing}


def spinlock_recipe(sizes, vector):
    return " + ".join(f"{n} x {label}" if n > 1 else label
                      for label, n in zip(sizes, vector) if n) or "bare handle"


def print_spinlock(report, measured, shown):
    sizes, counts, rows = report["sizes"], report["counts"], report["settings"]
    unit, pair = report["unit"], report["handles"] == 2
    setups = sum(len(row["per_side"]) for row in rows)
    print(f"{report['name']} / {len(rows)} weights / {setups} balanced setups / results in {unit}")
    basis = "specified" if measured else "nominal"
    print(f"Handle including both collars: {report['handle']} ({basis}).")
    print("Plates per handle: " + ", ".join(f"{n} x {s}" for s, n in zip(sizes, counts)))
    odd = [s for s, n in zip(sizes, counts) if n % 2]
    if odd:
        print("One unpaired plate excluded per handle for each of: " + ", ".join(odd))
    if not pair:
        print("Single dumbbell. No matching pair included.")
    print("Repeat each setup on both ends of the handle. Check sleeve space and limits.")
    pair_label = f"{'Pair':>12}" if pair else ""
    print(f"{'Per hand':>12}{pair_label}  Plates on each end")
    for row in shown:
        pair_value = f"{row['pair']:>12}" if pair else ""
        for vector in row["per_side"]:
            print(f"{row['per_hand']:>12}{pair_value}  {spinlock_recipe(sizes, vector)}")
    if report["missing"] is None:
        print("Gap list omitted for mixed plate units or more than 5,000 intervals.")
    else:
        gaps = ", ".join(map(str, report["missing"])) or "none"
        print(f"Missing per hand at the common plate-pair increment ({unit}): {gaps}")


def write_spinlock_csv(path, report):
    sizes = report["sizes"]
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        writer.writerow(["model", "unit", "per_hand", "pair", "plates_per_hand", "per_side",
                         *[f"{s[:-2]}_{s[-2:]}_count_per_side" for s in sizes]])
        for row in report["settings"]:
            for v in row["per_side"]:
                writer.writerow([report["model"], report["unit"], row["per_hand"], row["pair"],
                                 2 * sum(v), spinlock_recipe(sizes, v), *v])


def dumbbell_report(model, stage=None, unit="lb", handle=None, plates=None):
    if model in SPINLOCKS:
        if stage is not None:
            raise ValueError("--stage is only available with --dumbbell powerblock.")
        return spinlock_report(model, unit, handle, plates)
    name, native, step = DUMBBELLS[model]
    if model == "powerblock":
        stage = 3 if stage is None else stage
        if stage not in (1, 2, 3):
            raise ValueError("PowerBlock stages are 1, 2 or 3.")
    elif stage is not None:
        raise ValueError("--stage is only available with --dumbbell powerblock.")

    def convert(weight):
        if unit != native:
            weight = weight * 0.45359237 if unit == "kg" else weight / 0.45359237
        value = round(weight, 2)
        return int(value) if value == int(value) else value

    settings, missing = [], []

    def add(selector, weight, blocks=None, adders=None):
        settings.append({"selector": selector, "blocks": blocks, "adders": adders,
                         "per_hand": convert(weight), "pair": convert(2 * weight)})

    if model == "powerblock":
        last = {1: 4, 2: 6, 3: 8}[stage]
        for blocks in range(last + 1):
            base = 5 + 10 * blocks
            for adders in range(3):
                add(f"Block {blocks}" if blocks else "Handle", base + step * adders, blocks, adders)
            if blocks < last:
                missing.append(convert(base + 3 * step))
    else:
        for index in range(1, 17):
            add(f"{step * index} {native}", step * index)
    return {"model": model, "name": name, "stage": stage, "unit": unit, "native_unit": native,
            "settings": settings, "missing": missing}


def dumbbell_graph(path, report, dark=False):
    """Compare the per-hand and matching-pair loads for each real selector setting."""
    plt = plotting()
    fig, ax = plt.subplots(figsize=(9, 5), layout="constrained")
    colors = DARK_SERIES if dark else ("#146d67", "#345bb8")
    settings = report["settings"]
    indices = range(len(settings))
    pair = settings[0]["pair"] is not None
    if len(settings) > 100:
        if pair:
            ax.plot(indices, [s["pair"] for s in settings], color=colors[1], label="Matching pair")
        ax.plot(indices, [s["per_hand"] for s in settings], color=colors[0], label="Per hand")
        ax.set_ylim(bottom=0)
    else:
        if pair:
            ax.bar([i + .21 for i in indices], [s["pair"] for s in settings], color=colors[1],
                   width=.39, label="Matching pair")
        ax.bar([i - .21 if pair else i for i in indices], [s["per_hand"] for s in settings],
               color=colors[0], width=.39 if pair else .7, label="Per hand")
    ticks = indices[::math.ceil(len(indices) / 28)]
    ax.set_xticks(ticks, [str(settings[i]["per_hand"]) for i in ticks], rotation=60, fontsize=8)
    ax.set_xlabel(f"Per-hand settings ({report['unit']})")
    ax.set_ylabel(f"Total weight ({report['unit']})")
    stage = f" / Stage {report['stage']}" if report.get("stage") else ""
    ax.set_title(f"{report['name']}{stage} / {len(settings)} settings", loc="left", weight="bold",
                 color=DARK_INK if dark else "black")
    ax.legend(loc="upper left")
    save_chart(plt, fig, path, dark)


def run_dumbbell(args, parser):
    try:
        report = dumbbell_report(args.dumbbell, args.stage, args.unit, args.handle, args.plates)
    except (argparse.ArgumentTypeError, ValueError) as exc:
        parser.error(str(exc))
    shown = text_page(report["settings"], args, parser)
    if args.report:
        try:
            args.report.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            parser.error(f"Cannot create report directory: {exc}")
        args.json = args.json or args.report / "dumbbells.json"
        args.csv = args.csv or args.report / "dumbbells.csv"
        args.graph = args.graph or args.report / "dumbbells.png"
    if args.json:
        emit_json(args.json, report)
    if args.graph:
        dumbbell_graph(args.graph, report, args.dark)
    if args.dumbbell in SPINLOCKS:
        if str(args.json) != "-":
            print_spinlock(report, args.handle is not None, shown)
        if args.csv:
            write_spinlock_csv(args.csv, report)
        return
    weights, unit, stage = report["settings"], report["unit"], report["stage"]
    if str(args.json) != "-":
        suffix = f" / Stage {stage}" if stage else ""
        print(f"{report['name']}{suffix} / {len(weights)} weights / results in {unit}")
        print(f"Per hand {weights[0]['per_hand']} to {weights[-1]['per_hand']} {unit}. "
              f"Matching pair {weights[0]['pair']} to {weights[-1]['pair']} {unit}.")
        if stage:
            print(f"Each hand in lb = 5 + 10 x blocks (0-{weights[-1]['blocks']}) + 2.5 x adders (0-2).")
        print(f"{'Selector':<12}{'Adders':>7}{'Per hand':>12}{'Pair':>10}")
        for row in shown:
            adders = row["adders"] if stage else "-"
            print(f"{row['selector']:<12}{adders:>7}{row['per_hand']:>12}{row['pair']:>10}")
        step = DUMBBELLS[args.dumbbell][2]
        gaps = ", ".join(map(str, report["missing"])) or "none"
        print(f"Missing per hand ({unit}) at {step} {report['native_unit']} intervals: {gaps}")
    if args.csv:
        with args.csv.open("w", newline="", encoding="utf-8") as output:
            writer = csv.writer(output)
            writer.writerow(["model", "stage", "unit", "selector", "blocks", "adders", "per_hand", "pair"])
            for row in weights:
                writer.writerow([report["model"], stage, unit, row["selector"], row["blocks"],
                                 row["adders"], row["per_hand"], row["pair"]])


def build_parser():
    parser = argparse.ArgumentParser(
        description=__doc__ + "\nBarbell loads include the bar. Rack counts cover both sides combined.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples
  python3 bench_plates.py 225 300 --all
  python3 bench_plates.py --max --all --page-size 10 --page 2
  python3 bench_plates.py --dumbbell dwp2 --page-size 5 --page 3
  python3 bench_plates.py --bar 20kg --plates "20kg:2,45lb:2,1.25kg:2" --unit kg --max --all
  python3 bench_plates.py --bar 20kg --plates "20kg:2,45lb:2" --unit kg --warmup 60
  python3 bench_plates.py --dumbbell powerblock --stage 3 --unit kg --json -
  python3 bench_plates.py --dumbbell nuobell80 --report dumbbell-report
  python3 bench_plates.py --dumbbell d2cl --unit kg
  python3 bench_plates.py --dumbbell yes4all200 --handle 5lb --plates "10lb:8,5lb:2,2.5lb:2"
  python3 bench_plates.py --dumbbell golds40 --dark --report spinlock-report
  python3 bench_plates.py --max --all --plates "45:6,35:2,25:4,10:4,5:6,2.5:2"
  python3 bench_plates.py --plan --max --report full-range
  python3 bench_plates.py --range 45 225
  python3 bench_plates.py --range 133.1849 153.1849 --increment 10 --shop-lb 1,5,10 --shop-kg 20 --results-unit both
  python3 bench_plates.py --unit kg --range 20 100
  python3 bench_plates.py --range 125 225 --increment 10 --json -
  python3 bench_plates.py --warmup 225 --json -
  python3 bench_plates.py --work 103.0913kg --compare 225lb --unit kg
  python3 bench_plates.py --work 125 --exercise bench --height-in 70 --equivalents
  python3 bench_plates.py --work 40 --exercise curl --height-cm 177.8 --equivalents --json -
  python3 bench_plates.py --work 125 --compare 225 --travel 18 --reps 8 --sets 3
  python3 bench_plates.py --work 125 --session 30 --body-kg 80 --mets 3.5
  python3 bench_plates.py --work 125 --compare 225 --dark --graph work.png

Text, CSV and JSON use Python 3.10+ alone. Charts and reports need Matplotlib.
Request a dumbbell model at bhbmaster@gmail.com or submit a pull request at
https://github.com/bhbmaster/bench-plate-calculator
""")
    parser.add_argument("targets", nargs="*", metavar="WEIGHT",
                        help="Loads in --unit, or tagged 225lb or 60kg. Defaults to 225lb and 300lb with the example rack.")
    modes = parser.add_argument_group("Modes (default: load the bar)").add_mutually_exclusive_group()
    modes.add_argument("--dumbbell", choices=[*DUMBBELLS, *SPINLOCKS], type=str.lower, metavar="MODEL",
                       help="All selector settings or balanced loads for one handle. "
                            f"Selectors: {', '.join(DUMBBELLS)}. Spinlocks: {', '.join(SPINLOCKS)}.")
    modes.add_argument("--plan", action="store_true",
                       help="Find the smallest set covering every 5 lb step (2.5 kg with --unit kg) from the bar to each goal.")
    modes.add_argument("--range", nargs=2, metavar=("MIN", "MAX"),
                       help="Buy a minimum set from the chosen unit catalog for MIN through MAX (up to 2000). Ignores --plates.")
    modes.add_argument("--warmup", metavar="WEIGHT",
                       help="Show reachable loads and plate changes at 40, 60, 80 and 90 percent, then the target.")
    modes.add_argument("--work", metavar="WEIGHT",
                       help="Estimate lifting work in joules, independent of your rack. "
                            "Accepts decimal lb or kg totals (equivalent to 0.25-10500 lb).")
    parser.add_argument("--stage", type=int, choices=(1, 2, 3),
                        help="PowerBlock expansion stage (default 3).")
    parser.add_argument("--handle", metavar="WEIGHT",
                        help="Spinlocks only. Replace the weight of one handle including both collars "
                             "with a measured value, e.g. 4.8lb or 2.2kg.")
    parser.add_argument("--unit", choices=("lb", "kg"), default="lb",
                        help="Unit for total weights and untagged targets (default lb).")
    rack = parser.add_argument_group("Bar and rack")
    rack.add_argument("--bar", metavar="WEIGHT", help="Empty bar (default 45 lb, or 20 kg for --range with --unit kg). Tag metric bars, e.g. 20kg.")
    rack.add_argument("--plates", metavar="WEIGHT:COUNT,...",
                      help=f"Plate counts, e.g. 45lb:4,20kg:2 (default {DEFAULT_PLATES}). "
                           "On spinlocks, replace the plate counts for ONE handle, both ends combined. "
                           "Untagged equipment weights are lb. Plate sizes use quarter-unit steps. Ignored for --range.")
    combos = parser.add_argument_group("All Combos and minimum sets")
    combos.add_argument("--max", dest="max_range", action="store_true",
                        help="Select every reachable total, or the last continuous step with --plan.")
    combos.add_argument("--all", action="store_true", help="List all setups or all tied minimum sets.")
    combos.add_argument("--increment", metavar="STEP",
                        help="Step for --range in the selected unit (default 5 lb or 2.5 kg).")
    for unit, example in (("lb", "1,5,10"), ("kg", "20")):
        combos.add_argument(f"--shop-{unit}", metavar="SIZE,...",
                            help=f"Plate sizes in {unit} for --range, e.g. {example}. "
                                 "Use either or both lists to replace the default catalog.")
    combos.add_argument("--results-unit", choices=("lb", "kg", "both"),
                        help="Display --range totals in these units without changing targets or plate markings.")
    work = parser.add_argument_group("Work on the load (--work)")
    work.add_argument("--exercise", choices=BASE_RISE, metavar="LIFT",
                      help=f"Estimate vertical rise for a lift (default bench press). Choose from {', '.join(BASE_RISE)}.")
    height = work.add_mutually_exclusive_group()
    height.add_argument("--height-in", type=float, metavar="IN",
                        help="Height in inches for the travel estimate (24-120, default 70).")
    height.add_argument("--height-cm", type=float, metavar="CM",
                        help="Height in centimeters for the travel estimate (60.96-304.8).")
    work.add_argument("--travel", type=float, metavar="IN",
                      help="Measured vertical rise per rep in inches. Overrides the height and lift estimate.")
    work.add_argument("--equivalents", action="store_true", default=None,
                      help="Show all matching energy comparisons for one rep, one set and all sets. "
                           "Include them in JSON. Default text shows the largest example for each.")
    work.add_argument("--reps", type=int, metavar="N", help="Reps per set (default: 8).")
    work.add_argument("--sets", type=int, metavar="N", help="Number of sets (default: 3).")
    work.add_argument("--compare", metavar="WEIGHT", help="Compare another load at the same rise, reps and sets.")
    session = parser.add_argument_group("Optional calorie estimate for the whole session (--work)")
    session.add_argument("--session", type=float, metavar="MIN",
                         help="Duration in minutes, including breaks. Requires --body-lb or --body-kg.")
    body = session.add_mutually_exclusive_group()
    body.add_argument("--body-lb", type=float, metavar="LB", help="Body weight in pounds.")
    body.add_argument("--body-kg", type=float, metavar="KG", help="Body weight in kilograms.")
    session.add_argument("--mets", type=float, choices=(3.5, 5, 6), metavar="{3.5,5,6}",
                         help="Average effort in METs. Use 3.5 for mixed lifts (default), 5 for squats or deadlifts, "
                              "or 6 for vigorous lifting. Gross kcal includes resting energy.")
    pages = parser.add_argument_group("Terminal listings")
    pages.add_argument("--page-size", type=page_size, metavar="N|all",
                       help="Show N weights, purchase goals or warm-up steps per page (default all). "
                            "Keeps tied setups together. Exports always include all pages.")
    pages.add_argument("--page", type=positive_int, default=1, metavar="N",
                       help="Page to print, starting at 1. Use with a numeric --page-size.")
    outputs = parser.add_argument_group("Output files")
    outputs.add_argument("--csv", type=Path, metavar="FILE", help="Save results as a spreadsheet-friendly table.")
    outputs.add_argument("--graph", type=Path, metavar="FILE", help="Draw bar setups, loading guides or cumulative work.")
    outputs.add_argument("--overview", type=Path, metavar="FILE", help="Plot setup counts or minimum purchases.")
    outputs.add_argument("--json", type=Path, metavar="FILE", help="Export results as JSON. Use - for JSON on stdout.")
    outputs.add_argument("--report", type=Path, metavar="DIR", help="Save CSV, JSON and charts together.")
    outputs.add_argument("--dark", action="store_true",
                         help="Use dark backgrounds for charts in --graph, --overview and --report.")
    return parser


def resolve_target(ticks, groups, fmt, parser):
    """A converted value printed to four decimals may be reused as a target."""
    if ticks in groups:
        return ticks
    if fmt.tagged:
        matches = [w for w in groups if fmt.show(w) == fmt.show(ticks)]
        if len(matches) == 1:
            return matches[0]
    nearest = min(groups, key=lambda total: abs(total-ticks))
    parser.error(f"{fmt.show(ticks)} {fmt.unit} is unavailable. "
                 f"Nearest attainable total: {fmt.show(nearest)} {fmt.unit}.")


def main():
    parser = build_parser()
    args = parser.parse_args()
    if args.page > 1 and args.page_size is None:
        parser.error("--page above 1 requires a numeric --page-size.")
    if args.work is not None and args.page_size is not None:
        parser.error("Use pagination for weights, purchase goals, warm-up steps or dumbbells.")
    for flag in ("increment", "shop_lb", "shop_kg", "results_unit"):
        if getattr(args, flag) is not None and not args.range:
            parser.error(f"--{flag.replace('_', '-')} requires --range MIN MAX.")
    if args.work is not None or args.warmup is not None or args.dumbbell or args.range:
        if args.targets or args.max_range or args.all or args.overview:
            parser.error("Positional targets, --max, --all and --overview apply only to load and plan modes.")
    if args.stage is not None and not args.dumbbell:
        parser.error("--stage requires --dumbbell powerblock.")
    energy_args = (args.exercise, args.height_in, args.height_cm, args.equivalents,
                   args.travel, args.reps, args.sets, args.compare,
                   args.session, args.body_lb, args.body_kg, args.mets)
    if args.work is None and any(v is not None for v in energy_args):
        parser.error("Work and session parameters require --work WEIGHT.")
    if args.handle is not None and args.dumbbell not in SPINLOCKS:
        parser.error("--handle requires a spinlock dumbbell model.")
    if args.dumbbell:
        if args.bar is not None:
            parser.error("Omit --bar for dumbbells. Use --handle for a spinlock.")
        if args.plates is not None and args.dumbbell not in SPINLOCKS:
            parser.error("Selector models have fixed loads. Omit --plates or choose a spinlock.")
        run_dumbbell(args, parser)
        return
    try:
        labels = {}
        if not args.range:
            args.plates = inventory(DEFAULT_PLATES if args.plates is None else args.plates, labels)
        default_bar = "20kg" if args.range and args.unit == "kg" else "45lb"
        args.bar, bar_unit = parse_mass(default_bar if args.bar is None else args.bar)
        fmt = LoadFormat(args.unit, native_label(args.bar, bar_unit), labels)
        args.targets = [parse_mass(v, args.unit, quarter=not fmt.tagged)[0] for v in args.targets]
        if args.warmup is not None:
            args.warmup = parse_mass(args.warmup, args.unit, quarter=not fmt.tagged)[0]
        if args.work is not None:
            args.work = parse_mass(args.work, args.unit, quarter=False)[0]
            if args.compare is not None:
                args.compare = parse_mass(args.compare, args.unit, quarter=False)[0]
    except argparse.ArgumentTypeError as exc:
        parser.error(str(exc))
    if args.work is not None:
        report = work_report(args, parser)
        set_report_paths(args, parser)
        if args.json:
            emit_json(args.json, report)
        if args.json != Path("-"):
            print_work(report, args)
        if args.csv:
            write_work_csv(args.csv, report)
        if args.graph:
            work_graph(args.graph, report, args.unit, args.dark)
        return
    if args.max_range and args.targets:
        parser.error("Use --max alone or supply explicit targets.")
    set_report_paths(args, parser)
    if args.plan:
        plan_purchases(args, parser, fmt)
        return
    if args.range:
        plan_range(args, parser, fmt)
        return
    groups = enumerate_loads(args.bar, args.plates)
    targets = list(groups) if args.max_range else args.targets
    if args.warmup is not None:
        targets = [args.warmup]
    if not targets:
        standard_rack = args.plates == inventory(DEFAULT_PLATES) and args.bar == units("45")
        targets = [units("225"), units("300")] if standard_rack else [min(groups), max(groups)]
    targets = list(dict.fromkeys(resolve_target(w, groups, fmt, parser) for w in targets))
    if args.warmup is not None:
        report = warmup_report(args.bar, args.plates, groups, targets[0], fmt)
        steps = report["warmup"]
        shown = text_page(steps, args, parser, "steps")
        if args.json:
            emit_json(args.json, report)
        if args.json != Path("-"):
            print_warmup(args.plates, shown, fmt)
        if args.csv:
            write_warmup_csv(args.csv, args.plates, steps, fmt)
        if args.graph:
            loads = [args.bar + 2 * sum(s * n for s, n in zip(args.plates, row["per_side"]))
                     for row in steps]
            target_graph(args.graph, args.bar, args.plates, groups, loads, fmt, args.dark)
        return
    shown = text_page(targets, args, parser)
    if args.json:
        emit_json(args.json, json_report(args.bar, args.plates, fmt, groups=groups))
    if args.json != Path("-"):
        print(f"{len(groups)} weights from {fmt.show(min(groups))} to {fmt.show(max(groups))} {fmt.unit}; "
              f"{sum(map(len, groups.values()))} balanced setups.")
        side = "each side" if fmt.tagged else "each side (lb)"
        for w in shown:
            choices = groups[w]
            print(f"{fmt.show(w)} {fmt.unit}: {2*sum(choices[0])} plates minimum; "
                  f"{side}: {fmt.describe(args.plates, choices[0])}; {len(choices)} setup(s).")
            if args.all:
                for v in choices:
                    print(f"  {2*sum(v):2} plates | {fmt.describe(args.plates, v)} per side")
    if args.csv:
        write_csv(args.csv, args.plates, groups, fmt)
    if args.graph:
        target_graph(args.graph, args.bar, args.plates, groups, targets, fmt, args.dark)
    elif args.report:
        # Paginate the full range to keep images readable and within plotting limits.
        weights = list(groups)
        for i in range(0, len(weights), 12):
            path = args.report / f"barbells-{1 + i // 12:03}.png"
            target_graph(path, args.bar, args.plates, groups, weights[i:i+12], fmt, args.dark)
    if args.overview:
        overview_graph(args.overview, groups, fmt, args.dark)


if __name__ == "__main__":
    try:
        main()
        sys.stdout.flush()
    except BrokenPipeError:
        # Readers such as head can close a long --max listing early.
        with open(os.devnull, "w") as sink:
            os.dup2(sink.fileno(), sys.stdout.fileno())
        raise SystemExit(1) from None
