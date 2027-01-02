"""Null worlds and other declared changes to a base config (DR-007).

Each transform takes a config dict and returns a new one. A transform changes exactly one
named mechanism, so an arm's difference from the intact world is its definition.

N1a null.no_secretion - secreted and leaked matter goes out of the system instead of to the site: the
                        producer's budget is unchanged, but nothing is transferred.
N1b null.no_recycling - a dead entity's stocks leave the system instead of returning to its site, which
                        removes the second inter-entity channel (necromass).
N1  = N1a + N1b, the complete "no transfer between entities" null. Run N1a and N1b separately as well:
                        the contrast shows which channel carries an effect.
N2 null.well_mixed    - entities are scattered over the whole lattice every tick: spatial structure removed.
                        This destroys *entity* neighbourhoods; resources still diffuse spatially.
N3 null.neutral       - reproduction and death no longer depend on what genes achieve. Rates must be
                        given explicitly (matched to the intact arm's demography by the experimenter).
N5 null.no_mutation   - every mutation rate is zero: no heritable variation.
N4 (spatially shuffled detector input) is an analysis-level control (see metrics.py).

Containment nulls (DR-022):
null.no_sharing       - hosts and guests exchange nothing while alive: no containment.share, and guests
                        trade with the site. Containment then only ties positions together. One channel
                        remains: a dead guest's stocks still return to its host.
null.random_partition - at host division guests are re-assigned to random eligible hosts on the site,
                        so the association is not inherited.

Partnership nulls (DR-027):
null.random_bonding   - any two free, unpartnered entities on a site may bond, whatever their genes, with the same
                        probability per proposed pair. More entities are eligible, so bonds are also more common:
                        compare who is paired with whom, and not only totals, with the intact arm.
null.no_joint_division - (DR-029) bond.joint_division is removed: partners keep their bond and sharing and divide alone.
null.no_bonds         - no bond.* rule at all. Bind genes still cost their upkeep. Bond measures are missing in such an arm.
null.no_bond_sharing  - partners share nothing. Bonds still form, break, cost their upkeep and move pairs together.

Not a null but an intervention, to be compared with an arm without it (DR-029):
perturb.cull          - one shock.cull at the end of the rule list: at `tick`, each entity is removed with `probability_ppm`;
                        `recycle` says whether what it held stays on its site. All three must be given.
"""
import copy


def _rules(cfg, id_):
    return [r for r in cfg["rules"] if r["id"] == id_]


def _new_stream(cfg):
    return max([r["stream"] for r in cfg["rules"]] + [0]) + 1


def _need(cfg, id_, why):
    found = _rules(cfg, id_)
    if not found:
        raise ValueError(f"transform needs a {id_} rule ({why}) but the base config has none")
    return found


def no_secretion(cfg, **_):
    cfg = copy.deepcopy(cfg)
    for rule in _need(cfg, "metabolism.genes", "to silence secretion"):
        rule["params"]["release_to"] = "sink"
    return cfg


def no_recycling(cfg, **_):
    cfg = copy.deepcopy(cfg)
    found = _rules(cfg, "death.starvation") + _rules(cfg, "death.random") + _rules(cfg, "shock.cull")
    if not found:
        raise ValueError("null.no_recycling needs at least one death.* or shock.cull rule")
    for rule in found:
        rule["params"]["recycle"] = False
    return cfg


def well_mixed(cfg, **_):
    cfg = copy.deepcopy(cfg)
    for rule in _rules(cfg, "move.random"):
        rule["params"]["probability_ppm"] = 0
    cfg["rules"].append({"id": "mix.relocate", "version": 1, "stream": _new_stream(cfg), "params": {"probability_ppm": 1_000_000}})
    return cfg


def neutral(cfg, birth_ppm=None, death_ppm=None, **_):
    if birth_ppm is None or death_ppm is None:
        raise ValueError("null.neutral needs explicit birth_ppm and death_ppm: there are no silent defaults")
    if _rules(cfg, "bond.joint_division"):
        raise ValueError("null.neutral would leave partners dividing by what they hold: apply null.no_joint_division first")
    cfg = copy.deepcopy(cfg)
    division = _need(cfg, "reproduction.division", "to replace it with random birth")
    template = division[0]["params"]
    recycle = all(r["params"]["recycle"] for r in _rules(cfg, "death.starvation")) if _rules(cfg, "death.starvation") else True
    kept = [r for r in cfg["rules"] if r["id"] not in ("reproduction.division", "death.starvation")]
    births = {"id": "reproduction.random", "version": 1, "stream": division[0]["stream"],
              "params": {"probability_ppm": birth_ppm, "site_capacity": template["site_capacity"], "mutation": template["mutation"]}}
    deaths = {"id": "death.random", "version": 1, "stream": _new_stream(cfg), "params": {"probability_ppm": death_ppm, "recycle": recycle}}
    cfg["rules"] = kept + [births, deaths]
    return cfg


