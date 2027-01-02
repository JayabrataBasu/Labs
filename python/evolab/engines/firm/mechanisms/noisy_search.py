"""Noisy search (Levinthal 1997, section 5.1, "Noisy search"), as two rules that replace search.local and search.long_jump.
Docs: docs/engines/firm-landscape-change.md.

The paper: the evaluation of a possible form equals "its true fitness value plus an error term"; the error is uniform from -E to E,
E = Delta * epsilon, Delta "the number of attributes by which the proposed form differs from the current organizational form",
epsilon the intrinsic noise (0 = the prior model; 0.025 "relatively noisy"; 0.01 "low noise"). Survival is not stated to use anything
but true fitness (the paper says noise "affects only search": selection is not re-examined).

NOT GIVEN in the paper, declared here:
 1. Scale. The paper's fitness is an average of N contributions in [0, 1]. Here fitness is a SUM of N integers 0..65535 (contribution
    c stands for c/65536), so the error half-width in fitness units is E = floor(Delta * noise_ppm * N * 65536 / 10^6): noise_ppm = 25000
    is epsilon = 0.025 and, at N = 10, E = Delta * 16384 (0.25 of one contribution's full range per differing attribute). The error
    is a uniform integer in -E .. +E, drawn as below(word, 2E + 1) - E.
 2. The CURRENT form is judged at its true fitness (`reference` = "true"; the paper puts the error on "a possible form"). The
    alternative `reference` = "noisy" gives the current form an independent error as well, half-width E for Delta = 1 (that of the smallest
    move): a declared sensitivity arm, not a reading of the paper.
 3. Every evaluation has its own independent draw. A form is adopted iff perceived fitness of the proposal is STRICTLY greater than
    the current true (or perceived) fitness. Adoption can lower true fitness.
 4. Local search keeps the first-superior rule of search.local: the same keyed examination order (draw indices 0 .. N-2), the first
    neighbour whose PERCEIVED fitness exceeds the current one is adopted, at most one move per tick. Noise draws use indices N .. 2N-1
    (neighbour at position j of the order uses N + j) and 2N (reference), so no draw is shared. With noise_ppm = 0 the rule is
    IDENTICAL to search.local (tested, same state hash).
 5. Long jump: same draws as search.long_jump (index 0: word 0 = the form, word 1 = the attempt gate); noise word = index 1 word 0,
    reference error = index 2 word 0. Delta = Hamming distance between the proposed and current form. noise_ppm = 0 is IDENTICAL to
    search.long_jump (tested). The rule records which firms made an accepted jump this tick (`jumped_this_tick`, for the cohort measure).
"""
from ...philox import below, draw

SCALE = 65536


def half_width(noise_ppm, n, delta):
    return delta * noise_ppm * n * SCALE // 1_000_000


def error(word, width):
    return below(word, 2 * width + 1) - width


class NoisyLocalSearch:
    id, version = "search.noisy_local", 1
    PARAMS = {"noise_ppm": int, "reference": str}

    def __init__(self, stream, params):
        self.stream, self.noise_ppm, self.reference = stream, params["noise_ppm"], params["reference"]
        if not 0 <= self.noise_ppm <= 1_000_000:
            raise ValueError("noise_ppm must be in 0..1000000")
        if self.reference not in ("true", "noisy"):
            raise ValueError("reference must be 'true' or 'noisy'")

    def check(self, engine):
        pass

    def apply(self, engine, firm, tick):
        n, bits = engine.n, engine.forms[firm]
        here = engine.fitness(firm, bits)
        width = half_width(self.noise_ppm, n, 1)
        if self.reference == "noisy":
            here += error(draw(engine.seed, self.stream, tick, firm, 2 * n)[0], width)
        order = list(range(n))
        for j in range(n - 1):
            pick = j + below(draw(engine.seed, self.stream, tick, firm, j)[0], n - j)
            order[j], order[pick] = order[pick], order[j]
        for position, decision in enumerate(order):
            candidate = bits ^ (1 << decision)
            perceived = engine.fitness(firm, candidate) + error(draw(engine.seed, self.stream, tick, firm, n + position)[0], width)
            if perceived > here:
                engine.forms[firm] = candidate
                engine.counts["local_moves"] += 1
                return


class NoisyLongJump:
    id, version = "search.noisy_long_jump", 1
    PARAMS = {"probability_ppm": int, "noise_ppm": int, "reference": str}

    def __init__(self, stream, params):
        self.stream, self.probability_ppm = stream, params["probability_ppm"]
        self.noise_ppm, self.reference = params["noise_ppm"], params["reference"]
        if not 0 <= self.probability_ppm <= 1_000_000 or not 0 <= self.noise_ppm <= 1_000_000:
            raise ValueError("probability_ppm and noise_ppm must be in 0..1000000")
        if self.reference not in ("true", "noisy"):
            raise ValueError("reference must be 'true' or 'noisy'")
        self.jumped_this_tick = set()

    def check(self, engine):
        pass

    def begin_tick(self, engine, tick):
        self.jumped_this_tick = set()

    def apply(self, engine, firm, tick):
        words = draw(engine.seed, self.stream, tick, firm, 0)
        if below(words[1], 1_000_000) >= self.probability_ppm:
            return
        bits = engine.forms[firm]
        candidate = words[0] & ((1 << engine.n) - 1)
        delta = bin(candidate ^ bits).count("1")
        perceived = engine.fitness(firm, candidate) + error(draw(engine.seed, self.stream, tick, firm, 1)[0], half_width(self.noise_ppm, engine.n, delta))
        here = engine.fitness(firm, bits)
        if self.reference == "noisy":
            here += error(draw(engine.seed, self.stream, tick, firm, 2)[0], half_width(self.noise_ppm, engine.n, 1))
        if perceived > here:
            engine.forms[firm] = candidate
            engine.counts["jumps"] += 1
            self.jumped_this_tick.add(firm)


RULES = (NoisyLocalSearch, NoisyLongJump)
