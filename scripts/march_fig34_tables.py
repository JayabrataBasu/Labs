#!/usr/bin/env python3
"""Tables for docs/engines/march-figures-3-4.md from the summary.csv of the march-fig3 / march-fig4 experiments. Stdlib only.
    python3 scripts/march_fig34_tables.py fig3 <out-dir>/march-fig3-explore/summary.csv
    python3 scripts/march_fig34_tables.py fig4 <out-dir>/march-fig4-p1-09-explore/summary.csv <paper p1: 0.9 or 0.1>
    add "correct" as the last argument for the proportion-correct measure (the text model, configs/march-text.toml): *_correct instead of *_net.
Verdict per cell: "ok" when |engine - paper| <= 0.02 + 2 SE (0.02 = reading error of the figure, generous), else "DIFF".Knowledge = net measure / m (code_net/30; individuals members_net/(n*30), slow_net/(slow_count*30), fast_net/(fast_count*30))."""
import csv
import statistics
import sys
from collections import defaultdict

# values read from March's figures (docs/dossiers/specs/march-group.md lines 209-225), reading error about +-0.01..0.02
FIG3 = {  # fraction fast -> (code, fast, slow, average individual); None where the paper has no curve point
    0.0: (.768, None, .478, .478), 0.1: (.769, .754, .511, .538), 0.2: (.781, .758, .510, .560), 0.5: (.780, .770, .532, .652),
    0.6: (.749, .741, .517, .652), 0.9: (.743, .727, .525, .703), 1.0: (.729, .729, None, .729)}
FIG4 = {"0.9": [.715, .813, .851, .851, .853, .840, .809, .767, .744, .678, .594],
        "0.1": [.763, .733, .675, .645, .642, .615, .610, .616, .619, .613, .609]}


def mean_se(xs):
    return (statistics.mean(xs), statistics.stdev(xs) / len(xs) ** 0.5) if len(xs) > 1 else (xs[0], 0.0)




def verdict(x, se, paper):
    return "ok" if abs(x - paper) <= 0.02 + 2 * se else "DIFF"


def fmt(x, se):
    return "n/a" if x is None else f"{x:.3f} ±{se:.3f}"


def main(a):
    fig, path = a[0], a[1]
    col = "correct" if a[-1] == "correct" else "net"
    rows = defaultdict(list)
    for r in csv.DictReader(open(path)):
        parts = dict(p.split("=") for p in r["point"].replace("_zero_score", "|zero_score").replace("_p3", "|p3").split("|"))
        rows[(parts.get("zero_score", "stored"), parts.get("fast_count") or parts.get("p3"))].append(r)
    for zs in (("stored",) if col == "correct" else ("randomized", "stored")):
        print(f"\n### zero_score = {zs}\n")
        if fig == "fig3":
            print("| fraction fast | runs | code (engine ±SE) | paper | verdict | fast indiv. | paper | verdict | slow indiv. | paper | verdict | avg indiv. | paper | verdict |")
            print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
            for fc in range(0, 51, 5):
                rs = rows[(zs, str(fc))]
                x = lambda f: [f(r) for r in rs]
                code = mean_se(x(lambda r: int(r["code_" + col]) / 30))
                fast = mean_se(x(lambda r: int(r["fast_" + col]) / (int(r["fast_count"]) * 30))) if fc else (None, 0)
                slow = mean_se(x(lambda r: int(r["slow_" + col]) / (int(r["slow_count"]) * 30))) if fc < 50 else (None, 0)
                avg = mean_se(x(lambda r: int(r["members_" + col]) / (50 * 30)))
                p = FIG3.get(fc / 50)
                def pv(i, m): return "" if p is None or p[i] is None else f"{p[i]:.3f} | {verdict(m[0], m[1], p[i])}"
                def pc(i, m): return pv(i, m) or " | "
                print(f"| {fc / 50:.1f} | {len(rs)} | {fmt(*code)} | {pc(0, code)} | {fmt(*fast)} | {pc(1, fast)} | {fmt(*slow)} | {pc(2, slow)} | {fmt(*avg)} | {pc(3, avg)} |")
        else:
            print("| p3 | runs | code (engine ±SE) | paper | diff | verdict |")
            print("|---|---|---|---|---|---|")
            for i in range(11):
                rs = rows[(zs, str(i * 100000))]
                code = mean_se([int(r["code_" + col]) / 30 for r in rs])
                pp = FIG4[a[2]][i]
                print(f"| {i / 10:.1f} | {len(rs)} | {fmt(*code)} | {pp:.3f} | {code[0] - pp:+.3f} | {verdict(code[0], code[1], pp)} |")


main(sys.argv[1:])
