import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))

from evolab import analysis, runner, spec, toml_out, transforms  # noqa: E402

CROSSFEED = tomllib.loads((ROOT / "configs" / "crossfeed.toml").read_text())
LAB = Path(os.environ.get("LAB_BIN") or ROOT / "target" / "release" / "lab")


class TomlWriter(unittest.TestCase):
    def test_roundtrips_real_configs(self):
        for name in sorted(p.name for p in (ROOT / "configs").glob("*.toml")):
            cfg = tomllib.loads((ROOT / "configs" / name).read_text())
            self.assertEqual(tomllib.loads(toml_out.dumps(cfg)), cfg, name)

    def test_rejects_floats_and_escapes_strings(self):
        with self.assertRaises(TypeError):
            toml_out.dumps({"x": 1.5})
        cfg = {"name": 'a "quoted"\\name'}
        self.assertEqual(tomllib.loads(toml_out.dumps(cfg)), cfg)

    def test_characters_above_the_basic_plane_and_control_characters_roundtrip(self):
        # JSON writes U+1F642 as a surrogate pair, which TOML rejects; DEL must be escaped in TOML.
        cfg = {"name": "x\U0001F642y\x7f\t\u00e9", "t": {"k\U0001F642": "v"}}
        self.assertEqual(tomllib.loads(toml_out.dumps(cfg)), cfg)


class Transforms(unittest.TestCase):
    def rule(self, cfg, id_):
        return [r for r in cfg["rules"] if r["id"] == id_]

    def test_no_secretion_changes_only_that_switch(self):
        out = transforms.apply(CROSSFEED, [{"name": "null.no_secretion"}])
        self.assertEqual(self.rule(out, "metabolism.genes")[0]["params"]["release_to"], "sink")
        self.assertEqual(self.rule(CROSSFEED, "metabolism.genes")[0]["params"]["release_to"], "site", "the base config is not modified")
        restored = json.loads(json.dumps(out))
        self.rule(restored, "metabolism.genes")[0]["params"]["release_to"] = "site"
        self.assertEqual(restored, CROSSFEED)

    def test_well_mixed_stops_walking_and_scatters(self):
        out = transforms.apply(CROSSFEED, [{"name": "null.well_mixed"}])
        self.assertEqual(self.rule(out, "move.random")[0]["params"]["probability_ppm"], 0)
        mix = self.rule(out, "mix.relocate")
        self.assertEqual(mix[0]["params"]["probability_ppm"], 1_000_000)
        streams = [r["stream"] for r in out["rules"]]
        self.assertEqual(len(streams), len(set(streams)), "the new rule gets an unused stream")

    def test_neutral_needs_explicit_rates_and_removes_selection(self):
        with self.assertRaises(ValueError):
            transforms.apply(CROSSFEED, [{"name": "null.neutral"}])
        out = transforms.apply(CROSSFEED, [{"name": "null.neutral", "birth_ppm": 30000, "death_ppm": 29000}])
        ids = [r["id"] for r in out["rules"]]
        self.assertNotIn("reproduction.division", ids)
        self.assertNotIn("death.starvation", ids)
        self.assertEqual(self.rule(out, "reproduction.random")[0]["params"]["probability_ppm"], 30000)
        self.assertEqual(self.rule(out, "death.random")[0]["params"]["probability_ppm"], 29000)
        self.assertEqual(self.rule(out, "reproduction.random")[0]["params"]["mutation"], self.rule(CROSSFEED, "reproduction.division")[0]["params"]["mutation"])

    def test_no_mutation_zeroes_every_rate_but_keeps_the_cap(self):
        m = self.rule(transforms.apply(CROSSFEED, [{"name": "null.no_mutation"}]), "reproduction.division")[0]["params"]["mutation"]
        self.assertEqual([m[k] for k in ("point_ppm", "retarget_ppm", "duplicate_ppm", "delete_ppm")], [0, 0, 0, 0])
        self.assertEqual(m["max_genes"], 16)

    def test_no_recycling_touches_every_death_route_and_n1_is_the_composition(self):
        out = transforms.apply(CROSSFEED, [{"name": "null.no_recycling"}])
        self.assertFalse(self.rule(out, "death.starvation")[0]["params"]["recycle"])
        self.assertTrue(self.rule(CROSSFEED, "death.starvation")[0]["params"]["recycle"])
        both = transforms.apply(CROSSFEED, [{"name": "null.no_secretion"}, {"name": "null.no_recycling"}])
        self.assertEqual(self.rule(both, "metabolism.genes")[0]["params"]["release_to"], "sink")
        self.assertFalse(self.rule(both, "death.starvation")[0]["params"]["recycle"])
        bare = {**CROSSFEED, "rules": [r for r in CROSSFEED["rules"] if r["id"] != "death.starvation"]}
        with self.assertRaises(ValueError):
            transforms.apply(bare, [{"name": "null.no_recycling"}])

    def test_neutral_death_inherits_the_recycling_setting(self):
        silent = transforms.apply(CROSSFEED, [{"name": "null.no_recycling"}, {"name": "null.neutral", "birth_ppm": 1, "death_ppm": 1}])
        self.assertFalse(self.rule(silent, "death.random")[0]["params"]["recycle"])

    def test_unknown_transform_and_missing_rule_are_errors(self):
        with self.assertRaises(ValueError):
            transforms.apply(CROSSFEED, [{"name": "null.nonsense"}])
        bare = {**CROSSFEED, "rules": [r for r in CROSSFEED["rules"] if r["id"] != "metabolism.genes"]}
        with self.assertRaises(ValueError):
            transforms.apply(bare, [{"name": "null.no_secretion"}])


