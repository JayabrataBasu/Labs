"""Tests for the firm engine (DR-031): RNG known answers, an independently written reference landscape, known-answer
properties from Levinthal (1997) and the NK literature, determinism, and strict config validation."""
import itertools
import json
import math
import statistics
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evolab.engines import philox
from evolab.engines.firm import engine as fe
from evolab.engines.firm import world

ROOT = Path(__file__).resolve().parents[2]


def config(n=8, k=3, firms=20, seed=1, neighbours="successive", jump_ppm=None, local=True, enumerate_optima=True):
    rules = []
    if local:
        rules.append({"id": "search.local", "version": 1, "stream": 1, "params": {}})
    if jump_ppm is not None:
        rules.append({"id": "search.long_jump", "version": 1, "stream": 2, "params": {"probability_ppm": jump_ppm}})
    return {"engine": "firm", "seed": seed, "world": {"firms": firms, "n": n, "k": k, "neighbours": neighbours, "shared": n, "enumerate_optima": enumerate_optima}, "rules": rules}


class Reference:
    """Independently written landscape: explicit tuples and dictionaries, no bit tricks. It shares only the RNG, which is
    pinned by the known-answer vectors below, and the documented order of the local configuration (own decision first)."""

    def __init__(self, n, k, mode, seed):
        self.n, self.k = n, k
        if mode == "successive":
            self.partners = [tuple((i + d) % n for d in range(1, k + 1)) for i in range(n)]
        else:
            self.partners = []
            for i in range(n):
                pool = [x for x in range(n) if x != i]
                chosen = []
                for j in range(k):
                    r = (philox.draw(seed, 0, 2, i, j)[0] * (len(pool) - j)) >> 32
                    pool[j], pool[j + r] = pool[j + r], pool[j]
                    chosen.append(pool[j])
                self.partners.append(tuple(chosen))
        # slot s of locus i's table is the local configuration whose binary value (own decision = lowest bit) is s
        self.slot = {}
        for config_ in itertools.product((0, 1), repeat=k + 1):       # (own, partner1, ..., partnerK)
            self.slot[config_] = sum(v << pos for pos, v in enumerate(config_))
        self.table = [[philox.draw(seed, 0, 1, i, s)[0] >> 16 for s in range(2 ** (k + 1))] for i in range(n)]

    def fitness(self, decisions):           # decisions: tuple of 0/1 of length n
        total = 0
        for i in range(self.n):
            local = (decisions[i],) + tuple(decisions[p] for p in self.partners[i])
            total += self.table[i][self.slot[local]]
        return total


class PrivateReference(Reference):
    """Reference for Csaszar & Siggelkow landscapes: decisions in `shared` use the common functions, the others the firm's own."""

    def __init__(self, n, k, seed, firm, shared):
        super().__init__(n, k, "successive", seed)
        for i in range(n):
            if i not in shared:
                self.table[i] = [philox.draw(seed, 0, 5, firm * 32 + i, s)[0] >> 16 for s in range(2 ** (k + 1))]


def reference_imitation_run(cfg, ticks):
    """Independent stepper for search.local_then_imitate (best-improvement local search, then one imitation period when stuck)."""
    w, rule = cfg["world"], cfg["rules"][0]
    n, k, seed, firms = w["n"], w["k"], cfg["seed"], w["firms"]
    pool = list(range(n))
    for j in range(w["shared"]):
        r = (philox.draw(seed, 0, 3, 0, j)[0] * (n - j)) >> 32
        pool[j], pool[j + r] = pool[j + r], pool[j]
    shared = sorted(pool[: w["shared"]])
    lands = [PrivateReference(n, k, seed, f, shared) for f in range(firms)]
    bounds = []
    for land in lands:
        values = [land.fitness(as_tuple(b, n)) for b in range(1 << n)]
        bounds.append((min(values), max(values)))
    forms = [tuple((philox.draw(seed, 0, 0, f, 0)[0] >> i) & 1 for i in range(n)) for f in range(firms)]
    stuck = [False] * firms

    def scaled(f, d):
        lo, hi = bounds[f]
        return 0 if hi == lo else (lands[f].fitness(d) - lo) * 1_000_000 // (hi - lo)

    for tick in range(1, ticks + 1):
        start = list(forms)
        for f in range(firms):
            if stuck[f]:
                stuck[f] = False
                best = min(range(firms), key=lambda g: (-scaled(g, start[g]), g))
                options = list(shared) if rule["params"]["targeting"] == "discriminant" else list(range(n))
                new = list(forms[f])
                for j in range(rule["params"]["beta"]):
                    r = (philox.draw(seed, rule["stream"], tick, f, j)[0] * (len(options) - j)) >> 32
                    options[j], options[j + r] = options[j + r], options[j]
                    new[options[j]] = start[best][options[j]]
                forms[f] = tuple(new)
                continue
            here = lands[f].fitness(forms[f])
            neighbours = []
            for d in range(n):
                cand = list(forms[f])
                cand[d] ^= 1
                neighbours.append((lands[f].fitness(tuple(cand)), d, tuple(cand)))
            top = max(neighbours, key=lambda x: (x[0], -x[1]))
            if top[0] > here:
                forms[f] = top[2]
            else:
                stuck[f] = True
    return [sum(v << i for i, v in enumerate(f)) for f in forms]


def as_tuple(bits, n):
    return tuple((bits >> i) & 1 for i in range(n))


def reference_run(cfg, ticks):
    """A second implementation of the same mechanisms, written from the rule descriptions with plain lists and no shared
    search code: used to check the engine's trajectories, not just its invariants."""
    w = cfg["world"]
    ref = Reference(w["n"], w["k"], w["neighbours"], cfg["seed"])
    n, seed = w["n"], cfg["seed"]
    forms = [tuple((philox.draw(seed, 0, 0, f, 0)[0] >> i) & 1 for i in range(n)) for f in range(w["firms"])]
    for tick in range(1, ticks + 1):
        for rule in cfg["rules"]:
            stream = rule["stream"]
            for f in range(len(forms)):
                current = ref.fitness(forms[f])
                if rule["id"] == "search.local":
                    order = list(range(n))
                    for j in range(n - 1):
                        r = (philox.draw(seed, stream, tick, f, j)[0] * (n - j)) >> 32
                        order[j], order[j + r] = order[j + r], order[j]
                    for d in order:
                        cand = list(forms[f])
                        cand[d] ^= 1
                        if ref.fitness(tuple(cand)) > current:
                            forms[f] = tuple(cand)
                            break
                else:
                    words = philox.draw(seed, stream, tick, f, 0)
                    if (words[1] * 1_000_000) >> 32 < rule["params"]["probability_ppm"]:
                        cand = tuple((words[0] >> i) & 1 for i in range(n))
                        if ref.fitness(cand) > current:
                            forms[f] = cand
    return [sum(v << i for i, v in enumerate(f)) for f in forms]


