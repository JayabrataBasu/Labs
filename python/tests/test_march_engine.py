"""Tests for the March engine (DR-031): an independently written reference (plain lists, dicts, Fractions) must give the same trajectory;
known-answer constructions for every declared choice; sensitivity of each declared choice; determinism; strict configs; the experiment layer."""
import copy
import csv
import itertools
import json
import math
import shutil
import sys
import tempfile
import tomllib
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evolab.engines import philox
from evolab.engines.march import engine as me
from evolab.engines.march import world

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_VARIANT = {"knowledge_measure": "net", "zero_votes": "random", "member_update": "two_step", "k_when_code_zero": "margin", "env_timing": "end", "zero_score": "stored"}
TEXT_VARIANT = {"knowledge_measure": "count", "zero_votes": "abstain", "member_update": "one_step", "k_when_code_zero": "margin", "env_timing": "end", "zero_score": "stored"}


def config(m=8, n=10, seed=1, p1=300_000, p1_fast=900_000, fast=0, p2=500_000, p3=0, p4=0, **variant):
    return {"engine": "march", "seed": seed,
            "world": {"m": m, "n": n, "p1_slow_ppm": p1, "p1_fast_ppm": p1_fast, "fast_count": fast, "p2_ppm": p2, "p3_ppm": p3, "p4_ppm": p4},
            "variant": {**DEFAULT_VARIANT, **variant}}


