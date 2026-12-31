"""Organizational measures of bonded pairs and recovery from shocks, on hand-computed examples (DR-029)."""
import csv
import json
import os
import shutil
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))

from evolab import analysis, bonds, capability, counterfactual, organization, resilience, runner, spec  # noqa: E402
from evolab.data import Entity, Flow, Window  # noqa: E402
from test_bonds import A, ALL, B, B_MAKER, B_ONLY, C, C_MAKER, CHEM, E, genome  # noqa: E402

NOTHING = ()
LAB = Path(os.environ.get("LAB_BIN") or ROOT / "target" / "release" / "lab")


def window(genomes_by_site, bonds_, flows=(), handovers=(), start=100, end=120, stocks=None):
    entities, i = {}, 0
    for site, genomes in genomes_by_site.items():
        for g in genomes:
            entities[i] = Entity(i, site, None, 0, (stocks or {}).get(i, (1, 1, 1, 1)), g)
            i += 1
    return Window(start, end, 3, 3, True, ["E", "A", "B", "C"], entities, entities, list(flows), [], [], list(bonds_), handovers)


def took(entity, resource, amount):
    return Flow(entity, 0, resource, amount, 0, 0)


class Interdependence(unittest.TestCase):
    def types(self, *args):
        out = organization.measure(window(*args), CHEM)
        return [tuple(out[f"{who}_{kind}"] for kind in ("reciprocal", "sequential", "pooled")) for who in ("bond", "cosite")]

    def test_the_three_types(self):
        for pair, expected in [((B_MAKER, C_MAKER), (1, 0, 0)), ((B_MAKER, ALL), (0, 1, 0)), ((ALL, B_MAKER), (0, 1, 0)),
                               ((ALL, ALL), (0, 0, 1)), ((B_MAKER, B_MAKER), (0, 0, 1))]:
            self.assertEqual(self.types({0: pair}, [(0, 1, 90, None)]), [expected, expected])

    def test_an_uptake_gene_is_not_required_to_need_something(self):
        self.assertEqual(self.types({0: [B_ONLY, C_MAKER]}, [(0, 1, 90, None)])[0], (1, 0, 0))

    def test_shares_sum_to_one_and_the_baseline_covers_all_pairs_on_a_site(self):
        # Bonds: 0-1 reciprocal, 2-3 sequential. Site 0 has six pairs: B-C, B-B, B-ALL, C-B, C-ALL, B-ALL. Site 1: none.
        bonded, cosite = self.types({0: [B_MAKER, C_MAKER, B_MAKER, ALL], 1: [C_MAKER]}, [(0, 1, 90, None), (2, 3, 90, None), (0, 2, 50, 110)])
        self.assertEqual(bonded, (1 / 2, 1 / 2, 0), "bonds that ended do not count")
        self.assertEqual(cosite, (2 / 6, 3 / 6, 1 / 6))

    def test_reciprocal_is_the_older_measure_under_its_new_name(self):
        w = window({0: [B_MAKER, C_MAKER, B_ONLY, ALL]}, [(0, 1, 90, None), (2, 3, 90, None)])
        old, new = bonds.measure(w, CHEM), organization.measure(w, CHEM)
        self.assertEqual((new["bond_reciprocal"], new["cosite_reciprocal"]), (old["bond_complementary_lacking"], old["cosite_complementary_lacking"]))


class Specialization(unittest.TestCase):
    def values(self, *args):
        out = organization.measure(window(*args), CHEM)
        return [(out[f"{who}_build_distance"], out[f"{who}_build_unshared"]) for who in ("bond", "cosite")]

    def test_distance_and_count_of_products_only_one_partner_builds(self):
        # Everyone builds E. {E,B} and {E,C} share one of three products; {E,B} and {E,B,C} two of three.
        for pair, expected in [((B_MAKER, C_MAKER), (2 / 3, 2)), ((B_MAKER, ALL), (1 / 3, 1)), ((ALL, ALL), (0, 0)), ((NOTHING, ALL), (1, 3))]:
            (distance, unshared), cosite = self.values({0: pair}, [(0, 1, 90, None)])
            self.assertAlmostEqual(distance, expected[0])
            self.assertEqual((unshared, cosite), (expected[1], (distance, unshared)))

    def test_partners_who_build_nothing_have_no_distance(self):
        self.assertEqual(self.values({0: [NOTHING, NOTHING]}, [(0, 1, 90, None)])[0], (None, 0))

    def test_specialization_is_not_dependence(self):
        # In a world where nothing needs B or C the same two genomes differ as much and depend on each other not at all.
        idle = CHEM._replace(needs=frozenset({E}))
        out = organization.measure(window({0: [B_MAKER, C_MAKER]}, [(0, 1, 90, None)]), idle)
        self.assertEqual((out["bond_pooled"], out["bond_build_unshared"]), (1, 2))