class ContainmentNulls(unittest.TestCase):
    def setUp(self):
        self.base = json.loads(json.dumps(CROSSFEED))
        metabolism = [r for r in self.base["rules"] if r["id"] == "metabolism.genes"][0]
        metabolism["params"]["guests_trade_with"] = "host"
        self.base["rules"] += [
            {"id": "containment.share", "version": 1, "stream": 40, "params": {"resources": ["E"], "divisor": 4}},
            {"id": "containment.partition", "version": 1, "stream": 41, "params": {"probability_ppm": 1, "mode": "lineage", "max_guests": 2}},
        ]

    def params(self, cfg, id_):
        return [r["params"] for r in cfg["rules"] if r["id"] == id_]

    def test_no_sharing_cuts_both_exchange_routes_between_guest_and_host(self):
        out = transforms.apply(self.base, [{"name": "null.no_sharing"}])
        self.assertEqual(self.params(out, "containment.share"), [])
        self.assertEqual(self.params(out, "metabolism.genes")[0]["guests_trade_with"], "site")
        self.assertEqual(self.params(out, "containment.partition"), self.params(self.base, "containment.partition"))
        with self.assertRaises(ValueError):
            transforms.apply(CROSSFEED, [{"name": "null.no_sharing"}])

    def test_random_partition_changes_only_the_mode(self):
        out = transforms.apply(self.base, [{"name": "null.random_partition"}])
        self.assertEqual(self.params(out, "containment.partition")[0], {"probability_ppm": 1, "mode": "random", "max_guests": 2})
        self.assertEqual(self.params(self.base, "containment.partition")[0]["mode"], "lineage")
        with self.assertRaises(ValueError):
            transforms.apply(CROSSFEED, [{"name": "null.random_partition"}])


