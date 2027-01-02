"""Tests for imitation.rivkin_error (Rivkin 2000) and imitation.copy_best_or_flip (Lazer & Friedman 2007): an independently written
reference stepper, known answers (Rivkin: the share of imitators that match the benchmark is theta^N whatever K; Lazer & Friedman:
the error formula (1 - e)^d, revert-if-inferior, two exclusive stages), properties, and the direction of the paper's network result.
See docs/engines/firm-imitation.md for what is source-fixed and what is declared."""
import math
import sys
import unittest
from unittest import mock
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evolab.engines import philox
from evolab.engines.firm import engine as fe
from evolab.engines.firm.mechanisms import imitation as im
from tests.test_firm_engine import Reference, as_tuple, config

ONE = 1_000_000


def rivkin_params(theta=900_000, j=None, benchmark=0, at_tick=1, repeat=0, failure="complement", accept="always", n=8):
    return {"theta_ppm": theta, "j": n if j is None else j, "benchmark": benchmark, "at_tick": at_tick, "repeat_every": repeat, "failure": failure, "accept": accept}


def lf_params(graph="complete", radius=0, edge=0, rewirings=0, error=0, velocity=ONE, not_looking="search"):
    return {"graph": graph, "radius": radius, "edge_ppm": edge, "rewirings": rewirings, "error_ppm": error, "velocity_ppm": velocity, "not_looking": not_looking}


def make(rules, n=8, k=3, firms=20, seed=1, neighbours="random", enumerate_optima=True):
    cfg = config(n=n, k=k, firms=firms, seed=seed, neighbours=neighbours, local=False, enumerate_optima=enumerate_optima)
    cfg["rules"] = [{"id": rid, "version": 1, "stream": stream, "params": params} for rid, stream, params in rules]
    return cfg


def rivkin_cfg(params=None, **kw):
    n = kw.get("n", 8)
    return make([("imitation.rivkin_error", 7, params or rivkin_params(n=n))], **kw)


def lf_cfg(params=None, **kw):
    return make([("imitation.copy_best_or_flip", 9, params or lf_params())], **kw)


def step_reversed(e):
    """One tick with the firms visited in the opposite order (the start-of-pass snapshot is refreshed per rule, as Engine.step does)."""
    e.tick += 1
    for rule in e.rules:
        e.before = list(e.forms)
        for firm in reversed(range(len(e.forms))):
            rule.apply(e, firm, e.tick)


# ---------------------------------------------------------------- independent reference

def ref_graph(p, firms, seed, stream):
    """The visibility graph written again with dictionaries and sets."""
    adj = {f: set() for f in range(firms)}
    kind = p["graph"]
    if kind == "complete":
        for f in adj:
            adj[f] = set(range(firms)) - {f}
    elif kind == "linear":
        for f in range(firms - 1):
            adj[f].add(f + 1)
            adj[f + 1].add(f)
    elif kind == "random":
        for i in range(firms):
            for j in range(i + 1, firms):
                if (philox.draw(seed, stream, 0, i, j)[0] * ONE) >> 32 < p["edge_ppm"]:
                    adj[i].add(j)
                    adj[j].add(i)
    else:
        links = [(i, (i + d) % firms) for d in range(1, p["radius"] + 1) for i in range(firms)]
        for a, b in links:
            adj[a].add(b)
            adj[b].add(a)
        for s in range(p["rewirings"]):
            r = s + ((philox.draw(seed, stream, 0, 0, s)[0] * (len(links) - s)) >> 32)
            links[s], links[r] = links[r], links[s]
            u, v = links[s]
            adj[u].discard(v)
            adj[v].discard(u)
            free = sorted(set(range(firms)) - adj[u] - {u})
            w = free[(philox.draw(seed, stream, 0, 1, s)[0] * len(free)) >> 32]
            adj[u].add(w)
            adj[w].add(u)
    return {f: sorted(s) for f, s in adj.items()}


