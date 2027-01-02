"""Two imitation mechanisms for the firm engine (docs/engines/firm-imitation.md). Integer arithmetic only; every draw is a keyed
Philox draw with its own index.

imitation.rivkin_error v1 - Rivkin (2000), "Imitation of Complex Strategies", Management Science 46(6), heuristic B ("follow the
    leader"). The imitator tries to adjust J of its N decisions to the benchmark firm's; "the probability that each decision is
    matched correctly" is theta, so each adjusted decision is correct with probability theta_ppm / 1e6, independently.
    Source-supported (docs/dossiers/specs/imitation-group.md, Rivkin section 1.4 and Table 6): per-decision independent
    Bernoulli(theta); the imitator knows the benchmark's form; Table 6 panel C (decisions differing from the benchmark = N(1 - theta),
    J = N) implies that a FAILED decision is set to the wrong value.
    DECLARED, not fixed by the paper (spec section 3, items 3, 4 and the benchmark definition):
    - `failure`: what a failed decision becomes. "complement" (implied by Table 6 panel C): the opposite of the benchmark's value,
      whatever the firm held before, so the error is relative to the benchmark and the firm's own form does not matter.
      "keep_own": the decision is left as the firm had it. "redraw": a fresh fair bit. The last two are sensitivity arms.
    - The error applies to every one of the J adjusted decisions, including those the firm already shares with the benchmark.
    - Which J decisions when J < N: a keyed random subset (partial Fisher-Yates, redrawn at every attempt); the others are kept.
    - `benchmark`: a firm index, or -1 = the firm with the highest raw fitness at the start of the rule's pass (ties to the lowest
      index). NOT Rivkin's benchmark (the best of 100 exploratory hill-climbs); it is read from the start-of-pass snapshot and the
      benchmark firm itself never imitates.
    - `accept`: "always" (Table 6 reports the state right after the jump; acceptance is not stated) or "if_better" (adopt only
      if strictly higher fitness).
    - Timing: an attempt at tick `at_tick`, and again every `repeat_every` ticks (0 = once only).
    - Order with local search: rules apply in the listed order, so "jump then hill-climb" (Rivkin's hybrid) is [imitation,
      search.local] and the reverse [search.local, imitation]. The paper does not fix it; it is the config's choice.
    Not built: heuristic C's stopping rule and re-aiming, the second protocol (an evolving benchmark), a benchmark found by search.
    One landscape for every firm is required (world.shared = n), as in Rivkin.

imitation.copy_best_or_flip v1 - Lazer & Friedman (2007), "The Network Structure of Exploration and Exploitation", Administrative
    Science Quarterly 52(4): 667-694. Source text: literature/text/lazer-friedman-2007-network-structure-exploration-exploitation.txt.
    FIXED BY THE PAPER (quotes in docs/engines/firm-imitation.md): each round has two exclusive stages. (1) An actor that sees a
    superior solution among the actors it is connected to copies the most successful one (complete copy in the base model).
    (2) Otherwise it changes one randomly chosen bit and keeps the change only if it improves. Copying error e: each bit in which
    the copier differs from the copied is replaced with probability 1 - e and stays with probability e; if the error-induced
    state is inferior the actor reverts to its status quo. Velocity: the probability an actor looks at its network in a round.
    Ties are two-way (symmetric). Networks: linear, totally connected, Erdos-Renyi random (each pair linked with probability p),
    small world (a lattice in which each actor talks to its four closest neighbours, with a number of links rewired to
    distant nodes).
    DECLARED (the paper leaves these open, or the integer engine needs a rule):
    - Updates are synchronous: superiority, the best neighbour and the copied string are read from the start-of-pass snapshot.
    - "Superior" = strictly higher raw integer fitness than the actor's own. The most successful neighbour has the highest
      fitness, ties to the lowest firm index.
    - The flip keeps the change only for a STRICT improvement.
    - The error test: the error-induced state is "inferior" iff its fitness is strictly lower; equal fitness is adopted. The
      reversion applies to every copy (the paper applies it with e = 0 too, where it never triggers).
    - A reverted copy ends the round: the actor does not also flip (stage 2 runs only when nobody visible is superior).
    - An actor that does not look this round (velocity): `not_looking` = "search" (it skips stage 1 and does stage 2) or "idle"
      (it does nothing). The paper says only that actors "look around less frequently".
    - A looked-at network with nobody superior goes to stage 2 (the paper's "if no one is more successful").
    - Graph generation (keyed, integer only): `linear` = firm i is tied to i-1 and i+1 (no wrap-around); `complete`;
      `random` = each unordered pair i < j linked iff a keyed draw (seed, stream, tick 0, i, j) is below `edge_ppm`;
      `small_world` = the circular lattice with `radius` neighbours on each side (the paper: 2), then `rewirings` distinct lattice
      links chosen by a keyed partial Fisher-Yates over the lattice links, each moved at its first end to a node that is neither
      that end nor already tied to it, drawn uniformly from the eligible ones (Watts-Strogatz style; the paper gives no
      procedure). Rewiring can disconnect the graph; `components()` reports it. Unused graph parameters must be 0.
    - Not built: hub-spoke and caveman networks, the r^8 score transform and the ratio to the global maximum (reporting only;
      the series has fitness_total and global_fitness), the velocity clock being "asynchronous" beyond per-round Bernoulli looking.
    NK landscape: the paper's K partners are random per bit (world.neighbours = "random"); score is the SUM here (mean there).
    One landscape for every firm is required (world.shared = n).
"""
from ...philox import below, draw

