#!/usr/bin/env python3
"""Find balanced barbell setups and plot the results. Python 3.10+."""
import argparse
import csv
import itertools
import json
import os
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

# Quarter-pound precision includes 1.25 lb microplates.
SCALE = 4
DEFAULT_PLATES = "45:6,35:2,25:4,10:4,5:6,2.5:2"
STEP = 5 * SCALE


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


def plotting():
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        raise SystemExit("Graphing requires matplotlib. Run: python -m pip install matplotlib") from None
    return plt


def target_graph(path, bar, sizes, groups, targets):
    """Draw the two sleeves of the bar for the minimum setup of each target."""
    plt = plotting()
    from matplotlib.patches import FancyBboxPatch, Rectangle
    colors = ["#246875", "#377f69", "#566897", "#975d32", "#904e69", "#895a24"]
    colors_by_size = {size: colors[i % len(colors)] for i, size in enumerate(sizes)}
    longest = max(sum(groups[w][0]) for w in targets)
    half_width = 3.1 + max(2, longest)
    fig, axes = plt.subplots(len(targets), 1, figsize=(max(7.6, half_width*1.02), 1.0+1.65*len(targets)), squeeze=False)
    fig.subplots_adjust(top=1-.77/fig.get_figheight(), bottom=.07, left=.06, right=.94, hspace=.22)
    fig.suptitle("Minimum plates for each lift", x=.06, y=.97, ha="left", weight="bold", fontsize=17, color="#172f38")
    fig.text(.06, 1-.56/fig.get_figheight(), f"{pounds(bar)} lb bar included in each total. Plate labels are in pounds.", color="#465e68", fontsize=10)
    for ax, weight in zip(axes[:, 0], targets):
        v = groups[weight][0]
        side = [size for size, n in zip(sizes, v) for _ in range(n)]
        ax.set(xlim=(-half_width, half_width), ylim=(-.66, 1))
        ax.axis("off")
        ax.text(0,.99, f"{pounds(weight)} lb", transform=ax.transAxes, va="top", fontsize=15, weight="bold", color="#172f38")
        ax.text(1,.99, f"{2*len(side)} plates total  /  {len(side)} per side", transform=ax.transAxes, ha="right", va="top", fontsize=10, color="#465e68")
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
    fig.savefig(path,dpi=180,facecolor="white")
    plt.close(fig)


def overview_graph(path, groups):
    """Chart minimum physical plate count and number of setups for every total."""
    plt = plotting()
    xs = [w/SCALE for w in groups]
    series = ([2*sum(vectors[0]) for vectors in groups.values()],
              [len(vectors) for vectors in groups.values()])
    fig, axes = plt.subplots(2, 1, figsize=(9.2,5.8), sharex=True, layout="constrained")
    for ax, ys, label, color in zip(axes, series, ("Minimum plates on both sides", "Balanced combinations"), ("#246875","#975d32")):
        ax.scatter(xs,ys,s=15,color=color)
        ax.set_title(label,loc="left",weight="bold",fontsize=12)
        ax.set_ylim(bottom=-.7)
        ax.grid(axis="y",alpha=.2)
        ax.spines[["right","top"]].set_visible(False)
    axes[-1].set_xlabel("Total weight including bar (lb)")
    fig.savefig(path,dpi=180,facecolor="white")
    plt.close(fig)


def plan_graph(path, bar, plans):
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
    ink, dim = "#142f43", "#435b6c"
    ax.text(.28, .39, "Barbell loading guide", fontsize=18, color=ink, weight="bold")
    ax.text(.28, .71, f"Totals include a {pounds(bar)} lb bar. Match both sides.",
            fontsize=10.5, color=dim)
    ax.text(.28, 1.65, "Total (lb)", fontsize=10, weight="bold", color=ink)
    for i in range(rows):
        weight = bar + i * STEP
        y = 1.91 + i * .245
        bg = "#e4eff5" if weight in plans else ("#f2f6f8" if i % 2 == 0 else "white")
        ax.add_patch(Rectangle((.20, y-.12), width-.40, .24, color=bg, lw=0))
        ax.text(.69, y, pounds(weight), va="center", ha="center", weight="bold",
                fontsize=10.3, color=ink)
    for index, (goal, rack) in enumerate(plans.items()):
        x = 1.35 + index * 3.75
        color = ["#11675f", "#284f86"][index % 2]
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
    fig.savefig(path, dpi=190)
    plt.close(fig)