def reference_run(cfg, ticks):
    """Independent stepper for search.local, imitation.rivkin_error and imitation.copy_best_or_flip, in the listed order, with a
    start-of-pass snapshot for each rule. Plain tuples, a separate landscape, its own graph builder; shares only the RNG."""
    w = cfg["world"]
    n, seed, firms = w["n"], cfg["seed"], w["firms"]
    ref = Reference(n, w["k"], w["neighbours"], seed)
    forms = [tuple((philox.draw(seed, 0, 0, f, 0)[0] >> i) & 1 for i in range(n)) for f in range(firms)]

    def u(stream, tick, f, idx):
        return philox.draw(seed, stream, tick, f, idx)

    graphs = {r["stream"]: ref_graph(r["params"], firms, seed, r["stream"]) for r in cfg["rules"] if r["id"] == "imitation.copy_best_or_flip"}
    for tick in range(1, ticks + 1):
        for rule in cfg["rules"]:
            rid, s, p = rule["id"], rule["stream"], rule["params"]
            start = list(forms)
            fits = [ref.fitness(x) for x in start]
            for f in range(firms):
                here = ref.fitness(forms[f])
                if rid == "search.local":
                    order = list(range(n))
                    for j in range(n - 1):
                        r = (u(s, tick, f, j)[0] * (n - j)) >> 32
                        order[j], order[j + r] = order[j + r], order[j]
                    for d in order:
                        cand = list(forms[f])
                        cand[d] ^= 1
                        if ref.fitness(tuple(cand)) > here:
                            forms[f] = tuple(cand)
                            break
                elif rid == "imitation.rivkin_error":
                    due = tick == p["at_tick"] if p["repeat_every"] == 0 else tick >= p["at_tick"] and (tick - p["at_tick"]) % p["repeat_every"] == 0
                    bench = p["benchmark"] if p["benchmark"] >= 0 else min(range(firms), key=lambda g: (-fits[g], g))
                    if not due or f == bench:
                        continue
                    target, order = start[bench], list(range(n))
                    if p["j"] < n:
                        for j in range(n - 1):
                            r = (u(s, tick, f, j)[0] * (n - j)) >> 32
                            order[j], order[j + r] = order[j + r], order[j]
                    new = list(forms[f])
                    for d in order[: p["j"]]:
                        if (u(s, tick, f, n + d)[0] * ONE) >> 32 < p["theta_ppm"]:
                            new[d] = target[d]
                        elif p["failure"] == "complement":
                            new[d] = 1 - target[d]
                        elif p["failure"] == "redraw":
                            new[d] = u(s, tick, f, 2 * n + d)[1] & 1
                    if p["accept"] == "if_better" and ref.fitness(tuple(new)) <= here:
                        continue
                    forms[f] = tuple(new)
                else:
                    looks = (u(s, tick, f, 40)[0] * ONE) >> 32 < p["velocity_ppm"]
                    if looks:
                        nbrs = graphs[s][f]
                        best = min(nbrs, key=lambda g: (-fits[g], g)) if nbrs else None
                        if best is not None and fits[best] > here:
                            new = list(forms[f])
                            for d in range(n):
                                if forms[f][d] != start[best][d] and (u(s, tick, f, 1 + d)[0] * ONE) >> 32 >= p["error_ppm"]:
                                    new[d] = start[best][d]
                            if ref.fitness(tuple(new)) >= here:
                                forms[f] = tuple(new)
                            continue
                    elif p["not_looking"] == "idle":
                        continue
                    d = (u(s, tick, f, 0)[0] * n) >> 32
                    cand = list(forms[f])
                    cand[d] ^= 1
                    if ref.fitness(tuple(cand)) > here:
                        forms[f] = tuple(cand)
    return [sum(v << i for i, v in enumerate(x)) for x in forms]


def run(cfg, ticks):
    e = fe.Engine(cfg)
    for _ in range(ticks):
        e.step()
    return e


def z(observed, expected, variance):
    return abs(observed - expected) / math.sqrt(variance)


# ---------------------------------------------------------------- Rivkin (2000)

class RivkinReference(unittest.TestCase):
    def test_trajectories_equal_the_independent_stepper(self):
        local = ("search.local", 3, {})
        cases = [
            rivkin_cfg(seed=1),
            rivkin_cfg(rivkin_params(theta=700_000, j=4, benchmark=-1, failure="keep_own"), seed=2),
            rivkin_cfg(rivkin_params(theta=500_000, failure="redraw", accept="if_better"), seed=3),
            rivkin_cfg(rivkin_params(theta=900_000, at_tick=2, repeat=3, benchmark=5, accept="if_better"), seed=4),
            make([("imitation.rivkin_error", 7, rivkin_params(theta=800_000, j=5, benchmark=-1, at_tick=2)), local], seed=5),
            make([local, ("imitation.rivkin_error", 7, rivkin_params(theta=600_000, benchmark=-1, at_tick=2, repeat=2))], seed=6),
        ]
        for cfg in cases:
            self.assertEqual(run(cfg, 9).forms, reference_run(cfg, 9), cfg["rules"])

    def test_jump_then_climb_and_climb_then_jump_are_different_mechanisms_and_each_matches_its_reference(self):
        jump = ("imitation.rivkin_error", 7, rivkin_params(theta=800_000, benchmark=-1, at_tick=3))
        local = ("search.local", 3, {})
        a, b = make([jump, local], seed=8, firms=40), make([local, jump], seed=8, firms=40)
        ea, eb = run(a, 6), run(b, 6)
        self.assertNotEqual(ea.forms, eb.forms)
        self.assertEqual(ea.forms, reference_run(a, 6))
        self.assertEqual(eb.forms, reference_run(b, 6))

    def test_firm_order_does_not_matter_because_the_benchmark_is_read_from_the_start_of_the_pass(self):
        for params in (rivkin_params(benchmark=-1, repeat=1), rivkin_params(benchmark=3, failure="redraw", j=5)):
            a, b = fe.Engine(rivkin_cfg(params, seed=9)), fe.Engine(rivkin_cfg(params, seed=9))
            for _ in range(4):
                a.step()
                step_reversed(b)
            self.assertEqual(a.forms, b.forms)
            self.assertEqual(a.state_hash(), b.state_hash())