class Boundary(unittest.TestCase):
    def test_share_of_supply_through_the_bond_is_net_of_what_goes_back(self):
        # 0 builds B and lacks C. From its partner it gets 30 C and returns 10: net 20. From the site 20 C and 40 B.
        # 1 builds C and lacks B. It gets 10 B net of nothing, and takes 30 B from the site.
        flows = [took(0, C, 20), took(0, B, 40), took(1, B, 30), took(0, A, 999)]
        handed = [(1, 0, C, 30), (0, 1, C, 10), (0, 1, B, 10)]
        out = organization.measure(window({0: [B_MAKER, C_MAKER]}, [(0, 1, 99, None)], flows, handed), CHEM)
        self.assertEqual(out["boundary_entities"], 2)
        self.assertAlmostEqual(out["boundary_bond_share_lacked"], (20 / 40 + 10 / 40) / 2)
        self.assertAlmostEqual(out["boundary_bond_share"], (20 / 80 + 10 / 40) / 2)
        self.assertEqual(out["boundary_site_intake"], (60 + 30) / 2 / 20, "per entity and tick; A is not a product")

    def test_only_bonds_that_held_all_window_count(self):
        handed, flows = [(1, 0, C, 5)], [took(0, C, 5), took(2, C, 40), took(3, C, 80)]
        share = lambda *b: organization.measure(window({0: [B_MAKER] * 4}, b, flows, handed), CHEM)
        self.assertEqual(share((0, 1, 99, None))["boundary_entities"], 2)
        self.assertEqual(share((0, 1, 99, None))["boundary_bond_share_lacked"], 1 / 2, "1 got nothing from anywhere: no share")
        for bond in ((0, 1, 100, None), (0, 1, 99, 110)):
            out = share(bond)
            self.assertEqual((out["boundary_entities"], out["boundary_bond_share"], out["boundary_site_intake"]), (0, None, None))
            self.assertEqual(out["boundary_site_intake_unbonded"], (40 + 80) / 2 / 20, "someone bonded for part of the window is in neither group")

    def test_handovers_to_others_than_the_partner_are_not_the_bond(self):
        out = organization.measure(window({0: [B_MAKER, C_MAKER, C_MAKER]}, [(0, 1, 99, None)], [took(0, C, 10)], [(2, 0, C, 50), (1, 0, C, 10)]), CHEM)
        self.assertEqual(out["boundary_bond_share_lacked"], 1 / 2)

    def test_missing_records_give_missing_shares(self):
        out = organization.measure(window({0: [B_MAKER, C_MAKER]}, [(0, 1, 99, None)], [took(0, C, 10)], None), CHEM)
        self.assertIsNone(out["boundary_bond_share"], "windows written before handovers were recorded")
        self.assertEqual(out["boundary_site_intake"], 10 / 2 / 20)


class Undefined(unittest.TestCase):
    def test_no_bonds_or_no_population_is_missing_not_zero(self):
        for w in (window({0: [ALL]}, []), window({}, [])):
            out = organization.measure(w, CHEM)
            self.assertEqual(out.pop("boundary_entities"), 0)
            out.pop("boundary_site_intake_unbonded")
            self.assertEqual(set(out.values()), {None}, out)

    def test_born_together(self):
        entity = lambda i, born: Entity(i, 0, None, born, (), ALL)
        people = {i: entity(i, born) for i, born in enumerate((110, 110, 110, 105, 0, 0))}
        w = window({}, [(0, 1, 110, None), (2, 3, 110, None), (4, 5, 110, None)])._replace(entities_end=people)
        self.assertEqual(bonds.measure(w, CHEM)["bond_born_together"], 1 / 3)
        self.assertIsNone(bonds.measure(window({0: [ALL]}, []), CHEM)["bond_born_together"])