ONE = 1_000_000
LOOK_INDEX = 40          # draw index for the velocity test; flip bit = 0, copy bit d = 1 + d (d < 32)


def visibility(graph, firms, radius, edge_ppm, rewirings, seed, stream):
    """The visibility graph as a tuple of sorted neighbour tuples. Symmetric by construction; a function of its arguments only."""
    if graph == "complete":
        return tuple(tuple(g for g in range(firms) if g != f) for f in range(firms))
    if graph == "linear":
        return tuple(tuple(g for g in (f - 1, f + 1) if 0 <= g < firms) for f in range(firms))
    if graph == "random":
        links = [set() for _ in range(firms)]
        for i in range(firms):
            for j in range(i + 1, firms):
                if below(draw(seed, stream, 0, i, j)[0], ONE) < edge_ppm:
                    links[i].add(j)
                    links[j].add(i)
        return tuple(tuple(sorted(s)) for s in links)
    if graph == "small_world":
        links = [set() for _ in range(firms)]
        lattice = []
        for d in range(1, radius + 1):
            for i in range(firms):
                lattice.append((i, (i + d) % firms))
                links[i].add((i + d) % firms)
                links[(i + d) % firms].add(i)
        for s in range(rewirings):                      # keyed partial Fisher-Yates over the lattice links
            pick = s + below(draw(seed, stream, 0, 0, s)[0], len(lattice) - s)
            lattice[s], lattice[pick] = lattice[pick], lattice[s]
            u, v = lattice[s]
            links[u].discard(v)
            links[v].discard(u)
            eligible = [w for w in range(firms) if w != u and w not in links[u]]
            w = eligible[below(draw(seed, stream, 0, 1, s)[0], len(eligible))]
            links[u].add(w)
            links[w].add(u)
        return tuple(tuple(sorted(s)) for s in links)
    raise ValueError("graph must be 'linear', 'complete', 'random' or 'small_world'")


def components(neighbours):
    """Number of connected components of a visibility graph."""
    seen, count = set(), 0
    for start in range(len(neighbours)):
        if start in seen:
            continue
        count += 1
        stack = [start]
        while stack:
            f = stack.pop()
            if f not in seen:
                seen.add(f)
                stack.extend(neighbours[f])
    return count


class _PassCache:
    """Values that depend only on the start-of-pass snapshot `engine.before` (a new list object for every rule pass)."""
    _ref = None

    def _fresh(self, engine):
        if self._ref is not engine.before:
            self._ref = engine.before
            return True
        return False