class RivkinProperties(unittest.TestCase):
    def test_theta_one_copies_the_benchmark_exactly_for_every_k(self):
        for k in (0, 3, 7):
            e = run(rivkin_cfg(rivkin_params(theta=ONE), k=k, firms=50, seed=2 + k), 1)
            self.assertTrue(all(f == e.forms[0] for f in e.forms), k)

    def test_theta_zero_gives_the_complement_of_the_benchmark_and_keep_own_leaves_the_firm_alone(self):
        cfg = rivkin_cfg(rivkin_params(theta=0), firms=50, seed=3)
        e0 = fe.Engine(cfg)
        bench = e0.forms[0]
        e = run(cfg, 1)
        self.assertEqual(e.forms[0], bench)                                   # the benchmark never imitates
        self.assertTrue(all(f == (~bench & 255) for f in e.forms[1:]))
        keep = fe.Engine(rivkin_cfg(rivkin_params(theta=0, failure="keep_own"), firms=50, seed=3))
        start = list(keep.forms)
        keep.step()
        self.assertEqual(keep.forms, start)

    def test_j_zero_changes_nothing_and_j_limits_the_number_of_decisions_touched(self):
        e = fe.Engine(rivkin_cfg(rivkin_params(j=0), firms=30, seed=4))
        start = list(e.forms)
        e.step()
        self.assertEqual(e.forms, start)
        for j in (1, 3, 6):
            e = fe.Engine(rivkin_cfg(rivkin_params(theta=0, j=j), firms=200, seed=5))
            start = list(e.forms)
            e.step()
            changed = [bin(a ^ b).count("1") for a, b in zip(start, e.forms)]
            self.assertLessEqual(max(changed), j)
            self.assertEqual(max(changed), j)                                  # some firm differs from the complement on all j chosen

    def test_the_benchmark_is_the_fittest_firm_with_ties_to_the_lowest_index_and_never_imitates(self):
        e = fe.Engine(rivkin_cfg(rivkin_params(benchmark=-1, theta=0), firms=60, seed=6))
        fits = [e.fitness(f, b) for f, b in enumerate(e.forms)]
        best = min(range(60), key=lambda f: (-fits[f], f))
        start = list(e.forms)
        e.step()
        self.assertEqual(e.forms[best], start[best])
        self.assertEqual(e.rules[0].bench_firm, best)
        flat = fe.Engine(rivkin_cfg(rivkin_params(benchmark=-1, theta=ONE), firms=10, seed=7))
        flat.landscape.table = [[5] * len(r) for r in flat.landscape.table]
        target = flat.forms[0]
        flat.step()
        self.assertTrue(all(f == target for f in flat.forms))                  # all tie: firm 0 is the benchmark

    def test_if_better_never_lowers_fitness_and_always_may(self):
        cfg = rivkin_cfg(rivkin_params(theta=600_000, repeat=1, accept="if_better"), firms=60, seed=8)
        e = fe.Engine(cfg)
        before = [e.fitness(f, b) for f, b in enumerate(e.forms)]
        for _ in range(5):
            e.step()
            after = [e.fitness(f, b) for f, b in enumerate(e.forms)]
            self.assertTrue(all(a >= b for a, b in zip(after, before)))
            before = after
        loose = fe.Engine(rivkin_cfg(rivkin_params(theta=600_000, accept="always"), firms=60, seed=8))
        start = [loose.fitness(f, b) for f, b in enumerate(loose.forms)]
        loose.step()
        self.assertTrue(any(loose.fitness(f, b) < s for f, (b, s) in enumerate(zip(loose.forms, start))))

    def test_attempt_timing(self):
        e = fe.Engine(rivkin_cfg(rivkin_params(at_tick=3, repeat=2), firms=5, seed=1))
        seen = []
        for _ in range(8):
            e.step()
            seen.append(e.rules[0].attempts)
        self.assertEqual(seen, [0, 0, 4, 4, 8, 8, 12, 12])
        once = fe.Engine(rivkin_cfg(rivkin_params(at_tick=2, repeat=0), firms=5, seed=1))
        for _ in range(6):
            once.step()
        self.assertEqual(once.rules[0].attempts, 4)

    def test_counters_count_attempts_matches_and_adopted_changes(self):
        e = run(rivkin_cfg(rivkin_params(theta=ONE), firms=30, seed=12), 1)
        self.assertEqual((e.rules[0].attempts, e.rules[0].matches), (29, 29))
        self.assertEqual(e.rules[0].adopted, e.counts["imitations"])
        self.assertEqual(e.rules[0].adopted, sum(f != g for f, g in zip(fe.Engine(rivkin_cfg(rivkin_params(theta=ONE), firms=30, seed=12)).forms, e.forms)))
        z0 = run(rivkin_cfg(rivkin_params(theta=0), firms=30, seed=12), 1)
        self.assertEqual((z0.rules[0].attempts, z0.rules[0].matches), (29, 0))
        cols = z0.row()
        self.assertEqual((cols["rivkin_attempts"], cols["rivkin_matches"], cols["rivkin_benchmark_firm"]), (29, 0, 0))

    def test_the_boundaries_of_theta_are_exact_with_the_extreme_random_words(self):
        """theta = 0 must fail on every decision and theta = 1 succeed on every decision even when the keyed word is the smallest or largest."""
        for word, theta, expect_match in ((0, 0, False), (0xFFFFFFFF, ONE, True), (0, ONE, True), (0xFFFFFFFF, 0, False)):
            e = fe.Engine(rivkin_cfg(rivkin_params(theta=theta), firms=6, seed=2))
            with mock.patch.object(im, "draw", lambda *a, w=word: [w] * 4):
                e.step()
            self.assertEqual(e.rules[0].matches == 5, expect_match, (word, theta))

    def test_if_better_does_not_adopt_an_equal_fitness_form(self):
        for accept, moves in (("if_better", False), ("always", True)):
            e = fe.Engine(rivkin_cfg(rivkin_params(theta=0, accept=accept), firms=20, seed=3))
            e.landscape.table = [[9] * len(r) for r in e.landscape.table]
            start = list(e.forms)
            e.step()
            self.assertEqual(e.forms != start, moves, accept)

    def test_bad_configurations_are_refused(self):
        bad = [rivkin_params(theta=ONE + 1), rivkin_params(j=9), rivkin_params(benchmark=20), rivkin_params(benchmark=-2), rivkin_params(at_tick=0),
               rivkin_params(repeat=-1), rivkin_params(failure="flip"), rivkin_params(accept="never")]
        for p in bad:
            with self.assertRaises(ValueError, msg=str(p)):
                fe.Engine(rivkin_cfg(p))
        cfg = rivkin_cfg()
        cfg["world"]["shared"] = 4
        with self.assertRaises(ValueError):
            fe.Engine(cfg)
        cfg = rivkin_cfg()
        del cfg["rules"][0]["params"]["failure"]
        with self.assertRaises(ValueError):
            fe.Engine(cfg)