def no_mutation(cfg, **_):
    cfg = copy.deepcopy(cfg)
    found = _rules(cfg, "reproduction.division") + _rules(cfg, "reproduction.random") + _rules(cfg, "bond.joint_division")
    if not found:
        raise ValueError("null.no_mutation needs a reproduction rule")
    for rule in found:
        m = rule["params"]["mutation"]
        for key in ("point_ppm", "retarget_ppm", "duplicate_ppm", "delete_ppm"):
            m[key] = 0
    return cfg


def no_sharing(cfg, **_):
    cfg = copy.deepcopy(cfg)
    _need(cfg, "metabolism.genes", "to make guests trade with the site")
    containment = [r for r in cfg["rules"] if r["id"].startswith("containment.")]
    if not containment:
        raise ValueError("null.no_sharing needs a containment rule")
    cfg["rules"] = [r for r in cfg["rules"] if r["id"] != "containment.share"]
    for rule in _rules(cfg, "metabolism.genes"):
        rule["params"]["guests_trade_with"] = "site"
    return cfg


def random_partition(cfg, **_):
    cfg = copy.deepcopy(cfg)
    for rule in _need(cfg, "containment.partition", "to randomise it"):
        rule["params"]["mode"] = "random"
    return cfg


def random_bonding(cfg, **_):
    cfg = copy.deepcopy(cfg)
    for rule in _need(cfg, "bond.pair", "to ignore its tags"):
        rule["params"]["match"] = "any"
    return cfg


def no_bond_sharing(cfg, **_):
    cfg = copy.deepcopy(cfg)
    for rule in _need(cfg, "bond.pair", "to stop its sharing"):
        rule["params"]["share_ppm"] = 0
    return cfg


def no_joint_division(cfg, **_):
    cfg = copy.deepcopy(cfg)
    _need(cfg, "bond.joint_division", "to remove it")
    cfg["rules"] = [r for r in cfg["rules"] if r["id"] != "bond.joint_division"]
    return cfg


def no_bonds(cfg, **_):
    cfg = copy.deepcopy(cfg)
    _need(cfg, "bond.pair", "to remove it")
    cfg["rules"] = [r for r in cfg["rules"] if not r["id"].startswith("bond.")]
    return cfg


def cull(cfg, tick=None, probability_ppm=None, recycle=None, **_):
    if tick is None or probability_ppm is None or recycle is None:
        raise ValueError("perturb.cull needs explicit tick, probability_ppm and recycle: there are no silent defaults")
    cfg = copy.deepcopy(cfg)
    cfg["rules"].append({"id": "shock.cull", "version": 1, "stream": _new_stream(cfg),
                         "params": {"tick": tick, "probability_ppm": probability_ppm, "recycle": recycle}})
    return cfg


def _remove_firm_rule(cfg, rule_id):
    if cfg.get("engine") != "firm":
        raise ValueError(f"this transform is for the firm engine (config engine is {cfg.get('engine', 'cell')!r})")
    kept = [r for r in cfg["rules"] if r["id"] != rule_id]
    if len(kept) == len(cfg["rules"]):
        raise ValueError(f"the config has no {rule_id} rule, so this null would change nothing")
    cfg = copy.deepcopy(cfg)
    cfg["rules"] = kept
    return cfg


def no_long_jump(cfg):
    """Firm engine: firms search only locally (Levinthal 1997, section 3.1, local adaptation alone)."""
    return _remove_firm_rule(cfg, "search.long_jump")


def no_local_search(cfg):
    """Firm engine: firms only try random long jumps."""
    return _remove_firm_rule(cfg, "search.local")


REGISTRY = {
    "null.no_long_jump": no_long_jump,
    "null.no_local_search": no_local_search,
    "null.no_joint_division": no_joint_division,
    "null.no_bonds": no_bonds,
    "perturb.cull": cull,
    "null.random_bonding": random_bonding,
    "null.no_bond_sharing": no_bond_sharing,
    "null.no_sharing": no_sharing,
    "null.random_partition": random_partition,
    "null.no_secretion": no_secretion,
    "null.no_recycling": no_recycling,
    "null.well_mixed": well_mixed,
    "null.neutral": neutral,
    "null.no_mutation": no_mutation,
}


def apply(cfg, transforms):
    """Applies a list of `{ name = ..., **options }` in order."""
    for t in transforms:
        options = {k: v for k, v in t.items() if k != "name"}
        if t["name"] not in REGISTRY:
            raise ValueError(f"unknown transform {t['name']!r}; known: {sorted(REGISTRY)}")
        cfg = REGISTRY[t["name"]](cfg, **options)
    return cfg