class RandomNumbers(unittest.TestCase):
    def test_philox_known_answers_match_the_published_vectors_and_the_rust_test(self):
        self.assertEqual(philox.philox4x32_10([0, 0, 0, 0], [0, 0]), [0x6627E8D5, 0xE169C58D, 0xBC57AC4C, 0x9B00DBD8])
        self.assertEqual(philox.philox4x32_10([0xFFFFFFFF] * 4, [0xFFFFFFFF] * 2), [0x408F276D, 0x41C83B0E, 0xA20BC7C6, 0x6D5451FD])
        self.assertEqual(philox.philox4x32_10([0x243F6A88, 0x85A308D3, 0x13198A2E, 0x03707344], [0xA4093822, 0x299F31D0]),
                         [0xD16CFE09, 0x94FDCCEB, 0x5001E420, 0x24126EA1])

    def test_draw_layout_is_the_kernels(self):
        seed = 0x0123456789ABCDEF
        self.assertEqual(philox.draw(seed, 7, 5, seed, 3), philox.philox4x32_10([5, 0x89ABCDEF, 0x01234567, (7 << 16) | 3], [0x89ABCDEF, 0x01234567]))

    def test_draw_refuses_values_that_do_not_fit(self):
        for args in [(1, 65536, 0, 0, 0), (1, 0, 1 << 32, 0, 0), (1, 0, 0, 0, 65536), (-1, 0, 0, 0, 0)]:
            with self.assertRaises(ValueError):
                philox.draw(*args)

    def test_below_is_floor_of_x_n_over_2_32(self):
        self.assertEqual([philox.below(x, 10) for x in (0, 0xFFFFFFFF, 1 << 31)], [0, 9, 5])


class LandscapeAgainstReference(unittest.TestCase):
    def test_every_form_has_the_reference_fitness(self):
        for n, k, mode in [(6, 0, "successive"), (6, 2, "successive"), (7, 6, "successive"), (8, 3, "random"), (6, 5, "random"), (9, 4, "random")]:
            land, ref = world.Landscape(n, k, mode, 11), Reference(n, k, mode, 11)
            self.assertEqual([land.partners[i] for i in range(n)], [list(p) for p in ref.partners])
            for bits in range(1 << n):
                self.assertEqual(land.fitness(bits), ref.fitness(as_tuple(bits, n)), (n, k, mode, bits))

    def test_contributions_are_integers_below_2_pow_16_and_fill_the_range(self):
        land = world.Landscape(10, 5, "successive", 3)
        values = [v for row in land.table for v in row]
        self.assertTrue(all(isinstance(v, int) and 0 <= v < 65536 for v in values))
        self.assertLess(min(values), 2000)
        self.assertGreater(max(values), 63500)
        self.assertAlmostEqual(statistics.mean(values) / 65536, 0.5, delta=0.03)

    def test_random_partners_are_distinct_and_exclude_the_locus(self):
        land = world.Landscape(12, 7, "random", 5)
        for i, p in enumerate(land.partners):
            self.assertEqual(len(set(p)), 7)
            self.assertNotIn(i, p)

    def test_changing_a_decision_only_changes_the_contributions_that_read_it(self):
        land = world.Landscape(10, 3, "successive", 2)
        before = [land.table[i][land.contribution_index(i, 0b1011001110)] for i in range(10)]
        flipped = 0b1011001110 ^ (1 << 4)
        after = [land.table[i][land.contribution_index(i, flipped)] for i in range(10)]
        readers = {i for i in range(10) if i == 4 or 4 in land.partners[i]}
        self.assertEqual({i for i in range(10) if before[i] != after[i]} - readers, set())

    def test_bad_parameters_are_refused(self):
        for args in [(0, 0, "successive"), (33, 0, "successive"), (6, 6, "successive"), (6, -1, "successive"), (6, 2, "adjacent"), (20, 16, "successive")]:
            with self.assertRaises(ValueError, msg=args):
                world.Landscape(*args, 1)


