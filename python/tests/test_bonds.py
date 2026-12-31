"""Bond statistics, checked against hand-computed windows (DR-027)."""
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))

from evolab import bonds, capability, data, metrics  # noqa: E402
from evolab.data import Entity, Gene, Window  # noqa: E402

E, A, B, C = range(4)
# A enters from outside; B and C are needed to divide, E to live. B and C leak, E does not.
CHEM = capability.Chemistry(((A, B, 200000), (A, C, 200000), (A, E, 0)), frozenset({E, B, C}), frozenset({A}))


def genome(builds, takes):
    genes = [Gene("uptake", A, A, None, 0, 9), Gene("convert", A, E, None, 0, 9)]
    genes += [Gene("convert", A, r, None, 0, 9) for r in builds] + [Gene("uptake", r, r, None, 0, 9) for r in takes]
    return tuple(genes)


B_MAKER = genome([B], [C])  # depends on C
C_MAKER = genome([C], [B])  # depends on B
B_ONLY = genome([B], [])  # lacks C but has no gene to take it up
C_ONLY = genome([C], [])
ALL = genome([B, C], [B, C])


def window(genomes_by_site, bonds_, deaths=(), start=100, end=120):
    entities, i = {}, 0
    for site, genomes in genomes_by_site.items():
        for g in genomes:
            entities[i] = Entity(i, site, None, 0, (1, 1, 1, 1), g)
            i += 1
    return Window(start, end, 3, 3, True, ["E", "A", "B", "C"], entities, entities, [], [], list(deaths), list(bonds_))


class BondMeasures(unittest.TestCase):
    def measure(self, *args, **kw):
        return bonds.measure(window(*args, **kw), CHEM)

    def test_counts_fraction_and_durations(self):
        out = self.measure({0: [ALL] * 5}, [(0, 1, 99, None), (2, 3, 115, None), (7, 8, 90, 110), (0, 9, 101, 103)], deaths=[(110, 8), (103, 50)])
        self.assertEqual((out["bonds"], out["bonded_fraction"]), (2, 4 / 5))
        # Window ticks are 100 to 119: a bond formed in tick 99 is 20 ticks old after tick 119, one from 115 is 4.
        self.assertEqual(out["bond_mean_age"], 12)
        self.assertEqual((out["bonds_ended"], out["bond_mean_lifetime"]), (2, 11))
        self.assertEqual(out["bond_ended_by_death"], 1 / 2, "8 died in the tick its bond ended; 50 was in no bond")

    def test_complementary_means_each_depends_on_what_the_other_builds(self):
        share = lambda g, h: self.measure({0: [g, h]}, [(0, 1, 100, None)])["bond_complementary"]
        self.assertEqual(share(B_MAKER, C_MAKER), 1)
        self.assertEqual(share(B_MAKER, B_MAKER), 0)
        self.assertEqual(share(B_MAKER, ALL), 0, "one-sided dependence is not complementary")
        self.assertEqual(share(ALL, ALL), 0)

    def test_partners_without_uptake_genes_are_complementary_only_in_the_lacking_sense(self):
        out = self.measure({0: [B_ONLY, C_ONLY]}, [(0, 1, 100, None)])
        self.assertEqual((out["bond_complementary"], out["bond_complementary_lacking"]), (0, 1))
        out = self.measure({0: [B_MAKER, C_MAKER]}, [(0, 1, 100, None)])
        self.assertEqual(out["bond_complementary_lacking"], 1)
        self.assertEqual(self.measure({0: [B_ONLY, ALL]}, [(0, 1, 100, None)])["bond_complementary_lacking"], 0)

    def test_the_base_rate_counts_every_pair_sharing_a_site_bonded_or_not(self):
        # Site 0: three pairs, two of them complementary. Site 1: one pair, not. Across sites: none counted.
        out = self.measure({0: [B_MAKER, C_MAKER, C_MAKER], 1: [B_MAKER, B_MAKER]}, [(0, 1, 100, None)])
        self.assertEqual((out["bond_complementary"], out["cosite_complementary"], out["cosite_complementary_lacking"]), (1, 2 / 4, 2 / 4))

    def test_what_cannot_be_measured_is_missing_not_zero(self):
        alone = self.measure({0: [ALL]}, [])
        self.assertEqual((alone["bonds"], alone["bonded_fraction"], alone["bonds_ended"]), (0, 0, 0))
        for key in ("bond_mean_age", "bond_mean_lifetime", "bond_ended_by_death", "bond_complementary", "bond_complementary_lacking", "cosite_complementary"):
            self.assertIsNone(alone[key], key)
        self.assertIsNone(self.measure({}, [])["bonded_fraction"], "an extinct population has no bonded fraction")


class Plumbing(unittest.TestCase):
    SETTINGS = {"flux_radius": 1, "contact_radius": 0, "min_share": 0.05, "min_fraction": 0.05, "permutations": 2, "shuffle_seed": 1, "max_flux_pairs": 0}

    def run_dir(self, bond_rows):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        w = Path(d.name) / "obs" / "window-0000000100-0000000120"
        w.mkdir(parents=True)
        table = "id,site,x,y,mother,born,host,genes,stock_0,stock_1,stock_2,stock_3,genome\n0,0,0,0,,0,,0,1,1,1,1,\n1,0,0,0,,0,,0,1,1,1,1,\n"
        for name, text in {"entities-start.csv": table, "entities-end.csv": table, "flows.csv": "h\n", "births.csv": "h\n", "deaths.csv": "h\n",
                           "meta.json": '{"start":100,"end":120,"width":3,"height":3,"wrap":true,"resources":["E","A","B","C"]}'}.items():
            (w / name).write_text(text)
        if bond_rows is not None:
            (w / "bonds.csv").write_text("a,b,formed,ended\n" + bond_rows)
        return d.name, w

    def test_bond_files_are_read_and_may_be_absent_in_older_windows(self):
        _, w = self.run_dir("0,1,99,110\n0,1,112,\n")
        self.assertEqual(list(data.read_window(w).bonds), [(0, 1, 99, 110), (0, 1, 112, None)])
        _, w = self.run_dir(None)
        self.assertEqual(list(data.read_window(w).bonds), [])

    def test_bond_measures_appear_only_in_worlds_with_a_bond_rule(self):
        d, _ = self.run_dir("0,1,112,\n")
        with_rule = tomllib.loads((ROOT / "configs" / "bonds.toml").read_text())
        without = tomllib.loads((ROOT / "configs" / "blackqueen-symmetric.toml").read_text())
        rows, summary = metrics.analyse_run(d, with_rule, self.SETTINGS)
        self.assertEqual((rows[0]["bonded_fraction"], summary["bond_mean_age"]), (1, 7))
        old_rows, old_summary = metrics.analyse_run(d, without, self.SETTINGS)
        self.assertFalse([k for k in old_summary if "bond" in k or "cosite" in k], "older worlds keep their columns")
        self.assertEqual({k: v for k, v in rows[0].items() if k in old_rows[0]}, old_rows[0], "and bonds change no other measure")


if __name__ == "__main__":
    unittest.main()
