#!/usr/bin/env python3
"""Sensitivity of the firm engine's DECLARED choices (docs/engines/firm-sensitivity.md). Stdlib only.

The variants below are scratch subclasses of the production rules; they are registered under ids "sens.*" inside this process
and never change the production classes. With every flag at its production value a variant must reproduce the production
trajectory exactly (python/tests/test_firm_sensitivity.py checks this).

    python3 scripts/sensitivity_firm.py run <study> [--seeds 200] [--first-seed 101] [--procs 12] [--out FILE.json]
    python3 scripts/sensitivity_firm.py report <study> FILE.json          # markdown tables, paired-seed bootstrap 95% intervals
Studies: landscape, local, jump, imitate, cognitive, aspiration, res_local, res_imitate (tie rules at coarser contribution resolution).
"""
import argparse
import json
import multiprocessing
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))

from evolab.engines.firm import engine as fe            # noqa: E402
from evolab.engines.firm import rules as R              # noqa: E402
from evolab.engines.firm import world as W              # noqa: E402
from evolab.engines.philox import below, draw           # noqa: E402

MAXC = 65535


# ----------------------------------------------------------------------------------------------------------------- variants
class LocalVar(R.LocalSearch):
    """order: random (production) | asc | desc; accept: strict (production) | weak (>=); per_tick: 1 (production, one move) | 0 (climb until stuck)."""
    id, version = "sens.local", 1
    PARAMS = {"order": str, "accept": str, "per_tick": int}

    def __init__(self, stream, params):
        super().__init__(stream, params)
        self.order, self.accept, self.per_tick = params["order"], params["accept"], params["per_tick"]

    def apply(self, engine, firm, tick):
        n = engine.n
        while True:
            bits = engine.forms[firm]
            here = engine.fitness(firm, bits)
            order = list(range(n))
            if self.order == "random":
                for j in range(n - 1):
                    pick = j + below(draw(engine.seed, self.stream, tick, firm, j)[0], n - j)
                    order[j], order[pick] = order[pick], order[j]
            elif self.order == "desc":
                order.reverse()
            moved = False
            for d in order:
                cand = bits ^ (1 << d)
                v = engine.fitness(firm, cand)
                if v > here or (self.accept == "weak" and v == here):
                    engine.forms[firm] = cand
                    engine.counts["local_moves"] += 1
                    moved = True
                    break
            if self.per_tick or not moved or self.accept == "weak":
                return


class ImitateVar(R.LocalThenImitate):
    """template: start (production) | sequential; best_ties: low | high firm index; local_ties: low (production) | high | random decision index among
    equal-best alternatives; practices: random (production) | lowest | highest (the beta lowest / highest-indexed candidate decisions);
    rank: scaled (production) | raw fitness."""
    id, version = "sens.imitate", 1
    PARAMS = {"beta": int, "targeting": str, "template": str, "best_ties": str, "local_ties": str, "practices": str, "rank": str}

    def __init__(self, stream, params):
        super().__init__(stream, params)
        self.template, self.best_ties, self.local_ties = params["template"], params["best_ties"], params["local_ties"]
        self.practices, self.rank = params["practices"], params["rank"]

    def apply(self, engine, firm, tick):
        bits = engine.forms[firm]
        if engine.wants_imitation[firm]:
            engine.wants_imitation[firm] = False
            forms = engine.before if self.template == "start" else engine.forms
            score = (lambda f: engine.scaled_ppm(f, forms[f])) if self.rank == "scaled" else (lambda f: engine.fitness(f, forms[f]))
            sign = -1 if self.best_ties == "low" else 1
            best = max(range(len(forms)), key=lambda f: (score(f), sign * f))
            pool = list(engine.shared) if self.targeting == "discriminant" else list(range(engine.n))
            if self.practices == "random":
                for j in range(self.beta):
                    pick = j + below(draw(engine.seed, self.stream, tick, firm, j)[0], len(pool) - j)
                    pool[j], pool[pick] = pool[pick], pool[j]
                chosen = pool[: self.beta]
            elif self.practices == "lowest":
                chosen = sorted(pool)[: self.beta]
            else:
                chosen = sorted(pool)[len(pool) - self.beta:]
            for d in chosen:
                bits = (bits & ~(1 << d)) | (((forms[best] >> d) & 1) << d)
            engine.forms[firm] = bits
            engine.counts["imitations"] += 1
            return
        here, best_value, ties = engine.fitness(firm, bits), None, []
        for d in range(engine.n):
            v = engine.fitness(firm, bits ^ (1 << d))
            if v > here:
                if best_value is None or v > best_value:
                    best_value, ties = v, [d]
                elif v == best_value:
                    ties.append(d)
        if not ties:
            engine.wants_imitation[firm] = True
            return
        if self.local_ties == "low":
            d = ties[0]
        elif self.local_ties == "high":
            d = ties[-1]
        else:
            d = ties[below(draw(engine.seed, self.stream, tick, firm, 1000)[0], len(ties))]
        engine.forms[firm] = bits ^ (1 << d)
        engine.counts["local_moves"] += 1


