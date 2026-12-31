"""Organizational constructs measured on bonded pairs in one observation window (DR-029). Read-only.

The words come from organization theory; the measures are defined here and mean nothing beyond that. Each is given
for bonds alive at the window's end (`bond_*`) and for all pairs of entities on one site, bonded or not (`cosite_*`):
what bonds would show if they ignored genes. Everything undefined is None, never 0.

**Interdependence** (the vocabulary is Thompson's, 1967). From genes: one partner *needs* the other if it lacks a
product (needs it, cannot build it: `capability.lacks`) that the other builds.
- `*_reciprocal`: each needs the other. Equal to `*_complementary_lacking` in `bonds`.
- `*_sequential`: exactly one needs the other. No order in time is implied.
- `*_pooled`: neither does. They only share a place and a bond; no common output is implied.
The three shares sum to 1. This is need on paper: what actually passes between partners is the boundary measure.

**Specialization.** How differently two entities are equipped, whether or not either needs the difference.
- `*_build_distance`: Jaccard distance between the sets of products each builds (0 same, 1 nothing in common), over
  pairs of which at least one builds something. Its largest attainable value depends on the chemistry: a product
  everyone must build keeps it below 1.
- `*_build_unshared`: number of products that exactly one of the two builds.

**Boundary** (the make-or-buy vocabulary of transaction-cost economics, without costs or contracts). Over entities
whose bond held during the whole window, counting the products each needs:
- `boundary_bond_share`: net amount received from the partner / (that + amount taken from the site), averaged over
  entities that got anything. Net per product, since sharing can pass the same units back and forth.
- `boundary_bond_share_lacked`: the same for products the entity cannot build, the only ones it must obtain.
- `boundary_entities`: how many entities that is. With windows long against the life of a bond, few and long-lived.
- `boundary_site_intake`, `boundary_site_intake_unbonded`: needed products taken from the site per entity and tick, by
  these entities and by those that were alive throughout and never bonded in the window. If the bond replaces the
  site, the first is lower; the two groups may also differ in genes and age.
"""
from collections import defaultdict
from itertools import combinations
from statistics import fmean

from . import capability

KINDS = ("reciprocal", "sequential", "pooled")


def _mean(values):
    return fmean(values) if values else None


def interdependence(lacks_a, builds_a, lacks_b, builds_b):
    """One of KINDS."""
    return KINDS[2 - bool(lacks_a & builds_b) - bool(lacks_b & builds_a)]


def pair_profile(a, b):
    """(kind of interdependence, Jaccard distance or None, products only one builds) for two `(lacks, builds)`."""
    (lacks_a, builds_a), (lacks_b, builds_b) = a, b
    union, unshared = builds_a | builds_b, builds_a ^ builds_b
    return interdependence(lacks_a, builds_a, lacks_b, builds_b), len(unshared) / len(union) if union else None, len(unshared)


def _pair_measures(prefix, pairs, equipment):
    profiles = [pair_profile(equipment[a], equipment[b]) for a, b in pairs]
    out = {f"{prefix}_{kind}": _mean([p[0] == kind for p in profiles]) for kind in KINDS}
    out[f"{prefix}_build_distance"] = _mean([p[1] for p in profiles if p[1] is not None])
    out[f"{prefix}_build_unshared"] = _mean([p[2] for p in profiles])
    return out


def living_bonds(window):
    return [(a, b) for a, b, _, ended in window.bonds if ended is None]


def boundary(window, chemistry):
    throughout = window.entities_start.keys() & window.entities_end.keys()
    partner = {}
    for a, b, formed, ended in window.bonds:
        # A bond acts from the tick after the one it formed in.
        if ended is None and formed < window.start:
            partner.update({a: b, b: a})
    ever = {i for a, b, _, _ in window.bonds for i in (a, b)}
    taken, net = defaultdict(int), defaultdict(int)
    for f in window.flows:
        taken[(f.entity, f.resource)] += f.taken
    for giver, taker, resource, amount in window.handovers or ():
        if partner.get(taker) == giver:
            net[(taker, resource)] += amount
            net[(giver, resource)] -= amount

    def genome(i):
        return window.entities_end[i].genome

    def share(i, wanted):
        bond = sum(max(0, net[(i, r)]) for r in wanted)
        total = bond + sum(taken[(i, r)] for r in wanted)
        return bond / total if total else None

    def shares(wanted_by):
        if window.handovers is None:  # written before handovers were recorded
            return None
        return _mean([s for s in (share(i, wanted_by(genome(i), chemistry)) for i in sorted(partner)) if s is not None])

    def site_intake(members):
        ticks = window.end - window.start
        return _mean([sum(taken[(i, r)] for r in capability.needed(genome(i), chemistry)) / ticks for i in sorted(members)])

    return {
        "boundary_entities": len(partner),
        "boundary_bond_share": shares(capability.needed),
        "boundary_bond_share_lacked": shares(capability.lacks),
        "boundary_site_intake": site_intake(partner),
        "boundary_site_intake_unbonded": site_intake(throughout - ever),
    }


def measure(window, chemistry):
    known = {}
    equipment = {}
    at = defaultdict(list)
    for e in window.entities_end.values():
        g = tuple(e.genome)
        if g not in known:
            known[g] = (capability.lacks(g, chemistry), capability.builds(g, chemistry))
        equipment[e.id] = known[g]
        at[e.site].append(e.id)
    cosite = [pair for here in at.values() for pair in combinations(here, 2)]
    return {**_pair_measures("bond", living_bonds(window), equipment), **_pair_measures("cosite", cosite, equipment), **boundary(window, chemistry)}