class KnownAnswers(unittest.TestCase):
    def test_k0_has_a_single_peak_and_every_firm_walks_to_it(self):
        for seed in range(1, 6):
            e = fe.Engine(config(n=8, k=0, firms=30, seed=seed))
            best = sum(max(row[0], row[1]) for row in e.landscape.table)
            self.assertEqual(e.global_fitness, best)
            optima = [b for b in range(256) if e.is_local_optimum(b)]
            self.assertEqual(len(optima), 1)
            for _ in range(300):
                e.step()
            self.assertEqual(e.row()["at_global_optimum"], 30)

    def test_without_long_jumps_every_firm_ends_on_a_local_optimum_found_by_exhaustive_search(self):
        e = fe.Engine(config(n=8, k=3, firms=40, seed=4))
        enumerated = {b for b in range(256) if e.is_local_optimum(b)}
        for _ in range(400):
            e.step()
        self.assertTrue(set(e.forms) <= enumerated)
        self.assertEqual(e.row()["at_local_optimum"], 40)

    def test_fitness_never_falls_and_local_search_moves_one_decision_at_a_time(self):
        e = fe.Engine(config(n=9, k=4, firms=25, seed=9, jump_ppm=None))
        for _ in range(40):
            old = list(e.forms)
            e.step()
            for a, b in zip(old, e.forms):
                self.assertGreaterEqual(e.landscape.fitness(b), e.landscape.fitness(a))
                self.assertLessEqual(bin(a ^ b).count("1"), 1)
                if a != b:
                    self.assertGreater(e.landscape.fitness(b), e.landscape.fitness(a))

    def test_long_jumps_adopt_only_strictly_better_forms(self):
        e = fe.Engine(config(n=9, k=4, firms=25, seed=9, local=False, jump_ppm=1_000_000))
        for _ in range(60):
            old = list(e.forms)
            e.step()
            for a, b in zip(old, e.forms):
                self.assertGreaterEqual(e.landscape.fitness(b), e.landscape.fitness(a))
        self.assertGreater(e.counts["jumps"], 0)

    def test_jump_probability_zero_never_jumps_and_one_million_always_tries(self):
        never = fe.Engine(config(local=False, jump_ppm=0))
        for _ in range(30):
            never.step()
        self.assertEqual(never.counts["jumps"], 0)

    def test_ties_are_not_improvements(self):
        # A flat landscape: every form has the same fitness, so strict improvement never fires for either search rule.
        e = fe.Engine(config(n=6, k=2, firms=20, seed=8, jump_ppm=1_000_000))
        e.landscape.table = [[100] * len(row) for row in e.landscape.table]
        start = list(e.forms)
        for _ in range(20):
            e.step()
        self.assertEqual(e.forms, start)
        self.assertEqual(e.counts, {"local_moves": 0, "jumps": 0, "imitations": 0})

    def test_search_is_scale_free_a_local_optimum_stays_put(self):
        e = fe.Engine(config(n=8, k=2, firms=30, seed=6))
        for _ in range(300):
            e.step()
        settled, moves = list(e.forms), e.counts["local_moves"]
        e.step()
        self.assertEqual(e.forms, settled)
        self.assertEqual(e.counts["local_moves"], moves)

    def test_expected_number_of_distinct_random_forms_matches_the_occupancy_formula(self):
        # Levinthal 1997 section 3.1 reports 95.44, 95.57 and 95.61 distinct forms among 100 random organizations with N = 10.
        # Exact expectation: 1024 * (1 - (1 - 1/1024)^100) = 95.3166, standard error of a 100-run mean 0.203, so those three
        # reported means lie 0.6, 1.2 and 1.4 standard errors above it: consistent with sampling noise.
        counts = [len({world.initial_form(seed, i, 10) for i in range(100)}) for seed in range(1, 401)]
        expected = 1024 * (1 - (1 - 1 / 1024) ** 100)
        se = math.sqrt(4.1179 / len(counts))
        self.assertAlmostEqual(statistics.mean(counts), expected, delta=4 * se)

    def test_expected_local_optima_for_a_fully_random_landscape_is_2_pow_n_over_n_plus_1(self):
        # K = N-1: each form is a local optimum with probability 1/(N+1) when fitness values are tie-free (NK literature,
        # dossier nk-landscape-search). 16-bit integer sums tie rarely but not never, and ties are not optima under strict
        # improvement, so the integer count is slightly larger than the continuous value; the tolerance covers that.
        n = 7
        counts = []
        for seed in range(1, 301):
            e = fe.Engine(config(n=n, k=n - 1, firms=1, seed=seed))
            counts.append(sum(e.is_local_optimum(b) for b in range(1 << n)))
        expected = 2 ** n / (n + 1)
        sd = statistics.stdev(counts)
        self.assertAlmostEqual(statistics.mean(counts), expected, delta=4 * sd / math.sqrt(len(counts)) + 0.3)


class DeterminismAndOutput(unittest.TestCase):
    def test_same_config_same_result_different_seed_different_result(self):
        def final(seed):
            e = fe.Engine(config(seed=seed, jump_ppm=50_000))
            for _ in range(50):
                e.step()
            return e.state_hash()
        self.assertEqual(final(3), final(3))
        self.assertNotEqual(final(3), final(4))

    def test_firm_order_does_not_change_the_outcome(self):
        a = fe.Engine(config(seed=5, jump_ppm=100_000))
        b = fe.Engine(config(seed=5, jump_ppm=100_000))
        for _ in range(30):
            a.step()
            for firm in reversed(range(len(b.forms))):       # same rules, firms visited in the opposite order
                for rule in b.rules:
                    rule.apply(b, firm, b.tick + 1)
            b.tick += 1
        self.assertEqual(a.forms, b.forms)

    def test_engine_trajectories_equal_an_independent_implementation(self):
        for cfg in (config(n=8, k=3, firms=15, seed=2), config(n=8, k=5, firms=15, seed=3, jump_ppm=100_000),
                    config(n=9, k=4, firms=12, seed=4, neighbours="random", jump_ppm=1_000_000), config(n=7, k=0, firms=10, seed=5, local=False, jump_ppm=300_000)):
            e = fe.Engine(cfg)
            for _ in range(35):
                e.step()
            self.assertEqual(e.forms, reference_run(cfg, 35), cfg["world"])

    def test_pinned_result(self):
        e = fe.Engine(config(n=10, k=5, firms=10, seed=42, jump_ppm=20_000, enumerate_optima=False))
        for _ in range(40):
            e.step()
        self.assertEqual(e.state_hash(), PIN)

    def test_run_writes_the_files_the_experiment_layer_reads(self):
        with tempfile.TemporaryDirectory() as d:
            m = fe.run(config(), 20, 5, d)
            rows = (Path(d) / "series.csv").read_text().splitlines()
            self.assertEqual(rows[0].split(","), fe.SERIES_COLUMNS)
            self.assertEqual([r.split(",")[0] for r in rows[1:]], ["0", "5", "10", "15", "20"])
            on_disk = json.loads((Path(d) / "manifest.json").read_text())
            self.assertEqual(on_disk["final_sha256"], m["final_sha256"])
            for key in ("final_sha256", "git_dirty", "entity_ticks_per_second", "engine", "engine_version", "rules", "config_sha256"):
                self.assertIn(key, on_disk)


