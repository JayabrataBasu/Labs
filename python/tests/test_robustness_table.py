"""The declared-choice table of the robustness study (DR-032, docs/dossiers/research/choice-table.md).

It is data, not code: experiments/robustness/choice-table.toml. These tests pin its structure and the universe counts the
design document quotes, so the table cannot drift from the document silently, and check the loader rejects malformed tables."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))

from evolab import robustness  # noqa: E402

TABLE = ROOT / "experiments" / "robustness" / "choice-table.toml"

MINIMAL = """
version = 1
[[claim]]
id = "X1"
paper = "p"
wording = "w"
[[factor]]
id = "f.a"
paper = "p"
claims = ["X1"]
class = "core"
sources = ["A:1"]
[[factor.level]]
name = "one"
status = "ready"
[[factor.level]]
name = "two"
status = "ready"
"""


def load_text(text):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "t.toml"
        path.write_text(text)
        return robustness.load(path)


class TheShippedTable(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = robustness.load(TABLE)

    def test_universe_counts_match_the_design_document(self):
        got = {c: self.table.universes(c) for c in self.table.claim_ids()}
        self.assertEqual(got, {"L1": 4, "L3": 256, "C1": 32, "C2": 32, "G1": 64, "G2": 2048, "M1": 32, "M2": 64, "F1": 8, "F2": 16})

    def test_every_claim_has_one_sentence_wording_and_a_core_factor(self):
        for claim in self.table.claims:
            self.assertTrue(claim["wording"].strip().endswith("."), claim["id"])
            self.assertGreaterEqual(self.table.universes(claim["id"]), 2, claim["id"])

    def test_the_two_demoted_choices_are_not_core(self):
        classes = {f["id"]: f["class"] for f in self.table.factors}
        self.assertEqual(classes["lev.interaction_set"], "stress")
        self.assertEqual(classes["lev.genetic_load"], "stress")

    def test_every_factor_names_its_reader_sources(self):
        for f in self.table.factors:
            self.assertTrue(f["sources"], f["id"])

    def test_hash_is_the_file_hash_and_stable(self):
        import hashlib
        self.assertEqual(self.table.sha256, hashlib.sha256(TABLE.read_bytes()).hexdigest())

    def test_gaps_lists_engine_and_unaudited_levels_only(self):
        gaps = self.table.gaps()
        self.assertTrue(gaps)
        self.assertTrue(all(status in ("engine", "unaudited") for _, _, status in gaps))
        self.assertEqual([g for g in gaps if g[2] == "unaudited"], [], "the audit of core levels against the code is complete")
        ready = {(f["id"], lv["name"]) for f in self.table.factors for lv in f["level"] if lv["status"] == "ready"}
        self.assertFalse(ready & {(f, n) for f, n, _ in gaps})


class TheLoaderRejectsMalformedTables(unittest.TestCase):
    def test_minimal_table_loads(self):
        self.assertEqual(load_text(MINIMAL).universes("X1"), 2)

    def test_duplicate_factor_id(self):
        extra = MINIMAL.split("[[factor]]")[1]
        with self.assertRaisesRegex(ValueError, "duplicate factor"):
            load_text(MINIMAL + "[[factor]]" + extra)

    def test_core_factor_needs_two_levels(self):
        bad = MINIMAL.replace('[[factor.level]]\nname = "two"\nstatus = "ready"\n', "")
        with self.assertRaisesRegex(ValueError, "core factor .* at least two levels"):
            load_text(bad)

    def test_fixed_factor_needs_exactly_one_level(self):
        with self.assertRaisesRegex(ValueError, "fixed factor .* exactly one level"):
            load_text(MINIMAL.replace('class = "core"', 'class = "fixed"'))

    def test_unknown_claim_reference(self):
        with self.assertRaisesRegex(ValueError, "unknown claim"):
            load_text(MINIMAL.replace('claims = ["X1"]', 'claims = ["Z9"]'))

    def test_unknown_status(self):
        with self.assertRaisesRegex(ValueError, "status"):
            load_text(MINIMAL.replace('status = "ready"', 'status = "maybe"', 1))

    def test_unknown_class(self):
        with self.assertRaisesRegex(ValueError, "class"):
            load_text(MINIMAL.replace('class = "core"', 'class = "wild"'))

    def test_duplicate_level_name(self):
        with self.assertRaisesRegex(ValueError, "duplicate level"):
            load_text(MINIMAL.replace('name = "two"', 'name = "one"'))

    def test_analysis_factor_levels_must_be_analysis_status(self):
        with self.assertRaisesRegex(ValueError, "analysis factor"):
            load_text(MINIMAL.replace('class = "core"', 'class = "analysis"'))

    def test_factor_without_sources(self):
        with self.assertRaisesRegex(ValueError, "sources"):
            load_text(MINIMAL.replace('sources = ["A:1"]', "sources = []"))


if __name__ == "__main__":
    unittest.main()