class RivkinError(_PassCache):
    id, version = "imitation.rivkin_error", 1
    PARAMS = {"theta_ppm": int, "j": int, "benchmark": int, "at_tick": int, "repeat_every": int, "failure": str, "accept": str}

    def __init__(self, stream, params):
        self.stream = stream
        self.theta, self.j, self.benchmark, self.at_tick, self.repeat = (params[k] for k in ("theta_ppm", "j", "benchmark", "at_tick", "repeat_every"))
        self.failure, self.accept = params["failure"], params["accept"]
        if not 0 <= self.theta <= ONE:
            raise ValueError("theta_ppm must be in 0..1000000")
        if self.failure not in ("complement", "keep_own", "redraw"):
            raise ValueError("failure must be 'complement', 'keep_own' or 'redraw'")
        if self.accept not in ("always", "if_better"):
            raise ValueError("accept must be 'always' or 'if_better'")
        if self.at_tick < 1 or self.repeat < 0:
            raise ValueError("at_tick must be >= 1 and repeat_every >= 0")
        self.attempts = self.matches = self.adopted = 0
        self.bench_firm, self.bench_fitness = -1, 0

    def check(self, engine):
        firms = len(engine.forms)
        if engine.shared_count != engine.n:
            raise ValueError("imitation.rivkin_error needs one landscape for everybody (world.shared = n)")
        if firms < 2 or not -1 <= self.benchmark < firms:
            raise ValueError("needs at least 2 firms and benchmark in -1..firms-1")
        if not 0 <= self.j <= engine.n:
            raise ValueError(f"j must be in 0..{engine.n}")

    def state_bytes(self, engine):
        return b"".join(x.to_bytes(8, "little") for x in (self.attempts, self.matches, self.adopted))

    def columns(self, engine):
        return {"rivkin_attempts": self.attempts, "rivkin_matches": self.matches, "rivkin_adopted": self.adopted,
                "rivkin_benchmark_firm": self.bench_firm, "rivkin_benchmark_fitness": self.bench_fitness}

    def _benchmark(self, engine):
        if self._fresh(engine):
            fits = [engine.fitness(g, b) for g, b in enumerate(engine.before)]
            self._bench = self.benchmark if self.benchmark >= 0 else max(range(len(fits)), key=lambda g: (fits[g], -g))
            self._bench_fit = fits[self._bench]
        return self._bench, self._bench_fit

    def due(self, tick):
        if tick < self.at_tick:
            return False
        return (tick - self.at_tick) % self.repeat == 0 if self.repeat else tick == self.at_tick

    def apply(self, engine, firm, tick):
        if not self.due(tick):
            return
        bench, bench_fit = self._benchmark(engine)
        self.bench_firm, self.bench_fitness = bench, bench_fit
        if firm == bench:
            return
        n, target, own = engine.n, engine.before[bench], engine.forms[firm]
        chosen = list(range(n))
        if self.j < n:
            for j in range(n - 1):                        # keyed partial Fisher-Yates: which decisions are adjusted
                pick = j + below(draw(engine.seed, self.stream, tick, firm, j)[0], n - j)
                chosen[j], chosen[pick] = chosen[pick], chosen[j]
        new = own
        for d in chosen[: self.j]:
            correct = below(draw(engine.seed, self.stream, tick, firm, n + d)[0], ONE) < self.theta
            if correct:
                value = (target >> d) & 1
            elif self.failure == "complement":
                value = 1 - ((target >> d) & 1)
            elif self.failure == "keep_own":
                value = (own >> d) & 1
            else:
                value = draw(engine.seed, self.stream, tick, firm, 2 * n + d)[1] & 1
            new = (new & ~(1 << d)) | (value << d)
        self.attempts += 1
        self.matches += new == target
        if self.accept == "if_better" and engine.fitness(firm, new) <= engine.fitness(firm, own):
            return
        if new != own:
            engine.forms[firm] = new
            engine.counts["imitations"] += 1
            self.adopted += 1