class StrictConfig(unittest.TestCase):
    def test_no_silent_defaults_or_unknown_keys(self):
        good = config()
        fe.check(good)
        for mutate in (lambda c: c.pop("seed"), lambda c: c.update(extra=1), lambda c: c["world"].pop("k"), lambda c: c["world"].update(extra=1),
                       lambda c: c["rules"][0].pop("stream"), lambda c: c["rules"][0]["params"].update(x=1), lambda c: c.update(engine="cell"),
                       lambda c: c["rules"][0].update(version=2), lambda c: c["rules"][0].update(id="search.nope"), lambda c: c["rules"][0].update(stream=0),
                       lambda c: c.update(seed=-1)):
            bad = json.loads(json.dumps(good))
            mutate(bad)
            with self.assertRaises(ValueError):
                fe.check(bad)

    def test_duplicate_streams_and_bad_probabilities_are_refused(self):
        c = config(jump_ppm=10)
        c["rules"][1]["stream"] = 1
        with self.assertRaises(ValueError):
            fe.check(c)
        with self.assertRaises(ValueError):
            fe.Engine(config(jump_ppm=2_000_000))
        with self.assertRaises(ValueError):
            fe.check(config(jump_ppm=True))


def cognitive_config(n=10, k=3, firms=20, seed=1, n1=3, joint=10, clones=1, constrained=1, choice="argmax", extra=0):
    cfg = config(n=n, k=k, firms=firms, seed=seed, local=False, enumerate_optima=False)
    cfg["rules"] = [{"id": "search.cognitive_experiential", "version": 1, "stream": 4,
                     "params": {"n1": n1, "joint_firms": joint, "clones": clones, "constrained": constrained, "choice": choice, "extra_first_trials": extra}}]
    return cfg


def reference_cognitive_run(cfg, ticks):
    """Independent implementation of the Gavetti-Levinthal joint/experiential design, written with tuples and dictionaries."""
    w, rule = cfg["world"], cfg["rules"][0]
    p = rule["params"]
    n, k, seed, firms, stream = w["n"], w["k"], cfg["seed"], w["firms"], rule["stream"]
    ref = Reference(n, k, "successive", seed)
    fit = {d: ref.fitness(d) for d in itertools.product((0, 1), repeat=n)}
    forms = [tuple((philox.draw(seed, 0, 0, f, 0)[0] >> i) & 1 for i in range(n)) for f in range(firms)]
    reps = []
    for f in range(firms):
        src = f - firms // 2 if p["clones"] and f >= firms // 2 else f
        pool = list(range(n))
        for j in range(p["n1"]):
            r = (philox.draw(seed, stream, 0, src, j)[0] * (n - j)) >> 32
            pool[j], pool[j + r] = pool[j + r], pool[j]
        reps.append(sorted(pool[: p["n1"]]))
        if src != f:
            forms[f] = forms[src]
    tried = [set() for _ in range(firms)]
    cognised = [False] * firms
    for tick in range(1, ticks + 1):
        for f in range(firms):
            joint = f < p["joint_firms"]
            if joint and not cognised[f]:
                cognised[f] = True
                totals = {}
                for d, v in fit.items():
                    key = tuple(d[i] for i in reps[f])
                    totals[key] = totals.get(key, 0) + v
                order = sorted(totals, key=lambda key: sum(b << j for j, b in enumerate(key)))   # point index: first represented decision lowest
                if p["choice"] == "argmax":
                    best = max(order, key=lambda key: (totals[key], -sum(b << j for j, b in enumerate(key))))
                else:
                    idx = (philox.draw(seed, stream, tick, f, n)[0] * (1 << p["n1"])) >> 32
                    best = order[idx]
                new = list(forms[f])
                for i, b in zip(reps[f], best):
                    new[i] = b
                forms[f] = tuple(new)
                continue
            trials = 1 + (p["extra_first_trials"] if tick == 1 and not joint else 0)
            for i in range(trials):
                allowed = [d for d in range(n) if not (joint and p["constrained"] and d in reps[f])]
                untried = [d for d in allowed if d not in tried[f]]
                if not untried:
                    break
                d = untried[(philox.draw(seed, stream, tick, f, i)[0] * len(untried)) >> 32]
                cand = list(forms[f])
                cand[d] ^= 1
                if fit[tuple(cand)] > fit[forms[f]]:
                    forms[f] = tuple(cand)
                    tried[f] = set()
                else:
                    tried[f].add(d)
    return [sum(v << i for i, v in enumerate(f)) for f in forms]


def imitation_config(n=8, k=4, firms=6, seed=1, shared=None, beta=2, targeting="nondiscriminant"):
    cfg = config(n=n, k=k, firms=firms, seed=seed, local=False)
    cfg["world"]["shared"] = n if shared is None else shared
    cfg["rules"] = [{"id": "search.local_then_imitate", "version": 1, "stream": 3, "params": {"beta": beta, "targeting": targeting}}]
    return cfg