class Resilience(unittest.TestCase):
    SETTINGS = {"tick": 30, "pre_window": 20, "horizon": 50, "recovered_at": 0.9}

    def measure(self, entities, bonded=None, **changes):
        rows = [{"tick": str(10 * i), "entities": str(n), "bonded": str(b)} for i, (n, b) in enumerate(zip(entities, bonded or [0] * len(entities)))]
        return resilience.measure(rows, {**self.SETTINGS, **changes})

    def test_drop_and_recovery_against_the_mean_before_the_shock(self):
        # The shock acts in the step after tick 30, so ticks 20 and 30 are before it (mean 100); tick 10 is too early.
        out = self.measure([7, 7, 90, 110, 40, 60, 89, 90, 95])
        self.assertEqual(out["resilience_entities_pre"], 100)
        self.assertAlmostEqual(out["resilience_entities_drop"], 0.6)
        self.assertEqual((out["resilience_entities_recovered"], out["resilience_entities_recovery_ticks"], out["resilience_entities_recovery_ticks_bounded"]), (1, 40, 40))
        self.assertAlmostEqual(out["resilience_entities_end"], 0.925, msg="the last 20 ticks of the horizon")

    def test_never_recovering_is_censored(self):
        out = self.measure([7, 7, 100, 100, 40, 60, 89, 70, 80, 500])
        self.assertEqual((out["resilience_entities_recovered"], out["resilience_entities_recovery_ticks"], out["resilience_entities_recovery_ticks_bounded"]), (0, None, 50),
                         "what happens after the horizon is not looked at")
        out = self.measure([7, 7, 100, 100, 40, 0, 0, 0, 0])
        self.assertEqual((out["resilience_entities_drop"], out["resilience_entities_recovered"], out["resilience_entities_end"]), (1, 0, 0))

    def test_a_late_fall_counts_from_the_shock(self):
        out = self.measure([7, 7, 100, 100, 95, 50, 92, 100, 100])
        self.assertEqual(out["resilience_entities_recovery_ticks"], 30, "being above the mark before the fall is not recovery")

    def test_without_a_fall_there_is_nothing_to_recover(self):
        out = self.measure([7, 7, 100, 100, 95, 91, 100, 120, 130])
        self.assertAlmostEqual(out["resilience_entities_drop"], 0.09)
        self.assertEqual((out["resilience_entities_recovered"], out["resilience_entities_recovery_ticks"]), (1, 0))
        out = self.measure([7, 7, 150, 50, 100, 100, 100, 100, 100])
        self.assertEqual(out["resilience_entities_drop"], 0, "the record at the shock's own tick comes before it")

    def test_bonded_fraction_has_its_own_course_and_can_be_undefined(self):
        out = self.measure([10, 10, 100, 100, 50, 50, 50, 50, 50], [0, 0, 40, 60, 25, 5, 24, 25, 25])
        self.assertEqual((out["resilience_bonded_pre"], out["resilience_bonded_drop"], out["resilience_bonded_recovery_ticks"]), (0.5, 0.8, 30))
        for entities, bonded in (([10] * 9, [0] * 9), ([10] * 6 + [0] * 3, [5] * 6 + [0] * 3)):
            out = self.measure(entities, bonded)
            self.assertIsNone(out["resilience_bonded_drop"], "no bonds before the shock, or nobody left to be bonded")
            self.assertIsNone(out["resilience_bonded_recovered"])
        gone = self.measure([10, 10, 0, 0, 0, 0, 0, 0, 0])
        self.assertEqual({v for k, v in gone.items() if not k.endswith("_pre")}, {None}, "extinct before the shock")

    def test_a_series_that_stops_early_is_an_error(self):
        with self.assertRaisesRegex(ValueError, "series"):
            self.measure([10] * 8)

    def test_settings_must_fit_the_run_and_the_worlds_shocks(self):
        base = {"ticks": 100, "series_every": 10}
        resilience.check({**base, "resilience": self.SETTINGS})
        for changes, message in [({"tick": 60}, "ticks"), ({"tick": 10}, "pre_window"), ({"recovered_at": 1.5}, "recovered_at"), ({"pre_window": 5}, "series_every"),
                                 ({"horizon": 5}, "series_every"), ({"tick": True}, "integer"), ({"extra": 1}, "extra")]:
            with self.assertRaisesRegex(ValueError, message):
                resilience.check({**base, "resilience": {**self.SETTINGS, **changes}})
        with self.assertRaisesRegex(ValueError, "horizon"):
            resilience.check({**base, "resilience": {k: v for k, v in self.SETTINGS.items() if k != "horizon"}})
        cull = lambda tick: {"rules": [{"id": "shock.cull", "params": {"tick": tick}}]}
        resilience.check_world(cull(30), self.SETTINGS)
        resilience.check_world({"rules": []}, self.SETTINGS)  # an arm without the shock shows the drift
        with self.assertRaisesRegex(ValueError, "31"):
            resilience.check_world(cull(31), self.SETTINGS)


