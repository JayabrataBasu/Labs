"""Reads the per-run series.csv files of firm-levinthal-fig{6,7,9}-explore and prints the Levinthal (1997) figure quantities.
  python3 scripts/levinthal_change_report.py <results folder, the one containing run/> <survival|ratio> [--from TICK]
survival: per cell, mean over runs of cohort_alive / firms (percent) at periods 24, 25, 30, 40, 50 with the standard error of the mean.
ratio:    per cell and period, pooled (sum alive_jumped / sum alive) / (sum dead_jumped / sum dead), and the mean of per-run ratios where both are defined.
Exploratory descriptive output only: no inference."""
import csv
import math
import sys
from pathlib import Path


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def cells(root):
    for cell in sorted(Path(root, "run").iterdir()):
        runs = {}
        for seed_dir in sorted(cell.iterdir()):
            runs[seed_dir.name] = {int(r["tick"]): r for r in rows(seed_dir / "series.csv")}
        yield cell.name, runs


def survival(root, ticks=(24, 25, 26, 30, 40, 50)):
    print(f"{'cell':<44}{'runs':>5}" + "".join(f"{'t=' + str(t):>12}" for t in ticks))
    for name, runs in cells(root):
        out = []
        for t in ticks:
            xs = [100 * int(r[t]["cohort_alive"]) / int(r[t]["firms"]) for r in runs.values()]
            m = sum(xs) / len(xs)
            sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))
            out.append(f"{m:6.1f}+-{sd / math.sqrt(len(xs)):4.1f}")
        print(f"{name:<44}{len(runs):>5}" + "".join(f"{o:>12}" for o in out))


def ratio(root, ticks=(26, 30, 35, 40, 45, 49)):
    print(f"{'cell':<36}{'runs':>5}" + "".join(f"{'t=' + str(t):>18}" for t in ticks) + "   (pooled ratio / mean of per-run ratios [runs defined])")
    for name, runs in cells(root):
        out = []
        for t in ticks:
            A = sum(int(r[t]["cohort_alive"]) for r in runs.values())
            AJ = sum(int(r[t]["cohort_alive_jumped"]) for r in runs.values())
            D = sum(int(r[t]["cohort_dead"]) for r in runs.values())
            DJ = sum(int(r[t]["cohort_dead_jumped"]) for r in runs.values())
            pooled = (AJ / A) / (DJ / D) if A and D and DJ else float("nan")
            per = []
            for r in runs.values():
                a, aj, d, dj = (int(r[t][c]) for c in ("cohort_alive", "cohort_alive_jumped", "cohort_dead", "cohort_dead_jumped"))
                if a and d and dj:
                    per.append((aj / a) / (dj / d))
            out.append(f"{pooled:5.2f}/{(sum(per) / len(per) if per else float('nan')):5.2f}[{len(per)}]")
        print(f"{name:<36}{len(runs):>5}" + "".join(f"{o:>18}" for o in out))


if __name__ == "__main__":
    {"survival": survival, "ratio": ratio}[sys.argv[2]](sys.argv[1])
