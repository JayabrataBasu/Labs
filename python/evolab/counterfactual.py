"""Dependence and synergy by forking the world (DR-009).

Pairs are taken from the exact partner relation (same-site, reciprocal supply), not from the flux
estimator. From the run's final checkpoint three worlds are run on: the pair alone together, and
each member alone. "Output" of a member is itself if alive plus every descendant ever born (dead ones included).
Control pairs (same site, both dependent, unable to supply each other) are forked the same way, because two
entities sharing one site's stock score below zero whatever they do for each other: the reference is the control.
Several horizons may be given; the sign can change with the horizon, since entities hold large stocks.

synergy(i, j)    = output(i, j together) - output(i alone) - output(j alone)
dependence(i|j)  = output of i with j - output of i alone

Confounds, always report them with the numbers: (1) all other entities are removed in every fork,
so what the community left on the sites is available to solo and pair alike and runs down over the
horizon; (2) two members compete for the same site, which pushes synergy down (conservative);
(3) descendants' random draws differ between forks.
"""
import itertools
import json
import random
import statistics
import subprocess
from pathlib import Path

from . import capability, organization


def choose_pairs(entities, chemistry, count, seed):
    """Up to `count` disjoint same-site pairs that depend on each other's products."""
    at = {}
    for e in sorted(entities, key=lambda e: e.id):
        at.setdefault(e.site, []).append(e)
    candidates = []
    for here in at.values():
        info = [(e.id, capability.dependencies(e.genome, chemistry), capability.makes(e.genome, chemistry)) for e in here]
        for x, (i, needs_i, makes_i) in enumerate(info):
            for j, needs_j, makes_j in info[x + 1:]:
                if needs_i & makes_j and needs_j & makes_i:
                    candidates.append((i, j))
    random.Random(seed).shuffle(candidates)
    used, chosen = set(), []
    for i, j in candidates:
        if len(chosen) < count and i not in used and j not in used:
            chosen.append((i, j))
            used.update((i, j))
    return sorted(chosen)


def choose_control_pairs(entities, chemistry, count, seed, exclude=()):
    """Up to `count` disjoint same-site pairs that both depend on something but cannot supply each other.

    They meet the same competition for one site as reciprocal partners do, so the difference in synergy between the
    two kinds of pair is the part due to supply (zero is not the reference: two entities sharing a site's stock
    do worse than two alone even when they do nothing for each other)."""
    at = {}
    for e in sorted(entities, key=lambda e: e.id):
        if e.id not in exclude:
            at.setdefault(e.site, []).append(e)
    candidates = []
    for here in at.values():
        info = [(e.id, capability.dependencies(e.genome, chemistry), capability.makes(e.genome, chemistry)) for e in here]
        for x, (i, needs_i, makes_i) in enumerate(info):
            for j, needs_j, makes_j in info[x + 1:]:
                if needs_i and needs_j and not needs_i & makes_j and not needs_j & makes_i:
                    candidates.append((i, j))
    random.Random(seed + 1).shuffle(candidates)
    used, chosen = set(), []
    for i, j in candidates:
        if len(chosen) < count and i not in used and j not in used:
            chosen.append((i, j))
            used.update((i, j))
    return sorted(chosen)


def request(pairs, controls=()):
    """Fork sets: reciprocal pairs are named `n:...`, control pairs `cn:...`."""
    sets = []
    for prefix, group in (("", pairs), ("c", controls)):
        for n, (i, j) in enumerate(group):
            sets.append({"name": f"{prefix}{n}:pair", "keep": [i, j], "report": [i, j]})
            sets.append({"name": f"{prefix}{n}:first", "keep": [i], "report": [i]})
            sets.append({"name": f"{prefix}{n}:second", "keep": [j], "report": [j]})
    return {"sets": sets}


def output(member):
    return int(member["alive"]) + member["descendants"]