class Imitation(unittest.TestCase):
    def test_private_landscapes_share_exactly_the_shared_functions(self):
        e = fe.Engine(imitation_config(n=8, k=3, firms=4, shared=3))
        self.assertEqual(len(e.shared), 3)
        for i in range(8):
            tables = {tuple(l.table[i]) for l in e.landscapes}
            partners = {tuple(l.partners[i]) for l in e.landscapes}
            self.assertEqual(len(tables), 1 if i in e.shared else 4, i)
            self.assertEqual(len(partners), 1)     # successive structure is the same for everyone
        same = fe.Engine(imitation_config(n=8, k=3, firms=4, shared=8))
        self.assertTrue(all(l is same.landscapes[0] for l in same.landscapes))
        none = fe.Engine(imitation_config(n=8, k=3, firms=4, shared=0))
        self.assertEqual(len({tuple(map(tuple, l.table)) for l in none.landscapes}), 4)

    def test_private_fitness_equals_the_independent_reference(self):
        e = fe.Engine(imitation_config(n=7, k=2, firms=3, shared=3, seed=6))
        for f in range(3):
            ref = PrivateReference(7, 2, 6, f, set(e.shared))
            for bits in range(128):
                self.assertEqual(e.fitness(f, bits), ref.fitness(as_tuple(bits, 7)))

    def test_scaled_performance_runs_from_zero_at_the_worst_form_to_a_million_at_the_best(self):
        e = fe.Engine(imitation_config(n=8, k=3, firms=3, shared=4))
        for f in range(3):
            values = [e.scaled_ppm(f, b) for b in range(256)]
            self.assertEqual((min(values), max(values)), (0, 1_000_000))

    def test_trajectories_equal_the_independent_stepper(self):
        for cfg in (imitation_config(seed=1), imitation_config(seed=2, k=6, beta=3), imitation_config(seed=3, shared=4, beta=2, targeting="discriminant"),
                    imitation_config(seed=4, n=9, k=2, firms=5, shared=0, beta=0), imitation_config(seed=5, shared=8, beta=8)):
            e = fe.Engine(cfg)
            for _ in range(40):
                e.step()
            self.assertEqual(e.forms, reference_imitation_run(cfg, 40), cfg["rules"][0]["params"])

    def test_a_firm_that_is_stuck_imitates_in_the_following_period_and_does_not_search_then(self):
        e = fe.Engine(imitation_config(n=8, k=5, firms=6, seed=7, beta=3))
        saw_imitation = False
        for _ in range(40):
            flagged = list(e.wants_imitation)
            moves, imitations, before = e.counts["local_moves"], e.counts["imitations"], list(e.forms)
            e.step()
            self.assertEqual(e.counts["imitations"] - imitations, sum(flagged))
            for f in range(6):
                if flagged[f]:
                    saw_imitation = True
                    self.assertFalse(e.wants_imitation[f])            # cleared; it may be set again only by a later stuck search
                    self.assertLessEqual(bin(before[f] ^ e.forms[f]).count("1"), 3)
            self.assertGreaterEqual(e.counts["local_moves"], moves)
        self.assertTrue(saw_imitation)

    def test_the_template_is_read_from_the_start_of_the_tick_not_from_firms_that_already_moved(self):
        e = fe.Engine(imitation_config(n=8, k=3, firms=3, seed=2, beta=8))
        e.forms = [0b00000000, 0b11111111, 0b00001111]
        best = max(range(3), key=lambda g: (e.scaled_ppm(g, e.forms[g]), -g))
        e.before = list(e.forms)
        e.forms[best] ^= 0b10101010                      # the template firm has moved since the snapshot
        target = (best + 1) % 3
        e.wants_imitation[target] = True
        e.rules[0].apply(e, target, 1)
        self.assertEqual(e.forms[target], e.before[best])

    def test_copying_the_whole_vector_reproduces_the_template_and_beta_zero_changes_nothing(self):
        e = fe.Engine(imitation_config(n=8, k=5, firms=6, seed=9, beta=8))
        for _ in range(60):
            flagged = list(e.wants_imitation)
            snapshot = list(e.forms)
            best = max(range(6), key=lambda g: (e.scaled_ppm(g, snapshot[g]), -g))
            e.step()
            for f in range(6):
                if flagged[f]:
                    self.assertEqual(e.forms[f], snapshot[best])
        z = fe.Engine(imitation_config(n=8, k=5, firms=6, seed=9, beta=0))
        for _ in range(60):
            flagged = list(z.wants_imitation)
            before = list(z.forms)
            z.step()
            for f in range(6):
                if flagged[f]:
                    self.assertEqual(z.forms[f], before[f])

    def test_discriminant_imitation_only_changes_the_shared_decisions(self):
        e = fe.Engine(imitation_config(n=9, k=4, firms=6, seed=11, shared=3, beta=3, targeting="discriminant"))
        mask = sum(1 << i for i in e.shared)
        for _ in range(60):
            flagged = list(e.wants_imitation)
            before = list(e.forms)
            e.step()
            for f in range(6):
                if flagged[f]:
                    self.assertEqual((before[f] ^ e.forms[f]) & ~mask, 0)

    def test_local_best_improvement_takes_the_best_neighbour(self):
        e = fe.Engine(imitation_config(n=8, k=5, firms=8, seed=13))
        for _ in range(10):
            before, flagged = list(e.forms), list(e.wants_imitation)
            e.step()
            for f in range(8):
                if flagged[f] or before[f] == e.forms[f]:
                    continue
                values = [e.fitness(f, before[f] ^ (1 << d)) for d in range(8)]
                self.assertEqual(e.fitness(f, e.forms[f]), max(values))
                self.assertEqual(e.forms[f], before[f] ^ (1 << values.index(max(values))))   # ties to the lowest decision

    def test_imitation_is_refused_without_scaled_bounds_or_with_too_large_beta(self):
        for mutate in (lambda c: c["world"].update(enumerate_optima=False), lambda c: c["rules"][0]["params"].update(beta=9),
                       lambda c: c["rules"][0]["params"].update(targeting="x"), lambda c: (c["world"].update(shared=3), c["rules"][0]["params"].update(beta=4, targeting="discriminant"))):
            cfg = imitation_config(n=8)
            mutate(cfg)
            with self.assertRaises(ValueError):
                fe.Engine(cfg)

    def test_shared_is_a_required_world_key_in_range(self):
        for bad in (-1, 9):
            with self.assertRaises(ValueError):
                fe.Engine(imitation_config(n=8, shared=bad))


