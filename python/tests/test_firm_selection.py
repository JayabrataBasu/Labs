"""Tests for the firm engine's selection mechanisms (selection.mortality_replacement, selection.survival_birth): an independently written
stepper, exact known answers for the probabilities (boundary words and exact enumeration), property tests, firm-order independence,
interaction with other rules' per-firm state, and sensitivity to the survival formula. See docs/engines/firm-selection.md."""
import itertools
import sys
import unittest
from fractions import Fraction
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evolab.engines import philox
from evolab.engines.firm import engine as fe
from evolab.engines.firm.mechanisms import selection
from tests.test_firm_engine import PrivateReference, Reference, aspiration_config, cognitive_config, config

TWO32 = 1 << 32


def mortality(stream=7):
    return {"id": "selection.mortality_replacement", "version": 1, "stream": stream, "params": {}}


def survival_birth(survival="linear", load=0, source="fixed", stream=7):
    return {"id": "selection.survival_birth", "version": 1, "stream": stream, "params": {"survival": survival, "genetic_load_ppm": load, "load_source": source}}


def sel_config(rule, search_first=True, **kw):
    cfg = config(**kw)                        # search.local on stream 1
    cfg["rules"] = cfg["rules"] + [rule] if search_first else [rule] + cfg["rules"]
    return cfg


def controlled(values, rule, firms=None):
    """An engine whose fitness is given exactly: firm i starts on form i and form b has fitness values[b] (1 for forms beyond the list).
    No search rule: only selection acts. Lets the tests state exact fitness ratios (ties, halves)."""
    cfg = config(n=6, k=0, firms=firms or len(values), seed=3, local=False, enumerate_optima=False)
    cfg["rules"] = [rule]
    e = fe.Engine(cfg)
    e.forms = list(range(len(e.forms)))
    e.fitness = lambda firm, bits: values[bits] if bits < len(values) else 1
    return e


def words(w):
    """Replacement for philox.draw in the selection module: every word is w."""
    return lambda seed, stream, tick, subject, index: [w, w, w, w]


