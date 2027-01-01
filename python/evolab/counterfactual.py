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
import json
import random
import statistics
import subprocess
from pathlib import Path

from . import capability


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
    workdir = Path(workdir)
    scores = {}
    for h in horizons:
        if not pairs and not controls:
            scores[h] = score({"results": []})
            continue
        sets = workdir / f"fork-sets-h{h}.json"
        sets.write_text(json.dumps(request(pairs, controls)))
        done = subprocess.run([binary, "counterfactual", str(checkpoint), "--config", str(config), "--sets", str(sets),
                               "--ticks", str(h), "--threads", "1", "--out", str(workdir / f"forks-h{h}.json")], capture_output=True, text=True)
        if done.returncode != 0:
            raise RuntimeError(f"lab counterfactual failed: {done.stderr.strip()}")
        scores[h] = score(json.loads((workdir / f"forks-h{h}.json").read_text()))
    out = dict(scores[horizons[0]])
    out.update(horizon_keys(horizons, scores))
    return out