class BondNulls(unittest.TestCase):
    BONDS = tomllib.loads((ROOT / "configs" / "bonds.toml").read_text())

    def changed(self, name):
        """The settings a transform changed, as {key: (before, after)}, checking that nothing else did."""
        before = json.loads(json.dumps(self.BONDS))
        out = transforms.apply(self.BONDS, [{"name": name}])
        self.assertEqual(self.BONDS, before, "the base config is not modified")
        old, new = ([r for r in c["rules"] if r["id"] == "bond.pair"][0]["params"] for c in (before, out))
        diff = {k: (old[k], new[k]) for k in old if old[k] != new[k]}
        new.update(old)
        self.assertEqual(out, before, "only bond.pair's settings differ")
        return diff

    def test_random_bonding_ignores_the_tag_at_the_same_rate(self):
        self.assertEqual(self.changed("null.random_bonding"), {"match": ("tag", "any")})

    def test_no_bond_sharing_only_stops_the_sharing(self):
        self.assertEqual(self.changed("null.no_bond_sharing"), {"share_ppm": (200000, 0)})

    def test_random_bonding_also_replaces_lock_and_key_matching(self):
        lock = tomllib.loads((ROOT / "configs" / "bonds-lock.toml").read_text())
        pair = lambda c: [r for r in c["rules"] if r["id"] == "bond.pair"][0]["params"]
        self.assertEqual(pair(lock)["match"], "complement")
        self.assertEqual(pair(transforms.apply(lock, [{"name": "null.random_bonding"}])), {**pair(lock), "match": "any"})

    def test_without_joint_division_the_joint_world_is_the_bonds_world(self):
        joint = tomllib.loads((ROOT / "configs" / "bonds-joint.toml").read_text())
        self.assertNotEqual(joint, self.BONDS)
        self.assertEqual(transforms.apply(joint, [{"name": "null.no_joint_division"}]), self.BONDS)

    def test_no_bonds_removes_every_bond_rule_and_nothing_else(self):
        joint = tomllib.loads((ROOT / "configs" / "bonds-joint.toml").read_text())
        out = transforms.apply(joint, [{"name": "null.no_bonds"}])
        self.assertEqual([r for r in joint["rules"] if not r["id"].startswith("bond.")], out["rules"])
        self.assertEqual({**joint, "rules": 0}, {**out, "rules": 0})

    def test_nulls_of_selection_and_mutation_reach_joint_division(self):
        joint = tomllib.loads((ROOT / "configs" / "bonds-joint.toml").read_text())
        still = transforms.apply(joint, [{"name": "null.no_mutation"}])
        rates = [r["params"]["mutation"][k] for r in still["rules"] if "mutation" in r["params"] for k in ("point_ppm", "retarget_ppm", "duplicate_ppm", "delete_ppm")]
        self.assertEqual(rates, [0] * 8)
        neutral = {"name": "null.neutral", "birth_ppm": 1, "death_ppm": 1}
        with self.assertRaisesRegex(ValueError, "no_joint_division"):  # partners would still need stocks to divide
            transforms.apply(joint, [neutral])
        transforms.apply(joint, [{"name": "null.no_joint_division"}, neutral])

    def test_a_cull_is_added_with_explicit_settings_only(self):
        cull = {"name": "perturb.cull", "tick": 50, "probability_ppm": 300000, "recycle": True}
        out = transforms.apply(self.BONDS, [cull])
        self.assertEqual(out["rules"][:-1], self.BONDS["rules"])
        added = out["rules"][-1]
        self.assertEqual((added["id"], added["version"], added["params"]), ("shock.cull", 1, {"tick": 50, "probability_ppm": 300000, "recycle": True}))
        self.assertNotIn(added["stream"], [r["stream"] for r in self.BONDS["rules"]])
        for key in ("tick", "probability_ppm", "recycle"):
            with self.assertRaisesRegex(ValueError, "explicit"):
                transforms.apply(self.BONDS, [{k: v for k, v in cull.items() if k != key}])

    def test_all_need_a_bond_rule(self):
        for name in ("null.random_bonding", "null.no_bond_sharing", "null.no_bonds"):
            with self.assertRaisesRegex(ValueError, "bond.pair"):
                transforms.apply(CROSSFEED, [{"name": name}])
        with self.assertRaisesRegex(ValueError, "bond.joint_division"):
            transforms.apply(self.BONDS, [{"name": "null.no_joint_division"}])


