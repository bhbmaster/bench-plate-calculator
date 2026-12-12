#!/usr/bin/env python3
"""Platewise | Find balanced setups, plan plate sets and estimate lifting work."""
import argparse
import csv
import itertools
import json
import os
import sys
from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

# Quarter-pound precision includes 1.25 lb microplates.
SCALE = 4
DEFAULT_PLATES = "45:6,35:2,25:4,10:4,5:6,2.5:2"
STEP = 5 * SCALE
KG_PER_LB = 0.45359237
METERS_PER_INCH = 0.0254
GRAVITY = 9.80665


def units(value):
    """Parse a nonnegative weight in pounds into integer quarter-pound units."""
    try:
        scaled = SCALE * Fraction(value)
        if scaled < 0 or scaled.denominator != 1:
            raise ValueError
    except (ValueError, ZeroDivisionError):
        raise argparse.ArgumentTypeError("Use a nonnegative weight in 0.25 lb increments.") from None
    return int(scaled)


def pounds(value):
    whole, part = divmod(value, SCALE)
    return str(whole) + ("", ".25", ".5", ".75")[part]


def inventory(spec):
    """Read whole-rack counts and return plate sizes in descending order."""
    result = {}
    try:
        for entry in spec.split(","):
            weight, count = entry.split(":")
            size, count = units(weight.strip()), int(count)
            if size <= 0 or count < 0 or size in result:
                raise ValueError
            result[size] = count
    except (ValueError, argparse.ArgumentTypeError):
        raise argparse.ArgumentTypeError("Use unique positive sizes and whole counts, e.g. 45:6,2.5:2.") from None
    return dict(sorted(result.items(), reverse=True))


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