class BondForks(unittest.TestCase):
    def test_controls_are_unbonded_matched_by_type_then_by_stock(self):
        rich, poor = (0, 0, 50, 50), (0, 0, 1, 1)
        w = window({0: [B_MAKER, C_MAKER], 1: [B_MAKER, C_MAKER, B_MAKER], 2: [B_MAKER, C_MAKER], 3: [ALL, ALL], 4: [B_MAKER, C_MAKER]},
                   [(0, 1, 90, None), (9, 10, 90, None), (5, 6, 90, 100)], stocks={0: rich, 1: rich, 2: poor, 3: poor, 4: poor, 5: rich, 6: rich, 9: rich, 10: rich})
        pairs = counterfactual.choose_bonded_pairs(w, 5, 1)
        self.assertEqual(pairs, [(0, 1), (9, 10)], "bonds alive at the end")
        self.assertEqual(len(counterfactual.choose_bonded_pairs(w, 1, 1)), 1)
        controls = counterfactual.match_controls(w, CHEM, pairs[:1])
        self.assertEqual(controls, [(5, 6)], "same type, closest stocks, formerly bonded is allowed")
        both = counterfactual.match_controls(w, CHEM, pairs)
        self.assertEqual(both[0], (5, 6))
        self.assertIn(both[1], [(2, 3), (3, 4)], "a control is used once")
        alone = window({0: [B_MAKER, C_MAKER], 1: [ALL, ALL]}, [(0, 1, 90, None)])
        self.assertEqual(counterfactual.match_controls(alone, CHEM, [(0, 1)]), [None], "no reciprocal pair is left: no control")

    def test_requests_remove_the_bond_where_they_should(self):
        sets = {s["name"]: s for s in counterfactual.request_bonded([(3, 7), (1, 2)], [(4, 5), None])["sets"]}
        self.assertEqual(len(sets), 4 * 2 + 3)
        self.assertEqual(sets["b0:unbonded"], {"name": "b0:unbonded", "keep": [3, 7], "report": [3, 7], "unbonded": True})
        self.assertEqual({n for n, s in sets.items() if s["unbonded"]}, {"b0:unbonded", "b1:unbonded", "c0:pair", "c0:first", "c0:second"})

    @staticmethod
    def forks(name, **outputs):
        """Each member's output is itself plus its descendants."""
        return [{"name": f"{name}:{kind}", "members": [{"alive": True, "descendants": n - 1} for n in v]} for kind, v in outputs.items()]

    def test_arithmetic(self):
        result = {"results": self.forks("b0", pair=(5, 7), first=(3,), second=(4,), unbonded=(4, 5)) + self.forks("b1", pair=(2, 2), first=(3,), second=(3,), unbonded=(3, 3))
                  + self.forks("c1", pair=(2, 1), first=(4,), second=(4,))}
        out = counterfactual.score_bonded(result)
        self.assertEqual((out["bond_pairs_tested"], out["bond_control_pairs_tested"]), (2, 1))
        self.assertEqual(out["bond_synergy"], (5 - 2) / 2)
        self.assertEqual(out["bond_effect"], (3 - 2) / 2)
        self.assertEqual(out["bond_control_synergy"], -5)
        self.assertEqual(out["bond_synergy_excess"], -2 - -5, "only the pair that has a control")

    def test_nothing_to_fork_is_missing(self):
        out = counterfactual.score_bonded({"results": []})
        self.assertEqual((out["bond_pairs_tested"], out["bond_synergy"], out["bond_effect"], out["bond_synergy_excess"]), (0, None, None, None))