class Specs(unittest.TestCase):
    def make(self, extra="", seeds="[1001, 1002, 1003]"):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d, True)
        shutil.copy(ROOT / "configs" / "crossfeed.toml", d / "base.toml")
        text = f'''name = "t"
base_config = "base.toml"
ticks = 10
series_every = 5
threads = 1
seeds = {seeds}
primary_outcome = "entities"
aim = "test"
estimand = "test"
analysis_plan = "test"
[[arms]]
name = "intact"
transforms = []
[[arms]]
name = "N1_x"
transforms = [{{ name = "null.no_secretion" }}]
{extra}'''
        (d / "spec.toml").write_text(text)
        return d / "spec.toml"

    def test_names_that_become_folders_cannot_leave_the_results_folder(self):
        for bad in ('name = "../up"', 'name = "a/b"', 'name = ".hidden"'):
            path = self.make()
            path.write_text(path.read_text().replace('name = "t"', bad))
            with self.assertRaisesRegex(ValueError, "name"):
                spec.load(path)
        path = self.make()
        path.write_text(path.read_text().replace('name = "N1_x"', 'name = "../../x"'))
        with self.assertRaisesRegex(ValueError, "name"):
            spec.load(path)
        loaded, _, base = spec.load(self.make('[[sweeps]]\nname = "a/b"\npath = "world.wrap"\nvalues = [true]'))
        with self.assertRaisesRegex(ValueError, "name"):
            spec.expand(loaded, tomllib.loads(base.read_text()))

    def test_expansion_is_the_full_factorial(self):
        path = self.make('[[sweeps]]\npath = "rules.5.params.divisor"\nvalues = [10, 20]\n[[sweeps]]\npath = "init.founders.0.count"\nvalues = [100, 200, 300]\n')
        s, _, base = spec.load(path)
        runs = spec.expand(s, tomllib.loads(base.read_text()))
        self.assertEqual(len(runs), 2 * 2 * 3 * 3)
        first = runs[0]
        self.assertEqual(first["config"]["init"]["founders"][0]["count"], 100)
        self.assertEqual([r["stream"] for r in first["config"]["rules"] if r["id"] == "decay.fraction"][0], 4)
        self.assertEqual(sorted({r["seed"] for r in runs}), [1001, 1002, 1003])
        self.assertTrue(all(r["config"]["seed"] == r["seed"] for r in runs))

    def test_sweeps_may_only_change_existing_settings(self):
        path = self.make('[[sweeps]]\npath = "rules.5.params.no_such_key"\nvalues = [1]\n')
        s, _, base = spec.load(path)
        with self.assertRaises(ValueError):
            spec.expand(s, tomllib.loads(base.read_text()))
        path = self.make('[[sweeps]]\npath = "rules.99.params.divisor"\nvalues = [1]\n')
        s, _, base = spec.load(path)
        with self.assertRaises(ValueError):
            spec.expand(s, tomllib.loads(base.read_text()))

    def test_a_sweep_may_not_overwrite_what_an_arm_transform_sets(self):
        bonds = tomllib.loads((ROOT / "configs" / "bonds.toml").read_text())
        sweep = {"name": "share", "paths": ["rules.14.params.share_ppm"], "values": [200000, 1000000]}
        null_arm = {"name": "n", "transforms": [{"name": "null.no_bond_sharing"}]}
        s = {"arms": [null_arm], "seeds": [1], "sweeps": [sweep]}
        with self.assertRaises(ValueError) as caught:
            spec.expand(s, bonds)
        self.assertIn("transform", str(caught.exception))
        # an arm whose transforms leave the swept setting alone is fine
        s = {"arms": [{"name": "i", "transforms": []}], "seeds": [1], "sweeps": [sweep]}
        self.assertEqual(len(spec.expand(s, bonds)), 2)

    def test_a_named_sweep_moves_several_settings_together(self):
        path = self.make('[[sweeps]]\nname = "leak"\npaths = ["rules.6.params.reactions.0.leak_ppm", "rules.6.params.reactions.1.leak_ppm"]\nvalues = [7, 9]\n')
        s, _, base = spec.load(path)
        runs = spec.expand(s, tomllib.loads(base.read_text()))
        self.assertEqual(sorted({r["point"] for r in runs}), ["leak=7", "leak=9"])
        reactions = [r for r in runs[0]["config"]["rules"] if r["stream"] == 6][0]["params"]["reactions"]
        self.assertEqual([x["leak_ppm"] for x in reactions], [7, 7])

    def test_registered_specs_cannot_use_exploratory_seeds(self):
        path = self.make(seeds="[1, 2, 3]")
        with self.assertRaises(ValueError) as caught:
            spec.freeze(path)
        self.assertIn("reserved for exploration", str(caught.exception))
        self.assertFalse(spec.frozen_path(path).exists())
        spec.load(path)  # loading (exploratory use) is still allowed

    def test_sweep_paths_reach_into_lists(self):
        cfg = json.loads(json.dumps(CROSSFEED))
        spec.set_path(cfg, "rules.6.params.reactions.0.leak_ppm", 123)
        self.assertEqual([r for r in cfg["rules"] if r["stream"] == 6][0]["params"]["reactions"][0]["leak_ppm"], 123)
        for bad in ("rules.6.params.reactions.9.leak_ppm", "init.founders.3.count", "rules.6.params.reactions.x.leak_ppm"):
            with self.assertRaises(ValueError):
                spec.set_path(cfg, bad, 1)

    def test_missing_fields_and_duplicate_seeds_are_errors(self):
        path = self.make()
        text = path.read_text().replace('analysis_plan = "test"\n', "")
        path.write_text(text)
        with self.assertRaises(ValueError):
            spec.load(path)
        with self.assertRaises(ValueError):
            spec.load(self.make(seeds="[1001, 1001]"))

    def test_freezing_detects_every_kind_of_change(self):
        path = self.make()
        self.assertTrue(spec.verify_frozen(path), "an unfrozen spec is refused")
        spec.freeze(path)
        self.assertEqual(spec.verify_frozen(path), [])
        original = path.read_text()
        path.write_text(original.replace("ticks = 10", "ticks = 11"))
        self.assertIn("the spec has changed since it was frozen", spec.verify_frozen(path))
        path.write_text(original)
        self.assertEqual(spec.verify_frozen(path), [])
        base = path.parent / "base.toml"
        base.write_text(base.read_text().replace("amount = 40", "amount = 41"))
        self.assertIn("the base config has changed since the spec was frozen", spec.verify_frozen(path))


