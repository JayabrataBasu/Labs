"""Fast deterministic regression checks for scripts/sensitivity_firm.py (docs/engines/firm-sensitivity.md).

1. With every flag at its production value each scratch variant reproduces the production rule exactly (same state hash).
2. Each alternative setting of a declared choice gives a pinned state hash, and differs from the baseline where the study found it can.
3. Choices the study found to be null by construction stay null (rank_raw on one landscape).
4. The bootstrap helper is deterministic.
The variants live in scripts/ and are scratch copies; production rules are untouched."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))

import sensitivity_firm as S  # noqa: E402
from evolab.engines.firm import engine as fe  # noqa: E402
from evolab.engines.firm import world as W  # noqa: E402


def state_hash(rules, enum=False, firms=6, n=8, k=3, seed=7, ticks=20, bits=16, neighbours="successive"):
    W.CONTRIBUTION_BITS = bits
    try:
        e = fe.Engine(S.cfg(seed, firms, n, k, neighbours, rules, enum))
        for _ in range(ticks):
            e.step()
        return e.state_hash()
    finally:
        W.CONTRIBUTION_BITS = 16


def prod(id_, stream, **p):
    return S.rule(id_, stream, **p)


# cog_* pins re-pinned 2027-01-02 after selection added per-firm search-mode flags to the cognitive rule's state bytes (forms unchanged).
PINS = {
    "local_asc": "3928a2397d377d5bb4ab2488dfb3b105a23e4df783a605b7eef9ad1a1ab889e6",
    "local_desc": "609e4bfb1aa00bbf37e1b1cd796320477afac3cb7c250a886152b65adb9ca7fe",
    "local_weak": "7e7d8cbfb7cf69ad8d883db18ae41f2f74adac98d038ead84e28fc37e8a372ce",
    "local_climb": "ea2adc5847c39447b826d6b20b05ac93ffb056a22a61b112393192d8822aca91",
    "cog_rep_first": "063b7b7950d1dd8a0222db0aaee5ec16f2fc7dba382ac93e47ba425ee861184a",
    "cog_rep_spread": "10c3ae69a6663d1e4afbdd91bda47f8ca09e81e408de5b391d7fec1d8f3fdb07",
    "cog_order_asc": "3ff65c6ee692e1f98025a919f4c8b6ab44b28a78749fb487320e11d424c78ba4",
    "cog_tick1_trial": "bc8ac638eec69e693611b618c149e233f2cec16c82d05afebf4a614eb8d9f58c",
    "cog_baseline": "f981914261fdebcb8c7300e6b8af9860dafcefb731d345b7df32112bb95210a3",
    "asp_baseline": "1e773f848365a50ad6336a5fae9f3c86d76e81bb1ab6fb028f8763f86adda911",
    "asp_init_zero": "d37ae1594fb35247d2a682802b8e2a9922ca8ce65f69e06e7e752b573b3e5a9e",
    "asp_init_mean": "4657efa471811eb97aff3f5d6befb2000246dded0abbcc6040a3301f984bc38f",
    "asp_init_max": "3eabed5264f5d6c49016088fe29cff3fe5b1be0b3b772ac0b804cc597e65d20e",
    "asp_tie_above": "c3bbe625dd081491c2ff67fa87e4404ca66234d3445f0df3a3e484d757e6e165",
    "asp_social_sequential": "53153329425d88b82ce5e939136e3da112a58e8bf334fa2e744e6fd48a64afeb",
    "imit_base_s5": "91d53bc3500fbd3632667c33829565f13d353fb478c9ea9a95e9564f5d2ef48a",
    "imit_template_sequential": "d7ba0c1423f95b857cfce143284c5eca44887dc7665ac7a50e31b8af8f952668",
    "imit_practices_lowest": "3ea9a94b0ee3631c2853195de337c63dda14d3965292831defb15c9101d5100c",
    "imit_base_b2": "6560ff38554d8295fdcf060ee152ee297e4e629ed243d5ea1c6fa2bf588951e4",
    "imit_best_ties_high_b2": "dcafc62f238d105b55a33e0035e602f9ce229d3ed59a47c38d6c0d9e6233cd73",
    "imit_local_ties_high_b2": "afeae06bcf61297e6ecda47569c23abd0ef0328e38025a4837c715532613cb42",
    "imit_local_ties_random_b2": "a6880e117edb580a303817aad8cff858c88519ca94ae3271b00aa3dd3f12b9d7",
    "local_base_b2": "6295784d8f7f12d61b92dad7babcd99066a21c9aa3b2048990e61e2b400666ad",
    "local_weak_b2": "7c4b0bb1c261a947a2d5a3b456225f264c08ee0847e7b2670a454a1234252d7c",
}
IMIT = dict(firms=5, n=10, k=2, ticks=60)


class Equivalence(unittest.TestCase):
    """Defaults of every variant are the production mechanism."""

    def test_local(self):
        jump = prod("search.long_jump", 2, probability_ppm=200000)
        self.assertEqual(state_hash([S.local_rule(1), jump]), state_hash([prod("search.local", 1), jump]))

    def test_imitate(self):
        for seed in (1, 5):
            self.assertEqual(state_hash([S.imitate_rule(3)], True, seed=seed, **IMIT),
                             state_hash([prod("search.local_then_imitate", 1, beta=3, targeting="nondiscriminant")], True, seed=seed, **IMIT))

    def test_cognitive(self):
        p = dict(n1=3, joint_firms=3, clones=1, constrained=1, choice="argmax", extra_first_trials=0)
        self.assertEqual(state_hash([S.cognitive_rule(joint_firms=3)]), state_hash([prod("search.cognitive_experiential", 1, **p)]))

    def test_aspiration(self):
        p = dict(memory_ppm=800000, social_ppm=500000, below_ppm=1000000, above_ppm=100000)
        self.assertEqual(state_hash([S.aspiration_rule(500000, 1000000, 100000)]), state_hash([prod("search.aspiration", 2, **p)]))


class Pinned(unittest.TestCase):
    def check(self, key, value):
        self.assertEqual(value, PINS[key], key)

    def test_local_variants(self):
        for name, over in (("asc", {"order": "asc"}), ("desc", {"order": "desc"}), ("weak", {"accept": "weak"}), ("climb", {"per_tick": 0})):
            h = state_hash([S.local_rule(**over)])
            self.check(f"local_{name}", h)
        self.assertNotEqual(PINS["local_asc"], PINS["local_desc"])
        self.assertEqual(PINS["local_weak"], state_hash([S.local_rule()]))      # no exact tie at 16 bits in this run: weak = strict

    def test_cognitive_variants(self):
        self.check("cog_baseline", state_hash([S.cognitive_rule(joint_firms=3)]))
        for name, over in (("rep_first", {"rep": "first"}), ("rep_spread", {"rep": "spread"}), ("order_asc", {"order": "asc"}), ("tick1_trial", {"tick1_trial": 1})):
            self.check(f"cog_{name}", state_hash([S.cognitive_rule(joint_firms=3, **over)]))
            self.assertNotEqual(PINS[f"cog_{name}"], PINS["cog_baseline"])
        # tie rule: identical to baseline here (no exact tie among 8 points in this run); the flat-landscape behaviour is production-tested
        self.assertEqual(state_hash([S.cognitive_rule(joint_firms=3, tie="high")]), PINS["cog_baseline"])

    def test_aspiration_variants(self):
        self.check("asp_baseline", state_hash([S.aspiration_rule(500000, 1000000, 100000)]))
        for name, over in (("init_zero", {"init": "zero"}), ("init_mean", {"init": "mean"}), ("init_max", {"init": "max"}), ("tie_above", {"tie": "above"}), ("social_sequential", {"social_read": "sequential"})):
            h = state_hash([S.aspiration_rule(500000, 1000000, 100000, **over)])
            self.check(f"asp_{name}", h)
            self.assertNotEqual(h, PINS["asp_baseline"])

    def test_imitation_variants(self):
        self.check("imit_base_s5", state_hash([S.imitate_rule(3)], True, seed=5, **IMIT))
        for name, over in (("template_sequential", {"template": "sequential"}), ("practices_lowest", {"practices": "lowest"})):
            h = state_hash([S.imitate_rule(3, **over)], True, seed=5, **IMIT)
            self.check(f"imit_{name}", h)
            self.assertNotEqual(h, PINS["imit_base_s5"])

    def test_tie_choices_at_coarse_resolution(self):
        """With 2-bit contributions exact ties are common, so the tie rules bite; at 16 bits they essentially never do (see the study)."""
        self.check("imit_base_b2", state_hash([S.imitate_rule(3)], True, seed=2, bits=2, **IMIT))
        for name, over in (("best_ties_high", {"best_ties": "high"}), ("local_ties_high", {"local_ties": "high"}), ("local_ties_random", {"local_ties": "random"})):
            h = state_hash([S.imitate_rule(3, **over)], True, seed=2, bits=2, **IMIT)
            self.check(f"imit_{name}_b2", h)
            self.assertNotEqual(h, PINS["imit_base_b2"])
        self.check("local_base_b2", state_hash([S.local_rule()], seed=3, bits=2))
        self.check("local_weak_b2", state_hash([S.local_rule(accept="weak")], seed=3, bits=2))

    def test_rank_raw_is_null_on_one_landscape(self):
        for bits in (16, 2):
            self.assertEqual(state_hash([S.imitate_rule(3, rank="raw")], True, seed=2, bits=bits, **IMIT), state_hash([S.imitate_rule(3)], True, seed=2, bits=bits, **IMIT))

    def test_resolution_restored(self):
        state_hash([S.local_rule()], bits=2)
        self.assertEqual(W.CONTRIBUTION_BITS, 16)


class Bootstrap(unittest.TestCase):
    def test_deterministic_and_brackets_mean(self):
        xs = [float(i % 7 - 3) for i in range(60)]
        a, b = S.boot_ci(xs), S.boot_ci(xs)
        self.assertEqual(a, b)
        self.assertLess(a[0], sum(xs) / len(xs) + 1e-9)
        self.assertGreater(a[1], sum(xs) / len(xs) - 1e-9)

    def test_paired_difference(self):
        a = {1: {"5": {"perf": 1.0}}, 2: {"5": {"perf": 2.0}}}
        b = {1: {"5": {"perf": 1.5}}, 2: {"5": {"perf": 2.5}}}
        m, lo, hi, _ = S.paired(a, b, [1, 2], S.metric("perf", 5))
        self.assertEqual((m, lo, hi), (0.5, 0.5, 0.5))


if __name__ == "__main__":
    unittest.main()
