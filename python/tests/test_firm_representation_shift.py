"""Tests for cognition.representation_shift (Gavetti & Levinthal 2000, Figs 9 and 10): an independently written reference stepper (plain lists
and dictionaries, Fractions for the threshold and the top-third cut), exact-boundary tests in integers, properties, and the direction of
the paper's Fig 9 and Fig 10 results. What the paper fixes and what is declared: docs/engines/firm-representation-shift.md."""
import itertools
import math
import random
import statistics
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evolab.engines import philox
from evolab.engines.firm import engine as fe
from evolab.engines.firm.mechanisms import representation_shift as rs
from tests.test_firm_engine import Reference, config

ONE = 1_000_000


def shift_config(n=10, k=3, firms=18, seed=1, n1=3, mode="mixed", shift=100_000, threshold=250_000, leading=333_333, experiential=0, constrained=1, clones=None):
    cfg = config(n=n, k=k, firms=firms, seed=seed, local=False, enumerate_optima=False)
    cfg["rules"] = [{"id": "cognition.representation_shift", "version": 1, "stream": 5,
                     "params": {"n1": n1, "mode": mode, "shift_ppm": shift, "threshold_ppm": threshold, "leading_ppm": leading, "experiential": experiential,
                                "constrained": constrained, "clones": int(mode == "mixed") if clones is None else clones}}]
    return cfg


