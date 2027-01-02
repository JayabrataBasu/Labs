"""A timed landscape change (an INTERVENTION in the sense of CLAUDE.md) and the incumbent-cohort measurement that Levinthal 1997
Figures 6, 7 and 9 need. Docs: docs/engines/firm-landscape-change.md.

world.landscape_change v1 - Levinthal 1997 s4 ("halfway through the simulation (i.e., period 25) the fitness landscape was
    respecified"; Fig 6: only the fitness contribution of the FIRST element; Fig 7: five dimensions) and Gavetti & Levinthal 2000
    (A1.8: "Every five periods, the landscape is perturbed by respecifying a new random draw for the fitness contribution of eight of
    the ten policy choices").
    Params: at_tick (first change, >= 1), repeat_every (0 = one change only, else a change at at_tick + m * repeat_every), count (how many
    decisions are redrawn, chosen by a keyed draw) XOR explicit (a non-empty list of decision indices; then count must be 0), choice
    ("each_time": a fresh keyed choice at every change; "once": the choice of the first change is reused).
    What the sources do not fix, and the choices made here:
     1. A change redraws the WHOLE contribution table (2^(K+1) integers) of each chosen decision, with new Philox keys (world stream 0,
        tick tag 1000 + 2c, c = number of the change); the tables of the other decisions and all interaction sets are untouched, so
        the fitness of a form changes only through the chosen decisions' own contributions. The partners that read the chosen decision
        keep their tables (a contribution of another decision that depends on the chosen decision's VALUE is unchanged as a function).
        Levinthal says "the fitness contribution of the first element" (decision 0 = `explicit = [0]`); G&L do not say which eight.
     2. The change happens in `begin_tick` of its tick, BEFORE the rules listed after this one: list this rule first, so that survival
        (selection.survival_birth's begin_tick) at the change tick already sees the new landscape and the incumbents of period at_tick-1
        are judged on it (Fig 6: incumbents of period 24, change in period 25). Listed after the selection rule the change would act
        one period later: the order is a parameter of the config, not hidden.
     3. Which firms: ALL firms. With one common landscape (world.shared = n) there is one table and every firm changes at once. With
        per-firm landscapes (shared < n) a chosen decision that is SHARED gets the same new common table for every firm; a chosen
        decision that is PRIVATE gets a new private table for each firm (keyed by the firm: tick tag 1001 + 2c, subject firm*32+i).
     4. The decisions at a change are a keyed partial Fisher-Yates over the n decisions (draws of THIS rule's stream, keyed by the tick
        of the change, index j). G&L do not say whether the eight are random each time or fixed: "each_time" is the declared default of
        the configs, "once" is the alternative, and which is used is in the config.
     5. Integer fitness: contributions are redrawn from the same 0..65535 distribution, fitness is the sum; the exhaustive bounds
        cache of every landscape object is invalidated and engine.global_fitness (when enumerated) is recomputed.
     6. Forms do not move at a change; nothing else (aspiration levels, cognitive representations) is reset: stale values are part of
        the experiment (G&L: fixed representations).
    The realised schedule (tick, change number, decisions) is written to manifest.json under "interventions".

measure.incumbent_cohort v1 - the cohort measurement for Levinthal's Figs 6, 7, 9. At the END of tick `at_tick` (after births) every
    slot's firm is an incumbent. From then on, each tick, the firms that selection kills leave the cohort; a newborn that refills the
    slot is NOT an incumbent. Series columns (cumulative, as at the end of each tick):
      cohort_alive           incumbents still alive (Fig 6 = cohort_alive / firms at period 24)
      cohort_alive_jumped    of these, how many have made one or more ACCEPTED long jumps since at_tick + 1 (search.noisy_long_jump)
      cohort_dead            incumbents that have died
      cohort_dead_jumped     of these, how many made one or more accepted long jumps before dying
    Fig 7 = (cohort_alive_jumped / cohort_alive) / (cohort_dead_jumped / cohort_dead). Declared: "long-jump" = an accepted one (the
    paper has every firm try every period, so attempts cannot distinguish anyone); a death at tick t is decided at the start of t, so
    the dead firm made no jump at t (Levinthal footnote 11). Needs selection.survival_birth listed BEFORE this rule and a
    search.noisy_long_jump rule (which exposes which firms jumped this tick).
"""
from ...philox import below, draw


