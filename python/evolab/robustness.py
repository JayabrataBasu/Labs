"""Loader and validator for the robustness study's declared-choice table (DR-032).

The table is data (experiments/robustness/choice-table.toml): claims, and factors with levels. A factor's class says how it is
used: core (varied; its levels multiply the universes of the claims it applies to), stress (run and reported, outside the
classification), analysis (a measurement choice computed from the same runs; adds no universes), fixed (the paper states it).
A level's status says whether the lab can express it today: ready, analysis (computed from existing outputs), engine (needs
new engine work) or unaudited (not yet checked against the code). Universe counts are full factorials; choosing a fraction is a
separate, later, registered decision. Standard library only."""
import hashlib
import tomllib
from math import prod
from pathlib import Path

CLASSES = ("core", "stress", "analysis", "fixed")
STATUSES = ("ready", "analysis", "engine", "unaudited")


class Table:
    def __init__(self, data, sha256):
        self.version = data.get("version")
        self.claims = data.get("claim", [])
        self.factors = data.get("factor", [])
        self.sha256 = sha256
        self._validate()

    def _validate(self):
        if self.version != 1:
            raise ValueError("table version must be 1")
        claim_ids = [c.get("id") for c in self.claims]
        if len(set(claim_ids)) != len(claim_ids):
            raise ValueError("duplicate claim id")
        for c in self.claims:
            if not (c.get("id") and c.get("paper") and c.get("wording")):
                raise ValueError(f"claim needs id, paper and wording: {c}")
        seen = set()
        for f in self.factors:
            fid = f.get("id")
            if fid in seen:
                raise ValueError(f"duplicate factor id {fid}")
            seen.add(fid)
            if f.get("class") not in CLASSES:
                raise ValueError(f"factor {fid}: class must be one of {CLASSES}")
            if not f.get("sources"):
                raise ValueError(f"factor {fid}: sources must be non-empty")
            for cid in f.get("claims", []):
                if cid not in claim_ids:
                    raise ValueError(f"factor {fid}: unknown claim {cid}")
            levels = f.get("level", [])
            names = [lv.get("name") for lv in levels]
            if len(set(names)) != len(names):
                raise ValueError(f"factor {fid}: duplicate level name")
            for lv in levels:
                if lv.get("status") not in STATUSES:
                    raise ValueError(f"factor {fid}: level status must be one of {STATUSES}")
            if f["class"] == "core" and len(levels) < 2:
                raise ValueError(f"core factor {fid} needs at least two levels")
            if f["class"] == "fixed" and len(levels) != 1:
                raise ValueError(f"fixed factor {fid} needs exactly one level")
            if f["class"] == "analysis" and any(lv["status"] != "analysis" for lv in levels):
                raise ValueError(f"analysis factor {fid}: every level must have status 'analysis'")

    def claim_ids(self):
        return [c["id"] for c in self.claims]

    def core_factors(self, claim):
        return [f for f in self.factors if f["class"] == "core" and claim in f.get("claims", [])]

    def universes(self, claim):
        """Full-factorial number of implementation universes for one claim (its core factors only)."""
        if claim not in self.claim_ids():
            raise ValueError(f"unknown claim {claim}")
        return prod(len(f["level"]) for f in self.core_factors(claim))

    def gaps(self):
        """(factor id, level name, status) for every core level that is not yet expressible: engine work or unaudited."""
        return [(f["id"], lv["name"], lv["status"]) for f in self.factors if f["class"] == "core"
                for lv in f["level"] if lv["status"] in ("engine", "unaudited")]


def load(path):
    raw = Path(path).read_bytes()
    return Table(tomllib.loads(raw.decode("utf-8")), hashlib.sha256(raw).hexdigest())
