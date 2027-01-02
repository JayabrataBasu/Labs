"""cognition.representation_shift v1 - shifting representations, Gavetti & Levinthal 2000 (ASQ 45(1):113-137), section "Shifting
representations" (pp. 127-131), Figs 9 and 10. Fig 11 (dynamic landscape) is NOT built here (`world.landscape_change` is another module).

A firm has a representation: a set of N1 of its N decisions (see `search.cognitive_experiential`, whose cognitive choice, trial and
constraint code this class reuses by subclassing; that rule is unchanged). At tick 1 every firm makes its cognitive choice: the
represented decisions are set to the best point of the representation (highest total fitness over all completions, ties to the lowest
point), the other decisions keep their values. From tick 2 a firm may SHIFT its representation; after a shift it re-optimises over the
NEW representation in the same tick (the cognitive choice again, other bits kept) and that move is unconditional (the paper: a distinct
set of N1 parameters "will be identified"). Three shift modes, one per firm:
  fixed           never shifts.
  random          each tick, independent of performance, with probability `shift_ppm`: one uniformly chosen represented decision is replaced
                  by a uniformly chosen non-represented one ("simply replaced at random by one of" the others).
  semi_intelligent  deterministic threshold: if fitness is MORE than `threshold_ppm` below the maximum fitness of the population (the paper:
                  25 percent), i.e. (Fmax - F) * 1e6 > threshold_ppm * Fmax, the firm adopts the whole representation of one firm chosen
                  uniformly among the leaders (paper: the top third). Exact integer arithmetic; equality does not trigger.
  mixed           the paper's Fig 9/10 design: the population is three equal groups, in the order fixed, random, semi_intelligent, on ONE
                  landscape, so the "overall population" of the semi-intelligent rule is all the firms (footnote 9's "top 10 instead of top
                  30" fits 90 firms; inference in docs/dossiers/specs/cognitive-group.md A3 item 8). With `clones` = 1 (the paper's design,
                  "clones in position and N1 set, differing only in search mechanism") groups 2 and 3 start as exact copies (form and
                  representation) of group 1; a firm's partner in group 1 is firm index mod (firms / 3).
`experiential` = 0 is the pure cognitive condition of Fig 9 (no trials; the other N-N1 decisions "are left fixed"); `experiential` = 1 is
the joint condition of Fig 10: every firm makes one experiential trial per tick (as `search.cognitive_experiential` does) over the
decisions outside its CURRENT representation (`constrained` = 1, the paper's joint arm) or over all N (`constrained` = 0). A shift
clears the firm's trial memory.

Not fixed by the paper; every one is declared here and varied or tested in docs/engines/firm-representation-shift.md:
 1. The random-shift probability and the horizon: parameters (`shift_ppm`; the run length is the experiment's). Swept, never tuned.
 2. Timing: the shift decision is made from the forms and representations at the START of the rule's pass (a snapshot), so the order of
    firms does not matter; fitness and Fmax are those of the snapshot. Tick 1 is the cognitive choice only; a firm that shifts does not
    also make a trial in that tick. Mortality is not part of this rule (Figs 9, 10 have no selection in the text).
 3. Fitness is the integer sum of contributions (as everywhere in the engine), so "25 percent below" applies to that sum; it is not
    rescaled to the landscape's minimum.
 4. "Top third": the number of leaders is c = ceil(F * leading_ppm / 1e6) over the living firms (F = 90, leading_ppm = 333333: c = 30) and
    the leaders are ALL firms whose fitness is at least the c-th highest fitness. By value, not by rank, because the cloned groups start
    with equal fitness and a rank tie-break by index would make group 1 (fixed) the leaders. With ties at the cut there are more than c.
 5. The leader whose representation is adopted is chosen uniformly among the leaders and may be the firm itself; if the adopted set equals
    the current one nothing happens (no shift counted, no re-optimisation, no memory reset).
 6. Representations start as uniformly random N1-subsets (keyed partial Fisher-Yates, as in the cognitive rule).
 7. The set of leaders may contain firms of every mode, including fixed ones.
Draws (stream of the rule, one keyed draw each, distinct indices): tick 0 indices 0..N1-1 the starting representation; at a shift
decision index 64 the random-shift coin, 65 the dropped decision, 66 the added one, 67 the leader; experiential trials use index 0.
Import note: this module subclasses a rule of `rules.py`, which loads the mechanism modules itself, so import `evolab.engines.firm.engine`
(or `rules`) first, as the other mechanism modules' users do.
"""
from ...philox import below, draw
from ..rules import CognitiveExperiential

ONE = 1_000_000
COIN, DROP, ADD, LEADER = 64, 65, 66, 67
MODES = ("fixed", "random", "semi_intelligent")