class RivkinKnownAnswers(unittest.TestCase):
    """Table 6: the share of imitators that match the benchmark depends on theta^N and N, not on K (Rivkin: 'a high N makes errors
    likely, while a high K makes errors matter'). Compared with the exact binomial probabilities."""

    FIRMS = 6000

    def distances(self, n, theta, k, seed=1, failure="complement"):
        e = run(rivkin_cfg(rivkin_params(theta=theta, n=n, failure=failure), n=n, k=k, firms=self.FIRMS, seed=seed, enumerate_optima=False), 1)
        target = e.forms[0]
        return [bin(f ^ target).count("1") for f in e.forms[1:]], e

    def test_match_share_is_theta_to_the_n_and_the_distance_distribution_is_binomial(self):
        m = self.FIRMS - 1
        for n, theta in ((4, 900_000), (8, 900_000), (12, 900_000), (8, 700_000)):
            dist, _ = self.distances(n, theta, k=min(3, n - 1))
            p = Fraction(theta, ONE)
            for d in range(n + 1):
                prob = float(math.comb(n, d) * (1 - p) ** d * p ** (n - d))
                count = sum(x == d for x in dist)
                if m * prob >= 5:
                    self.assertLess(z(count, m * prob, m * prob * (1 - prob)), 4.5, (n, theta, d, count, m * prob))
            match = float(p ** n)
            self.assertLess(z(sum(x == 0 for x in dist), m * match, m * match * (1 - match)), 4.5, (n, theta))
            self.assertLess(z(sum(dist), m * n * (1 - float(p)), m * n * float(p) * (1 - float(p))), 4.5)   # panel C: N(1 - theta)

    def test_the_set_of_matching_firms_does_not_depend_on_k(self):
        matches = []
        for k in (0, 3, 7):
            dist, e = self.distances(8, 900_000, k)
            matches.append([i for i, d in enumerate(dist) if d == 0])
        self.assertEqual(matches[0], matches[1])
        self.assertEqual(matches[0], matches[2])
        self.assertGreater(len(matches[0]), 2000)

    def test_the_cost_of_a_miss_grows_with_k_even_though_the_match_share_does_not(self):
        """Panel B direction: the mean fitness shortfall of imitators against the benchmark is larger at K = 7 than at K = 0."""
        def shortfall(k):
            total = Fraction(0)
            for seed in range(1, 9):
                e = run(rivkin_cfg(rivkin_params(theta=900_000, n=12, benchmark=-1), n=12, k=k, firms=300, seed=seed, enumerate_optima=False), 1)
                bench, who = e.rules[0].bench_fitness, e.rules[0].bench_firm
                total += Fraction(sum(bench - e.fitness(f, b) for f, b in enumerate(e.forms) if f != who), bench * 299)
            return total / 8
        self.assertLess(shortfall(0), shortfall(7))

    def test_keep_own_depends_on_the_firms_own_form_and_matches_its_exact_probability(self):
        """Sensitivity to the declared failure rule: with keep_own the match probability of a firm is the product over decisions of
        theta (+ 1 - theta where it already agrees), which depends on the firm, unlike theta^N."""
        e0 = fe.Engine(rivkin_cfg(rivkin_params(theta=800_000, failure="keep_own"), firms=self.FIRMS, seed=2, enumerate_optima=False))
        target = e0.forms[0]
        p = Fraction(800_000, ONE)
        probs = []
        for f in e0.forms[1:]:
            pr = Fraction(1)
            for d in range(8):
                pr *= p + (1 - p) * (1 if (f >> d & 1) == (target >> d & 1) else 0)
            probs.append(pr)
        e0.step()
        got = sum(f == target for f in e0.forms[1:])
        exp = float(sum(probs))
        var = float(sum(q * (1 - q) for q in probs))
        self.assertLess(z(got, exp, var), 4.5)
        self.assertGreater(exp, self.FIRMS * 0.8 ** 8 * 1.5)                   # clearly above theta^N: a different mechanism
        dist, _ = self.distances(8, 800_000, 3, seed=2)
        self.assertGreater(len(set(probs)), 5)
        self.assertLess(z(sum(x == 0 for x in dist), (self.FIRMS - 1) * 0.8 ** 8, (self.FIRMS - 1) * 0.8 ** 8 * (1 - 0.8 ** 8)), 4.5)

    def test_redraw_gives_half_the_complement_distance(self):
        e = fe.Engine(rivkin_cfg(rivkin_params(theta=800_000, failure="redraw"), firms=self.FIRMS, seed=3, enumerate_optima=False))
        target = e.forms[0]
        e.step()
        m = self.FIRMS - 1
        q = 0.2 * 0.5                                                          # P(decision wrong) = (1 - theta) / 2
        self.assertLess(z(sum(bin(f ^ target).count("1") for f in e.forms[1:]), m * 8 * q, m * 8 * q * (1 - q)), 4.5)