def reference_shift_run(cfg, ticks):
    """Independent implementation: tuples and dictionaries; Fractions for the 25 percent rule and the top-third count. Returns forms, reps, shifts."""
    w, rule = cfg["world"], cfg["rules"][0]
    p = rule["params"]
    n, k, seed, firms, stream = w["n"], w["k"], cfg["seed"], w["firms"], rule["stream"]
    ref = Reference(n, k, "successive", seed)
    fit = {d: ref.fitness(d) for d in itertools.product((0, 1), repeat=n)}
    forms = [tuple((philox.draw(seed, 0, 0, f, 0)[0] >> i) & 1 for i in range(n)) for f in range(firms)]
    group = firms // 3
    mode_of = [("fixed", "random", "semi_intelligent")[f // group] if p["mode"] == "mixed" else p["mode"] for f in range(firms)]
    reps = []
    for f in range(firms):
        src = f % group if p["clones"] else f
        pool = list(range(n))
        for j in range(p["n1"]):
            r = (philox.draw(seed, stream, 0, src, j)[0] * (n - j)) >> 32
            pool[j], pool[j + r] = pool[j + r], pool[j]
        reps.append(sorted(pool[: p["n1"]]))
        if src != f:
            forms[f] = forms[src]
    tried = [set() for _ in range(firms)]
    cognised = [False] * firms
    shifts = {"random": 0, "semi_intelligent": 0}

    def cognise(f):
        totals = {}
        for d, v in fit.items():
            key = tuple(d[i] for i in reps[f])
            totals[key] = totals.get(key, 0) + v
        best = max(totals, key=lambda key: (totals[key], -sum(b << j for j, b in enumerate(key))))
        new = list(forms[f])
        for i, b in zip(reps[f], best):
            new[i] = b
        forms[f] = tuple(new)

    for tick in range(1, ticks + 1):
        start_forms, start_reps = list(forms), [list(r) for r in reps]
        start_fit = [fit[x] for x in start_forms]
        fmax = max(start_fit)
        count = math.ceil(Fraction(firms * p["leading_ppm"], ONE))
        cut = sorted(start_fit, reverse=True)[count - 1]
        leaders = [g for g in range(firms) if start_fit[g] >= cut]
        for f in range(firms):
            if not cognised[f]:
                cognised[f] = True
                cognise(f)
                continue
            new = None
            if mode_of[f] == "random":
                if (philox.draw(seed, stream, tick, f, 64)[0] * ONE) >> 32 < p["shift_ppm"]:
                    inside = [d for d in range(n) if d in reps[f]]
                    outside = [d for d in range(n) if d not in reps[f]]
                    drop = inside[(philox.draw(seed, stream, tick, f, 65)[0] * len(inside)) >> 32]
                    add = outside[(philox.draw(seed, stream, tick, f, 66)[0] * len(outside)) >> 32]
                    new = sorted([d for d in reps[f] if d != drop] + [add])
            elif mode_of[f] == "semi_intelligent":
                if start_fit[f] < fmax * (1 - Fraction(p["threshold_ppm"], ONE)):
                    lead = leaders[(philox.draw(seed, stream, tick, f, 67)[0] * len(leaders)) >> 32]
                    if start_reps[lead] != reps[f]:
                        new = list(start_reps[lead])
            if new is not None:
                shifts[mode_of[f]] += 1
                reps[f], tried[f] = new, set()
                cognise(f)
                continue
            if p["experiential"]:
                allowed = [d for d in range(n) if not (p["constrained"] and d in reps[f])]
                untried = [d for d in allowed if d not in tried[f]]
                if untried:
                    d = untried[(philox.draw(seed, stream, tick, f, 0)[0] * len(untried)) >> 32]
                    cand = list(forms[f])
                    cand[d] ^= 1
                    if fit[tuple(cand)] > fit[forms[f]]:
                        forms[f] = tuple(cand)
                        tried[f] = set()
                    else:
                        tried[f].add(d)
    return [sum(v << i for i, v in enumerate(f)) for f in forms], [sum(1 << d for d in r) for r in reps], shifts


def stepped(cfg, ticks, order=None):
    e = fe.Engine(cfg)
    for t in range(ticks):
        e.step(None if order is None else order(t))
    return e


class AgainstTheReference(unittest.TestCase):
    CASES = (dict(seed=1), dict(seed=2, experiential=1), dict(seed=3, experiential=1, constrained=0), dict(seed=4, shift=600_000, experiential=1),
             dict(seed=5, shift=1_000_000), dict(seed=6, threshold=50_000, leading=500_000), dict(seed=7, n=8, k=2, n1=5, firms=12, threshold=100_000, experiential=1),
             dict(seed=8, mode="random", shift=300_000, firms=10, clones=0), dict(seed=9, mode="semi_intelligent", firms=10, clones=0, threshold=10_000, experiential=1),
             dict(seed=10, mode="fixed", firms=7, clones=0, experiential=1), dict(seed=11, n=9, k=6, n1=2, firms=15, threshold=400_000, leading=200_000))

    def test_trajectories_equal_the_independent_implementation(self):
        for case in self.CASES:
            cfg = shift_config(**case)
            e = stepped(cfg, 40)
            forms, reps, shifts = reference_shift_run(cfg, 40)
            self.assertEqual(e.forms, forms, case)
            self.assertEqual(e.rules[0].rep, reps, case)
            self.assertEqual(e.rules[0].shifts, shifts, case)

    def test_the_cases_actually_exercise_both_kinds_of_shift(self):
        totals = {"random": 0, "semi_intelligent": 0}
        for case in self.CASES:
            for key, v in stepped(shift_config(**case), 40).rules[0].shifts.items():
                totals[key] += v
        self.assertGreater(totals["random"], 50)
        self.assertGreater(totals["semi_intelligent"], 50)


class ExactBoundaries(unittest.TestCase):
    """Fitness is set through the rule's own value table so that the comparisons land exactly on the boundary."""

    def make(self, firms, fits, reps, threshold=250_000, leading=333_333, mode="semi_intelligent"):
        cfg = shift_config(n=4, k=0, firms=firms, n1=1, mode=mode, threshold=threshold, leading=leading, clones=0)
        e = fe.Engine(cfg)
        rule = e.rules[0]
        rule.values = [0] * 16
        for f, v in enumerate(fits):
            e.forms[f] = f                                   # firm f holds form f: a distinct table slot each
            rule.values[f] = v
        rule.rep = [1 << d for d in reps]
        rule.done_cognition = [True] * firms
        e.before = list(e.forms)
        return e, rule

    def test_the_25_percent_threshold_is_strict_and_exact(self):
        for fit, shifts in ((750_000, 0), (749_999, 1), (750_001, 0), (1_000_000, 0)):
            e, rule = self.make(4, [1_000_000, 900_000, fit, 800_000], [0, 1, 2, 3], leading=250_000)     # leader = firm 0 only, representation bit 0
            e.rules[0].rep[2] = 1 << 3
            e.step()
            self.assertEqual(rule.shifts["semi_intelligent"], shifts, fit)
            self.assertEqual(rule.rep[2], (1 << 0) if shifts else (1 << 3), fit)

    def test_the_threshold_scales_exactly_with_the_maximum(self):
        # Fmax = 999_999: the boundary is 0.75 * 999_999 = 749_999.25, so 749_999 is below it and 750_000 is not.
        for fit, shifts in ((749_999, 1), (750_000, 0)):
            e, rule = self.make(4, [999_999, 900_000, fit, 800_000], [0, 1, 2, 3], leading=250_000)
            e.step()
            self.assertEqual(rule.shifts["semi_intelligent"], shifts, fit)

    def test_a_threshold_of_a_million_never_triggers_and_zero_triggers_below_the_maximum(self):
        e, rule = self.make(4, [1_000_000, 900_000, 1, 800_000], [0, 1, 2, 3], threshold=ONE, leading=250_000)
        e.step()
        self.assertEqual(rule.shifts["semi_intelligent"], 0)
        e, rule = self.make(4, [1_000_000, 999_999, 1_000_000, 800_000], [0, 1, 2, 3], threshold=0, leading=250_000)
        e.step()
        self.assertEqual(rule.shifts["semi_intelligent"], 2)              # firms 1 and 3 are below the maximum; firm 2 equals it

    def test_the_top_third_count_is_the_exact_ceiling(self):
        for firms, ppm, expected in ((90, 333_333, 30), (90, 333_334, 31), (90, 333_332, 30), (10, 300_000, 3), (10, 300_001, 4), (10, 1, 1), (10, ONE, 10), (9, 333_333, 3), (7, 333_333, 3)):
            e, rule = self.make(4, [4, 3, 2, 1], [0, 1, 2, 3], leading=ppm)
            e.alive = [True] * firms
            rule.values = [1000 - i for i in range(firms)]               # every firm has its own value: the count is the number of leaders
            e.before = list(range(firms))
            snap = rule.snapshot(e)
            self.assertEqual(snap["leaders"], list(range(expected)), (firms, ppm))

    def test_leaders_are_by_value_so_ties_at_the_cut_all_count_and_index_does_not_break_them(self):
        e, rule = self.make(6, [10, 8, 8, 8, 5, 1], [0, 1, 2, 3, 0, 1], leading=333_333)     # c = 2: cut value 8
        snap = rule.snapshot(e)
        self.assertEqual(snap["leaders"], [0, 1, 2, 3])
        e, rule = self.make(6, [5, 5, 5, 5, 5, 5], [0, 1, 2, 3, 0, 1])
        self.assertEqual(rule.snapshot(e)["leaders"], [0, 1, 2, 3, 4, 5])

    def test_dead_firms_are_neither_the_maximum_nor_leaders_nor_counted(self):
        e, rule = self.make(6, [10, 8, 8, 8, 5, 1], [0, 1, 2, 3, 0, 1], leading=333_333)
        e.alive[0] = False                                   # between a death and a birth inside one tick (selection rules)
        snap = rule.snapshot(e)
        self.assertEqual((snap["max"], snap["leaders"]), (8, [1, 2, 3]))          # 5 living firms: ceil(5/3) = 2 leaders at the cut value 8
        self.assertNotIn(0, snap["fit"])

    def test_the_adopted_representation_is_a_leaders_and_an_unchanged_one_is_not_a_shift(self):
        e, rule = self.make(4, [1_000_000, 100, 100, 100], [2, 0, 0, 1], leading=250_000)      # one leader (firm 0), representation {2}
        e.step()
        self.assertEqual(rule.rep, [1 << 2, 1 << 2, 1 << 2, 1 << 2])
        self.assertEqual(rule.shifts["semi_intelligent"], 3)
        e, rule = self.make(4, [1_000_000, 100, 100, 100], [2, 2, 2, 2], leading=250_000)     # already identical
        before = list(e.forms)
        e.step()
        self.assertEqual((rule.shifts["semi_intelligent"], e.forms), (0, before))

    def test_random_shift_probability_boundary(self):
        # the coin is `below(word, 1e6) < shift_ppm`: find a firm and tick whose value is v, then set shift_ppm to v and v + 1
        cfg = shift_config(mode="random", clones=0, firms=6, seed=3, shift=0)
        value = philox.below(philox.draw(3, 5, 2, 0, rs.COIN)[0], ONE)
        for shift, expected in ((value, 0), (value + 1, 1)):
            cfg["rules"][0]["params"]["shift_ppm"] = shift
            e = fe.Engine(cfg)
            e.step()
            e.step()
            # firm 0 shifted at tick 2 iff expected; other firms may also have shifted, so test firm 0 through its representation
            moved = e.rules[0].rep[0] != fe.Engine(cfg).rules[0].rep[0]
            self.assertEqual(moved, bool(expected), (shift, value))


class Properties(unittest.TestCase):
    def test_the_representation_always_has_n1_decisions(self):
        for case in AgainstTheReference.CASES:
            cfg = shift_config(**case)
            e = fe.Engine(cfg)
            for _ in range(30):
                e.step()
                self.assertTrue(all(bin(r).count("1") == case.get("n1", 3) for r in e.rules[0].rep), case)

    def test_fixed_never_shifts_and_probability_zero_never_shifts_and_threshold_million_never_shifts(self):
        for cfg in (shift_config(mode="fixed", clones=0, shift=ONE, threshold=0), shift_config(mode="random", clones=0, shift=0),
                    shift_config(mode="semi_intelligent", clones=0, threshold=ONE)):
            e = fe.Engine(cfg)
            start = list(e.rules[0].rep)
            for _ in range(30):
                e.step()
            self.assertEqual(e.rules[0].rep, start)
            self.assertEqual(e.rules[0].shifts, {"random": 0, "semi_intelligent": 0})

    def test_a_random_shift_replaces_exactly_one_decision_by_an_outside_one(self):
        e = fe.Engine(shift_config(mode="random", clones=0, shift=ONE, firms=8, seed=4))
        e.step()
        for _ in range(25):
            before = list(e.rules[0].rep)
            e.step()
            for old, new in zip(before, e.rules[0].rep):
                gone, came = old & ~new, new & ~old
                self.assertEqual((bin(gone).count("1"), bin(came).count("1")), (1, 1))
        self.assertEqual(e.rules[0].shifts["random"], 25 * 8)

    def test_a_shift_re_optimises_the_new_representation_and_keeps_the_other_decisions(self):
        e = fe.Engine(shift_config(mode="random", clones=0, shift=ONE, firms=6, seed=5, n=8, k=3, n1=3))
        ref = Reference(8, 3, "successive", 5)
        e.step()
        for _ in range(6):
            forms, reps = list(e.forms), list(e.rules[0].rep)
            e.step()
            for f in range(6):
                rep = e.rules[0].rep[f]
                self.assertEqual((forms[f] ^ e.forms[f]) & ~rep, 0)              # outside the new representation nothing changed
                positions = [d for d in range(8) if rep >> d & 1]
                totals = {}
                for bits in range(256):
                    key = tuple(bits >> d & 1 for d in positions)
                    totals[key] = totals.get(key, 0) + ref.fitness(tuple(bits >> i & 1 for i in range(8)))
                chosen = tuple(e.forms[f] >> d & 1 for d in positions)
                self.assertEqual(totals[chosen], max(totals.values()))

    def test_pure_cognitive_forms_change_only_when_the_firm_shifts(self):
        e = fe.Engine(shift_config(seed=6))
        e.step()
        for _ in range(30):
            before, reps, counts = list(e.forms), list(e.rules[0].rep), dict(e.rules[0].shifts)
            e.step()
            for f in range(18):
                if e.rules[0].rep[f] == reps[f]:
                    self.assertEqual(e.forms[f], before[f], f)

    def test_the_fixed_group_is_flat_after_period_one_in_the_pure_cognitive_condition(self):
        e = fe.Engine(shift_config(seed=2))
        e.step()
        held = e.forms[:6]
        for _ in range(30):
            e.step()
            self.assertEqual(e.forms[:6], held)

    def test_firm_order_does_not_matter(self):
        for case in (dict(seed=1, experiential=1), dict(seed=2, shift=500_000, experiential=1), dict(seed=3, threshold=100_000)):
            cfg = shift_config(**case)
            rng = random.Random(7)

            def shuffled(_t):
                order = list(range(18))
                rng.shuffle(order)
                return order
            a, b = stepped(cfg, 30), stepped(cfg, 30, order=shuffled)
            self.assertEqual((a.forms, a.rules[0].rep, a.state_hash()), (b.forms, b.rules[0].rep, b.state_hash()), case)
            self.assertEqual(a.state_hash(), stepped(cfg, 30, order=lambda t: list(range(17, -1, -1))).state_hash())

    def test_determinism_and_the_state_hash_sees_representations_and_counters(self):
        cfg = shift_config(seed=3, experiential=1)
        self.assertEqual(stepped(cfg, 20).state_hash(), stepped(cfg, 20).state_hash())
        e = stepped(cfg, 20)
        h = e.state_hash()
        e.rules[0].rep[0] ^= 0b11
        self.assertNotEqual(e.state_hash(), h)
        e = stepped(cfg, 20)
        e.rules[0].shifts["random"] += 1
        self.assertNotEqual(e.state_hash(), h)
        e = stepped(cfg, 20)
        e.rules[0].modes[0] = "random"
        self.assertNotEqual(e.state_hash(), h)

    def test_constrained_experiential_search_never_touches_the_current_representation_except_at_a_shift(self):
        e = fe.Engine(shift_config(seed=4, experiential=1, shift=50_000))
        e.step()
        for _ in range(40):
            forms, reps = list(e.forms), list(e.rules[0].rep)
            e.step()
            for f in range(18):
                if e.rules[0].rep[f] == reps[f]:
                    self.assertEqual((forms[f] ^ e.forms[f]) & reps[f], 0)
                    self.assertLessEqual(bin(forms[f] ^ e.forms[f]).count("1"), 1)

    def test_a_shift_clears_trial_memory_and_a_shifting_firm_makes_no_trial_that_tick(self):
        e = fe.Engine(shift_config(mode="random", clones=0, shift=ONE, firms=6, seed=9, experiential=1))
        e.step()
        for _ in range(10):
            e.step()
            self.assertEqual(e.rules[0].tried, [0] * 6)

    def test_draw_indices_of_the_shift_decision_do_not_collide_with_other_draws_of_the_rule(self):
        used = {rs.COIN, rs.DROP, rs.ADD, rs.LEADER}
        self.assertEqual(len(used), 4)
        self.assertTrue(used.isdisjoint(range(0, 17)))                   # starting representation (<= 15) and trials (0) at other ticks

    def test_the_coin_is_independent_of_performance(self):
        # random mode reads no fitness: changing the landscape values leaves the shift decisions (not the forms) the same
        cfg = shift_config(mode="random", clones=0, shift=300_000, firms=12, seed=4)
        a, b = fe.Engine(cfg), fe.Engine(cfg)
        b.rules[0].values = [v // 2 + 1 for v in b.rules[0].values]
        for _ in range(30):
            ra, rb = list(a.rules[0].rep), list(b.rules[0].rep)
            a.step()
            b.step()
            self.assertEqual([x != y for x, y in zip(ra, a.rules[0].rep)], [x != y for x, y in zip(rb, b.rules[0].rep)])

    def test_the_start_of_pass_snapshot_is_recomputed_each_pass(self):
        e = fe.Engine(shift_config(seed=5))
        e.step()
        first = e.rules[0]._snapshot_of
        e.step()
        self.assertIsNot(e.rules[0]._snapshot_of, first)

    def test_copy_firm_copies_representation_mode_and_memory(self):
        e = stepped(shift_config(seed=3, experiential=1), 5)
        rule = e.rules[0]
        rule.copy_firm(e, 13, 0)
        self.assertEqual((rule.rep[0], rule.modes[0], rule.tried[0], rule.done_cognition[0]), (rule.rep[13], rule.modes[13], rule.tried[13], rule.done_cognition[13]))


class DesignAndOutput(unittest.TestCase):
    def test_mixed_groups_and_clones(self):
        e = fe.Engine(shift_config(seed=3, firms=9))
        rule = e.rules[0]
        self.assertEqual(rule.modes, ["fixed"] * 3 + ["random"] * 3 + ["semi_intelligent"] * 3)
        self.assertEqual(e.forms[:3], e.forms[3:6])
        self.assertEqual(e.forms[:3], e.forms[6:])
        self.assertEqual(rule.rep[:3], rule.rep[3:6])
        self.assertEqual(rule.rep[:3], rule.rep[6:])
        self.assertGreater(len(set(rule.rep[:3])), 1)
        e = fe.Engine(shift_config(seed=3, firms=9, clones=0))
        self.assertNotEqual(e.forms[:3], e.forms[3:6])

    def test_period_one_is_the_same_cognitive_choice_as_the_existing_rule(self):
        cfg = shift_config(seed=6, mode="fixed", clones=0, firms=10)
        old = fe.Engine({**cfg, "rules": [{"id": "search.cognitive_experiential", "version": 1, "stream": 5,
                                           "params": {"n1": 3, "joint_firms": 10, "clones": 0, "constrained": 1, "choice": "argmax", "extra_first_trials": 0}}]})
        new = fe.Engine(cfg)
        self.assertEqual(old.rules[0].rep, new.rules[0].rep)
        old.step()
        new.step()
        self.assertEqual(old.forms, new.forms)

    def test_series_columns_add_up(self):
        e = fe.Engine(shift_config(seed=3))
        e.step()
        row = e.row()
        self.assertEqual(row["fixed_fitness_total"] + row["random_fitness_total"] + row["semi_intelligent_fitness_total"], row["fitness_total"])
        self.assertEqual((row["fixed_firms"], row["random_firms"], row["semi_intelligent_firms"]), (6, 6, 6))
        with tempfile.TemporaryDirectory() as d:
            fe.run(shift_config(seed=3), 4, 2, d)
            header = (Path(d) / "series.csv").read_text().splitlines()[0].split(",")
        self.assertIn("shifts_random", header)
        self.assertIn("distinct_representations", header)

    def test_bad_configurations_are_refused(self):
        bad = (lambda p: p.update(mode="sometimes"), lambda p: p.update(n1=0), lambda p: p.update(n1=10), lambda p: p.update(shift_ppm=-1), lambda p: p.update(shift_ppm=ONE + 1),
               lambda p: p.update(threshold_ppm=ONE + 1), lambda p: p.update(leading_ppm=0), lambda p: p.update(leading_ppm=ONE + 1), lambda p: p.update(experiential=2),
               lambda p: p.update(constrained=2), lambda p: p.update(clones=2), lambda p: p.update(mode="fixed", clones=1), lambda p: p.update(shift_ppm=True), lambda p: p.pop("clones"))
        for mutate in bad:
            cfg = shift_config()
            mutate(cfg["rules"][0]["params"])
            with self.assertRaises(ValueError):
                fe.Engine(cfg)
        cfg = shift_config(firms=10)                      # mixed needs a multiple of 3
        with self.assertRaises(ValueError):
            fe.Engine(cfg)
        cfg = shift_config()
        cfg["world"]["shared"] = 5
        with self.assertRaises(ValueError):
            fe.Engine(cfg)

    def test_the_existing_cognitive_rule_is_unchanged(self):
        self.assertIs(fe.REGISTRY["search.cognitive_experiential"].__mro__[1], object)
        self.assertEqual(fe.REGISTRY["cognition.representation_shift"].__mro__[1].id, "search.cognitive_experiential")


class DirectionOfThePapersResults(unittest.TestCase):
    """Fig 9 (pure cognitive) and Fig 10 (joint): N = 10, K = 3, N1 = 3, 3 x 30 firms, cloned starts, 50 periods. Mean fitness / (N * 65536)
    per group over paired seeds. Exploratory evidence in docs/engines/firm-representation-shift.md; here only the direction, with a loose margin."""

    @staticmethod
    def groups(experiential, seeds, shift=100_000):
        out = {"fixed": [], "random": [], "semi_intelligent": []}
        for seed in seeds:
            e = stepped(shift_config(seed=seed, firms=90, experiential=experiential, shift=shift), 50)
            row = e.row()
            for mode in out:
                out[mode].append(row[f"{mode}_fitness_total"] / (30 * 10 * 65536))
        return {m: statistics.mean(v) for m, v in out.items()}

    def test_fig_9_semi_intelligent_above_random_above_fixed_without_experiential_search(self):
        g = self.groups(0, range(1, 13))
        self.assertGreater(g["semi_intelligent"], g["random"] + 0.01)
        self.assertGreater(g["random"], g["fixed"] + 0.005)

    def test_fig_10_fixed_above_the_random_arm_when_random_shifts_are_frequent(self):
        # Direction only, and only for a shift probability of 1 (every period). At 10 percent the gap is about -0.01 and at 1 percent nil (docs).
        # The paper's other Fig 10 claim, semi-intelligent shifting far below fixed, is NOT reproduced (docs/engines/firm-representation-shift.md).
        g = self.groups(1, range(1, 13), shift=ONE)
        self.assertGreater(g["fixed"], g["random"] + 0.03)


if __name__ == "__main__":
    unittest.main()
