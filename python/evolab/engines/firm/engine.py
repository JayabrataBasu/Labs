"""Runs one firm-world: validates a config (no defaults), steps rules in listed order over firms in index order, writes
series.csv and manifest.json in the layout the experiment layer reads."""
import csv
import hashlib
import json
import subprocess
import time
from pathlib import Path

from . import ENGINE_ID, ENGINE_VERSION
from .rules import REGISTRY
from .world import Landscape, initial_form, shared_set

TOP = {"engine", "seed", "world", "rules"}
WORLD = {"firms", "n", "k", "neighbours", "shared", "enumerate_optima"}
SERIES_COLUMNS = ["tick", "firms", "fitness_total", "fitness_max", "fitness_min", "distinct_forms", "at_local_optimum",
                  "global_fitness", "at_global_optimum", "scaled_ppm_total", "local_moves", "jumps", "imitations"]


def check(cfg):
    problems = [f"unknown key {k!r}" for k in cfg if k not in TOP] + [f"missing key {k!r}" for k in TOP if k not in cfg]
    if problems:
        raise ValueError("; ".join(problems))
    if cfg["engine"] != ENGINE_ID:
        raise ValueError(f"engine must be {ENGINE_ID!r}")
    if not isinstance(cfg["seed"], int) or not 0 <= cfg["seed"] < 1 << 64:
        raise ValueError("seed must be an integer in 0 .. 2^64-1")
    w = cfg["world"]
    bad = [f"unknown world key {k!r}" for k in w if k not in WORLD] + [f"missing world key {k!r}" for k in WORLD if k not in w]
    if bad:
        raise ValueError("; ".join(bad))
    if not isinstance(w["firms"], int) or w["firms"] < 1:
        raise ValueError("firms must be a positive integer")
    streams = set()
    for rule in cfg["rules"]:
        if set(rule) != {"id", "version", "stream", "params"}:
            raise ValueError("a rule needs exactly id, version, stream, params")
        cls = REGISTRY.get(rule["id"])
        if cls is None:
            raise ValueError(f"unknown rule {rule['id']!r}; known: {sorted(REGISTRY)}")
        if rule["version"] != cls.version:
            raise ValueError(f"rule {rule['id']} is version {cls.version}, the config asks for {rule['version']}")
        if not isinstance(rule["stream"], int) or not 1 <= rule["stream"] < 1 << 16 or rule["stream"] in streams:
            raise ValueError("rule streams must be distinct integers in 1 .. 65535 (stream 0 is world set-up)")
        streams.add(rule["stream"])
        if set(rule["params"]) != set(cls.PARAMS):
            raise ValueError(f"rule {rule['id']} takes exactly {sorted(cls.PARAMS)}, got {sorted(rule['params'])}")
        for name, kind in cls.PARAMS.items():
            if isinstance(rule["params"][name], bool) or not isinstance(rule["params"][name], kind):
                raise ValueError(f"rule {rule['id']}: {name} must be {kind.__name__}")