# ---------------------------------------------------------------- Lazer & Friedman (2007)

class LazerReference(unittest.TestCase):
    def test_trajectories_equal_the_independent_stepper(self):
        cases = [
            lf_cfg(lf_params("complete"), seed=1),
            lf_cfg(lf_params("linear", error=300_000), seed=2, firms=25),
            lf_cfg(lf_params("random", edge=200_000, error=100_000, velocity=600_000), seed=3, firms=30),
            lf_cfg(lf_params("small_world", radius=2, rewirings=6, velocity=500_000, not_looking="idle"), seed=4, firms=30),
            lf_cfg(lf_params("small_world", radius=1, error=700_000, velocity=300_000), seed=5, firms=12, n=6, k=2),
        ]
        for cfg in cases:
            self.assertEqual(run(cfg, 25).forms, reference_run(cfg, 25), cfg["rules"][0]["params"])

    def test_firm_order_does_not_matter(self):
        for p in (lf_params("linear", error=200_000, velocity=700_000), lf_params("random", edge=300_000)):
            a, b = fe.Engine(lf_cfg(p, seed=6, firms=20)), fe.Engine(lf_cfg(p, seed=6, firms=20))
            for _ in range(10):
                a.step()
                step_reversed(b)
            self.assertEqual(a.state_hash(), b.state_hash())


class VisibilityGraph(unittest.TestCase):
    def graph(self, kind, firms=30, seed=1, stream=9, radius=0, edge=0, rewirings=0):
        return im.visibility(kind, firms, radius, edge, rewirings, seed, stream)

    def test_every_graph_is_symmetric_without_self_ties_and_equals_the_reference(self):
        for kind, kw in (("complete", {}), ("linear", {}), ("random", {"edge": 150_000}), ("small_world", {"radius": 2, "rewirings": 9})):
            g = self.graph(kind, **kw)
            for f, ns in enumerate(g):
                self.assertNotIn(f, ns)
                self.assertEqual(list(ns), sorted(set(ns)))
                for h in ns:
                    self.assertIn(f, g[h])
            p = {"graph": kind, "radius": kw.get("radius", 0), "edge_ppm": kw.get("edge", 0), "rewirings": kw.get("rewirings", 0)}
            self.assertEqual({f: list(ns) for f, ns in enumerate(g)}, ref_graph(p, 30, 1, 9), kind)

    def test_shapes_and_degrees(self):
        g = self.graph("complete", firms=7)
        self.assertTrue(all(len(x) == 6 for x in g))
        g = self.graph("linear", firms=7)
        self.assertEqual([len(x) for x in g], [1, 2, 2, 2, 2, 2, 1])
        self.assertEqual(g[0], (1,))
        self.assertEqual(im.components(g), 1)
        g = self.graph("small_world", firms=20, radius=2)
        self.assertTrue(all(len(x) == 4 for x in g))                           # the lattice of the paper: the four closest neighbours
        self.assertEqual(g[0], (1, 2, 18, 19))

    def test_random_graph_density_and_extremes(self):
        self.assertTrue(all(not x for x in self.graph("random", edge=0)))
        self.assertTrue(all(len(x) == 29 for x in self.graph("random", edge=ONE)))
        firms, p = 120, 0.2
        links = sum(len(x) for x in self.graph("random", firms=firms, edge=200_000)) // 2
        pairs = firms * (firms - 1) // 2
        self.assertLess(z(links, pairs * p, pairs * p * (1 - p)), 4.5)

    def test_rewiring_keeps_the_number_of_links_and_changes_the_graph(self):
        lattice = self.graph("small_world", radius=2)
        total = sum(len(x) for x in lattice)
        for r in (1, 5, 20):
            g = self.graph("small_world", radius=2, rewirings=r)
            self.assertEqual(sum(len(x) for x in g), total)
            self.assertNotEqual(g, lattice)
        lattice_links = {(min(a, b), max(a, b)) for a, ns in enumerate(lattice) for b in ns}
        g = self.graph("small_world", radius=2, rewirings=5)
        new_links = {(min(a, b), max(a, b)) for a, ns in enumerate(g) for b in ns}
        self.assertEqual(len(lattice_links - new_links), 5)

    def test_generation_is_keyed_and_deterministic(self):
        a = self.graph("random", edge=200_000, seed=1)
        self.assertEqual(a, self.graph("random", edge=200_000, seed=1))
        self.assertNotEqual(a, self.graph("random", edge=200_000, seed=2))
        self.assertNotEqual(a, self.graph("random", edge=200_000, stream=10))
        s = self.graph("small_world", radius=2, rewirings=5, seed=1)
        self.assertEqual(s, self.graph("small_world", radius=2, rewirings=5, seed=1))
        self.assertNotEqual(s, self.graph("small_world", radius=2, rewirings=5, seed=2))
        self.assertEqual(fe.Engine(lf_cfg(lf_params("random", edge=200_000), firms=30, seed=1)).rules[0].neighbours, a)   # the engine uses the rule's stream (9)

    def test_a_pair_keeps_its_tie_when_more_firms_are_added(self):
        small = self.graph("random", firms=20, edge=300_000)
        big = self.graph("random", firms=40, edge=300_000)
        for i in range(20):
            self.assertEqual([j for j in big[i] if j < 20], list(small[i]))

    def test_components_counts_separate_pieces(self):
        self.assertEqual(im.components(self.graph("random", edge=0)), 30)
        self.assertEqual(im.components(self.graph("complete")), 1)


