"""Tests for the timed landscape change (world.landscape_change), noisy search (search.noisy_*) and the incumbent cohort
(measure.incumbent_cohort): an independently written stepper for the change schedule, the new table values, search with noise, survival
and the cohort (by explicit agent identity, not slot index), exact counts, properties, firm-order independence, manifest record and
refusals. See docs/engines/firm-landscape-change.md."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evolab.engines import philox
from evolab.engines.firm import engine as fe
from evolab.engines.firm.mechanisms import noisy_search
from tests.test_firm_engine import PrivateReference, Reference, as_tuple

TWO32 = 1 << 32
NO_SELECTION = {"id": "selection.survival_birth", "version": 1, "stream": 7, "params": {"survival": "linear", "genetic_load_ppm": 0, "load_source": "computed"}}


def change_rule(at_tick=5, repeat_every=0, count=0, explicit=(0,), choice="each_time", stream=3):
    return {"id": "world.landscape_change", "version": 1, "stream": stream,
            "params": {"at_tick": at_tick, "repeat_every": repeat_every, "count": count, "explicit": list(explicit), "choice": choice}}


def local_rule(noise=0, reference="true"):
    return {"id": "search.noisy_local", "version": 1, "stream": 1, "params": {"noise_ppm": noise, "reference": reference}}


def jump_rule(noise=0, reference="true", prob=1_000_000):
    return {"id": "search.noisy_long_jump", "version": 1, "stream": 2, "params": {"probability_ppm": prob, "noise_ppm": noise, "reference": reference}}


def cohort_rule(at_tick=8):
    return {"id": "measure.incumbent_cohort", "version": 1, "stream": 8, "params": {"at_tick": at_tick}}


def survival(formula="linear", load=0, source="computed"):
    return {"id": "selection.survival_birth", "version": 1, "stream": 7, "params": {"survival": formula, "genetic_load_ppm": load, "load_source": source}}


def world(n=8, k=3, firms=20, seed=1, enumerate_optima=False, shared=None):
    return {"engine": "firm", "seed": seed, "world": {"firms": firms, "n": n, "k": k, "neighbours": "successive", "shared": n if shared is None else shared,
                                                    "enumerate_optima": enumerate_optima}, "rules": []}


def full(seed=1, n=8, k=3, firms=20, at=5, explicit=(0,), count=0, repeat=0, noise=0, reference="true", formula="linear", cohort_at=8, choice="each_time", load=0, source="computed"):
    cfg = world(n, k, firms, seed)
    cfg["rules"] = [change_rule(at, repeat, count, explicit, choice), survival(formula, load, source), local_rule(noise, reference), jump_rule(noise, reference), cohort_rule(cohort_at)]
    return cfg


# ------------------------------------------------------------------------------------------------------- independent reference
def word(seed, stream, tick, subject, index):
    return philox.draw(seed, stream, tick, subject, index)[0]


def ref_change_number(p, tick):
    if tick < p["at_tick"]:
        return None
    if p["repeat_every"] == 0:
        return 0 if tick == p["at_tick"] else None
    gap = tick - p["at_tick"]
    return gap // p["repeat_every"] if gap % p["repeat_every"] == 0 else None


def ref_decisions(rule, n, seed, tick, first):
    p = rule["params"]
    if p["explicit"]:
        return sorted(p["explicit"])
    key_tick = first if p["choice"] == "once" else tick
    pool = list(range(n))
    for j in range(p["count"]):
        r = (word(seed, rule["stream"], key_tick, 0, j) * (n - j)) >> 32
        pool[j], pool[j + r] = pool[j + r], pool[j]
    return sorted(pool[:p["count"]])


def ref_schedule(cfg, ticks):
    """[(tick, change number, decisions)] the change rule should produce in `ticks` ticks."""
    rule = next(r for r in cfg["rules"] if r["id"] == "world.landscape_change")
    out, first = [], None
    for t in range(1, ticks + 1):
        c = ref_change_number(rule["params"], t)
        if c is not None:
            if first is None:
                first = t
            out.append((t, c, ref_decisions(rule, cfg["world"]["n"], cfg["seed"], t, first)))
    return out


def redraw_reference(ref, decision, change, seed):
    ref.table[decision] = [word(seed, 0, 1000 + 2 * change, decision, s) >> 16 for s in range(2 ** (ref.k + 1))]


def err(w, width):
    return ((w * (2 * width + 1)) >> 32) - width


def ref_run(cfg, ticks):
    """Second implementation of [change, survival_birth, noisy_local, noisy_long_jump, cohort] for one common landscape. Firms are tuples of
    bits with an explicit agent number, so the cohort is followed by identity, not by slot. Returns forms, per-tick cohort tuples
    (alive, alive_jumped, dead, dead_jumped) and the schedule."""
    w = cfg["world"]
    n, seed, firms = w["n"], cfg["seed"], w["firms"]
    ref = Reference(n, w["k"], w["neighbours"], seed)
    rules = {r["id"]: r for r in cfg["rules"]}
    ch, sv, lc, lj, co = (rules[i] for i in ("world.landscape_change", "selection.survival_birth", "search.noisy_local", "search.noisy_long_jump", "measure.incumbent_cohort"))
    forms = [tuple((word(seed, 0, 0, f, 0) >> i) & 1 for i in range(n)) for f in range(firms)]
    agent, next_agent = list(range(firms)), firms
    cohort, jumped_ids, dead_ids, dead_jumped_ids = set(), set(), set(), set()
    fit = ref.fitness
    history, schedule, first = [], [], None
    for tick in range(1, ticks + 1):
        c = ref_change_number(ch["params"], tick)
        if c is not None:
            first = tick if first is None else first
            decs = ref_decisions(ch, n, seed, tick, first)
            for d in decs:
                redraw_reference(ref, d, c, seed)
            schedule.append((tick, c, decs))
        xs = [fit(x) for x in forms]
        top = max(xs)
        dead = []
        for f in range(firms):
            if top == 0 or xs[f] == top:
                continue
            e = 1 if sv["params"]["survival"] == "linear" else 2
            if not word(seed, sv["stream"], tick, f, 0) < -(-xs[f] ** e * TWO32 // top ** e):
                dead.append(f)
        if tick > co["params"]["at_tick"]:
            for f in dead:
                if agent[f] in cohort:
                    cohort.discard(agent[f])
                    dead_ids.add(agent[f])
                    if agent[f] in jumped_ids:
                        dead_jumped_ids.add(agent[f])
                        jumped_ids.discard(agent[f])
        alive = [f not in dead for f in range(firms)]
        jumped_now = set()
        for f in range(firms):                                   # search.noisy_local
            if not alive[f]:
                continue
            p, width = lc["params"], lc["params"]["noise_ppm"] * n * 65536 // 10**6
            here = fit(forms[f]) + (err(word(seed, lc["stream"], tick, f, 2 * n), width) if p["reference"] == "noisy" else 0)
            order = list(range(n))
            for j in range(n - 1):
                r = (word(seed, lc["stream"], tick, f, j) * (n - j)) >> 32
                order[j], order[j + r] = order[j + r], order[j]
            for pos, d in enumerate(order):
                cand = list(forms[f])
                cand[d] ^= 1
                if fit(tuple(cand)) + err(word(seed, lc["stream"], tick, f, n + pos), width) > here:
                    forms[f] = tuple(cand)
                    break
        for f in range(firms):                                   # search.noisy_long_jump
            if not alive[f]:
                continue
            p = lj["params"]
            words4 = philox.draw(seed, lj["stream"], tick, f, 0)
            if (words4[1] * 10**6) >> 32 >= p["probability_ppm"]:
                continue
            cand = tuple((words4[0] >> i) & 1 for i in range(n))
            delta = sum(a != b for a, b in zip(cand, forms[f]))
            perceived = fit(cand) + err(word(seed, lj["stream"], tick, f, 1), p["noise_ppm"] * delta * n * 65536 // 10**6)
            here = fit(forms[f]) + (err(word(seed, lj["stream"], tick, f, 2), p["noise_ppm"] * n * 65536 // 10**6) if p["reference"] == "noisy" else 0)
            if perceived > here:
                forms[f] = cand
                jumped_now.add(agent[f])
        if dead:                                                 # births, from the forms after search
            xs = [fit(x) for x in forms]
            live = [f for f in range(firms) if alive[f]]
            tot = sum(xs[g] for g in live)
            mx = max(xs[g] for g in live)
            load = 10**6 * (len(live) * mx - tot) // (len(live) * mx) if mx else 0
            if sv["params"]["load_source"] == "fixed":
                load = sv["params"]["genetic_load_ppm"]
            for f in dead:
                if word(seed, sv["stream"], tick, f, 1) * 10**6 < load * TWO32:
                    x = word(seed, sv["stream"], tick, f, 2)
                    forms[f] = tuple((x >> i) & 1 for i in range(n))
                else:
                    v = word(seed, sv["stream"], tick, f, 3)
                    if tot == 0:
                        forms[f] = forms[live[(v * len(live)) >> 32]]
                    else:
                        pick, run = (v * tot) >> 32, 0
                        for g in live:
                            run += xs[g]
                            if pick < run:
                                forms[f] = forms[g]
                                break
                agent[f] = next_agent
                next_agent += 1
        if tick == co["params"]["at_tick"]:
            cohort = set(agent)
        elif tick > co["params"]["at_tick"]:
            jumped_ids |= cohort & jumped_now
        history.append((len(cohort), len(jumped_ids), len(dead_ids), len(dead_jumped_ids)))
    return [sum(v << i for i, v in enumerate(x)) for x in forms], history, schedule


def engine_cohort(e):
    r = next(x for x in e.rules if x.id == "measure.incumbent_cohort")
    return (len(r.member), len(r.jumped), r.dead, r.dead_jumped)


def run_engine(cfg, ticks, order=None):
    e = fe.Engine(cfg)
    hist = []
    for _ in range(ticks):
        e.step(order(e) if order else None)
        hist.append(engine_cohort(e))
    return e, hist


CASES = [
    full(seed=1), full(seed=2, k=1), full(seed=3, k=5, formula="squared"), full(seed=4, noise=25000), full(seed=5, k=2, noise=25000, reference="noisy"),
    full(seed=6, n=9, k=4, firms=25, explicit=(), count=5, at=4, cohort_at=6), full(seed=7, explicit=(), count=3, repeat=3, at=3, cohort_at=3, noise=10000),
    full(seed=8, explicit=(2, 5), at=6, noise=25000, formula="squared", cohort_at=7), full(seed=9, k=1, load=300000, source="fixed"),
]


class AgainstIndependentStepper(unittest.TestCase):
    def test_forms_cohort_counts_and_schedule_equal_the_reference(self):
        for cfg in CASES:
            e, hist = run_engine(cfg, 30)
            forms, ref_hist, schedule = ref_run(cfg, 30)
            self.assertEqual(e.forms, forms, cfg["rules"])
            self.assertEqual(hist, ref_hist, cfg["rules"])
            self.assertEqual([(t, c, ds) for t, c, ds in e.rules[0].events], schedule)
        self.assertTrue(any(h[2] for c in CASES for h in [run_engine(c, 30)[1][-1]]), "no case had a single incumbent death: nothing tested")

    def test_the_cases_exercise_deaths_jumps_and_noisy_moves(self):
        e, hist = run_engine(full(seed=5, k=2, noise=25000, reference="noisy"), 30)
        self.assertGreater(hist[-1][2], 0)
        self.assertGreater(e.counts["jumps"], 0)
        self.assertGreater(e.counts["local_moves"], 0)
        self.assertGreater(max(h[3] for h in hist), 0)


class ScheduleAndTables(unittest.TestCase):
    def test_schedule_ticks_and_decision_sets_equal_the_reference(self):
        cfgs = [full(explicit=(0,), at=5), full(explicit=(), count=5, at=2, repeat=5), full(explicit=(), count=8, repeat=5, at=5, n=10, k=2),
                full(explicit=(), count=3, repeat=4, at=1, choice="once"), full(explicit=(7, 1, 3), repeat=2, at=3)]
        for cfg in cfgs:
            e = fe.Engine(cfg)
            for _ in range(22):
                e.step()
            self.assertEqual(list(e.rules[0].events), ref_schedule(cfg, 22), cfg["rules"][0])

    def test_exact_counts_for_gavetti_levinthal_every_five_periods_eight_of_ten(self):
        cfg = full(n=10, k=2, explicit=(), count=8, repeat=5, at=5, cohort_at=5)
        e = fe.Engine(cfg)
        for _ in range(23):
            e.step()
        events = e.rules[0].events
        self.assertEqual([t for t, _, _ in events], [5, 10, 15, 20])
        self.assertEqual([c for _, c, _ in events], [0, 1, 2, 3])
        for _, _, ds in events:
            self.assertEqual((len(ds), len(set(ds)), all(0 <= d < 10 for d in ds)), (8, 8, True))
        self.assertEqual(len({tuple(ds) for _, _, ds in events}), len(events), "each_time: the eight differ between changes (this seed)")
        self.assertEqual(e.rules[0].columns(e), {"landscape_changes": 4})

    def test_once_reuses_the_first_choice_each_time_does_not(self):
        once = fe.Engine(full(n=10, explicit=(), count=4, repeat=3, at=3, choice="once"))
        each = fe.Engine(full(n=10, explicit=(), count=4, repeat=3, at=3, choice="each_time"))
        for _ in range(12):
            once.step()
            each.step()
        self.assertEqual(len({tuple(ds) for _, _, ds in once.rules[0].events}), 1)
        self.assertGreater(len({tuple(ds) for _, _, ds in each.rules[0].events}), 1)

    def test_new_table_values_and_every_form_fitness_equal_the_reference_before_and_after(self):
        for seed, k, explicit, count in ((1, 3, (0,), 0), (2, 1, (2, 5), 0), (3, 4, (), 5), (4, 0, (1,), 0)):
            cfg = full(seed=seed, k=k, n=8, explicit=explicit, count=count, at=3)
            e = fe.Engine(cfg)
            ref = Reference(8, k, "successive", seed)
            old_tables = [list(t) for t in ref.table]
            for tick in range(1, 6):
                e.step()
                if tick == 2:                            # before the change: the original world
                    self.assertEqual(e.landscape.table, old_tables)
                    self.assertTrue(all(e.landscape.fitness(b) == ref.fitness(as_tuple(b, 8)) for b in range(256)))
            changed = e.rules[0].events[0][2]
            for d in changed:
                redraw_reference(ref, d, 0, seed)
            for d in range(8):
                self.assertEqual(e.landscape.table[d], ref.table[d], (seed, d))
                if d not in changed:
                    self.assertEqual(e.landscape.table[d], old_tables[d])
                else:
                    self.assertNotEqual(e.landscape.table[d], old_tables[d])
            self.assertTrue(all(e.landscape.fitness(b) == ref.fitness(as_tuple(b, 8)) for b in range(256)))

    def test_fitness_change_of_a_form_is_exactly_the_sum_of_the_changed_contributions(self):
        cfg = full(seed=6, k=3, n=8, explicit=(0, 4), at=2)
        e = fe.Engine(cfg)
        before = [e.landscape.fitness(b) for b in range(256)]
        old = [list(t) for t in e.landscape.table]
        e.step()
        e.step()
        land = e.landscape
        for b in range(256):
            delta = sum(land.table[d][land.contribution_index(d, b)] - old[d][land.contribution_index(d, b)] for d in (0, 4))
            self.assertEqual(land.fitness(b) - before[b], delta)

    def test_a_later_change_uses_new_keys_and_leaves_the_earlier_new_tables_of_other_decisions_alone(self):
        cfg = full(seed=2, n=8, k=2, explicit=(1,), repeat=2, at=2)
        e = fe.Engine(cfg)
        e.step()
        e.step()
        first = list(e.landscape.table[1])
        other = [list(t) for i, t in enumerate(e.landscape.table) if i != 1]
        e.step()
        e.step()
        self.assertNotEqual(e.landscape.table[1], first)
        self.assertEqual([t for i, t in enumerate(e.landscape.table) if i != 1], other)
        self.assertEqual(e.landscape.table[1], [word(2, 0, 1002, 1, s) >> 16 for s in range(8)])

    def test_bounds_and_global_fitness_follow_the_change(self):
        cfg = full(seed=3, n=8, k=3, explicit=(), count=4, at=3)
        cfg["world"]["enumerate_optima"] = True
        e = fe.Engine(cfg)
        first = e.global_fitness
        e.step()
        e.step()
        self.assertEqual(e.global_fitness, first)
        e.step()
        ref = Reference(8, 3, "successive", 3)
        for d in e.rules[0].events[0][2]:
            redraw_reference(ref, d, 0, 3)
        values = [ref.fitness(as_tuple(b, 8)) for b in range(256)]
        self.assertEqual(e.global_fitness, max(values))
        self.assertEqual(e.landscape.bounds(), (min(values), max(values)))
        self.assertNotEqual(e.global_fitness, first)

    def test_per_firm_landscapes_shared_decisions_change_alike_private_ones_per_firm(self):
        cfg = full(seed=4, n=8, k=2, firms=6, explicit=(), count=8, at=2)          # all eight decisions redrawn
        cfg["world"]["shared"] = 4
        e = fe.Engine(cfg)
        e.step()
        e.step()
        self.assertEqual(e.rules[0].events[0][2], list(range(8)))
        shared = sorted(e.shared)
        for f in range(6):
            ref = PrivateReference(8, 2, 4, f, shared)
            for d in range(8):
                ref.table[d] = [word(4, 0, 1000 if d in shared else 1001, d if d in shared else f * 32 + d, s) >> 16 for s in range(8)]
            self.assertTrue(all(e.fitness(f, b) == ref.fitness(as_tuple(b, 8)) for b in range(256)), f)
        for d in shared:
            self.assertTrue(all(e.landscapes[f].table[d] == e.landscapes[0].table[d] for f in range(6)))
        private = [d for d in range(8) if d not in shared]
        self.assertTrue(all(len({tuple(e.landscapes[f].table[d]) for f in range(6)}) == 6 for d in private))


class GavettiLevinthalDynamicLandscape(unittest.TestCase):
    def config(self, seed=1):
        import tomllib
        with open(Path(__file__).resolve().parents[2] / "configs" / "firm-dynamic-landscape.toml", "rb") as f:
            cfg = tomllib.load(f)
        cfg["seed"] = seed
        return cfg

    def test_the_shipped_config_changes_eight_of_ten_every_five_periods(self):
        e = fe.Engine(self.config())
        for _ in range(30):
            e.step()
        events = e.rules[0].events
        self.assertEqual([t for t, _, _ in events], [5, 10, 15, 20, 25, 30])
        self.assertEqual({len(ds) for _, _, ds in events}, {8})
        self.assertEqual(list(e.rules[0].events), ref_schedule(self.config(), 30))
        # the landscape between changes is constant: the same form has the same fitness at ticks 5 and 9, a different one after the change at 10
        e2 = fe.Engine(self.config())
        for _ in range(5):
            e2.step()
        probe = [e2.landscape.fitness(b) for b in range(1024)]
        for _ in range(4):
            e2.step()
        self.assertEqual(probe, [e2.landscape.fitness(b) for b in range(1024)])
        e2.step()
        self.assertNotEqual(probe, [e2.landscape.fitness(b) for b in range(1024)])

    def test_cognitive_firms_run_on_a_changing_landscape_deterministically_and_firm_order_does_not_matter(self):
        a, b = fe.Engine(self.config(3)), fe.Engine(self.config(3))
        for _ in range(26):
            a.step()
            b.step(list(reversed(range(90))))
        self.assertEqual(a.state_hash(), b.state_hash())


class Properties(unittest.TestCase):
    def test_a_world_with_the_rule_but_no_change_yet_equals_a_world_without_the_rule(self):
        cfg = full(seed=11, at=100)
        plain = copy.deepcopy(cfg)
        plain["rules"] = [r for r in plain["rules"] if r["id"] != "world.landscape_change"]
        a, b = fe.Engine(cfg), fe.Engine(plain)
        for _ in range(30):
            a.step()
            b.step()
            self.assertEqual(a.forms, b.forms)

    def test_draws_before_the_change_are_unchanged_by_it(self):
        cfg = full(seed=12, at=15)
        a = fe.Engine(cfg)
        plain = copy.deepcopy(cfg)
        plain["rules"][0]["params"]["at_tick"] = 1000
        b = fe.Engine(plain)
        for _ in range(14):
            a.step()
            b.step()
            self.assertEqual(a.forms, b.forms)
        a.step()
        b.step()
        self.assertNotEqual(a.landscape.table, b.landscape.table)

    def test_determinism_and_firm_order_independence(self):
        for cfg in CASES[:6]:
            x, hx = run_engine(cfg, 25)
            y, hy = run_engine(cfg, 25)
            z, hz = run_engine(cfg, 25, order=lambda e: list(reversed(range(len(e.forms)))))
            self.assertEqual((x.state_hash(), hx), (y.state_hash(), hy))
            self.assertEqual((x.state_hash(), hx), (z.state_hash(), hz), cfg["rules"])

    def test_changing_nothing_in_unchosen_decisions_keeps_their_contribution_functions(self):
        e = fe.Engine(full(seed=5, n=10, k=4, explicit=(), count=8, repeat=5, at=5))
        base = [list(t) for t in fe.Engine(full(seed=5, n=10, k=4)).landscape.table]
        for _ in range(5):
            e.step()
        chosen = e.rules[0].events[0][2]
        for d in range(10):
            self.assertEqual(e.landscape.table[d] == base[d], d not in chosen)

    def test_the_draws_of_a_run_are_distinct(self):
        seen, real = [], philox.draw

        def spy(seed, stream, tick, subject, index):
            seen.append((stream, tick, subject, index))
            return real(seed, stream, tick, subject, index)
        cfg = full(seed=13, n=6, k=2, firms=8, explicit=(), count=3, repeat=3, at=3, noise=25000, reference="noisy", cohort_at=3)
        modules = ["evolab.engines.firm.world", "evolab.engines.firm.mechanisms.landscape_change", "evolab.engines.firm.mechanisms.selection",
                   "evolab.engines.firm.mechanisms.noisy_search", "evolab.engines.firm.rules"]
        patches = [mock.patch(m + ".draw", spy) for m in modules]
        for p in patches:
            p.start()
        try:
            e = fe.Engine(cfg)
            seen.clear()
            for _ in range(12):
                e.step()
        finally:
            for p in patches:
                p.stop()
        self.assertEqual(len(seen), len(set(seen)), "a draw was made twice")
        self.assertTrue(any(t >= 1000 for _, t, _, _ in seen), "the change draws were not seen by the spy")


class Cohort(unittest.TestCase):
    def test_a_newborn_in_an_incumbents_slot_is_not_an_incumbent(self):
        e, hist = run_engine(full(seed=2, k=5), 40)
        alive, _, dead, _ = hist[-1]
        self.assertEqual(alive + dead, 20)
        self.assertGreater(dead, 0)
        self.assertEqual([h[0] + h[2] for h in hist[8:]], [20] * len(hist[8:]))
        self.assertEqual([h[0] for h in hist[:7]], [0] * 7)          # nothing is counted before the cohort exists (at_tick 8 => hist[7] is its first)

    def test_cohort_counts_never_increase_and_deaths_never_decrease(self):
        _, hist = run_engine(full(seed=3, k=5, noise=25000), 40)
        for a, b in zip(hist[7:], hist[8:]):
            self.assertGreaterEqual(a[0], b[0])
            self.assertLessEqual(a[2], b[2])
            self.assertLessEqual(a[3], b[3])

    def test_no_change_and_identical_firms_means_nobody_dies(self):
        cfg = full(seed=1, k=0, at=1000, firms=10)
        e = fe.Engine(cfg)
        e.forms = [0] * 10
        for _ in range(20):
            e.step()
        self.assertEqual(engine_cohort(e)[0], 10)

    def test_k0_noise_free_keeps_everyone_once_the_population_has_converged(self):
        alive = []
        for seed in range(1, 11):
            e = fe.Engine(full(seed=seed, k=0, firms=30, n=8, at=10, cohort_at=9))
            for _ in range(20):
                e.step()
            alive.append(engine_cohort(e)[0])
        self.assertEqual(alive, [30] * 10)         # all reach the single peak by tick 9; one redraw then kills nobody who is on the same form

    def test_refusals(self):
        bad = []
        for mutate in (lambda c: c["rules"][0]["params"].update(count=2),                              # explicit AND count
                       lambda c: c["rules"][0]["params"].update(explicit=[]),                          # neither
                       lambda c: c["rules"][0]["params"].update(at_tick=0),
                       lambda c: c["rules"][0]["params"].update(repeat_every=-1),
                       lambda c: c["rules"][0]["params"].update(explicit=[0, 0]),
                       lambda c: c["rules"][0]["params"].update(explicit=[99]),
                       lambda c: c["rules"][0]["params"].update(explicit=[], count=99),
                       lambda c: c["rules"][0]["params"].update(choice="sometimes"),
                       lambda c: c["rules"][0]["params"].pop("choice"),
                       lambda c: c["rules"].append(c["rules"].pop(1)),                                 # selection after the cohort rule
                       lambda c: c["rules"].pop(3),                                                    # no noisy_long_jump for the cohort
                       lambda c: c["rules"][2]["params"].update(reference="maybe"),
                       lambda c: c["rules"][2]["params"].update(noise_ppm=-1),
                       lambda c: c["rules"][3]["params"].update(noise_ppm=1_000_001),
                       lambda c: c["rules"][4]["params"].update(at_tick=0)):
            cfg = full()
            mutate(cfg)
            with self.assertRaises(ValueError, msg=str(cfg["rules"])):
                fe.Engine(cfg)
            bad.append(1)
        self.assertEqual(len(bad), 15)


class Noise(unittest.TestCase):
    def test_half_width_is_delta_epsilon_in_fitness_units(self):
        self.assertEqual(noisy_search.half_width(25000, 10, 1), 16384)        # 0.025 * 10 contributions * 65536
        self.assertEqual(noisy_search.half_width(25000, 10, 5), 81920)
        self.assertEqual(noisy_search.half_width(10000, 10, 1), 6553)         # floor(6553.6)
        self.assertEqual(noisy_search.half_width(0, 10, 7), 0)
        self.assertEqual(noisy_search.half_width(25000, 10, 0), 0)

    def test_error_covers_minus_e_to_plus_e_uniformly_at_the_boundary_words(self):
        e = 5
        self.assertEqual(noisy_search.error(0, e), -e)
        self.assertEqual(noisy_search.error(TWO32 - 1, e), e)
        values = [noisy_search.error(-(-k * TWO32 // (2 * e + 1)), e) for k in range(2 * e + 1)]      # smallest word of each of the 2E+1 cells
        self.assertEqual(values, list(range(-e, e + 1)))
        self.assertEqual(noisy_search.error(123456789, 0), 0)

    def test_zero_noise_is_exactly_the_plain_search_rules(self):
        for seed in (1, 2, 3):
            plain = full(seed=seed, k=3)
            plain["rules"][2] = {"id": "search.local", "version": 1, "stream": 1, "params": {}}
            plain["rules"][3] = {"id": "search.long_jump", "version": 1, "stream": 2, "params": {"probability_ppm": 1_000_000}}
            plain["rules"].pop()                      # the cohort needs the noisy jump rule
            noisy = copy.deepcopy(full(seed=seed, k=3))
            noisy["rules"].pop()
            a, b = fe.Engine(plain), fe.Engine(noisy)
            for _ in range(25):
                a.step()
                b.step()
            self.assertEqual((a.forms, a.counts), (b.forms, b.counts))

    def test_noise_can_make_a_firm_adopt_a_worse_form_and_zero_noise_never_does(self):
        def worse_moves(noise):
            cfg = world(n=8, k=3, firms=30, seed=4)
            cfg["rules"] = [local_rule(noise)]
            e, count = fe.Engine(cfg), 0
            for _ in range(20):
                before = [e.fitness(f, b) for f, b in enumerate(e.forms)]
                e.step()
                count += sum(e.fitness(f, b) < before[f] for f, b in enumerate(e.forms))
            return count
        self.assertEqual(worse_moves(0), 0)
        self.assertGreater(worse_moves(25000), 0)

    def test_a_tie_in_perceived_fitness_is_not_an_improvement(self):
        # flat landscape, and the error word chosen so that the error is exactly 0: perceived == current, so nothing moves (strict >)
        for noise in (0, 25000):
            cfg = world(n=6, k=0, firms=3, seed=2)
            cfg["rules"] = [local_rule(noise), jump_rule(noise)]
            e = fe.Engine(cfg)
            e.fitness = lambda firm, bits: 100
            start = list(e.forms)
            middle = TWO32 // 2                    # below(middle, 2E+1) - E == 0 for every E
            self.assertEqual(noisy_search.error(middle, 16384 * 1), 0)
            with mock.patch.object(noisy_search, "draw", lambda seed, stream, tick, subject, index: [middle if index >= 1 or stream == 1 else 0] * 4):
                for t in range(1, 4):
                    e.step()
            self.assertEqual(e.forms, start, noise)
            self.assertEqual(e.counts, {"local_moves": 0, "jumps": 0, "imitations": 0})

    def test_distance_scales_the_long_jump_error_and_the_reference_arm_differs(self):
        cfg = world(n=8, k=3, firms=1, seed=1)
        cfg["rules"] = [jump_rule(25000, "true")]
        e = fe.Engine(cfg)
        e.forms[0] = 0
        cand = word(1, 2, 1, 0, 0) & 255
        delta = bin(cand).count("1")
        width = 25000 * 8 * 65536 // 10**6 * 0 + delta * 25000 * 8 * 65536 // 10**6
        e0 = err(word(1, 2, 1, 0, 1), width)
        expected = e.fitness(0, cand) + e0 > e.fitness(0, 0)
        e.step()
        self.assertEqual(e.forms[0] == cand, expected and cand != 0)
        a, b = full(seed=4, k=2, noise=25000, reference="true"), full(seed=4, k=2, noise=25000, reference="noisy")
        x, y = fe.Engine(a), fe.Engine(b)
        for _ in range(30):
            x.step()
            y.step()
        self.assertNotEqual(x.forms, y.forms)

    def test_survival_uses_true_fitness_only(self):
        # same forms and landscape, different noise: the first survival decision (tick 1, before any search) is identical
        a, b = fe.Engine(full(seed=6, noise=0, at=50)), fe.Engine(full(seed=6, noise=25000, at=50))
        a.step()
        b.step()
        self.assertEqual(a.rules[1].last_deaths, b.rules[1].last_deaths)


class ManifestAndPins(unittest.TestCase):
    def test_manifest_records_the_schedule_and_the_realised_events(self):
        cfg = full(seed=1, n=10, explicit=(), count=8, repeat=5, at=5, cohort_at=5)
        with tempfile.TemporaryDirectory() as d:
            m = fe.run(cfg, 12, 1, d)
            on_disk = json.loads((Path(d) / "manifest.json").read_text())
        self.assertEqual(on_disk["interventions"], m["interventions"])
        rec = m["interventions"][0]
        self.assertEqual((rec["id"], rec["at_tick"], rec["repeat_every"], rec["count"], rec["choice"]), ("world.landscape_change", 5, 5, 8, "each_time"))
        self.assertEqual([(e["tick"], e["change"], e["decisions"]) for e in rec["events"]], ref_schedule(cfg, 12))
        self.assertEqual(len(rec["events"]), 2)

    def test_a_run_without_an_intervention_has_no_interventions_key(self):
        cfg = world()
        cfg["rules"] = [local_rule()]
        with tempfile.TemporaryDirectory() as d:
            self.assertNotIn("interventions", fe.run(cfg, 3, 1, d))

    def test_pinned_results(self):
        pins = {}
        for i, cfg in enumerate(CASES):
            e, _ = run_engine(cfg, 30)
            pins[i] = e.state_hash()
        self.assertEqual(pins, PINS)


PINS = {
    0: 'f5b51481eb1bbd453b104fe41e909afe596014e9ae538b9cc9c9ef4083f6d645',
    1: 'b4d944668765cb97d1745564da1af721470d080e281322b26f0616f717aadfc1',
    2: 'e86b7803ce7b235678cb5c2845373fed3722bc12889c57718f08771e4c8eee48',
    3: '32f7710121cfd3f0d6ab3a29f3a0c0a5c669661b9b242b55bf4d3a3e07543c70',
    4: 'ab4e7571bacd6bc3ffb8f5cdce963681080ce5614c79c5ba270d075e91d6c94b',
    5: 'e8aff75c6146b03ea676165e72e1807e843ddf990368adf72d8f928f3cceb85d',
    6: 'a559568e42786e0c80913d0dabc7746b6e2e1a921805a0462c12135106609828',
    7: '5128a6a411828a4f1e89b7da3218074e88e21ac1003465079a537e6676785158',
    8: 'cc860ee8ecdcc8bfe3cd394345b9a60ba9e11a7eccd5d27afdb3789e9ba7361e',
}

if __name__ == "__main__":
    unittest.main()


class RulesFollowTheLandscapeAfterAChange(unittest.TestCase):
    """The cognitive and shifting rules average over the whole landscape; after a landscape change they must use the NEW one."""

    def build(self, shift):
        from tests.test_firm_engine import cognitive_config
        cfg = cognitive_config(seed=3, n=8, k=3, firms=12, joint=6, n1=3)
        change = {"id": "world.landscape_change", "version": 1, "stream": 9,
                  "params": {"at_tick": 3, "repeat_every": 0, "count": 0, "explicit": [0, 1, 2, 3], "choice": "each_time"}}
        cfg["rules"] = [change, cfg["rules"][0]]
        if shift:
            cfg["rules"][1] = {"id": "cognition.representation_shift", "version": 1, "stream": 5,
                               "params": {"n1": 3, "mode": "mixed", "shift_ppm": 100000, "threshold_ppm": 250000, "leading_ppm": 333333,
                                          "experiential": 1, "constrained": 1, "clones": 1}}
        return fe.Engine(cfg)

    def test_cached_values_equal_the_current_landscape_after_a_change(self):
        for shift in (False, True):
            cfg_engine = self.build(shift)
            rule = cfg_engine.rules[1]
            for _ in range(5):
                cfg_engine.step()
            self.assertEqual(list(rule.values), [cfg_engine.fitness(0, b) for b in range(1 << 8)], f"shift={shift}")
            self.assertTrue(any(e[0] == 3 for e in cfg_engine.rules[0].events))