def _means(by_name, names):
    synergy, dependence = [], []
    for name in names:
        n = name.split(":")[0]
        together = [output(m) for m in by_name[name]]
        alone = [output(by_name[f"{n}:first"][0]), output(by_name[f"{n}:second"][0])]
        synergy.append(sum(together) - sum(alone))
        dependence.extend(t - a for t, a in zip(together, alone))
    return synergy, dependence


def score(result):
    """Mean synergy and dependence over reciprocal pairs, the same for control pairs, and their difference."""
    by_name = {r["name"]: r["members"] for r in result["results"]}
    pairs = sorted(n for n in by_name if n.endswith(":pair") and not n.startswith("c"))
    controls = sorted(n for n in by_name if n.endswith(":pair") and n.startswith("c"))
    synergy, dependence = _means(by_name, pairs)
    control, control_dependence = _means(by_name, controls)
    mean = lambda v: statistics.fmean(v) if v else None
    return {"pairs_tested": len(synergy), "control_pairs_tested": len(control),
            "synergy": mean(synergy), "dependence": mean(dependence),
            "control_synergy": mean(control), "control_dependence": mean(control_dependence),
            "synergy_excess": mean(synergy) - mean(control) if synergy and control else None}


def horizon_keys(horizons, scores):
    """Flatten per-horizon scores into columns `<measure>_h<ticks>`."""
    return {f"{k}_h{h}": v for h in horizons for k, v in scores[h].items()}


def run(binary, checkpoint, config, entities, chemistry, count, ticks, seed, workdir):
    """`ticks` is one horizon or a list of them. Returns the first horizon's scores under the plain names
    (`synergy`, `dependence`, ...) and every horizon's under `<name>_h<ticks>`."""
    horizons = list(ticks) if isinstance(ticks, (list, tuple)) else [ticks]
    pairs = choose_pairs(entities, chemistry, count, seed)
    controls = choose_control_pairs(entities, chemistry, count, seed, exclude={i for p in pairs for i in p})
    sets = request(pairs, controls)
    return _over_horizons(horizons, lambda h: score(_forks(binary, checkpoint, config, sets, h, Path(workdir), "")))


def _over_horizons(horizons, score_at):
    scores = {h: score_at(h) for h in horizons}
    return {**scores[horizons[0]], **horizon_keys(horizons, scores)}


def _forks(binary, checkpoint, config, request, ticks, workdir, prefix):
    """Runs the forks for `ticks` ticks and returns what `lab counterfactual` reports."""
    if not request["sets"]:
        return {"results": []}
    sets, out = workdir / f"{prefix}fork-sets-h{ticks}.json", workdir / f"{prefix}forks-h{ticks}.json"
    sets.write_text(json.dumps(request))
    done = subprocess.run([binary, "counterfactual", str(checkpoint), "--config", str(config), "--sets", str(sets),
                           "--ticks", str(ticks), "--threads", "1", "--out", str(out)], capture_output=True, text=True)
    if done.returncode != 0:
        raise RuntimeError(f"lab counterfactual failed: {done.stderr.strip()}")
    return json.loads(out.read_text())


# ---- bonded pairs (DR-029) ----------------------------------------------------------------
#
# Four forks per bonded pair: both together as they are; each member alone; both together with the bond undone and no
# bond rule from then on (bonds would otherwise form again within ticks).
#
# bond_synergy         = output(together) - output(first alone) - output(second alone)
# bond_effect          = output(together) - output(together, bond undone)      <- the same two entities, the bond alone differs
# bond_control_synergy = the first formula for a control pair: on one site, neither bonded at the time, with the same kind
#                        of interdependence and the closest total stock of products, run without bond rules
# bond_synergy_excess  = mean over pairs that have a control of (bond_synergy - bond_control_synergy)
#
# More confounds than above: (4) in a fork with bond rules, descendants bond too, so an effect is that of bonds in the lineage and
# not of this one bond; (5) controls match in kind and stock, not in age, place or exact genes; (6) with joint division,
# partners must wait for each other and a member alone need not, which lowers bond_synergy and bond_effect.