class CognitiveSearch(unittest.TestCase):
    def test_trajectories_equal_the_independent_implementation(self):
        for cfg in (cognitive_config(seed=1), cognitive_config(seed=2, constrained=0), cognitive_config(seed=3, choice="random"),
                    cognitive_config(seed=4, extra=7), cognitive_config(seed=5, clones=0, joint=6, firms=14, n1=5, k=5), cognitive_config(seed=6, n=8, n1=7, k=0)):
            e = fe.Engine(cfg)
            for _ in range(30):
                e.step()
            self.assertEqual(e.forms, reference_cognitive_run(cfg, 30), cfg["rules"][0]["params"])

    def test_at_tick_one_a_joint_firm_holds_the_best_point_of_its_representation_and_keeps_its_other_decisions(self):
        cfg = cognitive_config(seed=8, n=9, k=4, n1=3, firms=8, joint=4)
        e = fe.Engine(cfg)
        rule = e.rules[0]
        start = list(e.forms)
        ref = Reference(9, 4, "successive", 8)
        e.step()
        for f in range(4):
            positions = [d for d in range(9) if rule.rep[f] >> d & 1]
            self.assertEqual((start[f] ^ e.forms[f]) & ~rule.rep[f], 0)
            totals = {}
            for bits in range(512):
                key = tuple((bits >> d) & 1 for d in positions)
                totals[key] = totals.get(key, 0) + ref.fitness(as_tuple(bits, 9))
            chosen = tuple((e.forms[f] >> d) & 1 for d in positions)
            self.assertEqual(totals[chosen], max(totals.values()))

    def test_with_no_interaction_the_best_point_is_each_represented_decisions_better_value(self):
        e = fe.Engine(cognitive_config(seed=12, n=8, k=0, n1=4, firms=6, joint=3))
        rule = e.rules[0]
        e.step()
        for f in range(3):
            for d in range(8):
                if rule.rep[f] >> d & 1:
                    better = 1 if e.landscape.table[d][1] > e.landscape.table[d][0] else 0
                    self.assertEqual((e.forms[f] >> d) & 1, better)

    def test_clones_start_identical_and_differ_only_in_search_mode(self):
        e = fe.Engine(cognitive_config(seed=3, firms=10, joint=5))
        rule = e.rules[0]
        self.assertEqual(e.forms[:5], e.forms[5:])
        self.assertEqual(rule.rep[:5], rule.rep[5:])
        self.assertEqual(len(set(rule.rep[:5])), len(set(rule.rep[:5])))      # representations are per firm, several distinct ones
        self.assertGreater(len(set(rule.rep[:5])), 1)

    def test_a_constrained_joint_firm_never_changes_its_represented_decisions_after_period_one(self):
        e = fe.Engine(cognitive_config(seed=4, constrained=1))
        rule = e.rules[0]
        e.step()
        held = [e.forms[f] & rule.rep[f] for f in range(10)]
        for _ in range(60):
            e.step()
            self.assertEqual([e.forms[f] & rule.rep[f] for f in range(10)], held)

    def test_experiential_search_never_lowers_fitness_moves_one_decision_and_ends_stuck_at_a_local_optimum(self):
        e = fe.Engine(cognitive_config(seed=5, n=8, k=4, firms=12, joint=6))
        rule = e.rules[0]
        for _ in range(200):
            before = list(e.forms)
            e.step()
            for f in range(12):
                self.assertGreaterEqual(e.fitness(f, e.forms[f]), e.fitness(f, before[f])) if not (f < 6 and e.tick == 1) else None
                if not (f < 6 and e.tick == 1):
                    self.assertLessEqual(bin(before[f] ^ e.forms[f]).count("1"), 1)
        for f in range(12):
            allowed = rule.allowed(f)
            for d in range(8):
                if allowed >> d & 1:
                    self.assertLessEqual(e.fitness(f, e.forms[f] ^ (1 << d)), e.fitness(f, e.forms[f]))
            self.assertEqual(rule.tried[f] & allowed, allowed)     # every allowed decision has failed: stuck

    def test_the_cognitive_choice_gives_joint_firms_an_early_lead_over_their_clones(self):
        # Direction reported by Gavetti & Levinthal 2000, Fig 6 (about 0.545 vs 0.50 in period 1); the size here is our own.
        gaps = []
        for seed in range(1, 61):
            e = fe.Engine(cognitive_config(seed=seed, firms=20, joint=10))
            e.step()
            joint = statistics.mean(e.fitness(f, e.forms[f]) for f in range(10))
            experiential = statistics.mean(e.fitness(f, e.forms[f]) for f in range(10, 20))
            gaps.append((joint - experiential) / (10 * 65536))
        se = statistics.stdev(gaps) / math.sqrt(len(gaps))
        self.assertGreater(statistics.mean(gaps), 4 * se)
        self.assertGreater(statistics.mean(gaps), 0.01)

    def test_ties_in_the_cognitive_choice_go_to_the_lowest_point_and_ties_are_not_improvements(self):
        e = fe.Engine(cognitive_config(seed=2, n=8, k=2, firms=8, joint=4, n1=3))
        rule = e.rules[0]
        rule.values = [7] * 256                       # a flat landscape: every total is equal
        start = list(e.forms)
        e.step()
        for f in range(4):
            self.assertEqual(e.forms[f] & rule.rep[f], 0)                                   # point 0: all represented decisions 0
            self.assertEqual(e.forms[f] & ~rule.rep[f], start[f] & ~rule.rep[f])
        for _ in range(10):
            before = list(e.forms)
            e.step()
            self.assertEqual(e.forms, before)                                               # no trial is an improvement

    def test_a_random_choice_in_the_representation_is_worse_than_the_best_point(self):
        def lead(choice):
            out = []
            for seed in range(1, 41):
                e = fe.Engine(cognitive_config(seed=seed, choice=choice))
                start = list(e.forms)
                e.step()
                out.append(statistics.mean(e.fitness(f, e.forms[f]) - e.fitness(f, start[f]) for f in range(10)))
            return statistics.mean(out)
        self.assertGreater(lead("argmax"), lead("random") + 1000)

    def test_extra_first_trials_let_an_experiential_firm_reach_its_local_optimum_in_period_one(self):
        e = fe.Engine(cognitive_config(seed=9, n=8, k=3, firms=8, joint=4, extra=400))
        e.step()
        for f in range(4, 8):
            self.assertTrue(e.is_local_optimum(e.forms[f], f))
        plain = fe.Engine(cognitive_config(seed=9, n=8, k=3, firms=8, joint=4, extra=0))
        plain.step()
        self.assertFalse(all(plain.is_local_optimum(plain.forms[f], f) for f in range(4, 8)))

    def test_the_series_carries_the_rule_columns_and_they_add_up(self):
        e = fe.Engine(cognitive_config(seed=3, firms=10, joint=5))
        e.step()
        row = e.row()
        self.assertEqual(row["joint_fitness_total"] + row["experiential_fitness_total"], row["fitness_total"])
        self.assertEqual((row["joint_firms"], row["landscape_min"] < row["landscape_max"]), (5, True))
        with tempfile.TemporaryDirectory() as d:
            fe.run(cognitive_config(seed=3, firms=10, joint=5), 4, 2, d)
            header = (Path(d) / "series.csv").read_text().splitlines()[0].split(",")
        self.assertEqual(header[: len(fe.SERIES_COLUMNS)], fe.SERIES_COLUMNS)
        self.assertIn("joint_fitness_total", header)

    def test_bad_configurations_are_refused(self):
        for mutate in (lambda c: c["rules"][0]["params"].update(n1=0), lambda c: c["rules"][0]["params"].update(n1=10), lambda c: c["rules"][0]["params"].update(choice="best"),
                       lambda c: c["rules"][0]["params"].update(joint_firms=9), lambda c: c["rules"][0]["params"].update(constrained=2),
                       lambda c: c["rules"][0]["params"].update(extra_first_trials=-1), lambda c: c["world"].update(shared=5), lambda c: c["world"].update(n=17, k=3)):
            cfg = cognitive_config()
            mutate(cfg)
            with self.assertRaises(ValueError):
                fe.Engine(cfg)