class LazerMechanism(unittest.TestCase):
    def fixture(self, tables, forms, firms=None, error=0, **kw):
        """An engine whose landscape is the given per-decision tables (k = 0) and whose firms hold the given forms."""
        n = len(tables)
        kw.setdefault("graph", "linear" if len(forms) > 200 else "complete")
        e = fe.Engine(lf_cfg(lf_params(error=error, **kw), n=n, k=0, firms=firms or len(forms), seed=1))
        if len(forms) > 200:                                                   # a star around firm 0: everybody sees firm 0 only (cheap for thousands of firms)
            e.rules[0].neighbours = ((1,),) + tuple((0,) for _ in range(len(forms) - 1))
        e.landscape.table = [list(t) for t in tables]
        e.forms = list(forms)
        return e

    def test_stage_one_copies_the_most_successful_visible_firm_completely_and_does_not_also_flip(self):
        e = fe.Engine(lf_cfg(lf_params("complete"), firms=30, seed=11, n=10, k=4))
        fits = [e.fitness(f, b) for f, b in enumerate(e.forms)]
        best = min(range(30), key=lambda f: (-fits[f], f))
        start = list(e.forms)
        e.step()
        for f in range(30):
            if fits[f] < fits[best]:
                self.assertEqual(e.forms[f], start[best], f)
            else:                                                              # nobody is strictly better: stage two, at most one bit
                self.assertLessEqual(bin(e.forms[f] ^ start[f]).count("1"), 1)

    def test_the_best_is_chosen_from_neighbours_only_and_ties_go_to_the_lowest_index(self):
        tables = [[0, 1]] * 6                                                  # fitness = number of ones
        forms = [0b000000, 0b000111, 0b000111, 0b111111, 0b000000, 0b000000]
        e = self.fixture(tables, forms, graph="linear")
        e.step()
        self.assertEqual(e.forms[0], 0b000111)                                 # sees only firm 1
        self.assertEqual(e.forms[4], 0b111111)                                 # sees firm 3 (and 5)
        self.assertLessEqual(bin(e.forms[5]).count("1"), 1)                    # sees only firm 4, which ties: stage two
        eq = self.fixture([[0, 1]] * 4, [0b0000, 0b0011, 0b1100, 0b0000], firms=4, graph="linear")
        eq.step()
        self.assertEqual(eq.forms[3], 0b1100)                                  # the only neighbour, firm 2
        tie = self.fixture([[0, 1]] * 4, [0b0000, 0b0011, 0b0000, 0b1100], firms=4, graph="complete")
        tie.step()
        self.assertEqual(tie.forms[0], 0b0011)                                 # firms 1 and 3 tie: the lowest index

    def test_copy_error_replaces_each_differing_bit_with_probability_one_minus_e(self):
        """K = 0 with bit values 0 < 1 everywhere: a partial copy is never inferior, so the reversion cannot interfere. Firm 0 holds
        the optimum (all ones); each other firm holds a random form; check the replaced share and (1 - e)^d for exact copies."""
        n, firms, e_ppm = 10, 4000, 300_000
        e = self.fixture([[0, 10]] * n, [(1 << n) - 1] + [0] * (firms - 1), error=e_ppm)
        e.forms[1:] = [philox.draw(5, 0, 0, f, 0)[0] & ((1 << n) - 1) for f in range(1, firms)]
        start = list(e.forms)
        diff = [bin(start[f] ^ start[0]).count("1") for f in range(firms)]
        e.step()
        replaced = sum(bin(start[f] ^ e.forms[f]).count("1") for f in range(1, firms) if diff[f] and e.fitness(f, start[f]) < e.fitness(0, start[0]))
        differing = sum(diff[f] for f in range(1, firms) if diff[f])
        p = 1 - e_ppm / ONE
        self.assertLess(z(replaced, differing * p, differing * p * (1 - p)), 4.5)
        for d in (4, 5, 6):
            group = [f for f in range(1, firms) if diff[f] == d]
            exact = sum(e.forms[f] == start[0] for f in group)
            q = p ** d
            self.assertLess(z(exact, len(group) * q, len(group) * q * (1 - q)), 4.5, d)

    def test_an_inferior_error_induced_state_reverts_to_the_status_quo(self):
        # bit 0: [5, 0] (prefers 0), bit 1: [0, 100]. Own (0, 0) = 5; target (1, 1) = 100. Partial copy of bit 0 only = (1, 0) = 0 < 5.
        firms, e_ppm = 3000, 500_000
        e = self.fixture([[5, 0], [0, 100]], [0b11] + [0b00] * (firms - 1), error=e_ppm)
        e.step()
        outcomes = {}
        for f in e.forms[1:]:
            outcomes[f] = outcomes.get(f, 0) + 1
        self.assertNotIn(0b01, outcomes)                                        # bit 0 replaced, bit 1 not: inferior, so reverted
        self.assertEqual(set(outcomes), {0b00, 0b10, 0b11})
        m = firms - 1
        self.assertLess(z(outcomes[0b10], m / 4, m * 3 / 16), 4.5)
        self.assertLess(z(outcomes[0b11], m / 4, m * 3 / 16), 4.5)
        self.assertLess(z(outcomes[0b00], m / 2, m / 4), 4.5)                   # no replacement (1/4) or the reverted one (1/4)
        self.assertLess(z(e.rules[0].reverted, m / 4, m * 3 / 16), 4.5)

    def test_a_tie_with_the_status_quo_is_not_inferior_and_is_adopted(self):
        # bits 0,1: [5, 0] and [0, 5]; bit 2: [0, 100]. Own 000 = 5; target 111 = 105. Copying bits 0 and 1 only gives 011 = 5: equal.
        firms = 4000
        e = self.fixture([[5, 0], [0, 5], [0, 100]], [0b111] + [0b000] * (firms - 1), error=500_000)
        e.step()
        m = firms - 1
        self.assertLess(z(sum(f == 0b011 for f in e.forms[1:]), m / 8, m * 7 / 64), 4.5)

    def test_error_one_changes_nothing_and_blocks_the_flip_of_a_firm_that_saw_a_better_one(self):
        e = self.fixture([[0, 1]] * 6, [0b111111, 0b000000, 0b000001], error=ONE)
        e.step()
        self.assertEqual(e.forms[1:], [0b000000, 0b000001])
        self.assertEqual(e.forms[0] & 63, e.forms[0])
        self.assertEqual(e.rules[0].copied, 0)

    def test_fitness_never_falls_for_any_error_graph_or_velocity(self):
        for p in (lf_params("complete", error=400_000), lf_params("linear", error=900_000, velocity=500_000),
                  lf_params("small_world", radius=2, rewirings=4, error=200_000), lf_params("random", edge=100_000, error=600_000, not_looking="idle")):
            e = fe.Engine(lf_cfg(p, n=10, k=4, firms=30, seed=12))
            before = [e.fitness(f, b) for f, b in enumerate(e.forms)]
            for _ in range(15):
                e.step()
                after = [e.fitness(f, b) for f, b in enumerate(e.forms)]
                self.assertTrue(all(a >= b for a, b in zip(after, before)), p)
                before = after

    def test_stage_two_is_a_single_random_trial_not_a_scan(self):
        """Isolated firms (no ties) all at a form with exactly one improving flip out of 8: each moves with probability 1/8, not 1."""
        n, firms = 8, 4000
        e = self.fixture([[0, 1]] + [[0, 0]] * (n - 1), [0] * firms)
        e.rules[0].neighbours = tuple(() for _ in range(firms))
        e.step()
        moved = sum(f != 0 for f in e.forms)
        self.assertLess(z(moved, firms / n, firms / n * (1 - 1 / n)), 4.5)
        self.assertTrue(all(f in (0, 1) for f in e.forms))

    def test_stage_two_keeps_only_strict_improvements(self):
        e = fe.Engine(lf_cfg(lf_params("random"), firms=20, seed=3))
        e.landscape.table = [[7] * len(r) for r in e.landscape.table]
        start = list(e.forms)
        for _ in range(10):
            e.step()
        self.assertEqual(e.forms, start)
        self.assertEqual(e.counts, {"local_moves": 0, "jumps": 0, "imitations": 0})

    def test_velocity_is_the_probability_of_looking_and_the_two_not_looking_rules(self):
        firms = 4000
        for v in (0, 250_000, 1_000_000):
            e = fe.Engine(lf_cfg(lf_params("linear", velocity=v), n=10, k=4, firms=firms, seed=4, enumerate_optima=False))
            e.step()
            p = v / ONE
            if 0 < v < ONE:
                self.assertLess(z(e.rules[0].looks, firms * p, firms * p * (1 - p)), 4.5)
            else:
                self.assertEqual(e.rules[0].looks, firms * v // ONE)
        idle = fe.Engine(lf_cfg(lf_params("complete", velocity=0, not_looking="idle"), firms=30, seed=5))
        start = list(idle.forms)
        for _ in range(5):
            idle.step()
        self.assertEqual(idle.forms, start)
        search = fe.Engine(lf_cfg(lf_params("complete", velocity=0, not_looking="search"), firms=30, seed=5))
        for _ in range(5):
            search.step()
        self.assertNotEqual(search.forms, start)
        self.assertEqual(search.rules[0].copy_stage, 0)                        # no looking, so never a copy
        empty = fe.Engine(lf_cfg(lf_params("random", edge=0), firms=30, seed=5))
        for _ in range(5):
            empty.step()
        self.assertEqual(empty.forms, search.forms)                            # an empty network and not looking are the same dynamics

    def test_the_counters_add_up_to_the_firms_that_changed_each_tick(self):
        e = fe.Engine(lf_cfg(lf_params("complete", error=300_000, velocity=800_000), n=10, k=4, firms=40, seed=13))
        for _ in range(12):
            start, before = list(e.forms), (e.rules[0].copied, e.rules[0].flips, e.counts["imitations"], e.counts["local_moves"])
            e.step()
            changed = sum(a != b for a, b in zip(start, e.forms))
            r = e.rules[0]
            self.assertEqual(changed, (r.copied - before[0]) + (r.flips - before[1]))
            self.assertEqual((e.counts["imitations"] - before[2], e.counts["local_moves"] - before[3]), (r.copied - before[0], r.flips - before[1]))
        self.assertGreater(e.rules[0].copied, 0)
        self.assertGreater(e.rules[0].flips, 0)
        self.assertGreater(e.rules[0].reverted, 0)
        cols = e.row()
        self.assertEqual((cols["lf_copied"], cols["lf_flips_kept"], cols["lf_reverted"], cols["lf_looks"]), (e.rules[0].copied, e.rules[0].flips, e.rules[0].reverted, e.rules[0].looks))

    def test_probability_boundaries_are_exact_with_the_extreme_random_words(self):
        """velocity 0 never looks and velocity 1 always looks; error 0 replaces every differing bit and error 1 none; edge 0 has no link and edge 1 all."""
        for word in (0, 0xFFFFFFFF):
            for velocity, looks in ((0, 0), (ONE, 6)):
                e = fe.Engine(lf_cfg(lf_params("complete", velocity=velocity), firms=6, seed=2))
                with mock.patch.object(im, "draw", lambda *a, w=word: [w] * 4):
                    e.step()
                self.assertEqual(e.rules[0].looks, looks, (word, velocity))
            with mock.patch.object(im, "draw", lambda *a, w=word: [w] * 4):
                self.assertTrue(all(not x for x in im.visibility("random", 6, 0, 0, 0, 1, 1)))
                self.assertTrue(all(len(x) == 5 for x in im.visibility("random", 6, 0, ONE, 0, 1, 1)))
        for word in (0, 0xFFFFFFFF):
            for error, replaced in ((0, True), (ONE, False)):
                e = self.fixture([[0, 10]] * 4, [0b1111, 0b0000], error=error)
                with mock.patch.object(im, "draw", lambda *a, w=word: [w] * 4):
                    e.step()
                self.assertEqual(e.forms[1] == 0b1111, replaced, (word, error))

    def test_k0_every_firm_reaches_the_global_optimum_on_linear_and_complete_networks(self):
        """Paper: facing a simple problem, both networks find the global maximum in the long run."""
        for graph in ("linear", "complete"):
            e = run(lf_cfg(lf_params(graph), n=8, k=0, firms=30, seed=6), 250)
            self.assertTrue(all(e.fitness(f, b) == e.global_fitness for f, b in enumerate(e.forms)), graph)

    def test_bad_configurations_are_refused(self):
        bad = [lf_params("ring"), lf_params("complete", radius=1), lf_params("complete", edge=5), lf_params("complete", rewirings=1), lf_params("linear", edge=1),
               lf_params("random", radius=1), lf_params("small_world"), lf_params("small_world", radius=1, edge=1), lf_params("small_world", radius=30),
               lf_params("complete", error=ONE + 1), lf_params("complete", velocity=-1), lf_params("complete", not_looking="wait"),
               lf_params("small_world", radius=1, rewirings=999), lf_params("small_world", radius=10, rewirings=1)]
        for p in bad:
            with self.assertRaises(ValueError, msg=str(p)):
                fe.Engine(lf_cfg(p, firms=20))
        cfg = lf_cfg()
        cfg["world"]["shared"] = 4
        with self.assertRaises(ValueError):
            fe.Engine(cfg)


class LazerFriedmanDirection(unittest.TestCase):
    """The paper's headline (Fig. 4, Fig. 11): the totally connected network is ahead early and behind late; copying error lowers
    short-run and raises long-run performance. The scale here is small (N = 10, K = 4, 60 actors, 8 spaces, paired by seed) because
    the test suite must be fast; docs/engines/firm-imitation.md reports the larger exploratory run."""

    SEEDS = range(1, 9)

    def curve(self, graph, error=0, ticks=70):
        totals = [Fraction(0)] * ticks
        for seed in self.SEEDS:
            e = fe.Engine(lf_cfg(lf_params(graph, error=error), n=10, k=4, firms=60, seed=seed))
            for t in range(ticks):
                e.step()
                totals[t] += Fraction(sum(e.fitness(f, b) for f, b in enumerate(e.forms)), 60 * e.global_fitness)
        return [float(x / len(self.SEEDS)) for x in totals]

    def test_totally_connected_leads_early_and_the_linear_network_wins_late_and_error_trades_short_for_long(self):
        complete, linear, noisy = self.curve("complete"), self.curve("linear"), self.curve("complete", error=500_000)
        self.assertGreater(complete[2], linear[2] + 0.05)                     # short run: the efficient network is ahead
        self.assertGreater(linear[-1], complete[-1] + 0.01)                   # long run: the inefficient network is ahead
        self.assertLess(noisy[0], complete[0] - 0.05)                         # error costs the short run
        self.assertGreater(noisy[-1], complete[-1] + 0.01)                    # and raises the long run
        self.assertTrue(all(noisy[t] <= complete[t] + 0.02 for t in range(3)))


if __name__ == "__main__":
    unittest.main()
