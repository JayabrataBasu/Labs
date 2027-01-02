"""Selection for the firm engine: who dies, and who takes the empty place. Two mechanisms, one shared skeleton (docs/engines/firm-selection.md).

selection.mortality_replacement v1 - Gavetti & Levinthal 2000 (ASQ 45(1):126-127, "Selection"): each period a firm dies with probability
    1 - F/Fmax, Fmax the current maximum fitness in the population; dead firms are replaced by copies of a randomly chosen survivor.
selection.survival_birth v1 - Levinthal 1997 (Management Science 43(7), section 2.2): in each period (1) the firms of the prior period
    survive or not, with a probability that depends on fitness relative to the population maximum; (2) survivors search; (3) births
    replace the dead so that the population size is constant; a birth is RANDOM with probability equal to the genetic load and
    otherwise a copy of a survivor chosen with probability proportional to fitness. Order (1)-(2)-(3) is the paper's, and it is why this
    rule uses the engine's `begin_tick` (survival) and `end_tick` (births) hooks around the search rules listed in the config.

What the sources do NOT fix, and the choices made here (all of them are declared, none is silent):
 1. The survival probability of Levinthal 1997 is not given in the paper ("determined by its fitness level relative to the most fit
    organization"). `survival` chooses it: "linear" P = F/Fmax (the same as Gavetti & Levinthal's, and the natural reading),
    "squared" P = (F/Fmax)^2 (stronger selection), "threshold" P = 1 if 2F >= Fmax else 0 (deterministic). The three are a sensitivity
    analysis, not a claim about what Levinthal did.
 2. Fmax is the maximum over ALL living firms at the moment of the decision (for Levinthal: at the start of the period, before search;
    for Gavetti & Levinthal, whose order within a period is not given: at the position of the rule in the listed order, so listing it
    after the search rule gives "after this period's search"). Fmax is a population maximum, never the landscape's.
 3. Arithmetic is integer. Fitness is an integer sum; a death is decided by `below(word, Fmax) < Fmax - F` (or `below(word, Fmax^2)
    < Fmax^2 - F^2` for the squared formula): exact probability ceil(m * 2^32 / n) / 2^32, within 2^-32 of m / n, no floats.
    The genetic load is stored in ppm, computed as floor(10^6 * (S * Fmax - sum F) / (S * Fmax)) over the S survivors (0 if S * Fmax = 0).
 4. Ties: all firms at the maximum have probability of death 0 and all survive. If every firm has the same fitness nobody dies.
    If Fmax = 0 then every F = 0 = Fmax, so nobody dies and the division is never made. A firm at Fmax always survives, so the
    survivor set is never empty and a population of one never dies. (An empty population cannot arise; the engine also refuses firms < 1.)
 5. Replacement / birth: the dead firm's SLOT is refilled; the slot keeps its index, and therefore its own landscape when landscapes
    are per firm (world.shared < n): the copied form is evaluated on the slot's landscape, not the parent's. With shared = n (one
    landscape) this is no choice at all. The copy includes the firm's other mechanism state where a rule exposes `copy_firm`
    (cognitive representation, search mode and trial memory; aspiration level; pending imitation): a replica is a full replica.
    Gavetti & Levinthal do not say whether the replica copies representation and type; it must copy type for their Fig 8's proportion to move.
 6. Levinthal's genetic load is computed from the surviving set after search (0 if all survivors are equally fit). Here `load_source` is
    "computed" (that formula, at the time of births) or "fixed" (the value `genetic_load_ppm`, for controlled sweeps); with "computed"
    `genetic_load_ppm` is required but ignored (no silent defaults). A random birth is a uniformly random form; a birth by replication
    copies the parent's form exactly (no copying error: none is in the paper).
 7. Parent choice is proportional to fitness among survivors at the time of births, in index order over the cumulative sum, by
    `below(word, sum F)`. If the survivors' total fitness is 0 the parent is uniform among them.
 8. Random births cannot be combined with a rule that keeps per-firm state but has no `reset_firm` (the cognitive rule: a random newborn has
    no defined representation): refused at start-up. Copy births are always possible.
 9. A firm that dies in `begin_tick` does not search or otherwise act until its slot is refilled at `end_tick` (Levinthal footnote 11: non-
    survivors cannot jump). It is still in the reference populations some rules read (`engine.before`, the aspiration rule's others'
    mean); this is a known, small interaction, stated and not corrected.
10. Only one selection rule per world (their death/birth bookkeeping would collide).
11. `selection.neutral_replacement` is a third rule, the null model (death independent of fitness), declared in its own docstring.

Population-level steps under a per-firm engine: the mortality rule acts once per tick, from `apply` for firm 0, and is a no-op for every
other firm; it reads the forms at that moment and writes only the dead slots, so no firm's fate depends on another firm's already-written
result and the order in which firms are visited cannot matter. The survival/birth rule never uses `apply`. Both use keyed draws
(seed, stream, tick, firm, index) with DISTINCT indices (mortality: 0 death, 1 replacement parent; survival/birth: 0 survival, 1 birth
kind, 2 random form, 3 parent) so no two decisions share a random number.
"""
from ...philox import below, draw