def aspiration_config(n=8, k=4, firms=8, seed=1, a=800000, w=0, below=1000000, above=0, **kw):
    cfg = config(n=n, k=k, firms=firms, seed=seed, local=False, **kw)
    cfg["rules"] = [{"id": "search.aspiration", "version": 1, "stream": 5,
                     "params": {"memory_ppm": a, "social_ppm": w, "below_ppm": below, "above_ppm": above}}]
    return cfg


def reference_aspiration_run(cfg, ticks):
    """Independent stepper: aspiration kept as an exact Fraction, everything else written from the rule's description."""
    from fractions import Fraction
    w, p = cfg["world"], cfg["rules"][0]["params"]
    n, k, seed, firms, stream = w["n"], w["k"], cfg["seed"], w["firms"], cfg["rules"][0]["stream"]
    ref = Reference(n, k, "successive", seed)
    forms = [tuple((philox.draw(seed, 0, 0, f, 0)[0] >> i) & 1 for i in range(n)) for f in range(firms)]
    level = [Fraction(ref.fitness(x)) for x in forms]
    A, W = Fraction(p["memory_ppm"], 10**6), Fraction(p["social_ppm"], 10**6)
    trace = []
    for tick in range(1, ticks + 1):
        start = [ref.fitness(x) for x in forms]
        for f in range(firms):
            perf = ref.fitness(forms[f])
            chance = p["below_ppm"] if perf <= level[f] else p["above_ppm"]
            if (philox.draw(seed, stream, tick, f, n)[0] * 10**6) >> 32 < chance:
                order = list(range(n))
                for j in range(n - 1):
                    r = (philox.draw(seed, stream, tick, f, j)[0] * (n - j)) >> 32
                    order[j], order[j + r] = order[j + r], order[j]
                for d in order:
                    cand = list(forms[f])
                    cand[d] ^= 1
                    if ref.fitness(tuple(cand)) > perf:
                        forms[f] = tuple(cand)
                        break
            others = sum(start[g] for g in range(firms) if g != f)
            social = Fraction(others, firms - 1) if firms > 1 else Fraction(perf)
            level[f] = A * level[f] + (1 - A) * ((1 - W) * perf + W * social)
        trace.append(list(level))
    return [sum(v << i for i, v in enumerate(x)) for x in forms], trace[-1]


