"""Print the tables of RQ1-REPORT.md from docs/experiments/data."""
import csv, json, statistics as st
D = 'docs/experiments/data/'
read = lambda n: list(csv.DictReader(open(D + n + '-summary.csv')))
ARMS = ['intact', 'N1a_no_secretion', 'N1b_no_recycling', 'N2_well_mixed', 'N3_neutral']
vals = lambda g, m: [float(r[m]) for r in g if r[m] != '']
num = lambda x: f'{x:.0f}' if abs(x) >= 100 else f'{x:.3f}'
def cell(v):
    if not v: return 'none'
    return f'{num(st.median(v))} ({num(min(v))} to {num(max(v))}); mean {num(st.mean(v))}' + (f'; n={len(v)}' if len(v) != 30 else '')
for w in ('blackqueen', 'symmetric'):
    print(f'\n### Tests: {w}\n\n| Hypothesis | Estimate [95% interval] | Threshold | Adjusted p | Verdict |\n|---|---|---|---|---|')
    for r in json.load(open(D + f'rq1-{w}-inference.json')):
        print(f"| {r['name'][:2]} | {r['estimate']:+.4f} [{r['low']:+.4f}, {r['high']:+.4f}] | {r['smallest_effect']} | {r['p_adjusted']:.2g} | {r['verdict']} |")
    rows = read(f'rq1-{w}')
    print(f'\n### Distributions: {w}\n\nMedian (min to max); mean. 30 seeds unless stated.\n\n| Measure | ' + ' | '.join(a.split('_')[0] for a in ARMS) + ' |\n|---|' + '---|' * 5)
    for m in ['population', 'births', 'deaths', 'complementary', 'reciprocal_excess', 'lacking_leaked', 'dependent_fraction_leaked', 'dependent_fraction', 'site_E']:
        print(f'| {m} | ' + ' | '.join(cell(vals([r for r in rows if r['arm'] == a], m)) for a in ARMS) + ' |')
for w in ('blackqueen', 'symmetric'):
    rows = read(f'rq1-sensitivity-{w}')
    print(f'\n### Sensitivity: {w}\n\n| leak ppm | decay divisor | consume | H1: complementary, intact / N2 | H2: reciprocal_excess, intact | H4: dependent (leaked), intact / N1b | intact minus N1b |\n|---|---|---|---|---|---|---|')
    pts = sorted({r['point'] for r in rows}, key=lambda p: [int(x.split('=')[1]) for x in p.split('_')])
    for p in pts:
        g = lambda a, m: st.mean(vals([r for r in rows if r['point'] == p and r['arm'] == a], m))
        a, b = g('intact', 'dependent_fraction_leaked'), g('N1b_no_recycling', 'dependent_fraction_leaked')
        print('| ' + ' | '.join(x.split('=')[1] for x in p.split('_')) + f" | {g('intact','complementary'):.2f} / {g('N2_well_mixed','complementary'):.2f} | {g('intact','reciprocal_excess'):+.4f} | {a:.3f} / {b:.3f} | {a-b:+.3f} |")
rows = read('rq1b-containment-explore')
print('\n### Containment\n\n| Arm | contained entities | between-host share | excess over chance |\n|---|---|---|---|')
for a in ('intact', 'no_sharing', 'random_partition'):
    g = [r for r in rows if r['arm'] == a]
    f = lambda m: f'{st.mean(vals(g,m)):.3g} ({min(vals(g,m)):.3g} to {max(vals(g,m)):.3g})'
    print(f"| {a} | {f('contained')} | {f('host_fitness_between')} | {f('host_fitness_between_excess')} |")