class Reference:
    """Written from the declared rules (`engines/march/__init__.py` items 1-9), not from world.py. Plain lists and dicts, exact Fractions for
    probabilities, k computed as the footnote's "differ minus do not differ" for a nonzero code. It shares only the Philox function."""

    def __init__(self, cfg):
        self.cfg, self.seed = cfg, cfg["seed"]
        w, self.v = cfg["world"], cfg["variant"]
        self.m, self.n, self.w = w["m"], w["n"], w
        self.members = {i: {"p1": w["p1_fast_ppm"] if i < w["fast_count"] else w["p1_slow_ppm"]} for i in range(self.n)}
        self.reality = [1 if self.u(0, 0, 0, j) >= 2 ** 31 else -1 for j in range(self.m)]
        for i in range(self.n):
            self.members[i]["b"] = [(self.u(0, 0, i + 1, j) * 3) // 2 ** 32 - 1 for j in range(self.m)]
        self.code = [0] * self.m

    def u(self, stream, tick, subject, j):
        return philox.draw(self.seed, stream, tick, subject, j // 4)[j % 4]

    def chance(self, x, ppm):
        return Fraction(x, 2 ** 32) < Fraction(ppm, 10 ** 6)

    def score(self, b):
        if self.v["knowledge_measure"] == "net":
            return sum(x * r for x, r in zip(b, self.reality))
        return sum(1 for x, r in zip(b, self.reality) if x == r)

    def learn(self, t):
        before = {i: list(mem["b"]) for i, mem in self.members.items()}
        code0 = list(self.code)
        put = {}
        for i in before:
            put[i] = [x if (x != 0 or self.v["zero_votes"] == "abstain") else (1 if self.u(3, t, i, j) >= 2 ** 31 else -1) for j, x in enumerate(before[i])]
        judged = put if self.v["zero_score"] == "randomized" else before
        group = [i for i in before if self.score(judged[i]) > self.score(code0)]
        for j in range(self.m):
            votes = [put[i][j] for i in group]
            pos, neg = votes.count(1), votes.count(-1)
            if pos == neg:
                continue
            majority = 1 if pos > neg else -1
            if code0[j] == majority:
                continue
            if code0[j] != 0:
                k = sum(1 for x in votes if x not in (0, code0[j])) - sum(1 for x in votes if x == code0[j])
            else:
                k = pos + neg if self.v["k_when_code_zero"] == "voters" else abs(pos - neg)
            assert k >= 1
            if Fraction(self.u(2, t, 0, j), 2 ** 32) < 1 - Fraction(10 ** 6 - self.w["p2_ppm"], 10 ** 6) ** k:
                self.code[j] = majority
        for i, mem in self.members.items():
            for j in range(self.m):
                c = code0[j]
                if c and self.chance(self.u(1, t, i, j), mem["p1"]):
                    b = before[i][j]
                    mem["b"][j] = c if self.v["member_update"] == "one_step" else {0: c, -c: 0, c: c}[b]

    def environment(self, t):
        for i, mem in self.members.items():
            if self.chance(self.u(4, t, i, 0), self.w["p3_ppm"]):
                mem["b"] = [(self.u(5, t, i, j) * 3) // 2 ** 32 - 1 for j in range(self.m)]
        for j in range(self.m):
            if self.chance(self.u(6, t, 0, j), self.w["p4_ppm"]):
                self.reality[j] *= -1

    def step(self, t):
        for phase in (["environment", "learn"] if self.v["env_timing"] == "start" else ["learn", "environment"]):
            getattr(self, phase)(t)

    def snapshot(self):
        return (tuple(self.reality), tuple(self.code), tuple(tuple(self.members[i]["b"]) for i in range(self.n)))


def engine_snapshot(model):
    return (tuple(model.reality), tuple(model.code), tuple(tuple(b) for b in model.beliefs))


def trajectories(cfg, ticks):
    model, ref = world.Model(cfg), Reference(cfg)
    pairs = [(engine_snapshot(model), ref.snapshot())]
    for t in range(1, ticks + 1):
        model.step()
        ref.step(t)
        pairs.append((engine_snapshot(model), ref.snapshot()))
    return pairs


def set_state(model, reality=None, code=None, beliefs=None):
    """Overwrites the model's state with an exact construction (the model has no hidden state besides counters)."""
    if reality is not None:
        model.reality = list(reality)
    if code is not None:
        model.code = list(code)
    if beliefs is not None:
        model.beliefs = [list(b) for b in beliefs]
    return model


class RandomNumbers(unittest.TestCase):
    def test_a_dimension_uses_word_j_mod_4_of_draw_j_div_4(self):
        for j in (0, 1, 3, 4, 7, 29):
            self.assertEqual(world.word(9, 2, 5, 3, j), philox.draw(9, 2, 5, 3, j // 4)[j % 4])

    def test_every_purpose_has_its_own_stream_and_the_documented_number(self):
        streams = [world.S_SETUP, world.S_SOCIALIZE, world.S_CODE, world.S_ZERO_VOTE, world.S_LEAVE, world.S_REPLACE, world.S_TURBULENCE]
        self.assertEqual(streams, [0, 1, 2, 3, 4, 5, 6])

    def test_bernoulli_is_exact_at_the_edges(self):
        self.assertFalse(world.bernoulli(0, 0))
        self.assertTrue(world.bernoulli(0xFFFFFFFF, 1_000_000))
        self.assertTrue(world.bernoulli(0, 1))
        self.assertFalse(world.bernoulli(0xFFFFFFFF, 999_999))
        # the threshold for 500000 ppm is exactly 2^31
        self.assertTrue(world.bernoulli(2 ** 31 - 1, 500_000))
        self.assertFalse(world.bernoulli(2 ** 31, 500_000))


class AgainstReference(unittest.TestCase):
    def check(self, cfg, ticks=12):
        for t, (a, b) in enumerate(trajectories(cfg, ticks)):
            self.assertEqual(a, b, f"tick {t} differs for {cfg}")

    def test_every_combination_of_declared_switches_matches_the_reference(self):
        keys = list(me.VARIANT)
        for combo in itertools.product(*[me.VARIANT[k] for k in keys]):
            if dict(zip(keys, combo))["zero_score"] == "randomized" and dict(zip(keys, combo))["zero_votes"] == "abstain":
                continue                                        # refused by the strict check (tested below)
            with self.subTest(combo=combo):
                self.check(config(m=9, n=12, seed=3, p3=150_000, p4=100_000, **dict(zip(keys, combo))), ticks=10)

    def test_heterogeneous_populations_high_turnover_and_turbulence_match(self):
        self.check(config(m=30, n=50, seed=5, p1=100_000, p1_fast=900_000, fast=17, p2=900_000, p3=100_000, p4=20_000), ticks=25)
        self.check(config(m=6, n=7, seed=8, p1=1_000_000, p2=1_000_000, p3=500_000, p4=500_000), ticks=15)
        self.check(config(m=5, n=4, seed=2, p1=0, p2=250_000), ticks=10)

    def test_many_seeds(self):
        for seed in range(20, 32):
            self.check(config(m=7, n=9, seed=seed, p3=50_000, p4=50_000, p2=100_000 * (seed % 9 + 1)), ticks=14)

    def test_pinned_result(self):
        model = world.Model(config(m=30, n=50, seed=42, p1=100_000, p2=500_000, p3=50_000, p4=20_000))
        for _ in range(60):
            model.step()
        self.assertEqual(me.state_hash(model), PIN)


class DeclaredChoices(unittest.TestCase):
    """One construction per declared choice, with known answers computed by hand."""

    def model(self, **kw):
        return world.Model(config(**kw))

    def test_threshold_of_the_code_update_is_exactly_one_minus_q_to_the_k(self):
        for p2, k in [(500_000, 1), (500_000, 5), (100_000, 7), (900_000, 3), (999_999, 2), (1, 40)]:
            mod = self.model(p2=p2)
            p = 1 - Fraction(10 ** 6 - p2, 10 ** 6) ** k
            x0 = math.ceil(p * 2 ** 32)                    # the smallest word that does NOT update
            self.assertTrue(mod.update_code_at(x0 - 1, k), (p2, k))
            self.assertFalse(mod.update_code_at(x0, k), (p2, k))

    def test_p2_zero_never_updates_and_p2_one_always_does(self):
        self.assertFalse(self.model(p2=0).update_code_at(0, 30))
        self.assertTrue(self.model(p2=1_000_000).update_code_at(0xFFFFFFFF, 1))

    def test_p2_zero_keeps_the_code_empty(self):
        mod = self.model(m=30, n=50, p2=0)
        for _ in range(20):
            mod.step()
        self.assertEqual(mod.code, [0] * 30)

    def test_no_one_learns_without_socialization_and_the_code_is_fixed_when_p2_is_zero(self):
        mod = self.model(m=10, n=10, p1=0, p2=0)
        start = [list(b) for b in mod.beliefs]
        for _ in range(10):
            mod.step()
        self.assertEqual(mod.beliefs, start)

    def test_superior_group_must_be_strictly_better_than_the_code(self):
        # all members equal to the code in score: nobody is superior, the code stays
        mod = set_state(self.model(m=4, n=3, p1=0, p2=1_000_000, knowledge_measure="count", zero_votes="abstain"),
                        reality=[1, 1, 1, 1], code=[1, -1, 0, 0], beliefs=[[1, 0, 0, 0], [0, 1, 0, 0], [1, 1, 0, 0]])
        # member scores (count): 1, 1, 2; code score: 1 -> only member 2 is superior
        mod.step()
        self.assertEqual(mod.superior, 1)
        self.assertEqual(mod.code, [1, 1, 0, 0])      # member 2 votes +1 on dims 0,1; code held +1 on dim 0, -1 on dim 1 -> moves (p2 = 1)
        mod = set_state(self.model(m=4, n=2, p1=0, p2=1_000_000, knowledge_measure="count", zero_votes="abstain"),
                        reality=[1, 1, 1, 1], code=[1, 1, 0, 0], beliefs=[[1, 1, 0, 0], [0, 0, 1, 1]])
        mod.step()
        self.assertEqual((mod.superior, mod.code), (0, [1, 1, 0, 0]))

    def test_a_tied_vote_leaves_the_code_unchanged_and_the_majority_is_plurality_of_nonzero_votes(self):
        for k_rule in ("margin", "voters"):           # "voters" would give a tie k = 4 (p2 = 1: certain update), so the tie rule itself is tested
            mod = set_state(self.model(m=3, n=4, p1=0, p2=1_000_000, knowledge_measure="count", zero_votes="abstain", k_when_code_zero=k_rule),
                            reality=[1, 1, 1], code=[0, 0, 0], beliefs=[[1, 1, 1], [-1, 1, 0], [1, 0, 0], [-1, 1, 0]])
            # scores (count) 3, 1, 1, 1; the code has 0: all four superior. dim0 votes +1,-1,+1,-1 tie; dim1 +1,+1,0,+1 -> +; dim2 +1 only
            mod.step()
            self.assertEqual(mod.code, [0, 1, 1], k_rule)

    def test_zero_votes_abstain_or_vote_at_random(self):
        def code_after(zero_votes, seed):
            mod = set_state(self.model(m=40, n=1, p1=0, p2=1_000_000, seed=seed, knowledge_measure="count", zero_votes=zero_votes),
                            reality=[1] * 40, code=[0] * 40, beliefs=[[1] + [0] * 39])
            mod.step()
            return mod.code
        self.assertEqual(code_after("abstain", 1), [1] + [0] * 39)
        randomised = code_after("random", 1)
        self.assertTrue(all(c != 0 for c in randomised))                 # p2 = 1 and k = 1: every random vote moves the code
        self.assertTrue(10 < sum(c == 1 for c in randomised) < 30)       # fair coin on 39 dimensions (binomial(39, .5), > 5 sigma wide)
        self.assertEqual(code_after("random", 1), randomised)

    def test_zero_score_randomized_lets_the_random_values_into_the_superiority_test(self):
        # an all-zero member has net score 0 = the empty code's, so it is never superior when judged on stored beliefs; judged on the random +-1
        # fill-in it is superior exactly when the fill-in has more +1 than -1 on the dimensions where reality is +1
        for seed in range(1, 31):
            draws = [1 if philox.draw(seed, 3, 1, 0, j // 4)[j % 4] >> 31 else -1 for j in range(40)]
            for zero_score, expected in (("stored", 0), ("randomized", 1 if sum(draws) > 0 else 0)):
                mod = set_state(self.model(m=40, n=1, seed=seed, p1=0, p2=0, zero_votes="random", zero_score=zero_score),
                                reality=[1] * 40, code=[0] * 40, beliefs=[[0] * 40])
                mod.step()
                self.assertEqual(mod.superior, expected, (seed, zero_score))

    def test_random_votes_are_temporary_the_stored_beliefs_keep_their_zeros(self):
        mod = set_state(self.model(m=12, n=2, p1=0, p2=1_000_000, knowledge_measure="count", zero_votes="random"),
                        reality=[1] * 12, code=[0] * 12, beliefs=[[1] + [0] * 11, [0] * 12])
        mod.step()
        self.assertEqual(mod.beliefs, [[1] + [0] * 11, [0] * 12])

    def test_zero_randomisation_does_not_enter_the_superiority_test(self):
        # member 0 has score 0 under count (all zeros): never superior to a code of score 0, whatever random votes it could cast
        mod = set_state(self.model(m=6, n=1, p1=0, p2=1_000_000, knowledge_measure="count", zero_votes="random"),
                        reality=[1] * 6, code=[0] * 6, beliefs=[[0] * 6])
        mod.step()
        self.assertEqual((mod.superior, mod.code), (0, [0] * 6))

    def test_net_and_count_choose_different_superior_groups(self):
        beliefs = [[1, 1, -1, -1]]
        for measure, superior in (("count", 1), ("net", 0)):
            mod = set_state(self.model(m=4, n=1, p1=0, p2=0, knowledge_measure=measure), reality=[1, 1, 1, 1], code=[1, 0, 0, 0], beliefs=beliefs)
            mod.step()
            self.assertEqual(mod.superior, superior, measure)

    def test_the_reported_scores_are_net_and_count(self):
        mod = set_state(self.model(m=4, n=1), reality=[1, 1, -1, -1], code=[1, -1, 0, -1], beliefs=[[1, 1, 1, 0]])
        row = mod.row()
        self.assertEqual((row["code_correct"], row["code_net"], row["members_correct"], row["members_net"]), (2, 1, 2, 1))

    def test_k_for_a_nonzero_code_is_votes_against_minus_votes_for_the_code(self):
        # code -1, votes +1 x3, -1 x1: majority +1, k = 3 - 1 = 2; p2 = 1/2: change probability 3/4. Seeds vary the random word only.
        changed = 0
        trials = 600
        for seed in range(trials):
            mod = set_state(self.model(m=1, n=4, seed=seed, p1=0, p2=500_000, knowledge_measure="count", zero_votes="abstain"),
                            reality=[1], code=[-1], beliefs=[[1], [1], [1], [-1]])
            # score: count; code -1 has 0, members with +1 have 1, the -1 member has 0 -> only three members superior: votes 3 vs 0, k = 3
            mod.step()
            changed += mod.code[0] == 1
        # superior = the three +1 members only (strictly better than the code), so k = 3: P = 7/8
        self.assertTrue(abs(changed / trials - 7 / 8) < 5 * math.sqrt(7 / 64 / trials), changed)

    def test_k_when_code_is_zero_margin_or_voters(self):
        def rate(variant):
            hits, trials = 0, 800
            for seed in range(trials):
                mod = set_state(self.model(m=1, n=5, seed=seed, p1=0, p2=500_000, knowledge_measure="count", zero_votes="abstain", k_when_code_zero=variant),
                                reality=[1], code=[0], beliefs=[[1], [1], [1], [-1], [-1]])
                # count scores: 1,1,1,0,0 vs code 0 -> three superior, all +1: margin 3 and voters 3 are equal. Use net with reality giving score to -1 members?
                mod.step()
                hits += mod.code[0] == 1
            return hits / trials
        # construct a case where they differ: the superior members must vote both ways, so use two dimensions; the second carries the -1 votes
        def rate2(variant):
            hits, trials = 0, 800
            for seed in range(trials):
                mod = set_state(self.model(m=2, n=5, seed=seed, p1=0, p2=500_000, knowledge_measure="count", zero_votes="abstain", k_when_code_zero=variant),
                                reality=[1, 1], code=[0, 0], beliefs=[[1, 1], [1, 1], [1, -1], [1, -1], [1, 1]])
                # all five are superior (count >= 1 > 0). Dimension 1 votes: +1 x3, -1 x2 -> majority +1; margin k = 1, voters k = 5
                mod.step()
                hits += mod.code[1] == 1
            return hits / trials
        margin, voters = rate2("margin"), rate2("voters")
        self.assertTrue(abs(margin - 0.5) < 5 * math.sqrt(0.25 / 800), margin)          # 1 - 1/2
        self.assertTrue(abs(voters - 31 / 32) < 5 * math.sqrt(31 / 1024 / 800), voters)  # 1 - (1/2)^5

    def test_each_member_uses_its_own_socialisation_rate(self):
        mod = set_state(self.model(m=6, n=4, p1=0, p1_fast=1_000_000, fast=2, p2=0, member_update="one_step"),
                        reality=[1] * 6, code=[1] * 6, beliefs=[[-1] * 6 for _ in range(4)])
        mod.step()
        self.assertEqual(mod.beliefs, [[1] * 6, [1] * 6, [-1] * 6, [-1] * 6])       # the two fast members copy, the two slow ones do not
        self.assertEqual(mod.counts["member_changes"], 12)

    def test_a_code_that_already_holds_the_majority_view_does_not_change(self):
        mod = set_state(self.model(m=3, n=3, p1=0, p2=1_000_000, knowledge_measure="count", zero_votes="abstain"),
                        reality=[1, 1, 1], code=[1, 0, 0], beliefs=[[1, 1, 1], [1, 1, 0], [1, 0, 0]])
        mod.step()                                    # superior: members 0 and 1 (count 3, 2 > 1). Dim 0: both vote +1 = the code
        self.assertEqual(mod.code, [1, 1, 1])
        self.assertEqual(mod.counts["code_changes"], 2)

    def test_one_step_and_two_step_socialisation(self):
        def after(update, start, code, ticks):
            mod = set_state(self.model(m=1, n=1, p1=1_000_000, p2=0, member_update=update), reality=[1], code=[code], beliefs=[[start]])
            out = []
            for _ in range(ticks):
                mod.step()
                out.append(mod.beliefs[0][0])
            return out
        self.assertEqual(after("one_step", -1, 1, 2), [1, 1])
        self.assertEqual(after("two_step", -1, 1, 3), [0, 1, 1])
        self.assertEqual(after("two_step", 0, -1, 2), [-1, -1])
        self.assertEqual(after("two_step", 1, 1, 1), [1])
        self.assertEqual(after("one_step", 1, 0, 1), [1])       # a zero code never teaches
        self.assertEqual(after("two_step", -1, 0, 1), [-1])

    def test_socialisation_reads_the_code_of_the_previous_period(self):
        # synchronous update: the code that the member sees is the one at the start of the period, not the one just learned
        mod = set_state(self.model(m=2, n=1, p1=1_000_000, p2=1_000_000, knowledge_measure="count", zero_votes="abstain", member_update="one_step"),
                        reality=[1, 1], code=[0, 0], beliefs=[[1, 0]])
        mod.step()
        self.assertEqual((mod.code, mod.beliefs), ([1, 0], [[1, 0]]))        # code learned dim 0; the member saw the old, empty code
        mod.step()
        self.assertEqual(mod.beliefs, [[1, 0]])                              # code 1 on dim 0 equals the belief; nothing to copy on dim 1

    def test_code_learns_from_the_members_of_the_previous_period(self):
        # member 0 would adopt the code's +1 this period; the code must still vote with the member's belief as it stood at the start
        mod = set_state(self.model(m=1, n=2, p1=1_000_000, p2=1_000_000, knowledge_measure="count", zero_votes="abstain", member_update="one_step"),
                        reality=[1], code=[-1], beliefs=[[1], [-1]])
        mod.step()
        self.assertEqual(mod.code, [1])
        self.assertEqual(mod.beliefs, [[-1], [-1]])       # member 0 (+1) copied the OLD code -1; neither saw the code's new +1

    def test_env_timing_start_moves_turbulence_before_learning(self):
        for timing, expected in (("end", [1]), ("start", [-1])):
            mod = set_state(self.model(m=1, n=1, p1=0, p2=1_000_000, p4=1_000_000, knowledge_measure="count", zero_votes="abstain", env_timing=timing),
                            reality=[1], code=[0], beliefs=[[1]])
            mod.step()
            # end: the code learns +1 from the member (+1 matched reality), then reality flips; start: reality flips first, the member is then wrong,
            # is not superior to an empty code under count... its count is 0, so the code stays 0
            self.assertEqual(mod.code, expected if timing == "end" else [0])
            self.assertEqual(mod.reality, [-1])

    def test_turnover_replaces_and_keeps_the_slots_socialisation_rate(self):
        mod = self.model(m=50, n=6, p1=200_000, p1_fast=800_000, fast=2, p2=0, p3=1_000_000)
        before = [list(b) for b in mod.beliefs]
        mod.step()
        self.assertEqual(mod.counts["turnovers"], 6)
        self.assertTrue(all(a != b for a, b in zip(before, mod.beliefs)))
        self.assertEqual(mod.p1, [800_000, 800_000, 200_000, 200_000, 200_000, 200_000])

    def test_replacements_are_uniform_on_three_values_like_the_initial_members(self):
        mod = self.model(m=4096, n=20, p1=0, p2=0, p3=1_000_000)
        mod.step()
        flat = [x for b in mod.beliefs for x in b]
        for value in (-1, 0, 1):
            self.assertTrue(abs(flat.count(value) / len(flat) - 1 / 3) < 0.006, value)

    def test_no_turnover_or_turbulence_at_zero_and_all_at_one(self):
        quiet = self.model(m=30, n=20, p3=0, p4=0)
        loud = self.model(m=30, n=20, p3=0, p4=1_000_000)
        r0 = list(loud.reality)
        for _ in range(5):
            quiet.step()
            loud.step()
        self.assertEqual((quiet.counts["turnovers"], quiet.counts["flips"]), (0, 0))
        self.assertEqual(loud.counts["flips"], 150)
        self.assertEqual(loud.reality, [-x for x in r0])     # five flips of every dimension

    def test_turbulence_and_turnover_rates(self):
        mod = self.model(m=200, n=100, p1=0, p2=0, p3=100_000, p4=20_000)
        for _ in range(50):
            mod.step()
        flips, leaves = mod.counts["flips"], mod.counts["turnovers"]
        self.assertTrue(abs(flips - 200 * 50 * 0.02) < 5 * math.sqrt(200 * 50 * 0.02 * 0.98), flips)
        self.assertTrue(abs(leaves - 100 * 50 * 0.1) < 5 * math.sqrt(100 * 50 * 0.1 * 0.9), leaves)

    def test_initial_conditions_are_uniform_on_three_values_and_balanced_reality(self):
        mod = self.model(m=4096, n=50)
        flat = [x for b in mod.beliefs for x in b]
        for value in (-1, 0, 1):
            self.assertTrue(abs(flat.count(value) / len(flat) - 1 / 3) < 0.004, value)
        self.assertTrue(abs(sum(mod.reality)) < 5 * math.sqrt(4096))
        self.assertEqual(mod.code, [0] * 4096)

    def test_the_first_tick_record_is_the_empty_code(self):
        # March's Figure 5: code knowledge is 0 at period 1 (tick 0 here); it has learned by the next record
        mod = self.model(m=30, n=50, p2=500_000)
        self.assertEqual(mod.row()["code_correct"], 0)
        mod.step()
        self.assertTrue(mod.row()["code_correct"] > 10)

    def test_reality_and_initial_beliefs_are_redrawn_for_each_seed(self):
        a, b = self.model(seed=1), self.model(seed=2)
        self.assertNotEqual((a.reality, a.beliefs), (b.reality, b.beliefs))


class Sensitivity(unittest.TestCase):
    """Each declared choice must matter (else it is not a choice) in at least one configuration; the size is in docs/engines/march.md."""

    def final(self, **kw):
        m = world.Model(config(m=30, n=50, p1=100_000, p2=500_000, **kw))
        for _ in range(40):
            m.step()
        return me.state_hash(m)

    def test_every_switch_changes_the_trajectory(self):
        base = self.final(**DEFAULT_VARIANT)
        for key, alternatives in me.VARIANT.items():
            if key == "env_timing":
                continue                                      # matters only with turnover or turbulence: next test
            other = next(a for a in alternatives if a != DEFAULT_VARIANT[key])
            self.assertNotEqual(self.final(**{**DEFAULT_VARIANT, key: other}), base, key)

    def test_env_timing_changes_the_trajectory_only_with_environment_change(self):
        self.assertEqual(self.final(env_timing="end"), self.final(env_timing="start"))            # p3 = p4 = 0: same run
        a = world.Model(config(m=30, n=50, p3=100_000, p4=50_000, env_timing="end"))
        b = world.Model(config(m=30, n=50, p3=100_000, p4=50_000, env_timing="start"))
        for _ in range(20):
            a.step()
            b.step()
        self.assertNotEqual(me.state_hash(a), me.state_hash(b))


class KnownAnswers(unittest.TestCase):
    def test_code_knowledge_rises_from_zero_in_a_closed_world_and_never_exceeds_m(self):
        mod = world.Model(config(m=30, n=50, p1=500_000, p2=500_000))
        best = 0
        for _ in range(60):
            mod.step()
            row = mod.row()
            self.assertLessEqual(row["code_correct"], 30)
            self.assertLessEqual(abs(row["code_net"]), row["code_correct"] + 30 - row["code_correct"])
            best = max(best, row["code_net"])
        self.assertGreater(best, 10)

    def test_net_is_correct_minus_wrong_and_count_plus_wrong_plus_zero_is_m(self):
        mod = world.Model(config(m=30, n=50))
        b, r = mod.beliefs[0], mod.reality
        right, wrong = mod.correct(b), sum(1 for x, y in zip(b, r) if x == -y)
        self.assertEqual(mod.net(b), right - wrong)
        self.assertEqual(right + wrong + b.count(0), 30)

    def test_p1_large_and_p2_one_make_everyone_agree_with_the_code_in_a_closed_world(self):
        mod = world.Model(config(m=12, n=20, p1=1_000_000, p2=1_000_000, knowledge_measure="count", zero_votes="abstain", member_update="one_step"))
        for _ in range(40):
            mod.step()
        self.assertTrue(all(b[j] == mod.code[j] for b in mod.beliefs for j in range(12) if mod.code[j]))

    def test_levinthal_style_direction_of_figure_1_fast_code_learning_beats_slow_at_slow_socialisation(self):
        # March Figure 1 / Chanda & Miller: at p1 = 0.1 the p2 = 0.9 curve lies above the p2 = 0.1 curve (.977 vs .857 in March). Small
        # sample, 100 periods; the registered-style check with more runs is in docs/engines/march.md.
        def level(p2):
            tot = 0
            for seed in range(1, 13):
                mod = world.Model(config(m=30, n=50, seed=seed, p1=100_000, p2=p2))
                for _ in range(100):
                    mod.step()
                tot += mod.row()["code_net"]
            return tot / (12 * 30)
        self.assertGreater(level(900_000), level(100_000) + 0.05)


class DeterminismAndOutput(unittest.TestCase):
    def test_same_config_same_result_different_seed_different_result(self):
        def h(seed):
            mod = world.Model(config(seed=seed, p3=100_000, p4=10_000))
            for _ in range(15):
                mod.step()
            return me.state_hash(mod)
        self.assertEqual(h(1), h(1))
        self.assertNotEqual(h(1), h(2))

    def test_the_state_hash_covers_reality_code_beliefs_tick_and_counters(self):
        base = world.Model(config())
        h = me.state_hash(base)
        for change in (lambda m: m.reality.__setitem__(0, -m.reality[0]), lambda m: m.code.__setitem__(0, 1), lambda m: m.beliefs[-1].__setitem__(-1, 1 - m.beliefs[-1][-1] if m.beliefs[-1][-1] != 1 else 0),
                       lambda m: setattr(m, "tick", 5), lambda m: m.counts.__setitem__("flips", 1), lambda m: m.counts.__setitem__("turnovers", 1)):
            other = world.Model(config())
            change(other)
            self.assertNotEqual(me.state_hash(other), h)

    def test_run_writes_the_files_the_experiment_layer_reads(self):
        with tempfile.TemporaryDirectory() as d:
            m = me.run(config(), 20, 5, d)
            rows = (Path(d) / "series.csv").read_text().splitlines()
            self.assertEqual(rows[0].split(","), me.SERIES_COLUMNS)
            self.assertEqual([r.split(",")[0] for r in rows[1:]], ["0", "5", "10", "15", "20"])
            on_disk = json.loads((Path(d) / "manifest.json").read_text())
            self.assertEqual(on_disk["final_sha256"], m["final_sha256"])
            for key in ("final_sha256", "git_dirty", "entity_ticks_per_second", "engine", "engine_version", "config_sha256"):
                self.assertIn(key, on_disk)

    def test_the_command_line_and_the_version_flag(self):
        import subprocess
        env = {"PYTHONPATH": str(ROOT / "python"), "PATH": "/usr/bin:/bin"}
        version = subprocess.run([sys.executable, "-m", "evolab.engines.march", "--version"], capture_output=True, text=True, env=env)
        self.assertEqual(version.stdout.strip(), "march-engine 1")
        with tempfile.TemporaryDirectory() as d:
            done = subprocess.run([sys.executable, "-m", "evolab.engines.march", "run", str(ROOT / "configs" / "march-replication.toml"), "--ticks", "6",
                                   "--out", d, "--series-every", "3", "--threads", "4"], capture_output=True, text=True, env=env)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(json.loads((Path(d) / "manifest.json").read_text())["engine"], "march")

    def test_shipped_configs_pass_the_strict_check_and_differ_in_exactly_the_three_features(self):
        a = tomllib.loads((ROOT / "configs" / "march-replication.toml").read_text())
        b = tomllib.loads((ROOT / "configs" / "march-text.toml").read_text())
        me.check(a)
        me.check(b)
        self.assertEqual({k for k in a["variant"] if a["variant"][k] != b["variant"][k]}, {"knowledge_measure", "zero_votes", "member_update", "zero_score"})
        self.assertEqual(a["world"], b["world"])


class StrictConfig(unittest.TestCase):
    def test_no_silent_defaults_or_unknown_keys_or_out_of_range_values(self):
        good = config()
        me.check(good)
        for mutate in (lambda c: c.pop("seed"), lambda c: c.update(extra=1), lambda c: c["world"].pop("m"), lambda c: c["world"].update(extra=1),
                       lambda c: c["variant"].pop("zero_votes"), lambda c: c["variant"].update(extra="x"), lambda c: c.update(engine="firm"),
                       lambda c: c["variant"].update(zero_votes="coin"), lambda c: c["world"].update(p1_slow_ppm=1_000_001),
                       lambda c: c["world"].update(p2_ppm=-1), lambda c: c["world"].update(p3_ppm=True), lambda c: c["world"].update(p4_ppm=0.5),
                       lambda c: c["world"].update(fast_count=11), lambda c: c["world"].update(m=0), lambda c: c["world"].update(n=0),
                       lambda c: c.update(seed=-1), lambda c: c["world"].update(m=1 << 20),
                       lambda c: c["variant"].update(zero_votes="abstain", zero_score="randomized")):
            bad = json.loads(json.dumps(good))
            mutate(bad)
            with self.assertRaises(ValueError):
                me.check(bad)


class ExperimentLayer(unittest.TestCase):
    def test_a_tiny_spec_runs_through_the_experiment_layer(self):
        from evolab import runner
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d, True)
        shutil.copy(ROOT / "configs" / "march-text.toml", d / "base.toml")     # zero_score = stored, so zero_votes can be swept
        (d / "spec.toml").write_text('''name = "t"
engine = "march"
base_config = "base.toml"
ticks = 10
series_every = 5
threads = 1
seeds = [1, 2]
primary_outcome = "code_net"
aim = "test"
estimand = "test"
analysis_plan = "test"

[[arms]]
name = "a"
transforms = []

[[sweeps]]
name = "p2"
paths = ["world.p2_ppm"]
values = [100000, 900000]

[[sweeps]]
name = "zero"
paths = ["variant.zero_votes"]
values = ["abstain", "random"]
''')
        root = runner.run_experiment(d / "spec.toml", d / "out", 2, exploratory=True)
        with open(root / "summary.csv", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 8)
        self.assertTrue(all(r["final_sha256"] and r["tick"] == "10" for r in rows))
        self.assertEqual(json.loads((root / "experiment.json").read_text())["engine"], "march")


PIN = "95f520c074c60660cbab4768a88b578abb9c460a7db141594e66f23087eb15e6"   # engine and independent reference agree

if __name__ == "__main__":
    unittest.main()