class LandscapeChange:
    id, version = "world.landscape_change", 1
    PARAMS = {"at_tick": int, "repeat_every": int, "count": int, "explicit": list, "choice": str}

    def __init__(self, stream, params):
        self.stream = stream
        self.at_tick, self.repeat_every, self.count = params["at_tick"], params["repeat_every"], params["count"]
        self.explicit, self.choice = list(params["explicit"]), params["choice"]
        if self.at_tick < 1 or self.repeat_every < 0 or self.count < 0:
            raise ValueError("at_tick must be >= 1, repeat_every and count >= 0")
        if self.choice not in ("each_time", "once"):
            raise ValueError("choice must be 'each_time' or 'once'")
        if bool(self.explicit) == (self.count > 0):
            raise ValueError("give exactly one of: count > 0 (random decisions) or a non-empty explicit list (then count = 0)")
        if any(isinstance(d, bool) or not isinstance(d, int) or d < 0 for d in self.explicit) or len(set(self.explicit)) != len(self.explicit):
            raise ValueError("explicit must be distinct non-negative integers")
        self.events = []                     # (tick, change number, decisions)
        self.first_choice = None

    def check(self, engine):
        if self.count > engine.n or any(d >= engine.n for d in self.explicit):
            raise ValueError("a change cannot redraw more decisions than the world has, or one that does not exist")

    def schedule(self, tick):
        """The change number at `tick`, or None."""
        if tick < self.at_tick:
            return None
        if self.repeat_every == 0:
            return 0 if tick == self.at_tick else None
        d = tick - self.at_tick
        return d // self.repeat_every if d % self.repeat_every == 0 else None

    def decisions_at(self, engine, tick):
        if self.explicit:
            return sorted(self.explicit)
        key_tick = tick if self.choice == "each_time" or self.first_choice is None else self.first_choice[0]
        pool = list(range(engine.n))
        for j in range(self.count):
            pick = j + below(draw(engine.seed, self.stream, key_tick, 0, j)[0], engine.n - j)
            pool[j], pool[pick] = pool[pick], pool[j]
        chosen = sorted(pool[:self.count])
        if self.first_choice is None:
            self.first_choice = (tick, chosen)
        return chosen

    def begin_tick(self, engine, tick):
        c = self.schedule(tick)
        if c is None:
            return
        chosen = self.decisions_at(engine, tick)
        seen = set()
        for land in engine.landscapes:       # one object when all firms share one landscape, else one per firm
            if id(land) in seen:
                continue
            seen.add(id(land))
            for d in chosen:
                land.redraw(d, c)
        engine.landscape_epoch += 1
        if engine.global_fitness is not None:
            engine.global_fitness = engine.landscape.max_fitness()
        self.events.append((tick, c, chosen))

    def apply(self, engine, firm, tick):
        pass

    def state_bytes(self, engine):
        return b"".join(t.to_bytes(4, "little") + sum(1 << d for d in ds).to_bytes(4, "little") for t, _, ds in self.events)

    def columns(self, engine):
        return {"landscape_changes": len(self.events)}

    def manifest_record(self):
        return {"id": self.id, "at_tick": self.at_tick, "repeat_every": self.repeat_every, "count": self.count, "explicit": self.explicit,
                "choice": self.choice, "events": [{"tick": t, "change": c, "decisions": ds} for t, c, ds in self.events]}


class IncumbentCohort:
    id, version = "measure.incumbent_cohort", 1
    PARAMS = {"at_tick": int}

    def __init__(self, stream, params):
        self.stream, self.at_tick = stream, params["at_tick"]
        if self.at_tick < 1:
            raise ValueError("at_tick must be >= 1")
        self.member, self.jumped = set(), set()
        self.dead = self.dead_jumped = 0
        self.selection = self.jumper = None

    def check(self, engine):
        ids = [r.id for r in engine.rules]
        if "selection.survival_birth" not in ids or "search.noisy_long_jump" not in ids:
            raise ValueError(f"{self.id} needs selection.survival_birth and search.noisy_long_jump")
        if ids.index("selection.survival_birth") > ids.index(self.id):
            raise ValueError(f"{self.id} must be listed after selection.survival_birth")
        self.selection = engine.rules[ids.index("selection.survival_birth")]
        self.jumper = engine.rules[ids.index("search.noisy_long_jump")]

    def apply(self, engine, firm, tick):
        pass

    def begin_tick(self, engine, tick):
        if tick <= self.at_tick:
            return
        for f in self.selection.last_deaths:
            if f in self.member:
                self.member.discard(f)
                self.dead += 1
                if f in self.jumped:
                    self.jumped.discard(f)
                    self.dead_jumped += 1

    def end_tick(self, engine, tick):
        if tick == self.at_tick:
            self.member = set(range(len(engine.forms)))
        elif tick > self.at_tick:
            self.jumped |= self.member & self.jumper.jumped_this_tick

    def state_bytes(self, engine):
        return (sum(1 << f for f in self.member).to_bytes(16, "little") + sum(1 << f for f in self.jumped).to_bytes(16, "little")
                + self.dead.to_bytes(8, "little") + self.dead_jumped.to_bytes(8, "little"))

    def columns(self, engine):
        return {"cohort_alive": len(self.member), "cohort_alive_jumped": len(self.jumped), "cohort_dead": self.dead, "cohort_dead_jumped": self.dead_jumped}


RULES = (LandscapeChange, IncumbentCohort)
