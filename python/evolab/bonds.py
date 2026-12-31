"""Statistics of partnerships (`bond.pair`, DR-027) in one observation window. Read-only.

Shares and ages describe the window's last tick; endings are counted over the whole window. Measures
are separate on purpose: how common bonds are, how long they last and who is in them can move apart.

- `bond_mean_age`: ticks since formation, over bonds alive at the end. These are unfinished, so it is not
  a mean duration. `bond_mean_lifetime`: full duration of the bonds that ended in the window.
- `bond_complementary`: share of bonds in which each partner *depends* (in the sense of `capability`) on a
  product the other builds. That definition needs a gene to take the product up, which a partner supplied
  through its bond can do without; `bond_complementary_lacking` drops that condition (needs, cannot build).
- `bond_born_together`: share of bonds formed in the tick in which both partners were born. Joint division makes such
  bonds (DR-029), but two newborns on a site may also find each other in that tick: compare with a world without it.
- `cosite_*`: the same two shares over all pairs of entities on one site, bonded or not: what bonds would
  show if they ignored genes. A share of bonds means nothing without it.
"""
from itertools import combinations
from statistics import fmean

from . import capability

RULE = "bond.pair"


def has_bond_rule(config):
    return any(r["id"] == RULE for r in config["rules"])


def _reciprocal(wants, builds, pairs):
    """Share of `pairs` in which each member wants something the other builds. None without pairs."""
    hits = [bool(wants[a] & builds[b]) and bool(wants[b] & builds[a]) for a, b in pairs]
    return sum(hits) / len(hits) if hits else None


def measure(window, chemistry):
    entities = window.entities_end
    alive = [(a, b, formed) for a, b, formed, ended in window.bonds if ended is None]
    over = [(a, b, formed, ended) for a, b, formed, ended in window.bonds if ended is not None]
    deaths = set(window.deaths)
    genomes = {i: tuple(e.genome) for i, e in entities.items()}
    kinds = {g: (capability.dependencies(g, chemistry), capability.lacks(g, chemistry), capability.builds(g, chemistry)) for g in set(genomes.values())}
    depends, lacks, builds = ({i: kinds[g][k] for i, g in genomes.items()} for k in range(3))
    at = {}
    for e in entities.values():
        at.setdefault(e.site, []).append(e.id)
    cosite = [pair for here in at.values() for pair in combinations(here, 2)]
    partners = [(a, b) for a, b, _ in alive]
    last_tick = window.end - 1
    return {
        "bonds": len(alive),
        "bonded_fraction": 2 * len(alive) / len(entities) if entities else None,
        "bond_mean_age": fmean(last_tick - formed for _, _, formed in alive) if alive else None,
        "bond_born_together": sum(entities[a].born == entities[b].born == formed for a, b, formed in alive) / len(alive) if alive else None,
        "bonds_ended": len(over),
        "bond_mean_lifetime": fmean(ended - formed for _, _, formed, ended in over) if over else None,
        "bond_ended_by_death": sum((t, a) in deaths or (t, b) in deaths for a, b, _, t in over) / len(over) if over else None,
        "bond_complementary": _reciprocal(depends, builds, partners),
        "bond_complementary_lacking": _reciprocal(lacks, builds, partners),
        "cosite_complementary": _reciprocal(depends, builds, cosite),
        "cosite_complementary_lacking": _reciprocal(lacks, builds, cosite),
    }