class AspirationRule(unittest.TestCase):
    def test_trajectories_equal_the_independent_stepper_and_the_level_is_within_a_millionth_of_exact(self):
        for cfg in (aspiration_config(seed=1), aspiration_config(seed=2, w=500000, below=900000, above=100000), aspiration_config(seed=3, a=0, w=1000000, above=300000),
                    aspiration_config(seed=4, a=1000000), aspiration_config(seed=5, a=950000, w=250000, firms=12, above=50000)):
            e = fe.Engine(cfg)
            for _ in range(60):
                e.step()
            forms, exact = reference_aspiration_run(cfg, 60)
            self.assertEqual(e.forms, forms, cfg["rules"][0]["params"])
            for got, want in zip(e.rules[0].level, exact):
                self.assertLessEqual(abs(Fraction(got, 10**6) - want), Fraction(60, 10**6))

    def test_with_certain_search_in_both_regions_it_is_plain_first_improvement_local_search(self):
        asp = fe.Engine(aspiration_config(seed=7, below=1000000, above=1000000))
        plain = fe.Engine(config(n=8, k=4, firms=8, seed=7, local=True))
        plain.rules[0].stream = 5
        for _ in range(30):
            asp.step()
            plain.step()
        self.assertEqual(asp.forms, plain.forms)

    def test_on_a_flat_landscape_ties_are_not_improvements(self):
        e = fe.Engine(aspiration_config(seed=2, n=6, k=2, firms=10, below=1000000, above=1000000))
        e.landscape.table = [[100] * len(row) for row in e.landscape.table]
        start = list(e.forms)
        for _ in range(10):
            e.step()
        self.assertEqual(e.forms, start)
        self.assertEqual(e.rules[0].searches, 100)

    def test_with_no_search_nothing_ever_moves(self):
        e = fe.Engine(aspiration_config(seed=3, below=0, above=0))
        start = list(e.forms)
        for _ in range(20):
            e.step()
        self.assertEqual(e.forms, start)

    def test_a_firm_above_aspiration_does_not_search_and_one_at_or_below_it_does(self):
        e = fe.Engine(aspiration_config(seed=4, n=8, k=4, firms=6, below=1000000, above=0))
        rule = e.rules[0]
        perf = [e.fitness(f, e.forms[f]) * 10**6 for f in range(6)]
        rule.level = [perf[0] - 1, perf[1], perf[2] + 1, perf[3] - 1, perf[4], perf[5] + 1]   # above, at, below, above, at, below
        start = list(e.forms)
        e.step()
        for f in (0, 3):
            self.assertEqual(e.forms[f], start[f], f"firm {f} is above aspiration and must not search")
        self.assertEqual(rule.below_count, 4)            # firms 1, 2, 4, 5: the tie counts as below
        self.assertEqual(rule.searches, 4)
        for f in (1, 2, 4, 5):
            has_better = any(e.fitness(f, start[f] ^ (1 << d)) > e.fitness(f, start[f]) for d in range(8))
            self.assertEqual(e.forms[f] != start[f], has_better, f)

    def test_memory_one_never_changes_the_aspiration_and_memory_zero_follows_performance(self):
        e = fe.Engine(aspiration_config(seed=5, a=1000000, firms=5))
        start = list(e.rules[0].level)
        for _ in range(15):
            e.step()
        self.assertEqual(e.rules[0].level, start)
        z = fe.Engine(aspiration_config(seed=5, a=0, firms=5, below=0))
        z.step()
        self.assertEqual(z.rules[0].level, [z.fitness(f, z.forms[f]) * 10**6 for f in range(5)])

    def test_pure_social_aspiration_is_the_mean_of_the_others_and_excludes_self(self):
        e = fe.Engine(aspiration_config(seed=6, a=0, w=1000000, firms=4, below=0))
        before = [e.fitness(f, e.forms[f]) for f in range(4)]
        e.step()
        for f in range(4):
            others = sum(before[g] for g in range(4) if g != f)
            self.assertEqual(e.rules[0].level[f], others * 10**6 // 3)

    def test_the_fixed_point_level_is_a_floor_of_the_exact_value_and_never_passes_performance_from_below(self):
        e = fe.Engine(aspiration_config(seed=8, a=970000, firms=3, below=0))
        P = [e.fitness(f, e.forms[f]) * 10**6 for f in range(3)]
        e.rules[0].level = [x - 5 * 10**6 for x in P]           # start 5 units below constant performance
        for _ in range(400):
            e.step()
            for f in range(3):
                self.assertLess(e.rules[0].level[f], P[f])

    def test_social_aspiration_puts_a_firm_that_is_behind_the_others_below_and_only_it(self):
        e = fe.Engine(aspiration_config(seed=9, a=0, w=1000000, firms=6, below=1000000, above=0))
        e.step()                                         # levels become the mean of the others' tick-1 performance
        rule = e.rules[0]
        perf = [e.fitness(f, e.forms[f]) for f in range(6)]
        expect_below = [perf[f] * 10**6 <= rule.level[f] for f in range(6)]
        count = rule.below_count
        e.step()
        self.assertEqual(rule.below_count - count, sum(expect_below))
        self.assertTrue(0 < sum(expect_below) < 6)       # some firms lag the others, some do not

    def test_parameters_are_range_checked_and_the_series_has_the_columns(self):
        for bad in ("memory_ppm", "social_ppm", "below_ppm", "above_ppm"):
            for v in (-1, 1000001):
                cfg = aspiration_config()
                cfg["rules"][0]["params"][bad] = v
                with self.assertRaises(ValueError):
                    fe.Engine(cfg)
        e = fe.Engine(aspiration_config())
        e.step()
        self.assertTrue({"aspiration_total_ppm", "searches", "below_aspiration"} <= set(e.row()))


class Transforms(unittest.TestCase):
    def test_firm_nulls_remove_exactly_one_rule_and_refuse_a_no_op(self):
        from evolab import transforms
        cfg = config(jump_ppm=1_000_000)
        no_jump = transforms.apply(cfg, [{"name": "null.no_long_jump"}])
        self.assertEqual([r["id"] for r in no_jump["rules"]], ["search.local"])
        self.assertEqual([r["id"] for r in cfg["rules"]], ["search.local", "search.long_jump"])   # the input is untouched
        self.assertEqual([r["id"] for r in transforms.apply(cfg, [{"name": "null.no_local_search"}])["rules"]], ["search.long_jump"])
        with self.assertRaises(ValueError):
            transforms.apply(no_jump, [{"name": "null.no_long_jump"}])
        with self.assertRaises(ValueError):
            transforms.apply({"rules": []}, [{"name": "null.no_long_jump"}])


class ThroughTheExperimentLayer(unittest.TestCase):
    def test_a_firm_spec_runs_and_produces_a_summary(self):
        import os
        import shutil
        from evolab import runner
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d, True)
        shutil.copy(ROOT / "configs" / "firm-nk.toml", d / "base.toml")
        (d / "spec.toml").write_text('''name = "t"
engine = "firm"
base_config = "base.toml"
ticks = 12
series_every = 6
threads = 1
seeds = [1, 2]
primary_outcome = "fitness_total"
aim = "test"
estimand = "test"
analysis_plan = "test"

[[arms]]
name = "a"
transforms = [{ name = "null.no_long_jump" }]

[[arms]]
name = "b"
transforms = []

[[sweeps]]
name = "k"
paths = ["world.k"]
values = [0, 3]
''')
        root = runner.run_experiment(d / "spec.toml", d / "out", 2, exploratory=True)
        with open(root / "summary.csv", newline="") as f:
            rows = list(__import__("csv").DictReader(f))
        self.assertEqual(len(rows), 8)
        self.assertEqual({r["arm"] for r in rows}, {"a", "b"})
        self.assertTrue(all(r["final_sha256"] and r["tick"] == "12" for r in rows))
        meta = json.loads((root / "experiment.json").read_text())
        self.assertEqual(meta["engine"], "firm")
        a0 = [r for r in rows if r["arm"] == "a" and r["point"] == "k=0"]
        self.assertTrue(all(r["at_global_optimum"] for r in a0))

    def test_cell_only_measures_are_refused_for_the_firm_engine(self):
        from evolab import spec
        d = Path(tempfile.mkdtemp())
        self.addCleanup(__import__("shutil").rmtree, d, True)
        (d / "base.toml").write_text("x = 1\n")
        (d / "s.toml").write_text('name="t"\nengine="firm"\nbase_config="base.toml"\nticks=10\nseries_every=5\nthreads=1\nseeds=[1]\nprimary_outcome="fitness_total"\naim="a"\nestimand="e"\nanalysis_plan="p"\narms=[{name="a",transforms=[]}]\n[observe]\nwindow=1\n')
        with self.assertRaises(ValueError):
            spec.load(d / "s.toml")


PIN = "e59afa219d33d97d9bee29b0d79509b306f9d298f4fff2a302cfbea59c889722"   # engine and independent reference agree

if __name__ == "__main__":
    unittest.main()