def purchase_graph(path, bar, choices, goals):
    """Show the smallest number to own for continuous coverage to each goal."""
    plt = plotting()
    weights = list(choices)
    counts = [sum(options[0].values()) for options in choices.values()]
    fig, ax = plt.subplots(figsize=(8.6, 4.1), layout="constrained")
    ax.set_title("Minimum plates to buy for every 5 lb step", loc="left",
                 color="#142f43", fontsize=15, weight="bold", pad=14)
    ax.step([w/SCALE for w in weights], counts, where="post", color="#146d67", lw=2)
    ax.scatter([w/SCALE for w in weights], counts, s=16, color="#146d67")
    for goal in goals:
        n = sum(choices[goal][0].values())
        ax.scatter(goal/SCALE, n, s=52, color="#b44b16", zorder=3)
        near_start = goal < bar + (weights[-1] - bar) / 3
        ax.annotate(f"{pounds(goal)} lb, {n} plates", (goal/SCALE, n),
                    xytext=(5 if near_start else -5, 10), textcoords="offset points",
                    ha="left" if near_start else "right",
                    weight="bold", color="#953b12")
    ax.set_ylim(-.55, max(counts)+2)
    ax.set_yticks(sorted(set(counts)))
    ax.grid(axis="y", color="#dbe6e9")
    ax.set_axisbelow(True)
    ax.spines[["right","top"]].set_visible(False)
    ax.set_ylabel("Plates to own, both sides")
    ax.set_xlabel(f"Target including the {pounds(bar)} lb bar (lb)")
    fig.savefig(path, dpi=190, facecolor="white")
    plt.close(fig)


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
        plan_graph(args.graph, args.bar, plans)
    if args.overview:
        purchase_graph(args.overview, args.bar, options, goals)


def set_report_paths(args, parser):
    """Choose predictable report names without changing explicit output paths."""
    if not args.report:
        return
    try:
        args.report.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        parser.error(f"Cannot create report directory: {exc}")
    args.csv = args.csv or args.report / ("loading-guide.csv" if args.plan else "combinations.csv")
    args.json = args.json or args.report / ("purchases.json" if args.plan else "loads.json")
    args.overview = args.overview or args.report / ("minimum-purchase.png" if args.plan else "overview.png")
    if args.plan:
        args.graph = args.graph or args.report / "loading-guide.png"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("targets", nargs="*", type=units, help="Total weights in lb (default: 225 300)")
    parser.add_argument("--bar", type=units, default="45", metavar="LB", help="Bar weight in lb (default: 45)")
    parser.add_argument("--plates", type=inventory, default=DEFAULT_PLATES, metavar="LB:COUNT,...", help="Whole-rack counts")
    parser.add_argument("--plan", action="store_true", help="Minimize plates to buy for every 5 lb step through each target")
    parser.add_argument("--max", dest="max_range", action="store_true",
                        help="Select every reachable total, or the last continuous 5 lb step with --plan")
    parser.add_argument("--all", action="store_true", help="Print all setups or all minimum purchases in plan mode")
    parser.add_argument("--csv", type=Path, metavar="FILE", help="Export all setups or each step of the selected plans")
    parser.add_argument("--graph", type=Path, metavar="FILE", help="Draw bar setups or a loading guide in plan mode")
    parser.add_argument("--overview", type=Path, metavar="FILE", help="Plot counts for all totals or minimum purchases in plan mode")
    parser.add_argument("--json", type=Path, metavar="FILE",
                        help="Export every setup or all tied minimum kits. Use - for JSON stdout.")
    parser.add_argument("--report", type=Path, metavar="DIR",
                        help="Write CSV, JSON, overview and loading diagrams into a directory")
    args = parser.parse_args()
    if args.max_range and args.targets:
        parser.error("Use --max alone or supply explicit targets.")
    set_report_paths(args, parser)
    if args.plan:
        plan_purchases(args, parser)
        return
    groups = enumerate_loads(args.bar, args.plates)
    targets = list(groups) if args.max_range else args.targets
    if not targets:
        standard_rack = args.plates == inventory(DEFAULT_PLATES) and args.bar == units("45")
        targets = [units("225"), units("300")] if standard_rack else [min(groups), max(groups)]
    targets = list(dict.fromkeys(targets))
    for w in targets:
        if w not in groups:
            nearest = min(groups, key=lambda total: abs(total-w))
            parser.error(f"{pounds(w)} lb is unavailable. Nearest attainable total: {pounds(nearest)} lb.")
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
        target_graph(args.graph, args.bar, args.plates, groups, targets)
    elif args.report:
        # Paginate the full range to keep images readable and within plotting limits.
        weights = list(groups)
        for i in range(0, len(weights), 12):
            path = args.report / f"barbells-{1 + i // 12:03}.png"
            target_graph(path, args.bar, args.plates, groups, weights[i:i+12])
    if args.overview:
        overview_graph(args.overview, groups)


if __name__ == "__main__":
    try:
        main()
        sys.stdout.flush()
    except BrokenPipeError:
        # Readers such as head can close a long --max listing early.
        with open(os.devnull, "w") as sink:
            os.dup2(sink.fileno(), sys.stdout.fileno())
        raise SystemExit(1) from None
