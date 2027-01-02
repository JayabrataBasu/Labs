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


REGISTRY = {cls.id: cls for cls in (LocalSearch, LongJump, LocalThenImitate)}