class RegistrationGuards(unittest.TestCase):
    def make(self, seeds="[1001, 1002]", name="t"):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d, True)
        shutil.copy(ROOT / "configs" / "crossfeed.toml", d / "base.toml")
        (d / "spec.toml").write_text(f'''name = "{name}"
base_config = "base.toml"
ticks = 10
series_every = 5
threads = 1
seeds = {seeds}
primary_outcome = "entities"
aim = "test"
estimand = "test"
analysis_plan = "test"
[[arms]]
name = "intact"
transforms = []
''')
        return d

    def test_a_frozen_record_is_never_overwritten_by_a_different_spec(self):
        d = self.make()
        first = spec.freeze(d / "spec.toml")
        self.assertEqual(spec.freeze(d / "spec.toml"), first, "freezing the same spec again changes nothing")
        (d / "spec.toml").write_text((d / "spec.toml").read_text().replace("ticks = 10", "ticks = 11"))
        with self.assertRaisesRegex(ValueError, "already frozen"):
            spec.freeze(d / "spec.toml")
        self.assertEqual(json.loads(spec.frozen_path(d / "spec.toml").read_text())["spec_sha256"], first["spec_sha256"])

    def test_changed_analysis_code_is_detected_after_freezing(self):
        d = self.make()
        spec.freeze(d / "spec.toml")
        self.assertEqual(spec.verify_frozen(d / "spec.toml"), [])
        record = json.loads(spec.frozen_path(d / "spec.toml").read_text())
        record["analysis_sha256"] = "0" * 64
        spec.frozen_path(d / "spec.toml").write_text(json.dumps(record))
        self.assertTrue(any(m.startswith("the analysis code has changed since the spec was frozen") for m in spec.verify_frozen(d / "spec.toml")))

    def test_the_registered_analysis_code_can_be_exported_after_the_code_moves_on(self):
        d = self.make()
        pkg = d / "python" / "evolab"
        shutil.copytree(ROOT / "python" / "evolab", pkg, ignore=shutil.ignore_patterns("__pycache__"))
        git = lambda *a: subprocess.run(["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)
        git("init", "-q")
        git("add", ".")
        git("commit", "-qm", "registered")
        record = spec.freeze(d / "spec.toml", package=pkg)
        self.assertIsNotNone(record["analysis_commit"])
        git("add", ".")
        git("commit", "-qm", "freeze record")
        (pkg / "stats.py").write_text((pkg / "stats.py").read_text() + "\n# later change\n")
        git("commit", "-qam", "analysis moves on")
        self.assertNotEqual(spec.analysis_sha256(pkg), record["analysis_sha256"])
        out = spec.export_analysis(d / "spec.toml", d / "export", package=pkg)
        self.assertEqual(spec.analysis_sha256(out / "evolab"), record["analysis_sha256"])

    def test_an_export_that_does_not_match_the_recorded_hash_is_refused(self):
        d = self.make()
        pkg = d / "python" / "evolab"
        shutil.copytree(ROOT / "python" / "evolab", pkg, ignore=shutil.ignore_patterns("__pycache__"))
        git = lambda *a: subprocess.run(["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)
        git("init", "-q")
        git("add", ".")
        git("commit", "-qm", "registered")
        spec.freeze(d / "spec.toml", package=pkg)
        fp = spec.frozen_path(d / "spec.toml")
        record = json.loads(fp.read_text())
        record["analysis_sha256"] = "0" * 64
        fp.write_text(json.dumps(record))
        with self.assertRaisesRegex(ValueError, "not the recorded"):
            spec.export_analysis(d / "spec.toml", d / "export", package=pkg)

    def test_a_dirty_analysis_tree_records_no_commit(self):
        d = self.make()
        pkg = d / "python" / "evolab"
        shutil.copytree(ROOT / "python" / "evolab", pkg, ignore=shutil.ignore_patterns("__pycache__"))
        subprocess.run(["git", "-C", str(d), "init", "-q"], check=True)
        self.assertIsNone(spec.freeze(d / "spec.toml", package=pkg)["analysis_commit"], "nothing committed yet")

    def test_exploratory_runs_may_not_use_registered_seeds(self):
        d = self.make()
        with self.assertRaisesRegex(SystemExit, "reserved for registered"):
            runner.run_experiment(d / "spec.toml", d / "out", 1, exploratory=True)
        self.assertFalse((d / "out").exists())

    def test_results_folders_are_never_reused(self):
        d = self.make(seeds="[1, 2]")
        (d / "out" / "t").mkdir(parents=True)
        (d / "out" / "t" / "experiment.json").write_text("{}")
        with self.assertRaisesRegex(SystemExit, "already holds results"):
            runner.run_experiment(d / "spec.toml", d / "out", 1, exploratory=True)

    def test_leftover_raw_observations_are_cleared_before_a_run(self):
        out = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, out, True)
        (out / "obs").mkdir()
        (out / "obs" / "window-old.csv").write_text("x")
        runner.clear_run_folder(out)
        self.assertFalse((out / "obs").exists())


class Analysis(unittest.TestCase):
    rows = [{"arm": a, "point": "base", "seed": str(s), "entities": str(v)}
            for a, vals in {"intact": [10, 20, 30, 40, 50], "N1_x": [5, 5, 5, 5, 5]}.items() for s, v in enumerate(vals)]

    def test_describe(self):
        d = analysis.describe([1, 2, 3, 4, 5])
        self.assertEqual((d["n"], d["mean"], d["median"], d["min"], d["max"], d["q1"], d["q3"]), (5, 3, 3, 1, 5, 2, 4))
        self.assertAlmostEqual(d["sd"], 1.5811388, places=6)
        self.assertEqual(analysis.describe([7])["sd"], 0.0)

    def test_construct_check_flags_the_failure_modes(self):
        ok = analysis.construct_check(self.rows, "entities")
        self.assertTrue(all(o for o, _ in ok) is False, "the constant N1 arm is reported")
        self.assertTrue(any("identical across all seeds" in m for _, m in ok))
        constant = [{**r, "entities": "7"} for r in self.rows]
        self.assertFalse(analysis.construct_check(constant, "entities")[0][0])
        few = [r for r in self.rows if r["seed"] in ("0", "1")]
        self.assertFalse(dict((m.split(":")[0], o) for o, m in analysis.construct_check(few, "entities"))["seeds per cell"])
        no_null = [r for r in self.rows if r["arm"] == "intact"]
        self.assertTrue(any(not o and "null-world" in m for o, m in analysis.construct_check(no_null, "entities")))


@unittest.skipUnless(LAB.exists(), "needs `cargo build --release`")
class EndToEnd(unittest.TestCase):
    def test_run_is_reproducible_and_null_world_differs(self):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d, True)
        cfg = json.loads(json.dumps(CROSSFEED))
        cfg["world"]["width"] = cfg["world"]["height"] = 16
        cfg["init"]["founders"][0]["count"] = 80
        (d / "base.toml").write_text(toml_out.dumps(cfg))
        (d / "spec.toml").write_text('''name = "e2e"
base_config = "base.toml"
ticks = 150
series_every = 3
threads = 1
seeds = [1001, 1002]
primary_outcome = "entities"
aim = "test"
estimand = "test"
analysis_plan = "test"
[[arms]]
name = "intact"
transforms = []
[[arms]]
name = "N1_no_interaction"
transforms = [{ name = "null.no_secretion" }, { name = "null.no_recycling" }]
''')
        os.environ["LAB_BIN"] = str(LAB)
        self.addCleanup(os.environ.pop, "LAB_BIN", None)
        with self.assertRaises(SystemExit):
            runner.run_experiment(d / "spec.toml", d / "out", 2)  # unfrozen: refused
        spec.freeze(d / "spec.toml")
        first = runner.run_experiment(d / "spec.toml", d / "out1", 2)
        second = runner.run_experiment(d / "spec.toml", d / "out2", 3)
        a, b = analysis.load_summary(first), analysis.load_summary(second)
        self.assertEqual(len(a), 4)
        self.assertEqual([r["final_sha256"] for r in a], [r["final_sha256"] for r in b], "same spec, same hashes, whatever the parallelism")
        self.assertEqual(len({r["final_sha256"] for r in a}), 4, "arms and seeds all differ")
        meta = json.loads((first / "experiment.json").read_text())
        self.assertTrue(meta["registered"])

        n1 = (first / "N1_no_interaction" / "base" / "seed-1001" / "series.csv").read_text().splitlines()
        self.assertGreater(len(n1), 10)
        self.assertNotEqual(by_arm_hash(a, "intact"), by_arm_hash(a, "N1_no_interaction"), "removing the channels changes the trajectory")

        def site_b(arm):
            lines = (first / arm / "base" / "seed-1001" / "series.csv").read_text().splitlines()
            col = lines[0].split(",").index("site_B")
            return [int(line.split(",")[col]) for line in lines[1:]]

        # B is created only by conversion inside entities and reaches a site only by secretion or by an entity's death.
        # With both switched off (the full N1), no B can ever be on a site.
        self.assertEqual(set(site_b("N1_no_interaction")), {0}, "full N1: no transfer of B between entities")
        self.assertGreater(max(site_b("intact")), 0, "the intact world does put B on sites")


@unittest.skipUnless(LAB.exists(), "needs `cargo build --release`")
class AnalysisVersion(unittest.TestCase):
    def test_the_hash_follows_the_analysis_code_and_ignores_line_endings(self):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d, True)
        (d / "b.py").write_bytes(b"x = 1\n")
        (d / "a.py").write_bytes(b"y = 2\n")
        first = runner.source_hash(d)
        self.assertRegex(first, r"^[0-9a-f]{64}$")
        (d / "a.py").write_bytes(b"y = 2\r\n")
        (d / "notes.txt").write_text("not code")
        self.assertEqual(runner.source_hash(d), first)
        (d / "a.py").write_bytes(b"y = 3\n")
        self.assertNotEqual(runner.source_hash(d), first)


class ObservedExperiment(unittest.TestCase):
    def test_observed_runs_are_analysed_summarised_and_cleaned_up(self):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d, True)
        cfg = tomllib.loads((ROOT / "configs" / "positive-control.toml").read_text())
        cfg["world"]["width"] = cfg["world"]["height"] = 12
        for founder in cfg["init"]["founders"]:
            founder["count"] = 94
        (d / "base.toml").write_text(toml_out.dumps(cfg))
        (d / "spec.toml").write_text('''name = "obs"
base_config = "base.toml"
ticks = 200
series_every = 100
threads = 1
seeds = [1, 2]
primary_outcome = "dependent_fraction"
aim = "test"
estimand = "test"
analysis_plan = "test"
[observe]
window = 20
count = 3
flux_radius = 1
contact_radius = 0
min_share = 0.05
min_fraction = 0.05
permutations = 5
shuffle_seed = 1
counterfactual_pairs = 3
counterfactual_ticks = 60
max_flux_pairs = 1000000
keep_raw = false
[[arms]]
name = "intact"
transforms = []
''')
        os.environ["LAB_BIN"] = str(LAB)
        self.addCleanup(os.environ.pop, "LAB_BIN", None)
        root = runner.run_experiment(d / "spec.toml", d / "out", 2, exploratory=True)
        rows = analysis.load_summary(root)
        self.assertEqual(len(rows), 2)
        self.assertEqual(json.loads((root / "experiment.json").read_text())["analysis_sha256"], runner.source_hash())
        for row in rows:
            self.assertEqual(float(row["dependent_fraction"]), 1.0)
            self.assertEqual(float(row["complementary"]), 1.0)
            self.assertGreater(float(row["cross_supply_share"]), 0.3)
            self.assertGreater(int(float(row["pairs_tested"])), 0)
            self.assertEqual(int(float(row["windows"])), 3)
        run_dir = root / "intact" / "base" / "seed-1"
        self.assertTrue((run_dir / "metrics.json").exists() and (run_dir / "windows.csv").exists())
        self.assertFalse((run_dir / "obs").exists(), "raw observations are removed unless asked for")
        again = analysis.load_summary(runner.run_experiment(d / "spec.toml", d / "out2", 1, exploratory=True))
        self.assertEqual(rows, again, "the analysis is deterministic")


def by_arm_hash(rows, arm):
    return [r["final_sha256"] for r in rows if r["arm"] == arm and r["seed"] == "1001"][0]


if __name__ == "__main__":
    unittest.main()
