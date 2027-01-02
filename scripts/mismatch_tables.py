"""Regenerates every number quoted in docs/engines/mismatch-investigation.md from the run folders (stdlib only).

Usage: python3 scripts/mismatch_tables.py [runs/mismatch]
Reads runs/mismatch/<spec-name>/run/<cell>/seed-*/series.csv, prints the tables and writes one summary CSV per spec to
docs/experiments/data/mismatch-<spec>.csv (cell means and standard errors of the mean over seeds).
Fitness is scaled as group fitness_total / (30 firms x 10 decisions x 65536): a per-firm mean on the 0..1 scale.
"""
import csv
import glob
import math
import os
import statistics
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else "runs/mismatch"
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "experiments", "data")
SCALE = 30 * 10 * 65536
GROUPS = ("fixed", "random", "semi_intelligent")


def series(spec, cell):
    for path in sorted(glob.glob(f"{ROOT}/{spec}/run/{cell}/seed-*/series.csv")):
        yield {int(r["tick"]): r for r in csv.DictReader(open(path))}


def mean_se(values):
    values = list(values)
    return statistics.mean(values), (statistics.stdev(values) / math.sqrt(len(values)) if len(values) > 1 else float("nan")), len(values)


def cells(spec):
    return sorted(os.listdir(f"{ROOT}/{spec}/run"))


def write(spec, header, rows):
    os.makedirs(DATA, exist_ok=True)
    with open(os.path.join(DATA, f"mismatch-{spec}.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def level_table(spec, ticks, extra=None):
    header = ["cell", "tick", "group", "mean", "se", "n"]
    rows = []
    for cell in cells(spec):
        runs = list(series(spec, cell))
        for t in ticks:
            for g in GROUPS:
                m, se, n = mean_se(int(r[t][f"{g}_fitness_total"]) / SCALE for r in runs)
                rows.append([cell, t, g, f"{m:.4f}", f"{se:.4f}", n])
        if extra:
            for name, fn in extra(runs):
                rows.append([cell, "", name, f"{fn[0]:.4f}", f"{fn[1]:.4f}", fn[2]])
    return header, rows


def show(title, header, rows):
    print(f"\n== {title}")
    for r in rows:
        print("  ", "  ".join(str(x) for x in r))


def main():
    # H1: threshold sweep
    spec = "firm-mismatch-fig10-threshold"
    h, rows = level_table(spec, (50,), extra=lambda runs: [("semi_shifts_per_firm_at_50", mean_se(int(r[50]["shifts_semi_intelligent"]) / 30 for r in runs))])
    write(spec, h, rows)
    show(spec, h, rows)
    # H2: constrained vs not, static
    spec = "firm-mismatch-fig10-constrained"
    h, rows = level_table(spec, (30, 50))
    write(spec, h, rows)
    show(spec, h, rows)
    # H3: dynamic landscape. The landscape changes at ticks 5, 10, ..., 45, so ticks are compared at the SAME PHASE of the change
    # cycle only: phase 0 = the change tick itself (changes act at the start of the tick), phase 3 = three ticks after it.
    spec = "firm-mismatch-fig11-constrained"
    header = ["cell", "phase", "tick", "quantity", "mean", "se", "n"]
    rows = []
    for cell in cells(spec):
        runs = list(series(spec, cell))
        for phase in (0, 3):
            for change in range(5, 46, 5):
                t = change + phase
                if t > 48:
                    continue
                for g in ("semi_intelligent", "random"):
                    m, se, n = mean_se(int(r[t][f"{g}_fitness_total"]) / int(r[t]["fixed_fitness_total"]) for r in runs)
                    rows.append([cell, phase, t, f"{g}/fixed", f"{m:.4f}", f"{se:.4f}", n])
                m, se, n = mean_se(int(r[t]["fixed_fitness_total"]) / SCALE for r in runs)
                rows.append([cell, phase, t, "fixed_absolute", f"{m:.4f}", f"{se:.4f}", n])
    write(spec, header, rows)
    show(spec, header, rows)


main()