class Chemistry(unittest.TestCase):
    def test_joint_division_requirements_are_needs(self):
        joint = tomllib.loads((ROOT / "configs" / "bonds-joint.toml").read_text())
        joint["rules"] = [r for r in joint["rules"] if r["id"] != "reproduction.division"]
        self.assertEqual(capability.chemistry_of(joint).needs, {E, B, C})


SPEC = """name = "org"
base_config = "{base}"
ticks = 120
series_every = 1
threads = 1
seeds = [1]
primary_outcome = "entities"
aim = "test"
estimand = "test"
analysis_plan = "test"
[observe]
window = 10
count = 2
flux_radius = 1
contact_radius = 0
min_share = 0.05
min_fraction = 0.05
permutations = 2
shuffle_seed = 1
counterfactual_pairs = 3
counterfactual_ticks = [20, 40]
max_flux_pairs = 0
keep_raw = false
[resilience]
tick = 60
pre_window = 20
horizon = 50
recovered_at = 0.9
[[arms]]
name = "shocked"
transforms = [{{ name = "perturb.cull", tick = {tick}, probability_ppm = 500000, recycle = true }}]
[[arms]]
name = "calm"
transforms = []
[[arms]]
name = "no_bonds"
transforms = [{{ name = "null.no_bonds" }}]
"""


class EndToEnd(unittest.TestCase):
    def spec(self, tick):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d, True)
        (d / "spec.toml").write_text(SPEC.format(base=(ROOT / "configs" / "bonds-joint.toml").as_posix(), tick=tick))
        return d

    def test_every_measure_is_a_column_of_the_summary(self):
        d = self.spec(60)
        os.environ["LAB_BIN"] = str(LAB)
        self.addCleanup(os.environ.pop, "LAB_BIN", None)
        root = runner.run_experiment(d / "spec.toml", d / "out", 1, exploratory=True)
        rows = {r["arm"]: r for r in analysis.load_summary(root)}
        for key in ("bond_reciprocal", "cosite_reciprocal", "bond_sequential", "bond_pooled", "bond_build_distance", "cosite_build_distance", "bond_build_unshared",
                    "boundary_bond_share", "boundary_bond_share_lacked", "boundary_site_intake", "boundary_site_intake_unbonded", "bond_born_together",
                    "resilience_entities_drop", "resilience_bonded_drop", "bond_pairs_tested", "bond_synergy_h20", "bond_effect_h40", "bond_synergy_excess"):
            self.assertIn(key, rows["calm"])
        shocked, calm, free = (rows[a] for a in ("shocked", "calm", "no_bonds"))
        self.assertGreater(float(shocked["resilience_entities_drop"]), 0.3, "half were removed")
        self.assertLess(float(calm["resilience_entities_drop"]), 0.3)
        self.assertEqual(float(calm["bond_pairs_tested"]), 3)
        self.assertAlmostEqual(sum(float(calm[f"bond_{k}"]) for k in ("reciprocal", "sequential", "pooled")), 1)
        self.assertEqual((free["bonded"], free["bond_reciprocal"], free["resilience_bonded_drop"], free["bond_synergy"]), ("0", "", "", ""), "missing, not zero")
        self.assertNotEqual(free["resilience_entities_drop"], "")

    def test_a_shock_at_another_tick_than_declared_is_refused_before_running(self):
        d = self.spec(61)
        loaded, _, base = spec.load(d / "spec.toml")
        with self.assertRaisesRegex(ValueError, "61"):
            spec.expand(loaded, tomllib.loads(base.read_text()))


if __name__ == "__main__":
    unittest.main()