class Engine:
    def __init__(self, cfg):
        check(cfg)
        self.cfg, self.seed = cfg, cfg["seed"]
        w = cfg["world"]
        self.n, self.shared_count = w["n"], w["shared"]
        self.enumerate = w["enumerate_optima"]
        self.shared = shared_set(self.seed, w["n"], w["shared"])
        if w["shared"] == w["n"]:                      # one landscape for everybody
            self.landscapes = [Landscape(w["n"], w["k"], w["neighbours"], self.seed)] * w["firms"]
        else:
            self.landscapes = [Landscape(w["n"], w["k"], w["neighbours"], self.seed, firm=f, shared=self.shared) for f in range(w["firms"])]
        self.landscape = self.landscapes[0]
        self.forms = [initial_form(self.seed, i, w["n"]) for i in range(w["firms"])]
        self.before = list(self.forms)                 # forms at the start of the rule now running (for rules that look at other firms)
        self.wants_imitation = [False] * w["firms"]
        self.landscape_epoch = 0                        # +1 at every landscape change; rules that cache landscape values compare it
        self.alive = [True] * w["firms"]               # False only between a death and a birth inside one tick (selection rules); rules skip dead firms
        self.rules = [REGISTRY[r["id"]](r["stream"], r["params"]) for r in cfg["rules"]]
        for rule in self.rules:
            rule.check(self)
        self.counts = {"local_moves": 0, "jumps": 0, "imitations": 0}
        self.tick = 0
        self.global_fitness = self.landscape.max_fitness() if self.enumerate and w["shared"] == w["n"] else None

    def fitness(self, firm, bits):
        return self.landscapes[firm].fitness(bits)

    def scaled_ppm(self, firm, bits):
        """Performance scaled to 0..1000000 between the landscape's worst and best form (Csaszar & Siggelkow 2010, 3.1),
        rounded down. Needs exhaustive bounds, so n <= 20."""
        low, high = self.landscapes[firm].bounds()
        return 0 if high == low else (self.fitness(firm, bits) - low) * 1_000_000 // (high - low)

    def step(self, order=None):
        """One tick: every rule's optional `begin_tick` hook, then each rule over the living firms (ascending index, or `order`, which
        exists so that tests can show the outcome does not depend on it), then every rule's optional `end_tick` hook."""
        self.tick += 1
        firms = range(len(self.forms)) if order is None else order
        for rule in self.rules:
            if hasattr(rule, "begin_tick"):
                rule.begin_tick(self, self.tick)
        for rule in self.rules:
            self.before = list(self.forms)
            for firm in firms:
                if self.alive[firm]:
                    rule.apply(self, firm, self.tick)
        for rule in self.rules:
            if hasattr(rule, "end_tick"):
                rule.end_tick(self, self.tick)

    def is_local_optimum(self, bits, firm=0):
        here = self.fitness(firm, bits)
        return all(self.fitness(firm, bits ^ (1 << d)) <= here for d in range(self.n))

    def extra_columns(self):
        extra = {}
        for rule in self.rules:
            extra.update(getattr(rule, "columns", lambda engine: {})(self))
        return extra

    def row(self):
        fits = [self.fitness(f, b) for f, b in enumerate(self.forms)]
        top = self.global_fitness
        scaled = sum(self.scaled_ppm(f, b) for f, b in enumerate(self.forms)) if self.enumerate else ""
        return {"tick": self.tick, "firms": len(fits), "fitness_total": sum(fits), "fitness_max": max(fits), "fitness_min": min(fits),
                "distinct_forms": len(set(self.forms)), "at_local_optimum": sum(self.is_local_optimum(b, f) for f, b in enumerate(self.forms)),
                "global_fitness": "" if top is None else top, "at_global_optimum": "" if top is None else sum(f == top for f in fits), "scaled_ppm_total": scaled,
                "local_moves": self.counts["local_moves"], "jumps": self.counts["jumps"], "imitations": self.counts["imitations"], **self.extra_columns()}

    def state_hash(self):
        data = self.tick.to_bytes(8, "little") + b"".join(b.to_bytes(4, "little") for b in self.forms)
        for rule in self.rules:                                  # rules that keep state of their own add it to the hash
            data += getattr(rule, "state_bytes", lambda engine: b"")(self)
        return hashlib.sha256(data).hexdigest()


def _git_dirty():
    try:
        root = Path(__file__).resolve().parents[4]
        return bool(subprocess.run(["git", "-C", str(root), "status", "--porcelain"], capture_output=True, text=True).stdout.strip())
    except OSError:
        return True


def run(cfg, ticks, series_every, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    engine = Engine(cfg)
    rows = [engine.row()]
    started = time.perf_counter()
    for t in range(1, ticks + 1):
        engine.step()
        if t % series_every == 0 or t == ticks:
            rows.append(engine.row())
    seconds = max(time.perf_counter() - started, 1e-9)
    with open(out / "series.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    config_text = json.dumps(cfg, sort_keys=True)
    interventions = [r.manifest_record() for r in engine.rules if hasattr(r, "manifest_record")]
    manifest = {"engine": ENGINE_ID, "engine_version": ENGINE_VERSION, "final_sha256": engine.state_hash(), "git_dirty": _git_dirty(),
                "entity_ticks_per_second": int(len(engine.forms) * ticks / seconds), "ticks": ticks, "series_every": series_every,
                "config_sha256": hashlib.sha256(config_text.encode()).hexdigest(),
                "rules": [{"id": r["id"], "version": r["version"], "stream": r["stream"]} for r in cfg["rules"]]}
    if interventions:                                # CLAUDE.md: the intervention schedule is recorded (schedule and the events that actually happened)
        manifest["interventions"] = interventions
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    return manifest
