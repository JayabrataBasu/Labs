"""Runs one March world: validates a config (no defaults), steps the model, writes series.csv and manifest.json for the experiment layer."""
import csv
import hashlib
import json
import subprocess
import time
from pathlib import Path

from . import ENGINE_ID, ENGINE_VERSION
from .world import Model

TOP = {"engine", "seed", "world", "variant"}
WORLD = {"m", "n", "p1_slow_ppm", "p1_fast_ppm", "fast_count", "p2_ppm", "p3_ppm", "p4_ppm"}
VARIANT = {"knowledge_measure": ("net", "count"), "zero_votes": ("abstain", "random"), "member_update": ("one_step", "two_step"),
           "k_when_code_zero": ("margin", "voters"), "env_timing": ("end", "start"),
           "zero_score": ("stored", "randomized")}
MAX_M = 1 << 12


def _integer(value, low, high, name):
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise ValueError(f"{name} must be an integer in {low} .. {high}")


def check(cfg):
    problems = [f"unknown key {k!r}" for k in cfg if k not in TOP] + [f"missing key {k!r}" for k in TOP if k not in cfg]
    if problems:
        raise ValueError("; ".join(problems))
    if cfg["engine"] != ENGINE_ID:
        raise ValueError(f"engine must be {ENGINE_ID!r}")
    _integer(cfg["seed"], 0, (1 << 64) - 1, "seed")
    for section, keys in (("world", WORLD), ("variant", VARIANT)):
        got = cfg[section]
        bad = [f"unknown {section} key {k!r}" for k in got if k not in keys] + [f"missing {section} key {k!r}" for k in keys if k not in got]
        if bad:
            raise ValueError("; ".join(bad))
    w = cfg["world"]
    _integer(w["m"], 1, MAX_M, "m")
    _integer(w["n"], 1, 1 << 16, "n")
    _integer(w["fast_count"], 0, w["n"] if isinstance(w["n"], int) else 0, "fast_count")
    for key in ("p1_slow_ppm", "p1_fast_ppm", "p2_ppm", "p3_ppm", "p4_ppm"):
        _integer(w[key], 0, 1_000_000, key)
    for key, allowed in VARIANT.items():
        if cfg["variant"][key] not in allowed:
            raise ValueError(f"variant.{key} must be one of {list(allowed)}")
    v = cfg["variant"]
    if v["zero_score"] == "randomized" and v["zero_votes"] != "random":
        raise ValueError('variant.zero_score = "randomized" needs zero_votes = "random" (it would silently do nothing otherwise)')


SERIES_COLUMNS = ["tick", "n", "m", "code_correct", "code_net", "code_nonzero", "members_correct", "members_net", "slow_count", "slow_correct",
                  "slow_net", "fast_count", "fast_correct", "fast_net", "superior", "code_changes", "member_changes", "turnovers", "flips"]


def _git_dirty():
    try:
        root = Path(__file__).resolve().parents[4]
        return bool(subprocess.run(["git", "-C", str(root), "status", "--porcelain"], capture_output=True, text=True).stdout.strip())
    except OSError:
        return True


def state_hash(model):
    return hashlib.sha256(model.state_bytes()).hexdigest()


def run(cfg, ticks, series_every, out):
    check(cfg)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    model = Model(cfg)
    rows = [model.row()]
    started = time.perf_counter()
    for t in range(1, ticks + 1):
        model.step()
        if t % series_every == 0 or t == ticks:
            rows.append(model.row())
    seconds = max(time.perf_counter() - started, 1e-9)
    with open(out / "series.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SERIES_COLUMNS)
        w.writeheader()
        w.writerows(rows)
    manifest = {"engine": ENGINE_ID, "engine_version": ENGINE_VERSION, "final_sha256": state_hash(model), "git_dirty": _git_dirty(),
                "entity_ticks_per_second": int(model.n * ticks / seconds), "ticks": ticks, "series_every": series_every,
                "config_sha256": hashlib.sha256(json.dumps(cfg, sort_keys=True).encode()).hexdigest(), "variant": cfg["variant"]}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    return manifest