class RepresentationShift(CognitiveExperiential):
    id, version = "cognition.representation_shift", 1
    PARAMS = {"n1": int, "mode": str, "shift_ppm": int, "threshold_ppm": int, "leading_ppm": int, "experiential": int, "constrained": int, "clones": int}

    def __init__(self, stream, params):
        self.stream = stream
        self.n1, self.mode, self.shift_ppm = params["n1"], params["mode"], params["shift_ppm"]
        self.threshold_ppm, self.leading_ppm = params["threshold_ppm"], params["leading_ppm"]
        self.experiential, self.constrained, self.clones = params["experiential"], params["constrained"], params["clones"]
        self.choice, self.extra = "argmax", 0                          # attributes the inherited cognitive choice and trial read
        if self.mode not in MODES + ("mixed",):
            raise ValueError(f"mode must be one of {MODES + ('mixed',)}")
        for name in ("shift_ppm", "threshold_ppm"):
            if not 0 <= params[name] <= ONE:
                raise ValueError(f"{name} must be in 0..1000000")
        if not 1 <= self.leading_ppm <= ONE:
            raise ValueError("leading_ppm must be in 1..1000000")
        if self.experiential not in (0, 1) or self.constrained not in (0, 1) or self.clones not in (0, 1):
            raise ValueError("experiential, constrained and clones are 0 or 1")
        if self.clones and self.mode != "mixed":
            raise ValueError("clones = 1 needs mode 'mixed' (three groups cloned from the first)")
        self.shifts = {"random": 0, "semi_intelligent": 0}
        self._snapshot_of = None

    def check(self, engine):
        n, firms = engine.n, len(engine.forms)
        if engine.shared_count != n:
            raise ValueError("representation shift needs one landscape for everybody (world.shared = n)")
        if n > 16:
            raise ValueError("representation shift averages over all 2^N forms: n <= 16")
        if not 1 <= self.n1 < n:
            raise ValueError(f"n1 must be in 1..{n - 1}")
        if self.mode == "mixed" and firms % 3:
            raise ValueError("mode 'mixed' needs the number of firms to be a multiple of 3")
        self.everything = (1 << n) - 1
        self._engine, self._values_epoch = engine, -1
        group = firms // 3 if self.mode == "mixed" else 0
        self.modes = [MODES[f // group] if self.mode == "mixed" else self.mode for f in range(firms)]
        self.rep, self.tried = [], [0] * firms
        for f in range(firms):
            source = f % group if self.clones else f
            pool = list(range(n))
            for j in range(self.n1):
                pick = j + below(draw(engine.seed, self.stream, 0, source, j)[0], n - j)
                pool[j], pool[pick] = pool[pick], pool[j]
            self.rep.append(sum(1 << d for d in pool[: self.n1]))
            if source != f:
                engine.forms[f] = engine.forms[source]
        self.done_cognition = [False] * firms
        self.joint = [True] * firms                                      # every firm has a representation; `constrained` decides the trial set

    def state_bytes(self, engine):
        return (super().state_bytes(engine) + bytes(MODES.index(m) for m in self.modes)
                + self.shifts["random"].to_bytes(8, "little") + self.shifts["semi_intelligent"].to_bytes(8, "little"))

    def copy_firm(self, engine, src, dst):
        super().copy_firm(engine, src, dst)
        self.modes[dst] = self.modes[src]

    def columns(self, engine):
        out = {"landscape_min": min(self.values), "landscape_max": max(self.values), "distinct_representations": len(set(self.rep)),
               "shifts_random": self.shifts["random"], "shifts_semi_intelligent": self.shifts["semi_intelligent"]}
        for mode in MODES:
            members = [f for f in range(len(self.modes)) if self.modes[f] == mode]
            out[f"{mode}_firms"] = len(members)
            out[f"{mode}_fitness_total"] = sum(self.values[engine.forms[f]] for f in members)
        return out

    # ---- the start-of-pass snapshot the semi-intelligent rule reads (firm order cannot matter) ----
    def snapshot(self, engine):
        """Fitness, living firms, Fmax, leaders and representations at the start of this rule's pass. Taken at the first firm of the pass,
        before any firm has shifted, and cached for the pass (`engine.before` is a new list for each rule pass)."""
        if self._snapshot_of is not engine.before:
            living = [f for f in range(len(engine.before)) if engine.alive[f]]
            fit = {f: self.values[engine.before[f]] for f in living}
            count = -(-len(living) * self.leading_ppm // ONE)                          # ceil, exact
            cut = sorted(fit.values(), reverse=True)[count - 1]
            self._snap = {"fit": fit, "max": max(fit.values()), "leaders": [f for f in living if fit[f] >= cut], "rep": list(self.rep)}
            self._snapshot_of = engine.before
        return self._snap

    def wants_shift(self, firm):
        """The semi-intelligent trigger: more than threshold_ppm below the maximum, in exact integers."""
        snap = self._snap
        return (snap["max"] - snap["fit"][firm]) * ONE > self.threshold_ppm * snap["max"]

    def new_representation(self, engine, firm, tick):
        """The representation the firm shifts to, or None."""
        mode, rep = self.modes[firm], self.rep[firm]
        if mode == "random":
            if below(draw(engine.seed, self.stream, tick, firm, COIN)[0], ONE) >= self.shift_ppm:
                return None
            inside = [d for d in range(engine.n) if rep >> d & 1]
            outside = [d for d in range(engine.n) if not rep >> d & 1]
            drop = inside[below(draw(engine.seed, self.stream, tick, firm, DROP)[0], len(inside))]
            add = outside[below(draw(engine.seed, self.stream, tick, firm, ADD)[0], len(outside))]
            return rep ^ (1 << drop) ^ (1 << add)
        if mode == "semi_intelligent" and self.wants_shift(firm):
            leaders = self._snap["leaders"]
            adopted = self._snap["rep"][leaders[below(draw(engine.seed, self.stream, tick, firm, LEADER)[0], len(leaders))]]
            return None if adopted == rep else adopted
        return None

    def apply(self, engine, firm, tick):
        self.snapshot(engine)
        if not self.done_cognition[firm]:
            self.done_cognition[firm] = True
            self.cognitive_choice(engine, firm, tick)
            return
        new = self.new_representation(engine, firm, tick)
        if new is not None:
            self.shifts[self.modes[firm]] += 1
            self.rep[firm], self.tried[firm] = new, 0
            self.cognitive_choice(engine, firm, tick)
            return
        if self.experiential:
            self.trial(engine, firm, tick, 0)


RULES = (RepresentationShift,)