class CopyBestOrFlip(_PassCache):
    id, version = "imitation.copy_best_or_flip", 1
    PARAMS = {"graph": str, "radius": int, "edge_ppm": int, "rewirings": int, "error_ppm": int, "velocity_ppm": int, "not_looking": str}

    def __init__(self, stream, params):
        self.stream = stream
        self.graph, self.radius, self.edge_ppm, self.rewirings = (params[k] for k in ("graph", "radius", "edge_ppm", "rewirings"))
        self.error, self.velocity, self.not_looking = params["error_ppm"], params["velocity_ppm"], params["not_looking"]
        if self.graph not in ("linear", "complete", "random", "small_world"):
            raise ValueError("graph must be 'linear', 'complete', 'random' or 'small_world'")
        if self.not_looking not in ("search", "idle"):
            raise ValueError("not_looking must be 'search' or 'idle'")
        if not (0 <= self.error <= ONE and 0 <= self.velocity <= ONE and 0 <= self.edge_ppm <= ONE and self.radius >= 0 and self.rewirings >= 0):
            raise ValueError("error_ppm, velocity_ppm, edge_ppm in 0..1000000; radius, rewirings >= 0")
        small = self.graph == "small_world"
        if (small and self.radius < 1) or (not small and (self.radius or self.rewirings)) or (self.graph != "random" and self.edge_ppm):
            raise ValueError("radius >= 1 and rewirings only for small_world; edge_ppm only for random; the others must be 0")
        self.copy_stage = self.copied = self.reverted = self.flips = self.looks = 0

    def check(self, engine):
        firms = len(engine.forms)
        if engine.shared_count != engine.n:
            raise ValueError("imitation.copy_best_or_flip needs one landscape for everybody (world.shared = n)")
        if firms > 1 << 16:
            raise ValueError("at most 65536 firms")
        if self.graph == "small_world" and (2 * self.radius > firms - 1 or self.rewirings > firms * self.radius
                                            or self.rewirings >= 1 << 16 or self.rewirings and 2 * self.radius >= firms - 1):
            raise ValueError("small_world needs 2 * radius <= firms - 1, rewirings <= firms * radius and a non-complete lattice to rewire into")
        self.neighbours = visibility(self.graph, firms, self.radius, self.edge_ppm, self.rewirings, engine.seed, self.stream)

    def state_bytes(self, engine):
        return b"".join(x.to_bytes(8, "little") for x in (self.copy_stage, self.copied, self.reverted, self.flips, self.looks))

    def columns(self, engine):
        return {"lf_looks": self.looks, "lf_copy_stage": self.copy_stage, "lf_copied": self.copied, "lf_reverted": self.reverted, "lf_flips_kept": self.flips}

    def apply(self, engine, firm, tick):
        if self._fresh(engine):
            self._fit = [engine.fitness(g, b) for g, b in enumerate(engine.before)]
        own = engine.forms[firm]
        here = engine.fitness(firm, own)
        looks = below(draw(engine.seed, self.stream, tick, firm, LOOK_INDEX)[0], ONE) < self.velocity
        if looks:
            self.looks += 1
            seen = self.neighbours[firm]
            best = max(seen, key=lambda g: (self._fit[g], -g)) if seen else None
            if best is not None and self._fit[best] > here:          # stage 1: somebody visible is strictly superior
                self.copy_stage += 1
                target, new = engine.before[best], own
                for d in range(engine.n):
                    if (own ^ target) >> d & 1 and below(draw(engine.seed, self.stream, tick, firm, 1 + d)[0], ONE) >= self.error:
                        new ^= 1 << d                                # a differing bit is replaced with probability 1 - e
                if engine.fitness(firm, new) < here:
                    self.reverted += 1                               # error-induced state inferior: status quo
                elif new != own:
                    engine.forms[firm] = new
                    engine.counts["imitations"] += 1
                    self.copied += 1
                return
        elif self.not_looking == "idle":
            return
        candidate = own ^ (1 << below(draw(engine.seed, self.stream, tick, firm, 0)[0], engine.n))      # stage 2
        if engine.fitness(firm, candidate) > here:
            engine.forms[firm] = candidate
            engine.counts["local_moves"] += 1
            self.flips += 1


RULES = (RivkinError, CopyBestOrFlip)