ONE = 1_000_000
FORMULAS = ("linear", "squared", "threshold")


def fitnesses(engine):
    return [engine.fitness(f, b) for f, b in enumerate(engine.forms)]


def copy_firm(engine, src, dst):
    """Make slot `dst` a replica of firm `src`: its form, a pending imitation, and the state of every rule that keeps per-firm state."""
    engine.forms[dst] = engine.forms[src]
    engine.wants_imitation[dst] = engine.wants_imitation[src]
    for rule in engine.rules:
        if hasattr(rule, "copy_firm"):
            rule.copy_firm(engine, src, dst)


def refuse_second_selection(engine, me):
    if sum(1 for r in engine.rules if r.id.startswith("selection.")) != 1:
        raise ValueError(f"{me.id}: only one selection rule per world")


class MortalityReplacement:
    id, version = "selection.mortality_replacement", 1
    PARAMS = {}

    def __init__(self, stream, params):
        self.stream = stream
        self.deaths = self.replications = 0
        self.last_deaths = []

    def check(self, engine):
        refuse_second_selection(engine, self)

    def state_bytes(self, engine):
        return self.deaths.to_bytes(8, "little") + self.replications.to_bytes(8, "little")

    def columns(self, engine):
        return {"deaths": self.deaths, "replications": self.replications}

    def apply(self, engine, firm, tick):
        if firm != 0:                        # one population-level step per tick, done at firm 0
            return
        fits = fitnesses(engine)
        top = max(fits)
        dead = [f for f, x in enumerate(fits) if x < top and below(draw(engine.seed, self.stream, tick, f, 0)[0], top) < top - x]
        gone = set(dead)
        survivors = [f for f in range(len(fits)) if f not in gone]
        for f in dead:
            copy_firm(engine, survivors[below(draw(engine.seed, self.stream, tick, f, 1)[0], len(survivors))], f)
        self.last_deaths = dead
        self.deaths += len(dead)
        self.replications += len(dead)


