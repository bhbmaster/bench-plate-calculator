# Algorithm videos

How can two setups both weigh 65 lb? Start with a 45 lb bar and watch Python try every way to load two tens and four fives. Then change the question from "Which setups work?" to "Which totals are possible?" to see why a set can save work.

[![Platewise Python Lab](cover.jpg)](step/01-the-puzzle.mp4)

**Start with [the first clip](step/01-the-puzzle.mp4)** or [download the repository](https://github.com/bhbmaster/bench-plate-calculator/archive/refs/heads/main.zip), unzip it and open `videos/index.html` to watch offline. The player advances through the parts of each chapter automatically. On GitHub, use the download button if your browser does not show a player. Both lessons include English narration and on-screen captions.

## Step by step (16 min 30 sec)

The beginner lesson shows each calculation by hand before introducing the code. Pause at the prediction prompts, then play the next few seconds to check your answer.

1. [The 65 lb puzzle](step/01-the-puzzle.mp4)
2. [Follow the two nested loops](step/02-nested-loops.mp4)
3. [Replace loops with product](step/03-product.mp4)
4. [Match sizes and counts with zip](step/04-zip.mp4)
5. [Group setups by weight](step/05-dictionary.mp4)
6. [Choose the fewest plates](step/06-fewest-plates.mp4)
7. [Count rows and columns](step/07-counting-work.mp4)
8. Big O and exponential growth ([Part 1](step/08-big-o-part1.mp4) / [Part 2](step/08-big-o-part2.mp4))
9. [Keep a set of totals](step/09-sets.mp4)
10. [Skip or use the next pair](step/10-skip-or-use.mp4)
11. [Translate the checklist into Python](step/11-subset-sum.mp4)
12. [Measure the work of subset sum](step/12-dp-cost.mp4)
13. [Find the fewest pairs for a target](step/13-fewest-pairs.mp4)
14. [Why the loop runs backward](step/14-loop-direction.mp4)
15. [Read the knapsack code](step/15-knapsack.mp4)
16. [Prove a small rack is enough](step/16-cover-the-gaps.mp4)
17. [Score candidate purchases](step/17-compare-racks.mp4)
18. [Time and space for the search](step/18-purchase-cost.mp4)
19. [Try a new pair and check the answer](step/19-practice.mp4)

## Quick review (7 min 59 sec)

1. [The 65 lb puzzle](quick/01-the-puzzle.mp4)
2. [Cartesian product](quick/02-nested-loops.mp4)
3. Group and rank ([Part 1](quick/03-group-and-rank-part1.mp4) / [Part 2](quick/03-group-and-rank-part2.mp4))
4. Time and memory ([Part 1](quick/04-big-o-part1.mp4) / [Part 2](quick/04-big-o-part2.mp4))
5. Bounded subset sum ([Part 1](quick/05-subset-sum-part1.mp4) / [Part 2](quick/05-subset-sum-part2.mp4) / [Part 3](quick/05-subset-sum-part3.mp4))
6. [0/1 knapsack](quick/06-knapsack.mp4)
7. The purchase problem ([Part 1](quick/07-buy-a-rack-part1.mp4) / [Part 2](quick/07-buy-a-rack-part2.mp4))
8. [Practice](quick/08-practice.mp4)

## Code along

Use Python 3.8 or later. Run these from the repository root. The [lab](Platewise-lab.py) uses only the standard library.

```sh
python3 videos/Platewise-lab.py
python3 videos/Platewise-lab.py --answer
python3 videos/Platewise-lab.py --test
```

Try changing the number of 5 lb plates in `SMALL` from four to two, then run the walkthrough again. Which way of making 65 lb disappears? Restore the original counts before running the tests.

The examples use pounds and matching pairs. The [full calculator](../docs/how-it-works.md) handles mixed units and additional tie-breaking rules. The minimum-count table is an alternative to listing and sorting every setup.
