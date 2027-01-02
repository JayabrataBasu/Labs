"""Mechanisms of the firm engine. Each rule has its own random stream (>= 1), a version, and acts on one firm per tick.

search.local v1 - Levinthal 1997, section 2.1: examine the one-decision neighbours and adopt "the first superior form that it
    discovers", not the steepest. Not fixed by the paper and declared here: the examination order is a keyed random permutation of
    the N decisions, redrawn every tick; "superior" means strictly greater fitness; one move at most per tick.
search.local_then_imitate v1 - Csaszar & Siggelkow 2010, section 3.3: local search until stuck, then one imitation period, then local
    search again. Local search here is BEST improvement: test all N one-decision alternatives and take the best; keep the status quo
    if none is strictly higher (differs from Levinthal's first improvement; the two are different mechanisms). Stuck = no move in
    a local-search period; the next period the firm copies `beta` practices exactly from the best performing firm, without
    evaluating them, so the copy can lower performance. `targeting` = "discriminant" (copy from the S decisions whose contribution
    functions are shared) or "nondiscriminant" (from all N).
    Not fixed by the paper and declared here: the template is chosen from the forms at the start of the tick (so the order of firms
    does not matter); "best performing" is the scaled performance of each firm on its own landscape, ties to the lowest firm index
    (a firm may be its own template, which changes nothing); equal-best local alternatives go to the lowest decision index; the beta
    practices are beta distinct decisions chosen by a keyed random permutation.
search.long_jump v1 - same section: each period draw a new form (all N decisions set anew at random) and adopt it if superior.
    `probability_ppm` is how often a firm tries (1000000 = every tick, Levinthal's baseline); acceptance is strict improvement.
"""
from ..philox import below, draw


class LocalSearch:
    id, version = "search.local", 1
    PARAMS = {}

    def __init__(self, stream, params):
        self.stream = stream

    def check(self, engine):
        pass

    def apply(self, engine, firm, tick):
        land, bits = engine.n, engine.forms[firm]
        here = engine.fitness(firm, bits)
        order = list(range(land))
        for j in range(land - 1):                    # Fisher-Yates over the decisions, index j of this firm's draws
            pick = j + below(draw(engine.seed, self.stream, tick, firm, j)[0], land - j)
            order[j], order[pick] = order[pick], order[j]
        for decision in order:
            candidate = bits ^ (1 << decision)
            if engine.fitness(firm, candidate) > here:
                engine.forms[firm] = candidate
                engine.counts["local_moves"] += 1
                return


class LongJump:
    id, version = "search.long_jump", 1
    PARAMS = {"probability_ppm": int}

    def __init__(self, stream, params):
        self.stream, self.probability_ppm = stream, params["probability_ppm"]
        if not 0 <= self.probability_ppm <= 1_000_000:
            raise ValueError("probability_ppm must be in 0..1000000")

    def check(self, engine):
        pass

    def apply(self, engine, firm, tick):
        words = draw(engine.seed, self.stream, tick, firm, 0)
        if below(words[1], 1_000_000) >= self.probability_ppm:
            return
        candidate = words[0] & ((1 << engine.n) - 1)
        if engine.fitness(firm, candidate) > engine.fitness(firm, engine.forms[firm]):
            engine.forms[firm] = candidate
            engine.counts["jumps"] += 1


class LocalThenImitate:
    id, version = "search.local_then_imitate", 1
    PARAMS = {"beta": int, "targeting": str}

    def __init__(self, stream, params):
        self.stream, self.beta, self.targeting = stream, params["beta"], params["targeting"]
        if self.targeting not in ("discriminant", "nondiscriminant"):
            raise ValueError("targeting must be 'discriminant' or 'nondiscriminant'")

    def state_bytes(self, engine):
        return bytes(int(x) for x in engine.wants_imitation)

    def check(self, engine):
        limit = len(engine.shared) if self.targeting == "discriminant" else engine.n
        if not 0 <= self.beta <= limit:
            raise ValueError(f"beta must be in 0..{limit} for {self.targeting} imitation")
        if engine.enumerate is not True:
            raise ValueError("imitation ranks firms by scaled performance, which needs world.enumerate_optima = true (n <= 20)")

    def apply(self, engine, firm, tick):
        bits = engine.forms[firm]
        if engine.wants_imitation[firm]:
            engine.wants_imitation[firm] = False
            best = max(range(len(engine.before)), key=lambda f: (engine.scaled_ppm(f, engine.before[f]), -f))
            pool = list(engine.shared) if self.targeting == "discriminant" else list(range(engine.n))
            for j in range(self.beta):
                pick = j + below(draw(engine.seed, self.stream, tick, firm, j)[0], len(pool) - j)
                pool[j], pool[pick] = pool[pick], pool[j]
                source = (engine.before[best] >> pool[j]) & 1
                bits = (bits & ~(1 << pool[j])) | (source << pool[j])
            engine.forms[firm] = bits
            engine.counts["imitations"] += 1
            return
        here, best_value, best_bits = engine.fitness(firm, bits), None, None
        for decision in range(engine.n):
            candidate = bits ^ (1 << decision)
            value = engine.fitness(firm, candidate)
            if value > here and (best_value is None or value > best_value):
                best_value, best_bits = value, candidate
        if best_bits is None:
            engine.wants_imitation[firm] = True              # stuck: imitate in the following period
        else:
            engine.forms[firm] = best_bits
            engine.counts["local_moves"] += 1