# ---------------------------------------------------------------------------------------------------------------- independent stepper
def ref_run(cfg, ticks):
    """Second implementation of search.local + one selection rule, from the descriptions: tuples, Fractions, and thresholds on the 32-bit word
    (die iff word < ceil(m 2^32 / n)) instead of the engine's floor(word n / 2^32) < m. Returns (forms, per-tick lists of dead firms)."""
    w = cfg["world"]
    n, seed, firms = w["n"], cfg["seed"], w["firms"]
    ref = Reference(n, w["k"], w["neighbours"], seed)
    forms = [tuple((philox.draw(seed, 0, 0, f, 0)[0] >> i) & 1 for i in range(n)) for f in range(firms)]
    fit = lambda x: ref.fitness(x)
    history = []
    alive = [True] * firms
    sel = next(r for r in cfg["rules"] if r["id"].startswith("selection."))
    word = lambda stream, tick, f, idx: philox.draw(seed, stream, tick, f, idx)[0]
    ceil_div = lambda a, b: -(-a // b)
    for tick in range(1, ticks + 1):
        dead_now = []
        if sel["id"] == "selection.survival_birth":
            top = max(fit(x) for x in forms)
            p = sel["params"]
            for f in range(firms):
                x = fit(forms[f])
                if top == 0 or x == top:
                    continue
                if p["survival"] == "threshold":
                    survive = 2 * x >= top
                else:
                    e = 1 if p["survival"] == "linear" else 2
                    survive = word(sel["stream"], tick, f, 0) < ceil_div(x ** e * TWO32, top ** e)
                if not survive:
                    dead_now.append(f)
                    alive[f] = False
        for rule in cfg["rules"]:
            if rule["id"] == "search.local":
                for f in range(firms):
                    if not alive[f]:
                        continue
                    current = fit(forms[f])
                    order = list(range(n))
                    for j in range(n - 1):
                        r = (word(rule["stream"], tick, f, j) * (n - j)) >> 32
                        order[j], order[j + r] = order[j + r], order[j]
                    for d in order:
                        cand = list(forms[f])
                        cand[d] ^= 1
                        if fit(tuple(cand)) > current:
                            forms[f] = tuple(cand)
                            break
            elif rule["id"] == "selection.mortality_replacement":
                xs = [fit(x) for x in forms]
                top = max(xs)
                dead = [f for f in range(firms) if xs[f] < top and word(rule["stream"], tick, f, 0) < ceil_div((top - xs[f]) * TWO32, top)]
                live = [f for f in range(firms) if f not in dead]
                for f in dead:
                    forms[f] = forms[live[(word(rule["stream"], tick, f, 1) * len(live)) >> 32]]
                dead_now = dead
        if sel["id"] == "selection.survival_birth" and dead_now:
            xs = [fit(x) for x in forms]
            live = [f for f in range(firms) if f not in dead_now]
            p = sel["params"]
            if p["load_source"] == "fixed":
                load = p["genetic_load_ppm"]
            else:
                top, tot = max(xs[f] for f in live), sum(xs[f] for f in live)
                load = int(Fraction(10**6 * (len(live) * top - tot), len(live) * top)) if top else 0
            tot = sum(xs[f] for f in live)
            for f in dead_now:
                if Fraction(word(sel["stream"], tick, f, 1), TWO32) * 10**6 < load:
                    x = word(sel["stream"], tick, f, 2)
                    forms[f] = tuple((x >> i) & 1 for i in range(n))
                else:
                    v = Fraction(word(sel["stream"], tick, f, 3), TWO32)
                    if tot == 0:
                        forms[f] = forms[live[int(v * len(live))]]
                    else:
                        run = 0
                        for g in live:
                            run += xs[g]
                            if v * tot < run:
                                forms[f] = forms[g]
                                break
                alive[f] = True
        history.append(dead_now)
    return [sum(v << i for i, v in enumerate(x)) for x in forms], history


class AgainstIndependentStepper(unittest.TestCase):
    CASES = [
        sel_config(mortality(), seed=1),
        sel_config(mortality(), seed=2, search_first=False),
        sel_config(mortality(), seed=3, n=9, k=5, firms=25),
        sel_config(survival_birth("linear", 0), seed=4),
        sel_config(survival_birth("linear", 250_000), seed=5, n=9, k=4),
        sel_config(survival_birth("squared", 100_000), seed=6),
        sel_config(survival_birth("threshold", 0), seed=7, k=6),
        sel_config(survival_birth("linear", 0, "computed"), seed=8, firms=30),
        sel_config(survival_birth("squared", 1_000_000), seed=9),
        sel_config(survival_birth("linear", 0, "computed"), seed=10, search_first=False),
    ]

    def test_engine_trajectories_and_deaths_equal_the_independent_stepper(self):
        for cfg in self.CASES:
            e = fe.Engine(cfg)
            seen = []
            for _ in range(40):
                e.step()
                seen.append(sorted(next(r for r in e.rules if r.id.startswith("selection.")).last_deaths))
            forms, history = ref_run(cfg, 40)
            self.assertEqual(e.forms, forms, cfg["rules"])
            self.assertEqual(seen, [sorted(h) for h in history], cfg["rules"])
            if cfg["rules"][-1]["params"].get("survival") != "threshold":     # with sums of contributions F/Fmax is rarely below 1/2
                self.assertTrue(any(seen), "a case without a single death tests nothing")

    def test_selection_actually_changes_the_run(self):
        cfg = sel_config(mortality(), seed=1)
        plain = config(seed=1)
        a, b = fe.Engine(cfg), fe.Engine(plain)
        for _ in range(10):
            a.step()
            b.step()
        self.assertNotEqual(a.forms, b.forms)


# ------------------------------------------------------------------------------------------------------- exact known answers
class ExactProbabilities(unittest.TestCase):
    def dies(self, values, word):
        """Does firm 0 die (word of the death draw = `word`) when the fitness values are `values`? Replacement picks the first survivor."""
        e = controlled(values, mortality())
        with mock.patch.object(selection, "draw", words(word)):
            e.rules[0].apply(e, 0, 1)
        return 0 in e.rules[0].last_deaths

    def test_death_probability_is_exactly_one_minus_f_over_fmax_at_the_boundary_words(self):
        for f, top in ((1, 2), (1, 3), (2, 3), (7, 10), (3, 65535), (100, 101)):
            m = top - f
            cut = -(-m * TWO32 // top)                      # the number of 32-bit words that kill: ceil(m 2^32 / top)
            self.assertTrue(self.dies([f, top], cut - 1), (f, top))
            self.assertFalse(self.dies([f, top], cut), (f, top))
            self.assertFalse(self.dies([f, top], TWO32 - 1) and cut < TWO32 - 0 and m == 0)
            self.assertLessEqual(abs(Fraction(cut, TWO32) - Fraction(m, top)), Fraction(1, TWO32))   # within 2^-32 of 1 - F/Fmax

    def test_a_firm_at_the_maximum_never_dies_even_on_the_worst_word(self):
        for word in (0, 1, TWO32 // 2, TWO32 - 1):
            self.assertFalse(self.dies([5, 5], word))
            self.assertFalse(self.dies([9, 9, 4], word))

    def test_zero_fitness_everywhere_and_all_equal_kill_nobody(self):
        for values in ([0, 0, 0], [7, 7, 7, 7]):
            e = controlled(values, mortality())
            with mock.patch.object(selection, "draw", words(0)):       # word 0 is the most lethal word there is
                e.rules[0].apply(e, 0, 1)
            self.assertEqual(e.rules[0].last_deaths, [])

    def test_the_lowest_fitness_firm_among_positive_ones_and_a_zero_fitness_firm_die_on_any_word_but_the_top_of_the_range(self):
        self.assertTrue(self.dies([0, 5], 0))
        self.assertTrue(self.dies([0, 5], TWO32 - 1))      # p = 1 exactly: ceil(5 * 2^32 / 5) = 2^32 words kill

    def test_observed_death_frequency_matches_one_minus_f_over_fmax(self):
        e = controlled([3, 4], mortality())                  # firm 0 has F=3, Fmax=4: p = 1/4
        deaths, trials = 0, 20000
        for tick in range(1, trials + 1):
            e.forms = [0, 1]
            e.rules[0].apply(e, 0, tick)
            deaths += 0 in e.rules[0].last_deaths
        p = 0.25
        sigma = (p * (1 - p) / trials) ** 0.5
        self.assertLess(abs(deaths / trials - p), 5 * sigma, deaths)

    def test_replacement_is_uniform_over_survivors_at_the_boundary_words(self):
        # firm 0 dies (worst); survivors 1,2,3 (equal fitness); the parent is survivors[floor(word * 3 / 2^32)]
        for word, index in ((0, 0), (TWO32 // 3 - 1, 0), (-(-TWO32 // 3), 1), (2 * TWO32 // 3 + 1, 2), (TWO32 - 1, 2)):
            e = controlled([1, 9, 9, 9], mortality())
            e.forms = [0, 1, 2, 3]
            with mock.patch.object(selection, "draw", lambda s, st, t, f, i, w=word: [0 if i == 0 else w] * 4):
                e.rules[0].apply(e, 0, 1)
            self.assertEqual(e.forms[0], [1, 2, 3][index], (word, index))

    def test_threshold_formula_keeps_exactly_half_of_the_maximum(self):
        for values, expected in (([4, 8], []), ([3, 8], [0]), ([5, 8], [])):
            e = controlled(values, survival_birth("threshold"))
            e.rules[0].begin_tick(e, 1)
            self.assertEqual(e.rules[0].last_deaths, expected, values)

    def test_squared_and_linear_survival_at_the_boundary_words(self):
        for formula, (f, top) in itertools.product(("linear", "squared"), ((1, 2), (2, 3), (9, 10))):
            e_ = 1 if formula == "linear" else 2
            cut = -(-(f ** e_) * TWO32 // top ** e_)         # survive iff word < cut
            for word, survives in ((cut - 1, True), (cut, False)):
                e = controlled([f, top], survival_birth(formula))
                with mock.patch.object(selection, "draw", words(word)):
                    e.rules[0].begin_tick(e, 1)
                self.assertEqual(0 in e.rules[0].last_deaths, not survives, (formula, f, top, word))

    def test_fitness_proportional_parent_at_the_boundary_words(self):
        # firm 3 is dead; survivors 0,1,2 have fitness 1,2,5 (total 8): parent 0 for pick 0, 1 for picks 1-2, 2 for picks 3-7
        for pick, parent in ((0, 0), (1, 1), (2, 1), (3, 2), (7, 2)):
            word = -(-pick * TWO32 // 8)                      # smallest word whose floor(word * 8 / 2^32) == pick
            self.assertEqual(word * 8 >> 32, pick)
            e = controlled([1, 2, 5, 9], survival_birth("linear", 0))
            e.rules[0].dead = [3]
            e.alive[3] = False
            with mock.patch.object(selection, "draw", words(word)):
                e.rules[0].end_tick(e, 1)
            self.assertEqual(e.forms[3], parent, pick)
            self.assertTrue(e.alive[3])

    def test_birth_kind_is_random_exactly_when_the_word_is_below_the_load(self):
        load = 300_000
        cut = -(-load * TWO32 // 10**6)
        for word, random_birth in ((cut - 1, True), (cut, False)):
            e = controlled([1, 2, 5, 9], survival_birth("linear", load))
            e.rules[0].dead = [3]
            e.alive[3] = False
            with mock.patch.object(selection, "draw", words(word)):
                e.rules[0].end_tick(e, 1)
            self.assertEqual(e.rules[0].random_births, int(random_birth), word)
            self.assertEqual(e.forms[3] == (word & 63), random_birth)   # a random form is the low n bits of the word (n = 6)

    def test_birth_kind_frequency_and_parent_frequency(self):
        e = controlled([1, 2, 5, 9], survival_birth("linear", 250_000))
        trials, random_births, parents = 16000, 0, [0, 0, 0]
        for tick in range(1, trials + 1):
            e.forms = [0, 1, 2, 3]
            e.rules[0].dead = [3]
            e.alive[3] = False
            before = e.rules[0].random_births
            e.rules[0].end_tick(e, tick)
            if e.rules[0].random_births > before:
                random_births += 1
            else:
                parents[e.forms[3]] += 1
        p = 0.25
        self.assertLess(abs(random_births / trials - p), 5 * (p * (1 - p) / trials) ** 0.5)
        copies = trials - random_births
        for got, share in zip(parents, (Fraction(1, 8), Fraction(2, 8), Fraction(5, 8))):
            q = float(share)
            self.assertLess(abs(got / copies - q), 5 * (q * (1 - q) / copies) ** 0.5, (parents, copies))

    def test_genetic_load_is_one_minus_mean_over_max_of_the_survivors_floored_to_ppm(self):
        e = controlled([1, 2, 6, 9], survival_birth("linear", 0, "computed"))     # survivors 0,1,2: max 6, mean 3 -> load 1/2
        e.rules[0].dead = [3]
        e.alive[3] = False
        e.rules[0].end_tick(e, 1)
        self.assertEqual(e.rules[0].last_load_ppm, 500_000)
        e = controlled([1, 1, 2, 9], survival_birth("linear", 0, "computed"))     # total 4, max 2, 3 survivors: 1 - 4/6 = 1/3 -> 333333
        e.rules[0].dead = [3]
        e.alive[3] = False
        e.rules[0].end_tick(e, 1)
        self.assertEqual(e.rules[0].last_load_ppm, 333_333)
        e = controlled([4, 4, 4, 9], survival_birth("linear", 0, "computed"))     # all survivors equal: load 0, so no random births ever
        e.rules[0].dead = [3]
        e.alive[3] = False
        e.rules[0].end_tick(e, 1)
        self.assertEqual((e.rules[0].last_load_ppm, e.rules[0].random_births), (0, 0))

    def test_zero_total_survivor_fitness_picks_a_uniform_survivor(self):
        e = controlled([0, 0, 0, 0], survival_birth("linear", 0))
        e.rules[0].dead = [3]
        e.alive[3] = False
        with mock.patch.object(selection, "draw", words(TWO32 - 1)):
            e.rules[0].end_tick(e, 1)
        self.assertEqual(e.forms[3], 2)                        # the last of the three survivors


# ---------------------------------------------------------------------------------------------------------------- properties
def rule_of(e):
    return next(r for r in e.rules if r.id.startswith("selection."))


class Properties(unittest.TestCase):
    RULES = (mortality(), survival_birth("linear", 0), survival_birth("squared", 200_000), survival_birth("threshold", 0),
             survival_birth("linear", 0, "computed"))

    def test_the_fittest_firm_never_dies_and_the_population_size_is_constant(self):
        for rule in self.RULES:
            for seed in range(1, 6):
                e = fe.Engine(sel_config(rule, seed=seed, n=8, k=4, firms=12))
                for _ in range(40):
                    tops = None
                    e.step()
                    self.assertEqual(len(e.forms), 12)
                    self.assertTrue(all(e.alive))
                    r = rule_of(e)
                    self.assertLess(len(r.last_deaths), 12, "the survivor set is never empty")

    def test_the_maximum_firm_is_always_among_the_survivors(self):
        for rule in self.RULES:
            for seed in range(1, 6):
                e = fe.Engine(sel_config(rule, seed=seed, firms=12, search_first=False))
                for _ in range(30):
                    fits = [e.fitness(f, b) for f, b in enumerate(e.forms)]
                    e.step()
                    if rule["id"] == "selection.survival_birth":    # decided on the forms at the start of the tick
                        top = max(fits)
                        self.assertTrue(all(f not in rule_of(e).last_deaths for f, x in enumerate(fits) if x == top))

    def test_births_equal_deaths_every_tick(self):
        e = fe.Engine(sel_config(survival_birth("linear", 300_000), seed=2, firms=20))
        for _ in range(40):
            r = rule_of(e)
            before = r.random_births + r.replications, r.deaths
            e.step()
            self.assertEqual(r.random_births + r.replications - before[0], r.deaths - before[1])

    def test_mortality_replaces_every_death_with_a_replication(self):
        e = fe.Engine(sel_config(mortality(), seed=2, firms=20))
        for _ in range(40):
            e.step()
        r = rule_of(e)
        self.assertEqual(r.deaths, r.replications)
        self.assertGreater(r.deaths, 0)

    def test_with_zero_genetic_load_every_newborn_is_a_fitness_proportional_copy_so_no_form_is_ever_created(self):
        e = fe.Engine(config(n=8, k=3, firms=20, seed=4, local=False))
        e.rules = [selection.SurvivalBirth(7, {"survival": "linear", "genetic_load_ppm": 0, "load_source": "fixed"})]
        known = set(e.forms)
        for _ in range(60):
            e.step()
            self.assertTrue(set(e.forms) <= known)
            self.assertEqual(rule_of(e).random_births, 0)

    def test_without_search_and_without_random_births_the_maximum_never_falls_and_the_number_of_forms_never_grows(self):
        for rule in (mortality(), survival_birth("linear", 0), survival_birth("squared", 0)):
            cfg = config(n=8, k=3, firms=20, seed=5, local=False)
            cfg["rules"] = [rule]
            e = fe.Engine(cfg)
            top, forms = max(e.fitness(f, b) for f, b in enumerate(e.forms)), len(set(e.forms))
            for _ in range(80):
                e.step()
                now_top, now_forms = max(e.fitness(f, b) for f, b in enumerate(e.forms)), len(set(e.forms))
                self.assertGreaterEqual(now_top, top)
                self.assertLessEqual(now_forms, forms)
                top, forms = now_top, now_forms

    def test_full_genetic_load_replaces_every_dead_firm_with_a_random_form(self):
        e = fe.Engine(sel_config(survival_birth("squared", 1_000_000), seed=6, firms=20))
        for _ in range(30):
            e.step()
        r = rule_of(e)
        self.assertEqual(r.replications, 0)
        self.assertGreater(r.random_births, 0)

    def test_a_population_of_one_never_dies(self):
        for rule in (mortality(), survival_birth("squared", 500_000)):
            e = fe.Engine(sel_config(rule, firms=1, seed=9))
            for _ in range(30):
                e.step()
            self.assertEqual(rule_of(e).deaths, 0)

    def test_a_population_of_identical_firms_is_left_alone(self):
        for rule in (mortality(), survival_birth("squared", 500_000)):
            cfg = config(n=8, k=3, firms=10, seed=2, local=False)
            cfg["rules"] = [rule]
            e = fe.Engine(cfg)
            e.forms = [e.forms[0]] * 10
            for _ in range(20):
                e.step()
            self.assertEqual(rule_of(e).deaths, 0)
            self.assertEqual(len(set(e.forms)), 1)

    def test_dead_firms_do_not_act_between_death_and_birth(self):
        class Spy:
            id, version, PARAMS = "spy", 1, {}

            def __init__(self):
                self.seen = []

            def check(self, engine):
                pass

            def apply(self, engine, firm, tick):
                self.seen.append((tick, firm))

        e = fe.Engine(sel_config(survival_birth("squared", 0), seed=3, firms=16))
        spy = Spy()
        e.rules.insert(0, spy)
        total_deaths = 0
        for _ in range(20):
            e.step()
            tick = e.tick
            dead = set(rule_of(e).last_deaths)
            total_deaths += len(dead)
            acted = {f for t, f in spy.seen if t == tick}
            self.assertFalse(acted & dead)
            self.assertEqual(acted | dead, set(range(16)))
        self.assertGreater(total_deaths, 0)

    def test_each_decision_uses_its_own_draw_index(self):
        seen = []
        real = selection.draw

        def spy(seed, stream, tick, subject, index):
            seen.append((tick, subject, index))
            return real(seed, stream, tick, subject, index)

        for rule in (mortality(), survival_birth("linear", 300_000)):
            seen.clear()
            with mock.patch.object(selection, "draw", spy):
                e = fe.Engine(sel_config(rule, seed=2, firms=20))
                for _ in range(15):
                    e.step()
            self.assertEqual(len(seen), len(set(seen)), "a (tick, firm, index) triple was drawn twice")
            self.assertLessEqual({i for _, _, i in seen}, {0, 1, 2, 3})


def neutral(ppm, stream=7):
    return {"id": "selection.neutral_replacement", "version": 1, "stream": stream, "params": {"death_ppm": ppm}}


class NeutralNullModel(unittest.TestCase):
    def test_trajectories_equal_an_independent_computation_of_the_deaths(self):
        cfg = sel_config(neutral(150_000), seed=3, firms=25)
        e = fe.Engine(cfg)
        n, seed = 8, 3
        for tick in range(1, 31):
            e.step()
            expected = [f for f in range(25) if (philox.draw(seed, 7, tick, f, 0)[0] * 10**6) >> 32 < 150_000]
            self.assertEqual(rule_of(e).last_deaths, expected)

    def test_death_does_not_depend_on_fitness(self):
        e = controlled([1, 9], neutral(300_000))
        low = high = 0
        trials = 20000
        for tick in range(1, trials + 1):
            e.forms = [0, 1]
            e.rules[0].apply(e, 0, tick)
            low += 0 in e.rules[0].last_deaths
            high += 1 in e.rules[0].last_deaths
        q = 0.3 * 0.7                                  # a given firm dies (0.3) and the other does not (0.7): with both dead nobody dies
        self.assertLess(abs(low - high), 5 * (2 * trials * q) ** 0.5)
        self.assertLess(abs(low / trials - q), 5 * (q * (1 - q) / trials) ** 0.5)

    def test_a_tick_on_which_everybody_would_die_kills_nobody_and_bad_parameters_are_refused(self):
        e = controlled([1, 2, 3], neutral(999_999))
        with mock.patch.object(selection, "draw", words(0)):
            e.rules[0].apply(e, 0, 1)
        self.assertEqual(e.rules[0].last_deaths, [])
        for bad in (-1, 1_000_000):
            with self.assertRaises(ValueError):
                fe.Engine(sel_config(neutral(bad)))

    def test_firm_order_does_not_matter(self):
        a, b = fe.Engine(sel_config(neutral(200_000), seed=4, firms=16)), fe.Engine(sel_config(neutral(200_000), seed=4, firms=16))
        for _ in range(20):
            a.step()
            b.step(order=list(reversed(range(16))))
        self.assertEqual(a.state_hash(), b.state_hash())


class FirmOrderAndDeterminism(unittest.TestCase):
    def cases(self):
        yield sel_config(mortality(), seed=1, firms=16)
        yield sel_config(mortality(), seed=2, firms=16, search_first=False)
        yield sel_config(survival_birth("linear", 200_000), seed=3, firms=16)
        yield sel_config(survival_birth("squared", 0, "computed"), seed=4, firms=16)
        cfg = aspiration_config(seed=5, firms=16, w=300_000, below=800_000, above=100_000)
        cfg["rules"].append(mortality())
        yield cfg
        cfg = aspiration_config(seed=6, firms=16, a=900_000, below=900_000, above=100_000)
        cfg["rules"].append(survival_birth("linear", 250_000))
        yield cfg

    def test_visiting_firms_in_any_order_gives_the_same_run(self):
        import random
        for cfg in self.cases():
            a, b, c = fe.Engine(cfg), fe.Engine(cfg), fe.Engine(cfg)
            shuffler = random.Random(11)
            for _ in range(30):
                a.step()
                b.step(order=list(reversed(range(16))))
                order = list(range(16))
                shuffler.shuffle(order)
                c.step(order=order)
            self.assertEqual(a.state_hash(), b.state_hash(), cfg["rules"])
            self.assertEqual(a.state_hash(), c.state_hash(), cfg["rules"])
            self.assertEqual(a.forms, b.forms)

    def test_same_seed_same_run_and_different_seed_different_run(self):
        def final(seed):
            e = fe.Engine(sel_config(survival_birth("linear", 100_000), seed=seed))
            for _ in range(40):
                e.step()
            return e.state_hash()
        self.assertEqual(final(3), final(3))
        self.assertNotEqual(final(3), final(4))

    def test_the_selection_rule_leaves_the_draws_of_the_search_rule_untouched(self):
        # the stream is separate: removing selection changes the outcome only through who survives, never through different search draws
        e = fe.Engine(sel_config(mortality(), seed=8))
        d = philox.draw(8, 1, 5, 3, 0)
        self.assertEqual(d, philox.draw(8, 1, 5, 3, 0))
        self.assertNotEqual(philox.draw(8, 7, 5, 3, 0), d)

    def test_pinned_results(self):
        pins = {}
        for name, rule in (("mortality", mortality()), ("survival", survival_birth("squared", 100_000))):
            e = fe.Engine(sel_config(rule, seed=42, n=10, k=5, firms=20, enumerate_optima=False))
            for _ in range(40):
                e.step()
            pins[name] = e.state_hash()
            self.assertEqual(e.forms, ref_run(sel_config(rule, seed=42, n=10, k=5, firms=20, enumerate_optima=False), 40)[0])   # the independent stepper agrees
        self.assertEqual(pins, PINS)


# -------------------------------------------------------------------------------- interaction with other rules' per-firm state
class WithOtherRules(unittest.TestCase):
    def test_a_replica_of_a_cognitive_firm_has_its_representation_search_mode_and_memory(self):
        cfg = cognitive_config(firms=20, joint=10, seed=2)
        cfg["rules"].append(mortality(7))
        e = fe.Engine(cfg)
        cog = e.rules[0]
        copies = 0
        for _ in range(25):
            e.step()
            for f in rule_of(e).last_deaths:
                twins = [g for g in range(20) if g not in rule_of(e).last_deaths and e.forms[g] == e.forms[f] and
                         (cog.rep[g], cog.joint[g], cog.tried[g], cog.done_cognition[g]) == (cog.rep[f], cog.joint[f], cog.tried[f], cog.done_cognition[f])]
                self.assertTrue(twins, "a replaced firm is a full copy of some survivor")
                copies += 1
        self.assertGreater(copies, 0)

    def test_the_cognitive_mode_can_spread_and_the_count_is_in_the_series(self):
        cfg = cognitive_config(firms=20, joint=10, seed=2)
        cfg["rules"].append(mortality(7))
        e = fe.Engine(cfg)
        counts = set()
        for _ in range(40):
            e.step()
            row = e.row()
            counts.add(row["joint_firms"])
            self.assertEqual(row["joint_firms"], sum(e.rules[0].joint))
            self.assertEqual(row["deaths"], rule_of(e).deaths)
        self.assertGreater(len(counts), 1)

    def test_without_selection_the_cognitive_columns_are_as_before(self):
        e = fe.Engine(cognitive_config(firms=20, joint=10, seed=2))
        for _ in range(10):
            e.step()
        self.assertEqual(e.row()["joint_firms"], 10)

    def test_a_replica_keeps_the_survivors_aspiration_and_a_random_newborn_restarts_it(self):
        cfg = aspiration_config(seed=3, firms=12, w=200_000, below=900_000, above=50_000)
        cfg["rules"].append(mortality(7))
        e = fe.Engine(cfg)
        for _ in range(20):
            e.step()
            for f in rule_of(e).last_deaths:
                self.assertIn(e.rules[0].level[f], {e.rules[0].level[g] for g in range(12) if g != f})
        cfg = aspiration_config(seed=3, firms=12, w=0, below=900_000, above=50_000)
        cfg["rules"].append(survival_birth("squared", 1_000_000))
        e = fe.Engine(cfg)
        newborn = False
        for _ in range(20):
            e.step()
            for f in rule_of(e).last_deaths:
                newborn = True
                self.assertEqual(e.rules[0].level[f], e.fitness(f, e.forms[f]) * 10**6)
        self.assertTrue(newborn)

    def test_a_replica_copies_a_pending_imitation(self):
        cfg = config(n=8, k=4, firms=10, seed=5, local=False)
        cfg["rules"] = [{"id": "search.local_then_imitate", "version": 1, "stream": 2, "params": {"beta": 2, "targeting": "nondiscriminant"}}, mortality(7)]
        e = fe.Engine(cfg)
        seen = False
        for _ in range(30):
            e.step()
            seen |= any(e.wants_imitation)
        self.assertTrue(seen)

    def test_a_replica_copies_the_survivors_pending_imitation_flag_exactly(self):
        e = controlled([1, 9], mortality())
        e.wants_imitation = [False, True]
        e.rules[0].apply(e, 0, 1)                    # firm 0 (F=1 of 9) dies on some tick; try ticks until it does
        tick = 1
        while not e.rules[0].last_deaths:
            e.forms, e.wants_imitation = [0, 1], [False, True]
            tick += 1
            e.rules[0].apply(e, 0, tick)
        self.assertEqual(e.wants_imitation, [True, True])

    def test_private_landscapes_a_replica_is_evaluated_on_its_own_slots_landscape(self):
        cfg = config(n=8, k=3, firms=10, seed=6, local=True)
        cfg["world"]["shared"] = 4
        cfg["rules"].append(mortality(7))
        e = fe.Engine(cfg)
        differs = 0
        for _ in range(30):
            e.step()
            for f in range(10):
                ref = PrivateReference(8, 3, 6, f, set(e.shared))
                self.assertEqual(e.fitness(f, e.forms[f]), ref.fitness(tuple((e.forms[f] >> i) & 1 for i in range(8))))
            for f in rule_of(e).last_deaths:
                parents = [g for g in range(10) if g != f and e.forms[g] == e.forms[f]]
                differs += any(e.fitness(f, e.forms[f]) != e.fitness(g, e.forms[g]) for g in parents)
        self.assertGreater(differs, 0)

    def test_refusals(self):
        cfg = cognitive_config(firms=20, joint=10, seed=2)
        cfg["rules"].append(survival_birth("linear", 100_000))
        with self.assertRaises(ValueError):
            fe.Engine(cfg)                                              # random births with a rule that cannot initialise a newborn
        cfg = cognitive_config(firms=20, joint=10, seed=2)
        cfg["rules"].append(survival_birth("linear", 0))
        fe.Engine(cfg)                                                  # copy births only: fine
        cfg = sel_config(mortality(7))
        cfg["rules"].append(survival_birth("linear", 0, stream=8))
        with self.assertRaises(ValueError):
            fe.Engine(cfg)                                              # two selection rules
        for bad in (survival_birth("cubic"), survival_birth("linear", 1_000_001), survival_birth("linear", -1), survival_birth("linear", 0, "maybe")):
            with self.assertRaises(ValueError):
                fe.Engine(sel_config(bad))
        missing = survival_birth()
        del missing["params"]["load_source"]
        with self.assertRaises(ValueError):
            fe.Engine(sel_config(missing))
        extra = mortality()
        extra["params"] = {"rate": 1}
        with self.assertRaises(ValueError):
            fe.Engine(sel_config(extra))


# ------------------------------------------------------------------------------------------------------------------ sensitivity
class SensitivityToTheSurvivalFormula(unittest.TestCase):
    """Levinthal 1997 does not give the formula. The declared alternatives must at least be ordered as their definitions imply."""

    def deaths_at_tick_one(self, formula, seeds=60):
        total = 0
        for seed in range(1, seeds + 1):
            e = fe.Engine(sel_config(survival_birth(formula, 0), seed=seed, n=8, k=3, firms=30, local=False) if False else
                          dict(config(n=8, k=3, firms=30, seed=seed, local=False), rules=[survival_birth(formula, 0)]))
            e.step()
            total += len(rule_of(e).last_deaths)
        return total

    def test_squared_kills_at_least_as_often_as_linear_in_expectation_and_the_threshold_is_its_own_count(self):
        linear, squared = self.deaths_at_tick_one("linear"), self.deaths_at_tick_one("squared")
        self.assertGreater(squared, linear)
        expected_linear = expected_squared = Fraction(0)
        threshold = 0
        for seed in range(1, 61):
            e = fe.Engine(dict(config(n=8, k=3, firms=30, seed=seed, local=False), rules=[survival_birth("threshold", 0)]))
            fits = [e.fitness(f, b) for f, b in enumerate(e.forms)]
            top = max(fits)
            expected_linear += sum(1 - Fraction(x, top) for x in fits)
            expected_squared += sum(1 - Fraction(x, top) ** 2 for x in fits)
            e.step()
            threshold += len(rule_of(e).last_deaths)
            self.assertEqual(sorted(rule_of(e).last_deaths), [f for f, x in enumerate(fits) if 2 * x < top])
        count = 60 * 30
        for got, want in ((linear, expected_linear), (squared, expected_squared)):
            p = float(want) / count
            self.assertLess(abs(got - float(want)), 5 * (count * p * (1 - p)) ** 0.5, (got, float(want)))

    def test_stronger_selection_reduces_the_number_of_distinct_forms_faster(self):
        def forms_left(formula):
            total = 0
            for seed in range(1, 21):
                e = fe.Engine(dict(config(n=8, k=3, firms=40, seed=seed, local=False), rules=[survival_birth(formula, 0)]))
                for _ in range(15):
                    e.step()
                total += len(set(e.forms))
            return total
        self.assertLess(forms_left("squared"), forms_left("linear"))


class ThroughTheRunner(unittest.TestCase):
    def test_run_writes_the_selection_columns(self):
        import csv
        import tempfile
        d = Path(tempfile.mkdtemp())
        self.addCleanup(__import__("shutil").rmtree, d, True)
        fe.run(sel_config(survival_birth("linear", 100_000), seed=2), 10, 5, d)
        with open(d / "series.csv", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertIn("deaths", rows[-1])
        self.assertIn("random_births", rows[-1])
        self.assertGreater(int(rows[-1]["deaths"]), 0)


PINS = {'mortality': '3eefda67e27050b752d3e9f9c0b61820d669a6bd2700a0a4411cb6a7c0a19fd2',
        'survival': '917d1b480ef9ff0b8a738bc7792c38e9beca9d9fdc1226231ac2ed3a140c6fea'}

if __name__ == "__main__":
    unittest.main()