def coverage(bar, rack):
    """Return the last total before the first missing 5 lb step."""
    reachable = {bar}
    for size, count in rack.items():
        for _ in range(count // 2):
            # Only totals from the previous iteration can use the new pair.
            reachable |= {weight + 2 * size for weight in reachable}
    limit = bar
    while limit + STEP in reachable:
        limit += STEP
    return limit


def minimum_racks(bar, plates, goals):
    """Find every minimum-count purchase for each goal and rank by weight."""
    best = {goal: [] for goal in goals}
    fewest = {goal: float("inf") for goal in goals}
    for vector in pair_counts(plates):
        count = 2 * sum(vector)
        rack = {size: 2 * n for size, n in zip(plates, vector) if n}
        limit = coverage(bar, rack)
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


def describe(sizes, vector):
    parts = []
    for size, n in zip(sizes, vector):
        if n:
            parts.append(f"{n} x {pounds(size)}" if n > 1 else pounds(size))
    return " + ".join(parts) or "bare bar"


def write_csv(path, sizes, groups):
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        writer.writerow(["total_lb", "plates_total", "is_minimum", "per_side_lb",
                         *[f"{pounds(size)}_lb_count_per_side" for size in sizes]])
        for weight, vectors in groups.items():
            minimum = sum(vectors[0])
            for v in vectors:
                writer.writerow([pounds(weight), 2 * sum(v), sum(v) == minimum,
                                 describe(sizes, v), *v])


def json_report(bar, plates, *, groups=None, options=None):
    """Use the same size order for all vectors, including tied purchase choices."""
    report = {"bar_lb": bar / SCALE, "sizes_lb": [s / SCALE for s in plates],
              "counts": list(plates.values())}
    if groups is not None:
        report["loads"] = [{"total_lb": w / SCALE, "per_side": choices}
                           for w, choices in groups.items()]
    if options is not None:
        report["plans"] = [
            {"goal_lb": goal / SCALE,
             "kits": [{"counts": [rack.get(size, 0) for size in plates],
                       "through_lb": coverage(bar, rack) / SCALE} for rack in kits]}
            for goal, kits in options.items()]
    return report


def emit_json(path, report):
    data = json.dumps(report, separators=(",", ":"))
    if str(path) == "-":
        print(data)
    else:
        path.write_text(data + "\n", encoding="utf-8")


def lifting_work(weight, travel, reps, sets):
    """Compute the gain in the load's gravitational potential energy on each ascent."""
    lb = weight / SCALE
    height = travel * METERS_PER_INCH
    per_rep = lb * KG_PER_LB * GRAVITY * height
    per_set = per_rep * reps
    return {"total_lb": lb, "travel_in": travel, "reps": reps, "sets": sets,
            "joules_per_rep": per_rep, "joules_per_set": per_set,
            "joules_total": per_set * sets, "volume_lb": lb * reps * sets,
            "distance_m": height * reps * sets}


def work_report(args, parser):
    if any(w is not None and not 0 < w <= 10500 * SCALE for w in (args.work, args.compare)):
        parser.error("Use a total weight from 0.25 to 10500 lb.")
    travel = 18 if args.travel is None else args.travel
    reps = 8 if args.reps is None else args.reps
    sets = 3 if args.sets is None else args.sets
    if not 0 < travel <= 200:
        parser.error("--travel must be greater than 0 and at most 200 inches.")
    if not (1 <= reps <= 1000 and 1 <= sets <= 1000):
        parser.error("--reps and --sets must each be integers from 1 to 1000.")
    report = {"work": lifting_work(args.work, travel, reps, sets)}
    if args.compare is not None:
        report["comparison"] = lifting_work(args.compare, travel, reps, sets)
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


def print_work(report):
    work = report["work"]
    print("Positive work on the load during the upward movement (joules).")
    print(f"{work['sets']} sets x {work['reps']} reps, {work['travel_in']:g} in of vertical travel per rep.")
    for key in ("work", "comparison"):
        if key in report:
            row = report[key]
            print(f"{row['total_lb']:.12g} lb: {row['joules_per_rep']:,.2f} J per rep, "
                  f"{row['joules_per_set']:,.2f} J per set, {row['joules_total']:,.2f} J total.")
            print(f"  Volume: {row['volume_lb']:,.14g} lb. Total upward travel: {row['distance_m']:,.3f} m.")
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


def warmup_report(bar, plates, groups, target):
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
        sleeve = [s / SCALE for s, n in zip(plates, vector) for _ in range(n)]
        keep = 0
        for old, new in zip(previous, sleeve):
            if old != new:
                break
            keep += 1
        steps.append({"percent": pct, "total_lb": total / SCALE, "per_side": vector,
                      "remove_lb": previous[keep:][::-1], "add_lb": sleeve[keep:]})
        previous = sleeve
    return {**json_report(bar, plates), "target_lb": target / SCALE, "warmup": steps}


def size_list(weights):
    return " ".join(f"{w:g}" for w in weights)


def print_warmup(plates, steps):
    print("Warm-up loading guide. Percentages of the total target round down to available weights.")
    print("Changes apply to each side in the order shown. All weights are in lb.")
    for row in steps:
        stage = f"{row['percent']}%" if row["percent"] else "Bar"
        changes = []
        if row["remove_lb"]:
            changes.append("remove " + size_list(row["remove_lb"]))
        if row["add_lb"]:
            changes.append("add " + size_list(row["add_lb"]))
        suffix = "  |  " + " then ".join(changes) if changes else ""
        print(f"{stage:>4}  {row['total_lb']:>8.12g} lb  |  {describe(plates, row['per_side'])}{suffix}")


def write_warmup_csv(path, plates, steps):
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        writer.writerow(["percent", "total_lb", "per_side_lb", "remove_lb", "add_lb",
                         *[f"{pounds(size)}_lb_count_per_side" for size in plates]])
        for row in steps:
            writer.writerow([row["percent"], f"{row['total_lb']:.12g}", describe(plates, row["per_side"]),
                             size_list(row["remove_lb"]), size_list(row["add_lb"]), *row["per_side"]])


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


def work_graph(path, report, dark=False):
    plt = plotting()
    fig, ax = plt.subplots(figsize=(8, 4.4), layout="constrained")
    sets = report["work"]["sets"]
    xs = range(sets + 1)
    colors = DARK_SERIES if dark else ("#146d67", "#975d32")
    for key, color in zip(("work", "comparison"), colors):
        if key in report:
            row = report[key]
            ax.plot(xs, [n * row["joules_per_set"] for n in xs], color=color,
                    marker="o" if sets <= 24 else None, lw=2, label=f"{row['total_lb']:.12g} lb")
    ax.set_title("Cumulative positive work on the load", loc="left", weight="bold",
                 color=DARK_INK if dark else "black")
    ax.set_xlabel("Completed sets")
    ax.set_ylabel("Mechanical work (J)")
    if sets <= 12:
        ax.set_xticks(xs)
    ax.grid(axis="y", alpha=.2)
    ax.legend()
    save_chart(plt, fig, path, dark)


def target_graph(path, bar, sizes, groups, targets, dark=False):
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
    fig.suptitle("Minimum plates for each lift", x=.06, y=.97, ha="left", weight="bold", fontsize=17, color=ink)
    fig.text(.06, 1-.56/fig.get_figheight(), f"{pounds(bar)} lb bar included in each total. Plate labels are in pounds.", color=dim, fontsize=10)
    for ax, weight in zip(axes[:, 0], targets):
        v = groups[weight][0]
        side = [size for size, n in zip(sizes, v) for _ in range(n)]
        ax.set(xlim=(-half_width, half_width), ylim=(-.66, 1))
        ax.axis("off")
        ax.text(0,.99, f"{pounds(weight)} lb", transform=ax.transAxes, va="top", fontsize=15, weight="bold", color=ink)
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
                ax.text(x,-.05,pounds(size),ha="center",va="center",color="white",weight="bold",fontsize=10)
    save_chart(plt, fig, path, dark)


def overview_graph(path, groups, dark=False):
    """Chart minimum physical plate count and number of setups for every total."""
    plt = plotting()
    xs = [w/SCALE for w in groups]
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
    axes[-1].set_xlabel("Total weight including bar (lb)")
    save_chart(plt, fig, path, dark)


def plan_graph(path, bar, plans, dark=False):
    """Display the fewest plates to load at each step for each selected rack."""
    plt = plotting()
    from matplotlib.patches import Rectangle

    rows = (max(plans) - bar) // STEP + 1
    width = 1.45 + 3.75 * len(plans)
    height = 2.0 + rows * 0.245
    fig = plt.figure(figsize=(width, height), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(0, width), ylim=(height, 0))
    ax.axis("off")
    ink, dim = (DARK_INK, DARK_MUTED) if dark else ("#142f43", "#435b6c")
    colors = DARK_SERIES if dark else ("#11675f", "#284f86")
    goal_bg, even, odd = ("#1b4146", DARK_PANEL, DARK_BG) if dark else ("#e4eff5", "#f2f6f8", "white")
    ax.text(.28, .39, "Barbell loading guide", fontsize=18, color=ink, weight="bold")
    ax.text(.28, .71, f"Totals include a {pounds(bar)} lb bar. Match both sides.",
            fontsize=10.5, color=dim)
    ax.text(.28, 1.65, "Total (lb)", fontsize=10, weight="bold", color=ink)
    for i in range(rows):
        weight = bar + i * STEP
        y = 1.91 + i * .245
        bg = goal_bg if weight in plans else (even if i % 2 == 0 else odd)
        ax.add_patch(Rectangle((.20, y-.12), width-.40, .24, color=bg, lw=0))
        ax.text(.69, y, pounds(weight), va="center", ha="center", weight="bold",
                fontsize=10.3, color=ink)
    for index, (goal, rack) in enumerate(plans.items()):
        x = 1.35 + index * 3.75
        color = colors[index % 2]
        label = f"{pounds(goal)} lb goal (buy {sum(rack.values())} plates)"
        ax.text(x, 1.10, label, fontsize=12, weight="bold", color=color)
        shopping = "   ".join(f"{count}x{pounds(size)}" for size, count in rack.items())
        ax.text(x, 1.36, shopping or "Bare bar", fontsize=9.4, color=dim)
        ax.text(x, 1.65, "Load on each side (lb)", fontsize=10, weight="bold", color=color)
        groups = enumerate_loads(bar, rack)
        limit = coverage(bar, rack)
        for i in range(rows):
            weight = bar + i * STEP
            if weight > limit:
                break
            y = 1.91 + i * .245
            recipe = describe(rack, groups[weight][0])
            ax.text(x, y, recipe, fontsize=10.2, va="center", color=color,
                    weight="bold" if weight in plans else "normal")
    save_chart(plt, fig, path, dark, dpi=190)


def purchase_graph(path, bar, choices, goals, dark=False):
    """Show the smallest number to own for continuous coverage to each goal."""
    plt = plotting()
    weights = list(choices)
    counts = [sum(options[0].values()) for options in choices.values()]
    fig, ax = plt.subplots(figsize=(8.6, 4.1), layout="constrained")
    ax.set_title("Minimum plates to buy for every 5 lb step", loc="left",
                 color=DARK_INK if dark else "#142f43", fontsize=15, weight="bold", pad=14)
    line, point = DARK_SERIES if dark else ("#146d67", "#b44b16")
    ax.step([w/SCALE for w in weights], counts, where="post", color=line, lw=2)
    ax.scatter([w/SCALE for w in weights], counts, s=16, color=line)
    for goal in goals:
        n = sum(choices[goal][0].values())
        ax.scatter(goal/SCALE, n, s=52, color=point, zorder=3)
        near_start = goal < bar + (weights[-1] - bar) / 3
        ax.annotate(f"{pounds(goal)} lb, {n} plates", (goal/SCALE, n),
                    xytext=(5 if near_start else -5, 10), textcoords="offset points",
                    ha="left" if near_start else "right",
                    weight="bold", color=point if dark else "#953b12")
    ax.set_ylim(-.55, max(counts)+2)
    ax.set_yticks(sorted(set(counts)))
    ax.grid(axis="y", color="#314951" if dark else "#dbe6e9")
    ax.set_axisbelow(True)
    ax.spines[["right","top"]].set_visible(False)
    ax.set_ylabel("Plates to own, both sides")
    ax.set_xlabel(f"Target including the {pounds(bar)} lb bar (lb)")
    save_chart(plt, fig, path, dark, dpi=190)


def plan_purchases(args, parser):
    limit = coverage(args.bar, args.plates)
    goals = [limit] if args.max_range else sorted(set(args.targets or [units("225"), units("300")]))
    for goal in goals:
        if goal < args.bar or (goal - args.bar) % STEP:
            parser.error("Each goal must be the bar weight plus a multiple of 5 lb.")
    if goals[-1] > limit:
        parser.error(f"This inventory covers every 5 lb step only through {pounds(limit)} lb.")
    steps = range(args.bar, goals[-1] + STEP, STEP)
    options = minimum_racks(args.bar, args.plates, steps if args.overview else goals)
    plans = {goal: options[goal][0] for goal in goals}
    if args.json:
        emit_json(args.json, json_report(args.bar, args.plates,
                                         options={g: options[g] for g in goals}))
    if args.json != Path("-"):
        for goal, rack in plans.items():
            print(f"{pounds(args.bar)} to {pounds(goal)} lb: {sum(rack.values())} plates minimum.")
            kits = options[goal] if args.all else [rack]
            for kit in kits:
                if not kit:
                    print("  Bare bar.")
                    continue
                print(f"  Buy {describe(kit, kit.values())} lb (both sides combined). "
                      f"Full coverage through {pounds(coverage(args.bar, kit))} lb.")
    if args.csv:
        with args.csv.open("w", newline="", encoding="utf-8") as output:
            writer = csv.writer(output)
            writer.writerow(["goal_lb", "plates_owned", "total_lb", "per_side_lb", "plates_loaded"])
            for goal, rack in plans.items():
                groups = enumerate_loads(args.bar, rack)
                for weight in range(args.bar, goal + STEP, STEP):
                    vector = groups[weight][0]
                    writer.writerow([pounds(goal), sum(rack.values()), pounds(weight),
                                     describe(rack, vector), 2 * sum(vector)])
    if args.graph:
        plan_graph(args.graph, args.bar, plans, args.dark)
    if args.overview:
        purchase_graph(args.overview, args.bar, options, goals, args.dark)


def set_report_paths(args, parser):
    """Choose predictable report names without changing explicit output paths."""
    if not args.report:
        return
    try:
        args.report.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        parser.error(f"Cannot create report directory: {exc}")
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


def build_parser():
    parser = argparse.ArgumentParser(
        description=__doc__ + "\nAll loads include the bar. Rack counts cover both sides combined.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples
  python3 bench_plates.py 225 300 --all
  python3 bench_plates.py --max --all --plates "45:6,35:2,25:4,10:4,5:6,2.5:2"
  python3 bench_plates.py --plan --max --report full-range
  python3 bench_plates.py --warmup 225 --json -
  python3 bench_plates.py --work 125 --compare 225 --travel 18 --reps 8 --sets 3
  python3 bench_plates.py --work 125 --session 30 --body-kg 80 --mets 3.5
  python3 bench_plates.py --work 125 --compare 225 --dark --graph work.png

Text, CSV and JSON use Python 3.10+ alone. Charts and reports need Matplotlib.
""")
    parser.add_argument("targets", nargs="*", type=units, metavar="LB",
                        help="One or more total loads. Defaults to 225 and 300 with the example rack.")
    modes = parser.add_argument_group("Modes (default: load the bar)").add_mutually_exclusive_group()
    modes.add_argument("--plan", action="store_true",
                       help="Find the smallest set covering every 5 lb step from the bar to each goal.")
    modes.add_argument("--warmup", type=units, metavar="LB",
                       help="Show reachable loads and plate changes at 40, 60, 80 and 90 percent, then the target.")
    modes.add_argument("--work", type=units, metavar="LB",
                       help="Estimate positive mechanical work in joules for a total load, independent of the rack.")
    rack = parser.add_argument_group("Bar and rack")
    rack.add_argument("--bar", type=units, default="45", metavar="LB", help="Empty bar weight (default: 45 lb).")
    rack.add_argument("--plates", type=inventory, default=DEFAULT_PLATES, metavar="LB:COUNT,...",
                      help=f"Plate sizes and counts (default: {DEFAULT_PLATES}).")
    combos = parser.add_argument_group("All Combos and minimum sets")
    combos.add_argument("--max", dest="max_range", action="store_true",
                        help="Select every reachable total, or the last continuous 5 lb step with --plan.")
    combos.add_argument("--all", action="store_true", help="List all setups or all tied minimum sets.")
    work = parser.add_argument_group("Work on the load (--work)")
    work.add_argument("--travel", type=float, metavar="IN", help="Vertical rise per rep in inches (default: 18).")
    work.add_argument("--reps", type=int, metavar="N", help="Reps per set (default: 8).")
    work.add_argument("--sets", type=int, metavar="N", help="Number of sets (default: 3).")
    work.add_argument("--compare", type=units, metavar="LB", help="Compare another load at the same rise, reps and sets.")
    session = parser.add_argument_group("Optional calorie estimate for the whole session (--work)")
    session.add_argument("--session", type=float, metavar="MIN",
                         help="Duration in minutes, including breaks. Requires --body-lb or --body-kg.")
    body = session.add_mutually_exclusive_group()
    body.add_argument("--body-lb", type=float, metavar="LB", help="Body weight in pounds.")
    body.add_argument("--body-kg", type=float, metavar="KG", help="Body weight in kilograms.")
    session.add_argument("--mets", type=float, choices=(3.5, 5, 6), metavar="{3.5,5,6}",
                         help="Average effort in METs. Use 3.5 for mixed lifts (default), 5 for squats or deadlifts, "
                              "or 6 for vigorous lifting. Gross kcal includes resting energy.")
    outputs = parser.add_argument_group("Output files")
    outputs.add_argument("--csv", type=Path, metavar="FILE", help="Save results as a spreadsheet-friendly table.")
    outputs.add_argument("--graph", type=Path, metavar="FILE", help="Draw bar setups, loading guides or cumulative work.")
    outputs.add_argument("--overview", type=Path, metavar="FILE", help="Plot setup counts or minimum purchases.")
    outputs.add_argument("--json", type=Path, metavar="FILE", help="Export results as JSON. Use - for JSON on stdout.")
    outputs.add_argument("--report", type=Path, metavar="DIR", help="Save CSV, JSON and charts together.")
    outputs.add_argument("--dark", action="store_true",
                         help="Use dark backgrounds for charts in --graph, --overview and --report.")
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    if args.work is not None or args.warmup is not None:
        if args.targets or args.max_range or args.all or args.overview:
            parser.error("Positional targets, --max, --all and --overview apply only to load and plan modes.")
    if args.work is not None:
        report = work_report(args, parser)
        set_report_paths(args, parser)
        if args.json:
            emit_json(args.json, report)
        if args.json != Path("-"):
            print_work(report)
        if args.csv:
            write_work_csv(args.csv, report)
        if args.graph:
            work_graph(args.graph, report, args.dark)
        return
    if any(v is not None for v in (args.travel, args.reps, args.sets, args.compare,
                                    args.session, args.body_lb, args.body_kg, args.mets)):
        parser.error("Work and session parameters require --work LB.")
    if args.max_range and args.targets:
        parser.error("Use --max alone or supply explicit targets.")
    set_report_paths(args, parser)
    if args.plan:
        plan_purchases(args, parser)
        return
    groups = enumerate_loads(args.bar, args.plates)
    targets = list(groups) if args.max_range else args.targets
    if args.warmup is not None:
        targets = [args.warmup]
    if not targets:
        standard_rack = args.plates == inventory(DEFAULT_PLATES) and args.bar == units("45")
        targets = [units("225"), units("300")] if standard_rack else [min(groups), max(groups)]
    targets = list(dict.fromkeys(targets))
    for w in targets:
        if w not in groups:
            nearest = min(groups, key=lambda total: abs(total-w))
            parser.error(f"{pounds(w)} lb is unavailable. Nearest attainable total: {pounds(nearest)} lb.")
    if args.warmup is not None:
        report = warmup_report(args.bar, args.plates, groups, args.warmup)
        steps = report["warmup"]
        if args.json:
            emit_json(args.json, report)
        if args.json != Path("-"):
            print_warmup(args.plates, steps)
        if args.csv:
            write_warmup_csv(args.csv, args.plates, steps)
        if args.graph:
            target_graph(args.graph, args.bar, args.plates, groups,
                         [int(row["total_lb"] * SCALE) for row in steps], args.dark)
        return
    if args.json:
        emit_json(args.json, json_report(args.bar, args.plates, groups=groups))
    if args.json != Path("-"):
        print(f"{len(groups)} weights from {pounds(min(groups))} to {pounds(max(groups))} lb; {sum(map(len, groups.values()))} balanced setups.")
        for w in targets:
            choices = groups[w]
            print(f"{pounds(w)} lb: {2*sum(choices[0])} plates minimum; each side (lb): {describe(args.plates, choices[0])}; {len(choices)} setup(s).")
            if args.all:
                for v in choices:
                    print(f"  {2*sum(v):2} plates | {describe(args.plates, v)} per side")
    if args.csv:
        write_csv(args.csv, args.plates, groups)
    if args.graph:
        target_graph(args.graph, args.bar, args.plates, groups, targets, args.dark)
    elif args.report:
        # Paginate the full range to keep images readable and within plotting limits.
        weights = list(groups)
        for i in range(0, len(weights), 12):
            path = args.report / f"barbells-{1 + i // 12:03}.png"
            target_graph(path, args.bar, args.plates, groups, weights[i:i+12], args.dark)
    if args.overview:
        overview_graph(args.overview, groups, args.dark)


if __name__ == "__main__":
    try:
        main()
        sys.stdout.flush()
    except BrokenPipeError:
        # Readers such as head can close a long --max listing early.
        with open(os.devnull, "w") as sink:
            os.dup2(sink.fileno(), sys.stdout.fileno())
        raise SystemExit(1) from None