class CognitiveVar(R.CognitiveExperiential):
    """rep: random (production) | first (decisions 0..N1-1, contiguous) | spread (evenly spaced); tie: low (production) | high point in the argmax;
    order: random (production) | asc experiential trial order; tick1_trial: 0 (production) | 1 = joint firms also take one experiential trial at tick 1."""
    id, version = "sens.cognitive", 1
    PARAMS = dict(R.CognitiveExperiential.PARAMS, rep=str, tie=str, order=str, tick1_trial=int)

    def __init__(self, stream, params):
        super().__init__(stream, params)
        self.rep_mode, self.tie, self.order, self.tick1_trial = params["rep"], params["tie"], params["order"], params["tick1_trial"]

    def check(self, engine):
        super().check(engine)
        if self.rep_mode != "random":
            n = engine.n
            subset = list(range(self.n1)) if self.rep_mode == "first" else sorted({j * n // self.n1 for j in range(self.n1)})
            assert len(subset) == self.n1
            self.rep = [sum(1 << d for d in subset)] * len(self.rep)

    def cognitive_choice(self, engine, firm, tick):
        rep, n = self.rep[firm], engine.n
        positions = [d for d in range(n) if rep >> d & 1]
        totals = [0] * (1 << self.n1)
        for bits, value in enumerate(self.values):
            point = 0
            for j, d in enumerate(positions):
                point |= (bits >> d & 1) << j
            totals[point] += value
        if self.choice == "argmax":
            sign = -1 if self.tie == "low" else 1
            best = max(range(len(totals)), key=lambda p: (totals[p], sign * p))
        else:
            best = below(draw(engine.seed, self.stream, tick, firm, n)[0], 1 << self.n1)
        bits = engine.forms[firm] & ~rep
        for j, d in enumerate(positions):
            bits |= (best >> j & 1) << d
        engine.forms[firm] = bits

    def trial(self, engine, firm, tick, index):
        if self.order == "random":
            return super().trial(engine, firm, tick, index)
        untried = [d for d in range(engine.n) if self.allowed(firm) >> d & 1 and not self.tried[firm] >> d & 1]
        if not untried:
            return False
        bits = engine.forms[firm]
        cand = bits ^ (1 << untried[0])
        if self.values[cand] > self.values[bits]:
            engine.forms[firm] = cand
            self.tried[firm] = 0
            engine.counts["local_moves"] += 1
        else:
            self.tried[firm] |= 1 << untried[0]
        return True

    def apply(self, engine, firm, tick):
        if self.is_joint(firm) and not self.done_cognition[firm]:
            self.done_cognition[firm] = True
            self.cognitive_choice(engine, firm, tick)
            if self.tick1_trial:
                self.trial(engine, firm, tick, 0)
            return
        super().apply(engine, firm, tick)


class AspirationVar(R.Aspiration):
    """init: perf (production) | zero | mean (mean initial performance of all firms) | max (best initial performance);
    tie: below (production, P = L counts as below) | above; social_read: start (production) | sequential (others' CURRENT forms)."""
    id, version = "sens.aspiration", 1
    PARAMS = dict(R.Aspiration.PARAMS, init=str, tie=str, social_read=str)

    def __init__(self, stream, params):
        super().__init__(stream, {k: v for k, v in params.items() if k in R.Aspiration.PARAMS})
        self.init, self.tie, self.social_read = params["init"], params["tie"], params["social_read"]
        self._cache_tick = None

    def check(self, engine):
        super().check(engine)
        perf = [engine.fitness(f, b) for f, b in enumerate(engine.forms)]
        if self.init == "zero":
            self.level = [0] * len(perf)
        elif self.init == "mean":
            self.level = [sum(perf) * self.ONE // len(perf)] * len(perf)
        elif self.init == "max":
            self.level = [max(perf) * self.ONE] * len(perf)

    def apply(self, engine, firm, tick):
        ONE, firms = self.ONE, len(engine.forms)
        bits = engine.forms[firm]
        performance = engine.fitness(firm, bits)
        is_below = performance * ONE <= self.level[firm] if self.tie == "below" else performance * ONE < self.level[firm]
        self.below_count += is_below
        chance = self.p_below if is_below else self.p_above
        if below(draw(engine.seed, self.stream, tick, firm, engine.n)[0], ONE) < chance:
            self.searches += 1
            order = list(range(engine.n))
            for j in range(engine.n - 1):
                pick = j + below(draw(engine.seed, self.stream, tick, firm, j)[0], engine.n - j)
                order[j], order[pick] = order[pick], order[j]
            for d in order:
                if engine.fitness(firm, bits ^ (1 << d)) > performance:
                    engine.forms[firm] = bits ^ (1 << d)
                    engine.counts["local_moves"] += 1
                    break
        if self.social_read == "start":                  # same value as production's per-firm sum, computed once per rule pass
            if self._cache_tick != (tick, id(engine.before)) or firm == 0:
                self._cache_tick = (tick, id(engine.before))
                self._start_fit = [engine.fitness(g, engine.before[g]) for g in range(firms)]
                self._start_sum = sum(self._start_fit)
            others = self._start_sum - self._start_fit[firm]
        else:
            others = sum(engine.fitness(g, engine.forms[g]) for g in range(firms) if g != firm)
        social = others * ONE // (firms - 1) if firms > 1 else performance * ONE
        target = ((ONE - self.w) * performance * ONE + self.w * social) // ONE
        self.level[firm] = (self.a * self.level[firm] + (ONE - self.a) * target) // ONE


for _c in (LocalVar, ImitateVar, CognitiveVar, AspirationVar):
    R.REGISTRY[_c.id] = _c


# ----------------------------------------------------------------------------------------------------------------- designs
def rule(id_, stream, **params):
    return {"id": id_, "version": 1, "stream": stream, "params": params}


def cfg(seed, firms, n, k, neighbours, rules, enumerate_optima=False):
    return {"engine": "firm", "seed": seed, "world": {"firms": firms, "n": n, "k": k, "neighbours": neighbours, "shared": n, "enumerate_optima": enumerate_optima}, "rules": rules}


def local_rule(stream=1, **over):
    p = {"order": "random", "accept": "strict", "per_tick": 1}
    p.update(over)
    return rule("sens.local", stream, **p)


def study_landscape():
    cells = {}
    for nb in ("successive", "random"):
        for k in (2, 5, 8):
            for arm, extra in (("local", []), ("jump", [rule("search.long_jump", 2, probability_ppm=1_000_000)])):
                cells[f"{nb}|K{k}|{arm}"] = dict(firms=50, n=10, k=k, neighbours=nb, rules=[rule("search.local", 1)] + extra, ticks=50, checkpoints=[1, 5, 10, 25, 50])
    return cells


def study_local():
    variants = {"baseline": {}, "asc": {"order": "asc"}, "desc": {"order": "desc"}, "weak": {"accept": "weak"}, "climb": {"per_tick": 0}}
    cells = {}
    for name, over in variants.items():
        for k in (2, 5):
            for arm, extra in (("local", []), ("jump10", [rule("search.long_jump", 2, probability_ppm=100_000)])):
                cells[f"{name}|K{k}|{arm}"] = dict(firms=50, n=10, k=k, neighbours="successive", rules=[local_rule(**over)] + extra, ticks=50, checkpoints=[1, 5, 10, 25, 50])
    return cells


def study_jump():
    cells = {}
    for k in (2, 5):
        cells[f"K{k}|local_only"] = dict(firms=50, n=10, k=k, neighbours="successive", rules=[rule("search.local", 1)], ticks=50, checkpoints=[1, 5, 10, 25, 50])
        for ppm in (1_000_000, 300_000, 100_000, 10_000, 1_000):
            cells[f"K{k}|p{ppm}|local_first"] = dict(firms=50, n=10, k=k, neighbours="successive", rules=[rule("search.local", 1), rule("search.long_jump", 2, probability_ppm=ppm)], ticks=50, checkpoints=[1, 5, 10, 25, 50])
            cells[f"K{k}|p{ppm}|jump_first"] = dict(firms=50, n=10, k=k, neighbours="successive", rules=[rule("search.long_jump", 2, probability_ppm=ppm), rule("search.local", 1)], ticks=50, checkpoints=[1, 5, 10, 25, 50])
    return cells


def imitate_rule(beta, **over):
    p = {"beta": beta, "targeting": "nondiscriminant", "template": "start", "best_ties": "low", "local_ties": "low", "practices": "random", "rank": "scaled"}
    p.update(over)
    return rule("sens.imitate", 1, **p)


def study_imitate():
    variants = {"baseline": {}, "template_sequential": {"template": "sequential"}, "best_ties_high": {"best_ties": "high"}, "local_ties_high": {"local_ties": "high"},
                "local_ties_random": {"local_ties": "random"}, "practices_lowest": {"practices": "lowest"}, "rank_raw": {"rank": "raw"}}
    cells = {}
    for name, over in variants.items():
        for k in (2, 8):
            for beta in (0, 2, 5):
                cells[f"{name}|K{k}|beta{beta}"] = dict(firms=5, n=10, k=k, neighbours="successive", rules=[imitate_rule(beta, **over)], ticks=100, checkpoints=[4, 10, 100], enumerate_optima=True)
    return cells


def cognitive_rule(**over):
    p = {"n1": 3, "joint_firms": 20, "clones": 1, "constrained": 1, "choice": "argmax", "extra_first_trials": 0, "rep": "random", "tie": "low", "order": "random", "tick1_trial": 0}
    p.update(over)
    return rule("sens.cognitive", 1, **p)


def study_cognitive():
    variants = {"baseline": {}, "rep_first": {"rep": "first"}, "rep_spread": {"rep": "spread"}, "tie_high": {"tie": "high"}, "order_asc": {"order": "asc"},
                "tick1_trial": {"tick1_trial": 1}, "unconstrained": {"constrained": 0}, "choice_random": {"choice": "random"}}
    cells = {}
    for name, over in variants.items():
        for k in (3, 7):
            cells[f"{name}|K{k}"] = dict(firms=40, n=10, k=k, neighbours="successive", rules=[cognitive_rule(**over)], ticks=50, checkpoints=[1, 2, 5, 10, 50])
    return cells


def aspiration_rule(w, b, a, **over):
    p = {"memory_ppm": 800_000, "social_ppm": w, "below_ppm": b, "above_ppm": a, "init": "perf", "tie": "below", "social_read": "start"}
    p.update(over)
    return rule("sens.aspiration", 2, **p)


def study_aspiration():
    cells = {}
    variants = {"baseline": {}, "init_zero": {"init": "zero"}, "init_mean": {"init": "mean"}, "init_max": {"init": "max"}, "tie_above": {"tie": "above"}, "social_sequential": {"social_read": "sequential"}}
    for name, over in variants.items():
        for w in (0, 500_000):
            cells[f"{name}|w{w}|b1000000|a0"] = dict(firms=50, n=10, k=5, neighbours="successive", rules=[aspiration_rule(w, 1_000_000, 0, **over)], ticks=100, checkpoints=[1, 10, 50, 100])
    for b, a in ((1_000_000, 100_000), (1_000_000, 500_000), (1_000_000, 1_000_000), (500_000, 0), (100_000, 0), (500_000, 50_000)):
        for w in (0, 500_000):
            cells[f"step|w{w}|b{b}|a{a}"] = dict(firms=50, n=10, k=5, neighbours="successive", rules=[aspiration_rule(w, b, a)], ticks=100, checkpoints=[1, 10, 50, 100])
    return cells


def study_res_local():
    """Tie-related choices of local search at coarser contribution resolution, where ties between forms are real."""
    cells = {}
    for bits in (16, 4, 2):
        for name, over in {"strict": {}, "weak": {"accept": "weak"}, "asc_strict": {"order": "asc"}}.items():
            for arm, extra in (("local", []), ("jump10", [rule("search.long_jump", 2, probability_ppm=100_000)])):
                cells[f"b{bits}|{name}|{arm}"] = dict(firms=50, n=10, k=5, neighbours="successive", rules=[local_rule(**over)] + extra, ticks=50, checkpoints=[1, 5, 10, 50], bits=bits)
    return cells


def study_res_imitate():
    variants = {"baseline": {}, "best_ties_high": {"best_ties": "high"}, "local_ties_high": {"local_ties": "high"}, "local_ties_random": {"local_ties": "random"}, "rank_raw": {"rank": "raw"}}
    cells = {}
    for bits in (16, 4, 2):
        for name, over in variants.items():
            for beta in (0, 5):
                cells[f"b{bits}|{name}|beta{beta}"] = dict(firms=5, n=10, k=2, neighbours="successive", rules=[imitate_rule(beta, **over)], ticks=100, checkpoints=[4, 10, 100], enumerate_optima=True, bits=bits)
    return cells


STUDIES = {"res_local": study_res_local, "res_imitate": study_res_imitate, "landscape": study_landscape, "local": study_local, "jump": study_jump, "imitate": study_imitate, "cognitive": study_cognitive, "aspiration": study_aspiration}
BASE_UNUSED = {"landscape": "successive|K2|local", "local": "baseline|K2|local", "jump": "K2|local_only", "imitate": "baseline|K2|beta0", "cognitive": "baseline|K3", "aspiration": "baseline|w0|b1000000|a0"}


# ----------------------------------------------------------------------------------------------------------------- running
def observe(engine, spec):
    """One record of outcomes at the current tick. performance = mean fitness per firm / (n * 65535), or mean scaled performance when enumerated."""
    firms, n = len(engine.forms), engine.n
    maxc = (1 << spec.get("bits", 16)) - 1
    fits = [engine.fitness(f, b) for f, b in enumerate(engine.forms)]
    rec = {"perf": sum(fits) / firms / (n * maxc), "distinct": len(set(engine.forms)), "opt": sum(engine.is_local_optimum(b, f) for f, b in enumerate(engine.forms))}
    if spec.get("enumerate_optima"):
        rec["scaled"] = sum(engine.scaled_ppm(f, b) for f, b in enumerate(engine.forms)) / firms / 1e6
    for r in engine.rules:
        if hasattr(r, "searches"):
            rec["searches"] = r.searches
        if hasattr(r, "joint_firms"):
            h = r.joint_firms
            rec["joint"] = sum(fits[:h]) / h / (n * maxc)
            rec["exper"] = sum(fits[h:]) / (firms - h) / (n * maxc)
    rec["moves"] = engine.counts["local_moves"] + engine.counts["jumps"] + engine.counts["imitations"]
    return rec


def run_one(args):
    cell, spec, seed = args
    W.CONTRIBUTION_BITS = spec.get("bits", 16)          # scratch change of the landscape's resolution, per job; production value is 16
    e = fe.Engine(cfg(seed, spec["firms"], spec["n"], spec["k"], spec["neighbours"], spec["rules"], spec.get("enumerate_optima", False)))
    out = {}
    for t in range(1, spec["ticks"] + 1):
        e.step()
        if t in spec["checkpoints"]:
            out[str(t)] = observe(e, spec)
    return cell, seed, out, e.state_hash()


def run_study(study, seeds, procs, out):
    cells = STUDIES[study]()
    jobs = [(c, s, sd) for c, s in cells.items() for sd in seeds]
    data = {c: {} for c in cells}
    hashes = {c: {} for c in cells}
    with multiprocessing.Pool(procs) as pool:
        for cell, seed, rec, h in pool.imap_unordered(run_one, jobs, chunksize=4):
            data[cell][seed] = rec
            hashes[cell][seed] = h
    Path(out).write_text(json.dumps({"study": study, "seeds": seeds, "cells": {c: {"spec_rules": cells[c]["rules"], "ticks": cells[c]["ticks"]} for c in cells}, "data": data, "hashes": hashes}))


# ----------------------------------------------------------------------------------------------------------------- analysis
def boot_ci(xs, reps=4000, seed=12345):
    """Percentile bootstrap 95% interval of the mean of xs (resampling seeds)."""
    rnd = random.Random(seed)
    n = len(xs)
    means = sorted(sum(xs[rnd.randrange(n)] for _ in range(n)) / n for _ in range(reps))
    return means[int(0.025 * reps)], means[int(0.975 * reps) - 1]


def paired(a, b, seeds, fn):
    """Per-seed differences fn(b) - fn(a) over the common seeds: (mean, lo, hi, dz)."""
    d = [fn(b[s]) - fn(a[s]) for s in seeds]
    m = sum(d) / len(d)
    lo, hi = boot_ci(d)
    sd = statistics.pstdev(d) if len(d) > 1 else 0.0
    return m, lo, hi, (m / sd if sd > 0 else float("nan"))


def metric(key, t):
    return lambda rec: rec[str(t)][key]


def fmt(t, digits=4):
    m, lo, hi = t[:3]
    return f"{m:+.{digits}f} [{lo:+.{digits}f}, {hi:+.{digits}f}]"


def did(a0, a1, b0, b1, seeds, fn):
    """Difference in differences per seed: (b1 - b0) - (a1 - a0) (the headline contrast under choice b minus under choice a)."""
    d = [(fn(b1[s]) - fn(b0[s])) - (fn(a1[s]) - fn(a0[s])) for s in seeds]
    m = sum(d) / len(d)
    lo, hi = boot_ci(d)
    return m, lo, hi


def mean(data, seeds, fn):
    return sum(fn(data[s]) for s in seeds) / len(seeds)


def report(study, path):
    J = json.loads(Path(path).read_text())
    seeds = [int(s) for s in J["seeds"]]
    D = {c: {int(s): r for s, r in v.items()} for c, v in J["data"].items()}
    print(f"<!-- study {study}; {len(seeds)} seeds {seeds[0]}..{seeds[-1]}; cells {len(D)} -->")
    REPORT[study](D, seeds)


def rep_landscape(D, seeds):
    print("Mean over seeds (tick 50 unless stated): performance, distinct forms, firms at a local optimum (of 50).\n")
    print("| neighbours | K | arm | perf T=5 | perf T=50 | distinct T=50 | local optima T=50 |\n|---|---|---|---|---|---|---|")
    for c in D:
        nb, k, arm = c.split("|")
        print(f"| {nb} | {k[1:]} | {arm} | {mean(D[c], seeds, metric('perf', 5)):.4f} | {mean(D[c], seeds, metric('perf', 50)):.4f} | {mean(D[c], seeds, metric('distinct', 50)):.2f} | {mean(D[c], seeds, metric('opt', 50)):.2f} |")
    print("\nRandom minus successive neighbours (same seeds; the landscapes differ, so only initial forms are shared), mean difference [bootstrap 95%]:\n")
    print("| K | arm | perf T=5 | perf T=50 | distinct T=50 | local optima T=50 |\n|---|---|---|---|---|---|")
    for k in (2, 5, 8):
        for arm in ("local", "jump"):
            a, b = D[f"successive|K{k}|{arm}"], D[f"random|K{k}|{arm}"]
            print(f"| {k} | {arm} | {fmt(paired(a, b, seeds, metric('perf', 5)))} | {fmt(paired(a, b, seeds, metric('perf', 50)))} | {fmt(paired(a, b, seeds, metric('distinct', 50)), 2)} | {fmt(paired(a, b, seeds, metric('opt', 50)), 2)} |")
    print("\nHeadline contrasts under each neighbour rule. Jump effect = (local+jump) - (local only) at T=50; K effect = K8 - K2 (local only); DiD = random minus successive:\n")
    print("| contrast | outcome | successive | random | DiD (random - successive) |\n|---|---|---|---|---|")
    for name, key, t, f in (("jump effect K2", "perf", 50, lambda nb: (D[f"{nb}|K2|local"], D[f"{nb}|K2|jump"])),
                            ("jump effect K5", "perf", 50, lambda nb: (D[f"{nb}|K5|local"], D[f"{nb}|K5|jump"])),
                            ("jump effect K8", "perf", 50, lambda nb: (D[f"{nb}|K8|local"], D[f"{nb}|K8|jump"])),
                            ("K effect (8 vs 2, local)", "distinct", 50, lambda nb: (D[f"{nb}|K2|local"], D[f"{nb}|K8|local"])),
                            ("K effect (8 vs 2, local)", "opt", 50, lambda nb: (D[f"{nb}|K2|local"], D[f"{nb}|K8|local"])),
                            ("K effect (8 vs 2, local)", "perf", 50, lambda nb: (D[f"{nb}|K2|local"], D[f"{nb}|K8|local"]))):
        fn = metric(key, t)
        s0, s1 = f("successive")
        r0, r1 = f("random")
        ps, pr = paired(s0, s1, seeds, fn), paired(r0, r1, seeds, fn)
        dd = did(s0, s1, r0, r1, seeds, fn)
        print(f"| {name} | {key} T={t} | {fmt(ps)} | {fmt(pr)} | {fmt(dd)} |")


def rep_local(D, seeds):
    names = ["asc", "desc", "weak", "climb"]
    print("Each variant minus baseline (random order, strict, one move per tick), paired seeds, mean difference [bootstrap 95%]. Performance in 0..1 (mean fitness / (N*65535)).\n")
    print("| variant | K | arm | perf T=1 | perf T=5 | perf T=10 | perf T=50 | distinct T=50 | local optima T=50 |\n|---|---|---|---|---|---|---|---|---|")
    for v in names:
        for k in (2, 5):
            for arm in ("local", "jump10"):
                a, b = D[f"baseline|K{k}|{arm}"], D[f"{v}|K{k}|{arm}"]
                print(f"| {v} | {k} | {arm} | " + " | ".join(fmt(paired(a, b, seeds, metric(key, t)), 3 if key == "perf" else 2) for key, t in (("perf", 1), ("perf", 5), ("perf", 10), ("perf", 50), ("distinct", 50), ("opt", 50))) + " |")
    print("\nHeadline contrast (jump10 - local only, perf T=50) per variant; DiD vs baseline:\n")
    print("| variant | K | jump effect | DiD vs baseline |\n|---|---|---|---|")
    for v in ["baseline"] + names:
        for k in (2, 5):
            fn = metric("perf", 50)
            eff = paired(D[f"{v}|K{k}|local"], D[f"{v}|K{k}|jump10"], seeds, fn)
            dd = "" if v == "baseline" else fmt(did(D[f"baseline|K{k}|local"], D[f"baseline|K{k}|jump10"], D[f"{v}|K{k}|local"], D[f"{v}|K{k}|jump10"], seeds, fn))
            print(f"| {v} | {k} | {fmt(eff)} | {dd} |")
    print("\nFirst tick where mean performance differs: see T=1 column. Baseline levels (mean over seeds):\n")
    print("| K | arm | perf T=1 | T=5 | T=10 | T=50 | distinct T=50 | optima T=50 |\n|---|---|---|---|---|---|---|---|")
    for k in (2, 5):
        for arm in ("local", "jump10"):
            c = D[f"baseline|K{k}|{arm}"]
            print(f"| {k} | {arm} | " + " | ".join(f"{mean(c, seeds, metric(key, t)):.4f}" if key == "perf" else f"{mean(c, seeds, metric(key, t)):.2f}" for key, t in (("perf", 1), ("perf", 5), ("perf", 10), ("perf", 25), ("distinct", 50), ("opt", 50))) + " |")


def rep_jump(D, seeds):
    print("Mean performance, distinct forms, local optima (of 50) at T=50, by jump probability and rule order.\n")
    print("| K | p (ppm) | order | perf T=5 | perf T=50 | distinct T=50 | optima T=50 |\n|---|---|---|---|---|---|---|")
    for k in (2, 5):
        c = D[f"K{k}|local_only"]
        print(f"| {k} | none | local only | {mean(c, seeds, metric('perf', 5)):.4f} | {mean(c, seeds, metric('perf', 50)):.4f} | {mean(c, seeds, metric('distinct', 50)):.2f} | {mean(c, seeds, metric('opt', 50)):.2f} |")
        for ppm in (1_000_000, 300_000, 100_000, 10_000, 1_000):
            for order in ("local_first", "jump_first"):
                c = D[f"K{k}|p{ppm}|{order}"]
                print(f"| {k} | {ppm} | {order} | {mean(c, seeds, metric('perf', 5)):.4f} | {mean(c, seeds, metric('perf', 50)):.4f} | {mean(c, seeds, metric('distinct', 50)):.2f} | {mean(c, seeds, metric('opt', 50)):.2f} |")
    print("\nJump effect (cell minus local only), perf T=50, paired seeds, [bootstrap 95%]; and jump_first minus local_first at the same p:\n")
    print("| K | p (ppm) | jump effect, local first | jump effect, jump first | jump_first - local_first (perf T=50) | same for distinct T=50 | same for optima T=50 |\n|---|---|---|---|---|---|---|")
    for k in (2, 5):
        base = D[f"K{k}|local_only"]
        for ppm in (1_000_000, 300_000, 100_000, 10_000, 1_000):
            lf, jf = D[f"K{k}|p{ppm}|local_first"], D[f"K{k}|p{ppm}|jump_first"]
            print(f"| {k} | {ppm} | {fmt(paired(base, lf, seeds, metric('perf', 50)))} | {fmt(paired(base, jf, seeds, metric('perf', 50)))} | {fmt(paired(lf, jf, seeds, metric('perf', 50)))} | {fmt(paired(lf, jf, seeds, metric('distinct', 50)), 2)} | {fmt(paired(lf, jf, seeds, metric('opt', 50)), 2)} |")


def rep_imitate(D, seeds):
    names = ["template_sequential", "best_ties_high", "local_ties_high", "local_ties_random", "practices_lowest", "rank_raw"]
    print("Scaled performance (0..1). Headline contrast = beta effect: (beta - 0) at T=4, 10, 100, baseline mean [bootstrap 95%]:\n")
    print("| K | beta | beta effect T=4 | T=10 | T=100 | baseline level T=100 | distinct T=100 | optima T=100 (of 5) |\n|---|---|---|---|---|---|---|---|")
    for k in (2, 8):
        for beta in (2, 5):
            a, b = D[f"baseline|K{k}|beta0"], D[f"baseline|K{k}|beta{beta}"]
            print(f"| {k} | {beta} | " + " | ".join(fmt(paired(a, b, seeds, metric("scaled", t)), 3) for t in (4, 10, 100)) + f" | {mean(b, seeds, metric('scaled', 100)):.4f} | {mean(b, seeds, metric('distinct', 100)):.2f} | {mean(b, seeds, metric('opt', 100)):.2f} |")
    print("\nEach variant minus baseline at the same (K, beta), paired seeds (scaled performance T=4 / T=10 / T=100; distinct T=100):\n")
    print("| variant | K | beta | scaled T=4 | scaled T=10 | scaled T=100 | distinct T=100 |\n|---|---|---|---|---|---|---|")
    for v in names:
        for k in (2, 8):
            for beta in (0, 2, 5):
                a, b = D[f"baseline|K{k}|beta{beta}"], D[f"{v}|K{k}|beta{beta}"]
                print(f"| {v} | {k} | {beta} | " + " | ".join(fmt(paired(a, b, seeds, metric(key, t)), 3) for key, t in (("scaled", 4), ("scaled", 10), ("scaled", 100), ("distinct", 100))) + " |")
    print("\nHeadline contrast under each variant: beta effect (beta=5 minus beta=0) on scaled performance at T=100 and T=10; DiD vs baseline:\n")
    print("| variant | K | effect T=10 | DiD T=10 | effect T=100 | DiD T=100 |\n|---|---|---|---|---|---|")
    for v in ["baseline"] + names:
        for k in (2, 8):
            row = []
            for t in (10, 100):
                fn = metric("scaled", t)
                eff = paired(D[f"{v}|K{k}|beta0"], D[f"{v}|K{k}|beta5"], seeds, fn)
                dd = "" if v == "baseline" else fmt(did(D[f"baseline|K{k}|beta0"], D[f"baseline|K{k}|beta5"], D[f"{v}|K{k}|beta0"], D[f"{v}|K{k}|beta5"], seeds, fn), 3)
                row += [fmt(eff, 3), dd]
            print(f"| {v} | {k} | " + " | ".join(row) + " |")


def rep_cognitive(D, seeds):
    names = ["rep_first", "rep_spread", "tie_high", "order_asc", "tick1_trial", "unconstrained", "choice_random"]
    print("Headline contrast = joint minus experiential performance (same run, clones), mean over seeds [bootstrap 95%]:\n")
    print("| variant | K | J-E T=1 | J-E T=2 | J-E T=5 | J-E T=10 | J-E T=50 | J level T=5 | E level T=5 |\n|---|---|---|---|---|---|---|---|---|")
    for v in ["baseline"] + names:
        for k in (3, 7):
            c = D[f"{v}|K{k}"]
            row = []
            for t in (1, 2, 5, 10, 50):
                xs = [c[s][str(t)]["joint"] - c[s][str(t)]["exper"] for s in seeds]
                row.append(fmt((sum(xs) / len(xs),) + boot_ci(xs) + (0,), 3))
            print(f"| {v} | {k} | " + " | ".join(row) + f" | {mean(c, seeds, lambda r: r['5']['joint']):.4f} | {mean(c, seeds, lambda r: r['5']['exper']):.4f} |")
    print("\nVariant minus baseline in the J-E contrast (paired seeds, DiD), and in joint / experiential levels:\n")
    print("| variant | K | DiD J-E T=5 | DiD J-E T=10 | DiD J-E T=50 | joint T=50 | experiential T=50 |\n|---|---|---|---|---|---|---|")
    for v in names:
        for k in (3, 7):
            a, b = D[f"baseline|K{k}"], D[f"{v}|K{k}"]
            cells = []
            for t in (5, 10, 50):
                diffs = [(b[s][str(t)]["joint"] - b[s][str(t)]["exper"]) - (a[s][str(t)]["joint"] - a[s][str(t)]["exper"]) for s in seeds]
                m = sum(diffs) / len(diffs)
                cells.append(fmt((m,) + boot_ci(diffs) + (0,), 3))
            print(f"| {v} | {k} | " + " | ".join(cells) + f" | {fmt(paired(a, b, seeds, metric('joint', 50)), 3)} | {fmt(paired(a, b, seeds, metric('exper', 50)), 3)} |")


def rep_aspiration(D, seeds):
    print("Mean at T=100: performance, search attempts per run, firms at a local optimum (of 50), distinct forms.\n")
    print("| cell | perf T=10 | perf T=100 | attempts T=100 | optima T=100 | distinct T=100 |\n|---|---|---|---|---|---|")
    for c in D:
        print(f"| {c} | {mean(D[c], seeds, metric('perf', 10)):.4f} | {mean(D[c], seeds, metric('perf', 100)):.4f} | {mean(D[c], seeds, metric('searches', 100)):.0f} | {mean(D[c], seeds, metric('opt', 100)):.2f} | {mean(D[c], seeds, metric('distinct', 100)):.2f} |")
    names = ["init_zero", "init_mean", "init_max", "tie_above", "social_sequential"]
    print("\nHeadline contrast: social weight 0.5 minus 0 (above_ppm = 0), paired seeds, under each variant; and the variant's DiD vs baseline:\n")
    print("| variant | outcome | social effect | DiD vs baseline |\n|---|---|---|---|")
    for v in ["baseline"] + names:
        for key, t, digits in (("perf", 100, 4), ("searches", 100, 0), ("opt", 100, 2)):
            fn = metric(key, t)
            a0, a1 = D[f"{v}|w0|b1000000|a0"], D[f"{v}|w500000|b1000000|a0"]
            eff = paired(a0, a1, seeds, fn)
            dd = "" if v == "baseline" else fmt(did(D["baseline|w0|b1000000|a0"], D["baseline|w500000|b1000000|a0"], a0, a1, seeds, fn), digits)
            print(f"| {v} | {key} T={t} | {fmt(eff, digits)} | {dd} |")
    print("\nEach variant minus baseline (same w, above = 0), paired seeds:\n")
    print("| variant | w | perf T=10 | perf T=100 | attempts T=100 | optima T=100 |\n|---|---|---|---|---|---|")
    for v in names:
        for w in (0, 500000):
            a, b = D[f"baseline|w{w}|b1000000|a0"], D[f"{v}|w{w}|b1000000|a0"]
            print(f"| {v} | {w} | {fmt(paired(a, b, seeds, metric('perf', 10)), 4)} | {fmt(paired(a, b, seeds, metric('perf', 100)), 4)} | {fmt(paired(a, b, seeds, metric('searches', 100)), 0)} | {fmt(paired(a, b, seeds, metric('opt', 100)), 2)} |")
    print("\nStep-probability sweep relative to always-search (b=1e6, a=1e6), same w, paired seeds [bootstrap 95%]:\n")
    print("| w | below_ppm | above_ppm | perf T=100 minus always | attempts fraction of always | optima T=100 minus always |\n|---|---|---|---|---|---|")
    for w in (0, 500000):
        ref = D[f"step|w{w}|b1000000|a1000000"]
        for c in D:
            if c.startswith(f"step|w{w}|"):
                _, _, b, a = c.split("|")
                x = D[c]
                frac = mean(x, seeds, metric("searches", 100)) / mean(ref, seeds, metric("searches", 100))
                print(f"| {w} | {b[1:]} | {a[1:]} | {fmt(paired(ref, x, seeds, metric('perf', 100)), 4)} | {frac:.3f} | {fmt(paired(ref, x, seeds, metric('opt', 100)), 2)} |")


def rep_res_local(D, seeds):
    print("Mean over seeds at T=50: performance (0..1), firms at a local optimum (of 50; ties count as not better), distinct forms; then paired differences from `strict`.\n")
    print("| bits | variant | arm | perf T=10 | perf T=50 | optima T=50 | distinct T=50 | moves T=50 |\n|---|---|---|---|---|---|---|---|")
    for c in D:
        print(f"| {c.split('|')[0][1:]} | {c.split('|')[1]} | {c.split('|')[2]} | " + " | ".join(f"{mean(D[c], seeds, metric(k, t)):.4f}" if k == "perf" else f"{mean(D[c], seeds, metric(k, t)):.2f}" for k, t in (("perf", 10), ("perf", 50), ("opt", 50), ("distinct", 50), ("moves", 50))) + " |")
    print("\n| bits | variant minus strict | arm | perf T=10 | perf T=50 | optima T=50 |\n|---|---|---|---|---|---|")
    for bits in (16, 4, 2):
        for v in ("weak", "asc_strict"):
            for arm in ("local", "jump10"):
                a, b = D[f"b{bits}|strict|{arm}"], D[f"b{bits}|{v}|{arm}"]
                print(f"| {bits} | {v} | {arm} | " + " | ".join(fmt(paired(a, b, seeds, metric(k, t)), 4 if k == "perf" else 2) for k, t in (("perf", 10), ("perf", 50), ("opt", 50))) + " |")
    print("\nHeadline contrast (jump10 - local, perf T=50) per variant and resolution:\n\n| bits | variant | jump effect |\n|---|---|---|")
    for bits in (16, 4, 2):
        for v in ("strict", "weak", "asc_strict"):
            print(f"| {bits} | {v} | {fmt(paired(D[f'b{bits}|{v}|local'], D[f'b{bits}|{v}|jump10'], seeds, metric('perf', 50)))} |")


def rep_res_imitate(D, seeds):
    print("Scaled performance (0..1) and distinct forms at T=100, mean over seeds; paired difference of each variant from baseline at the same resolution [bootstrap 95%].\n")
    print("| bits | variant | beta | scaled T=4 | scaled T=10 | scaled T=100 | distinct T=100 | baseline level T=100 |\n|---|---|---|---|---|---|---|---|")
    for bits in (16, 4, 2):
        for v in ("best_ties_high", "local_ties_high", "local_ties_random", "rank_raw"):
            for beta in (0, 5):
                a, b = D[f"b{bits}|baseline|beta{beta}"], D[f"b{bits}|{v}|beta{beta}"]
                print(f"| {bits} | {v} | {beta} | " + " | ".join(fmt(paired(a, b, seeds, metric(k, t)), 3) for k, t in (("scaled", 4), ("scaled", 10), ("scaled", 100), ("distinct", 100))) + f" | {mean(a, seeds, metric('scaled', 100)):.4f} |")
    print("\nHeadline contrast: beta effect (beta=5 minus 0) on scaled performance T=100, per variant and resolution:\n\n| bits | variant | beta effect T=100 | DiD vs baseline |\n|---|---|---|---|")
    for bits in (16, 4, 2):
        for v in ("baseline", "best_ties_high", "local_ties_high", "local_ties_random", "rank_raw"):
            fn = metric("scaled", 100)
            eff = paired(D[f"b{bits}|{v}|beta0"], D[f"b{bits}|{v}|beta5"], seeds, fn)
            dd = "" if v == "baseline" else fmt(did(D[f"b{bits}|baseline|beta0"], D[f"b{bits}|baseline|beta5"], D[f"b{bits}|{v}|beta0"], D[f"b{bits}|{v}|beta5"], seeds, fn), 3)
            print(f"| {bits} | {v} | {fmt(eff, 3)} | {dd} |")


REPORT = {"res_local": rep_res_local, "res_imitate": rep_res_imitate, "landscape": rep_landscape, "local": rep_local, "jump": rep_jump, "imitate": rep_imitate, "cognitive": rep_cognitive, "aspiration": rep_aspiration}


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("study", choices=sorted(STUDIES))
    r.add_argument("--seeds", type=int, default=200)
    r.add_argument("--first-seed", type=int, default=101)
    r.add_argument("--procs", type=int, default=multiprocessing.cpu_count())
    r.add_argument("--out", required=True)
    p = sub.add_parser("report")
    p.add_argument("study", choices=sorted(STUDIES))
    p.add_argument("file")
    a = ap.parse_args()
    if a.cmd == "run":
        run_study(a.study, list(range(a.first_seed, a.first_seed + a.seeds)), a.procs, a.out)
    else:
        report(a.study, a.file)


if __name__ == "__main__":
    main()