class SurvivalBirth:
    id, version = "selection.survival_birth", 1
    PARAMS = {"survival": str, "genetic_load_ppm": int, "load_source": str}

    def __init__(self, stream, params):
        self.stream, self.formula = stream, params["survival"]
        self.load_ppm, self.load_source = params["genetic_load_ppm"], params["load_source"]
        if self.formula not in FORMULAS:
            raise ValueError(f"survival must be one of {FORMULAS}")
        if self.load_source not in ("fixed", "computed"):
            raise ValueError("load_source must be 'fixed' or 'computed'")
        if not 0 <= self.load_ppm <= ONE:
            raise ValueError("genetic_load_ppm must be in 0..1000000")
        self.deaths = self.random_births = self.replications = 0
        self.dead, self.last_deaths, self.last_load_ppm = [], [], 0

    def check(self, engine):
        refuse_second_selection(engine, self)
        if self.load_source == "computed" or self.load_ppm > 0:
            for rule in engine.rules:
                if hasattr(rule, "copy_firm") and not hasattr(rule, "reset_firm"):
                    raise ValueError(f"{self.id}: random births are possible but {rule.id} cannot initialise a newborn with a random form; "
                                     "use load_source = 'fixed' and genetic_load_ppm = 0")

    def state_bytes(self, engine):
        return self.deaths.to_bytes(8, "little") + self.random_births.to_bytes(8, "little") + self.replications.to_bytes(8, "little")

    def columns(self, engine):
        return {"deaths": self.deaths, "random_births": self.random_births, "replications": self.replications}

    def apply(self, engine, firm, tick):
        pass                                 # survival is decided in begin_tick, births in end_tick

    def survives(self, engine, tick, firm, x, top):
        if top == 0 or x == top:
            return True
        if self.formula == "threshold":
            return 2 * x >= top
        e = 1 if self.formula == "linear" else 2
        return below(draw(engine.seed, self.stream, tick, firm, 0)[0], top ** e) < x ** e

    def begin_tick(self, engine, tick):
        fits = fitnesses(engine)
        top = max(fits)
        self.dead = [f for f, x in enumerate(fits) if not self.survives(engine, tick, f, x, top)]
        for f in self.dead:
            engine.alive[f] = False
        self.last_deaths = list(self.dead)
        self.deaths += len(self.dead)

    def genetic_load_ppm(self, fits, survivors):
        if self.load_source == "fixed":
            return self.load_ppm
        top, total, count = max(fits[f] for f in survivors), sum(fits[f] for f in survivors), len(survivors)
        return ONE * (count * top - total) // (count * top) if count * top > 0 else 0

    def end_tick(self, engine, tick):
        dead, self.dead = self.dead, []
        if not dead:
            return
        fits = fitnesses(engine)
        gone = set(dead)
        survivors = [f for f in range(len(fits)) if f not in gone]
        load = self.last_load_ppm = self.genetic_load_ppm(fits, survivors)
        total = sum(fits[f] for f in survivors)
        for f in dead:
            if below(draw(engine.seed, self.stream, tick, f, 1)[0], ONE) < load:
                engine.forms[f] = draw(engine.seed, self.stream, tick, f, 2)[0] & ((1 << engine.n) - 1)
                engine.wants_imitation[f] = False
                for rule in engine.rules:
                    if hasattr(rule, "reset_firm"):
                        rule.reset_firm(engine, f)
                self.random_births += 1
            else:
                word = draw(engine.seed, self.stream, tick, f, 3)[0]
                if total == 0:
                    parent = survivors[below(word, len(survivors))]
                else:
                    pick, running = below(word, total), 0
                    for parent in survivors:
                        running += fits[parent]
                        if pick < running:
                            break
                copy_firm(engine, parent, f)
                self.replications += 1
            engine.alive[f] = True


class NeutralReplacement(MortalityReplacement):
    """selection.neutral_replacement v1 - the NULL MODEL for mortality_replacement, not a mechanism from the literature: each firm dies with
    probability `death_ppm` whatever its fitness, and dead firms are replaced by copies of a uniformly random survivor (same draws, same
    replacement, same bookkeeping). It keeps everything except the fitness dependence, so that drift (a finite population copying
    at random moves the mix of firm types without any selection) can be separated from selection. If every firm would die in one tick,
    nobody dies that tick (declared; needs death_ppm < 1000000, and is negligible for death_ppm far from 1)."""
    id, version = "selection.neutral_replacement", 1
    PARAMS = {"death_ppm": int}

    def __init__(self, stream, params):
        super().__init__(stream, params)
        self.death_ppm = params["death_ppm"]
        if not 0 <= self.death_ppm < ONE:
            raise ValueError("death_ppm must be in 0..999999")

    def apply(self, engine, firm, tick):
        if firm != 0:
            return
        firms = len(engine.forms)
        dead = [f for f in range(firms) if below(draw(engine.seed, self.stream, tick, f, 0)[0], ONE) < self.death_ppm]
        if len(dead) == firms:
            dead = []
        gone = set(dead)
        survivors = [f for f in range(firms) if f not in gone]
        for f in dead:
            copy_firm(engine, survivors[below(draw(engine.seed, self.stream, tick, f, 1)[0], len(survivors))], f)
        self.last_deaths = dead
        self.deaths += len(dead)
        self.replications += len(dead)


RULES = (MortalityReplacement, SurvivalBirth, NeutralReplacement)