class CognitiveExperiential:
    """search.cognitive_experiential v1 - Gavetti & Levinthal 2000 (ASQ 45(1):113-137), sections "Cognitive search", "Experiential
    search" and "Joint search".

    A firm's representation is a set of N1 of its N decisions. A point of the representation is valued at the average fitness of
    the 2^(N-N1) actual forms consistent with it. "Joint" firms use it once, in period 1 (tick 1): they set their N1 represented
    decisions to the best point of the representation, keep their existing values for the others (the paper: existing practices
    serve as defaults), and from tick 2 search experientially over the remaining decisions (`constrained` = 1) or over all N
    (`constrained` = 0). "Experiential" firms search over all N from tick 1: each tick one trial, a random untried decision is
    flipped and kept if fitness is strictly higher, otherwise reverted and remembered as failed; when every allowed decision has
    failed at the current form the firm is stuck. Moving clears the memory.

    The first `joint_firms` firms are joint, the rest experiential. With `clones` = 1 the second half of the firms start as exact
    clones (form and representation) of the first half, differing only in search mode (the paper's design; needs joint_firms =
    firms / 2). Fitness is compared as integer sums of contributions, so the argmax is exact.

    Not in the paper, declared here: representation = a uniformly random N1-subset (keyed partial Fisher-Yates); ties in the
    argmax go to the lowest point; tick 1 is the cognitive choice only (no experiential trial for joint firms); the order of
    trials is a keyed random draw among untried decisions. Two controls the paper lacks, for the "free off-line evaluation" problem:
    `choice` = "random" replaces the argmax by a random point (the value of the computation itself), and `extra_first_trials`
    gives EXPERIENTIAL firms that many additional trials at tick 1 (a budget-matched experiential arm).
    """
    id, version = "search.cognitive_experiential", 1
    PARAMS = {"n1": int, "joint_firms": int, "clones": int, "constrained": int, "choice": str, "extra_first_trials": int}

    def __init__(self, stream, params):
        self.stream = stream
        self.n1, self.joint_firms, self.clones = params["n1"], params["joint_firms"], params["clones"]
        self.constrained, self.choice, self.extra = params["constrained"], params["choice"], params["extra_first_trials"]
        if self.choice not in ("argmax", "random"):
            raise ValueError("choice must be 'argmax' or 'random'")
        if self.clones not in (0, 1) or self.constrained not in (0, 1) or self.extra < 0:
            raise ValueError("clones and constrained are 0 or 1; extra_first_trials is not negative")

    def check(self, engine):
        n, firms = engine.n, len(engine.forms)
        if engine.shared_count != n:
            raise ValueError("cognitive search needs one landscape for everybody (world.shared = n)")
        if n > 16:
            raise ValueError("cognitive search averages over all 2^N forms: n <= 16")
        if not 1 <= self.n1 < n:
            raise ValueError(f"n1 must be in 1..{n - 1}")
        if not 0 <= self.joint_firms <= firms:
            raise ValueError("joint_firms must be in 0..firms")
        if self.clones and (firms % 2 or self.joint_firms != firms // 2):
            raise ValueError("clones needs an even number of firms and joint_firms = firms / 2")
        self.everything = (1 << n) - 1
        self._engine, self._values_epoch = engine, -1                      # `values` is read lazily and refreshed after landscape changes
        self.rep, self.tried = [], [0] * firms
        for f in range(firms):
            source = f - firms // 2 if self.clones and f >= firms // 2 else f
            pool = list(range(n))
            for j in range(self.n1):
                pick = j + below(draw(engine.seed, self.stream, 0, source, j)[0], n - j)
                pool[j], pool[pick] = pool[pick], pool[j]
            self.rep.append(sum(1 << d for d in pool[: self.n1]))
            if source != f:
                engine.forms[f] = engine.forms[source]
        self.done_cognition = [False] * firms
        self.joint = [f < self.joint_firms for f in range(firms)]     # a firm's search mode; selection rules may copy it from a survivor

    @property
    def values(self):
        """Fitness of every form on the (single) landscape, re-read whenever a landscape change has happened since the last read."""
        if self._values_epoch != self._engine.landscape_epoch:
            self._engine_values = [self._engine.fitness(0, b) for b in range(1 << self._engine.n)]
            self._values_epoch = self._engine.landscape_epoch
        return self._engine_values

    @values.setter
    def values(self, table):
        """Pins a table (used by tests to inject a crafted landscape); it is replaced again at the next landscape change."""
        self._engine_values, self._values_epoch = list(table), self._engine.landscape_epoch

    def state_bytes(self, engine):
        return (b"".join(r.to_bytes(4, "little") + t.to_bytes(4, "little") for r, t in zip(self.rep, self.tried)) + bytes(int(x) for x in self.done_cognition)
                + bytes(int(x) for x in self.joint))

    def copy_firm(self, engine, src, dst):
        """Selection hook: `dst` becomes a full copy of `src` (representation, search mode, trial memory, whether it has done its cognitive choice)."""
        self.rep[dst], self.tried[dst] = self.rep[src], self.tried[src]
        self.done_cognition[dst], self.joint[dst] = self.done_cognition[src], self.joint[src]

    def is_joint(self, firm):
        return self.joint[firm]

    def columns(self, engine):
        """Outcomes per search mode, and the landscape's bounds so that performance can be scaled in analysis."""
        fits = [engine.fitness(f, b) for f, b in enumerate(engine.forms)]
        return {"joint_firms": sum(self.joint), "joint_fitness_total": sum(x for x, j in zip(fits, self.joint) if j),
                "experiential_fitness_total": sum(x for x, j in zip(fits, self.joint) if not j), "landscape_min": min(self.values), "landscape_max": max(self.values)}

    def allowed(self, firm):
        if self.is_joint(firm) and self.constrained:
            return self.everything & ~self.rep[firm]
        return self.everything

    def cognitive_choice(self, engine, firm, tick):
        """Best point of the representation: the assignment of the represented decisions with the highest total fitness over all completions."""
        rep, n = self.rep[firm], engine.n
        positions = [d for d in range(n) if rep >> d & 1]
        totals = [0] * (1 << self.n1)
        for bits, value in enumerate(self.values):
            point = 0
            for j, d in enumerate(positions):
                point |= (bits >> d & 1) << j
            totals[point] += value
        if self.choice == "argmax":
            best = max(range(len(totals)), key=lambda p: (totals[p], -p))
        else:
            best = below(draw(engine.seed, self.stream, tick, firm, n)[0], 1 << self.n1)
        bits = engine.forms[firm] & ~rep
        for j, d in enumerate(positions):
            bits |= (best >> j & 1) << d
        engine.forms[firm] = bits

    def trial(self, engine, firm, tick, index):
        untried = [d for d in range(engine.n) if self.allowed(firm) >> d & 1 and not self.tried[firm] >> d & 1]
        if not untried:
            return False
        decision = untried[below(draw(engine.seed, self.stream, tick, firm, index)[0], len(untried))]
        bits = engine.forms[firm]
        candidate = bits ^ (1 << decision)
        if self.values[candidate] > self.values[bits]:
            engine.forms[firm] = candidate
            self.tried[firm] = 0
            engine.counts["local_moves"] += 1
        else:
            self.tried[firm] |= 1 << decision
        return True

    def apply(self, engine, firm, tick):
        if self.is_joint(firm) and not self.done_cognition[firm]:
            self.done_cognition[firm] = True
            self.cognitive_choice(engine, firm, tick)
            return
        trials = 1 + (self.extra if tick == 1 and not self.is_joint(firm) else 0)
        for i in range(trials):
            if not self.trial(engine, firm, tick, i):
                break


class Aspiration:
    """search.aspiration v1 - performance-feedback (problemistic) search: Cyert & March 1963 as formalised by Levinthal & March 1981
    (exponentially weighted historical aspiration) and Greve 2003, chapters 3 and 5 (historical and social aspiration; search that
    falls with performance and is more likely below aspiration). The papers fix the SHAPE of the rules, not the numbers.

    Each tick a firm with performance P (its fitness) and aspiration L searches with probability `below_ppm` if P <= L (Greve
    eq. 5.1 counts P = L as below) and `above_ppm` otherwise (a step response, Greve Fig 3.2a; the spline of Fig 3.2b has no
    published coefficients). Searching is one first-improvement local move (the LocalSearch move, same draws). Then the aspiration
    is updated:
        target = (1 - w) * P + w * mean of the other firms' P      (w = social_ppm / 1e6; Greve eq. 5.4 with w_a = 1, self excluded)
        L      = A * L + (1 - A) * target                          (A = memory_ppm / 1e6; Greve eq. 3.1 = Levinthal & March's average)
    so the aspiration used at tick t was built from performance up to t-1. Other firms' P is read from the forms at the start of
    the tick (firm order does not matter). Exact integer arithmetic: L is stored times 1,000,000 and floored, so it is within
    1e-6 of the exact rational value (the exact recursion never reaches P from below either).
    Declared, not in the papers: the initial aspiration is the firm's initial performance; the step probabilities; that the
    search act is one local move; that P is the raw integer fitness. A firm whose performance stays above its aspiration
    stops searching and falls back into search only when L overtakes P (P falls, or, with social_ppm > 0, others improve).
    """
    id, version = "search.aspiration", 1
    PARAMS = {"memory_ppm": int, "social_ppm": int, "below_ppm": int, "above_ppm": int}
    ONE = 1_000_000

    def __init__(self, stream, params):
        self.stream = stream
        self.a, self.w, self.p_below, self.p_above = (params[k] for k in ("memory_ppm", "social_ppm", "below_ppm", "above_ppm"))
        for key, v in params.items():
            if not 0 <= v <= self.ONE:
                raise ValueError(f"{key} must be in 0..1000000")
        self.searches = self.below_count = 0

    def check(self, engine):
        self.level = [engine.fitness(f, b) * self.ONE for f, b in enumerate(engine.forms)]

    def state_bytes(self, engine):
        return b"".join(x.to_bytes(16, "little") for x in self.level) + self.searches.to_bytes(8, "little") + self.below_count.to_bytes(8, "little")

    def columns(self, engine):
        return {"aspiration_total_ppm": sum(self.level), "searches": self.searches, "below_aspiration": self.below_count}

    def copy_firm(self, engine, src, dst):
        self.level[dst] = self.level[src]

    def reset_firm(self, engine, firm):
        """Selection hook for a newborn with a random form: aspiration starts at its own performance, as at tick 0."""
        self.level[firm] = engine.fitness(firm, engine.forms[firm]) * self.ONE

    def apply(self, engine, firm, tick):
        ONE, firms = self.ONE, len(engine.forms)
        bits = engine.forms[firm]
        performance = engine.fitness(firm, bits)
        is_below = performance * ONE <= self.level[firm]
        self.below_count += is_below
        chance = self.p_below if is_below else self.p_above
        if below(draw(engine.seed, self.stream, tick, firm, engine.n)[0], ONE) < chance:
            self.searches += 1
            order = list(range(engine.n))
            for j in range(engine.n - 1):
                pick = j + below(draw(engine.seed, self.stream, tick, firm, j)[0], engine.n - j)
                order[j], order[pick] = order[pick], order[j]
            for decision in order:
                candidate = bits ^ (1 << decision)
                if engine.fitness(firm, candidate) > performance:
                    engine.forms[firm] = candidate
                    engine.counts["local_moves"] += 1
                    break
        others = sum(engine.fitness(g, engine.before[g]) for g in range(firms) if g != firm)
        social = others * ONE // (firms - 1) if firms > 1 else performance * ONE
        target = ((ONE - self.w) * performance * ONE + self.w * social) // ONE
        self.level[firm] = (self.a * self.level[firm] + (ONE - self.a) * target) // ONE


REGISTRY = {cls.id: cls for cls in (LocalSearch, LongJump, LocalThenImitate, CognitiveExperiential, Aspiration)}

# Further mechanisms live one per module in the `mechanisms` package; each module defines RULES = (class, ...). A module that
# fails to import stops the engine: nothing is skipped silently.
import importlib
import pkgutil

from . import mechanisms as _mechanisms

for _info in pkgutil.iter_modules(_mechanisms.__path__):
    for _cls in importlib.import_module(f"{_mechanisms.__name__}.{_info.name}").RULES:
        if _cls.id in REGISTRY:
            raise ValueError(f"rule id {_cls.id!r} is defined twice")
        REGISTRY[_cls.id] = _cls