def choose_bonded_pairs(window, count, seed):
    """Up to `count` of the bonds alive at the window's end, drawn at random."""
    pairs = sorted(organization.living_bonds(window))
    return sorted(random.Random(seed).sample(pairs, min(count, len(pairs))))


def match_controls(window, chemistry, pairs):
    """For each pair an unbonded pair on one site, none used twice, or None if there is none of the same kind."""
    entities = window.entities_end
    hosts = {e.host for e in entities.values() if e.host is not None}
    bonded = {i for p in organization.living_bonds(window) for i in p}
    products = capability.products(chemistry)
    gear = {i: (capability.lacks(e.genome, chemistry), capability.builds(e.genome, chemistry)) for i, e in entities.items()}

    def kind(i, j):
        return organization.pair_profile(gear[i], gear[j])[0]

    def stock(i, j):
        return sum(entities[m].stocks[r] for m in (i, j) for r in products)

    at, candidates = {}, {}
    for i, e in sorted(entities.items()):
        if i not in bonded and i not in hosts and e.host is None:
            at.setdefault(e.site, []).append(i)
    for here in at.values():
        for i, j in itertools.combinations(here, 2):
            candidates.setdefault(kind(i, j), []).append((stock(i, j), i, j))
    used, controls = set(), []
    for pair in pairs:
        target = stock(*pair)
        free = [(abs(s - target), i, j) for s, i, j in candidates.get(kind(*pair), ()) if i not in used and j not in used]
        controls.append(min(free)[1:] if free else None)
        used.update(controls[-1] or ())
    return controls


def request_bonded(pairs, controls):
    """Fork sets: bonded pairs are named `bn:...`, the control of pair n `cn:...`."""
    sets = []
    for prefix, group in (("b", pairs), ("c", controls)):
        for n, pair in enumerate(group):
            if pair is None:
                continue
            i, j = pair
            forks = [("pair", [i, j]), ("first", [i]), ("second", [j])] + ([("unbonded", [i, j])] if prefix == "b" else [])
            sets += [{"name": f"{prefix}{n}:{name}", "keep": ids, "report": ids, "unbonded": prefix == "c" or name == "unbonded"} for name, ids in forks]
    return {"sets": sets}


def score_bonded(result):
    total = {r["name"]: sum(output(m) for m in r["members"]) for r in result["results"]}
    synergy = {name[:-5]: n - total[f"{name[:-5]}:first"] - total[f"{name[:-5]}:second"] for name, n in total.items() if name.endswith(":pair")}
    bonded = [k for k in synergy if k[0] == "b"]
    controls = [k for k in synergy if k[0] == "c"]
    mean = lambda v: statistics.fmean(v) if v else None
    return {"bond_pairs_tested": len(bonded), "bond_control_pairs_tested": len(controls),
            "bond_synergy": mean([synergy[k] for k in bonded]),
            "bond_control_synergy": mean([synergy[k] for k in controls]),
            "bond_synergy_excess": mean([synergy["b" + k[1:]] - synergy[k] for k in controls]),
            "bond_effect": mean([total[f"{k}:pair"] - total[f"{k}:unbonded"] for k in bonded])}


def run_bonded(binary, checkpoint, config, window, chemistry, count, ticks, seed, workdir):
    """Forks of bonded pairs from the window's last tick, with the same horizons and column names as `run`."""
    horizons = list(ticks) if isinstance(ticks, (list, tuple)) else [ticks]
    pairs = choose_bonded_pairs(window, count, seed)
    sets = request_bonded(pairs, match_controls(window, chemistry, pairs))
    return _over_horizons(horizons, lambda h: score_bonded(_forks(binary, checkpoint, config, sets, h, Path(workdir), "bond-")))
