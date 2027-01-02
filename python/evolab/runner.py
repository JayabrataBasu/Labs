"""Runs an experiment: one `lab run` per (arm, sweep point, seed), in parallel processes."""
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tomllib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from . import bonds, capability, counterfactual, data, metrics, resilience, toml_out
from . import spec as specmod


def lab_binary():
    path = os.environ.get("LAB_BIN")
    if path:
        return path
    release = Path(__file__).resolve().parents[2] / "target" / "release"
    for name in ("lab", "lab.exe"):
        if (release / name).exists():
            return str(release / name)
    raise FileNotFoundError("lab binary not found: run `cargo build --release` or set LAB_BIN")


PYTHON_ENGINES = sorted(p.name for p in (Path(__file__).resolve().parent / "engines").iterdir() if (p / "__main__.py").is_file())


def engine_command(engine):
    """The command prefix of an engine: the Rust binary for `cell`, this package's Python module for `firm` (DR-031)."""
    if engine == "cell":
        return [lab_binary()]
    if engine in PYTHON_ENGINES:
        return [sys.executable, "-m", f"evolab.engines.{engine}"]
    raise ValueError(f"unknown engine {engine!r}")


def engine_env(engine):
    env = dict(os.environ)
    if engine != "cell":
        env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1]) + os.pathsep + env.get("PYTHONPATH", "")
    return env


def source_hash(folder=Path(__file__).resolve().parent):
    return specmod.analysis_sha256(folder)


def clear_run_folder(out):
    """Raw observation windows left by an earlier run must not be read as this run's."""
    shutil.rmtree(Path(out) / "obs", ignore_errors=True)


def _file_sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _uncommitted(paths):
    """Of `paths`, those that git does not have committed and unchanged. Empty outside a git repository."""
    folder = str(Path(paths[0]).resolve().parent)
    if subprocess.run(["git", "-C", folder, "rev-parse", "--git-dir"], capture_output=True).returncode != 0:
        return []
    bad = []
    for p in paths:
        tracked = subprocess.run(["git", "-C", folder, "ls-files", "--error-unmatch", str(Path(p).resolve())], capture_output=True).returncode == 0
        clean = subprocess.run(["git", "-C", folder, "diff", "--quiet", "HEAD", "--", str(Path(p).resolve())], capture_output=True).returncode == 0
        if not (tracked and clean):
            bad.append(Path(p).name)
    return bad


def _run_one(job):
    binary, out, config_text, ticks, series_every, threads, observe, recovery, engine = job
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    clear_run_folder(out)
    (out / "config.toml").write_text(config_text)
    command = [*binary, "run", str(out / "config.toml"), "--ticks", str(ticks), "--threads", str(threads), "--out", str(out), "--series-every", str(series_every)]
    if observe:
        command += ["--observe-window", str(observe["window"]), "--observe-count", str(observe["count"])]
    done = subprocess.run(command, capture_output=True, text=True, env=engine_env(engine))
    if done.returncode != 0:
        return {"ok": False, "out": str(out), "error": done.stderr.strip()}
    manifest = json.loads((out / "manifest.json").read_text())
    result = {"ok": True, "out": str(out), "final_sha256": manifest["final_sha256"], "git_dirty": manifest["git_dirty"],
              "entity_ticks_per_second": manifest["entity_ticks_per_second"], "measures": {}}
    if observe or recovery:
        try:
            if observe:
                result["measures"].update(_analyse(binary[0], out, tomllib.loads(config_text), ticks, observe))
            if recovery:
                result["measures"].update(resilience.measure(series_rows(out / "series.csv"), recovery))
        except Exception as error:  # a failed analysis is a failed run, reported with the others
            return {"ok": False, "out": str(out), "error": f"analysis failed: {error!r}"}
    return result


def _analyse(binary, out, config, ticks, observe):
    rows, summary = metrics.analyse_run(out, config, observe)
    if observe["counterfactual_pairs"]:
        last = data.read_window(data.windows(out)[-1])
        summary.update(counterfactual.run(binary, out / f"ckpt-{ticks}.bin", out / "config.toml", list(last.entities_end.values()),
                                          capability.chemistry_of(config), observe["counterfactual_pairs"],
                                          observe["counterfactual_ticks"], observe["shuffle_seed"], out))
        if bonds.has_bond_rule(config):
            summary.update(counterfactual.run_bonded(binary, out / f"ckpt-{ticks}.bin", out / "config.toml", last, capability.chemistry_of(config),
                                                     observe["counterfactual_pairs"], observe["counterfactual_ticks"], observe["shuffle_seed"], out))
    write_rows(out / "windows.csv", rows)
    (out / "metrics.json").write_text(json.dumps(summary, indent=1) + "\n")
    if not observe["keep_raw"]:
        shutil.rmtree(out / "obs")
    return summary


def write_rows(path, rows):
    keys = list(dict.fromkeys(k for row in rows for k in row))
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


def run_experiment(spec_path, out_root, jobs, exploratory=False):
    spec, text, base_path = specmod.load(spec_path)
    root = Path(out_root) / spec["name"]
    if exploratory:
        high = [s for s in spec["seeds"] if s >= specmod.EXPLORATORY_SEED_LIMIT]
        if high:
            raise SystemExit(f"refusing to run: seeds from {specmod.EXPLORATORY_SEED_LIMIT} up are reserved for registered runs: {high}")
    else:
        problems = specmod.verify_frozen(spec_path)
        if problems:
            raise SystemExit("refusing to run: " + "; ".join(problems) + "\n(use --exploratory for runs that are not part of a registered design)")
        loose = _uncommitted([spec_path, specmod.frozen_path(spec_path)])
        if loose:
            raise SystemExit("refusing to run: commit the spec and its frozen record first, so the design is on record before its results: " + ", ".join(loose))
    if (root / "experiment.json").exists():
        raise SystemExit(f"refusing to run: {root} already holds results; choose another --out (results are never overwritten)")
    base_cfg = tomllib.loads(base_path.read_text())
    runs = specmod.expand(spec, base_cfg)
    root.mkdir(parents=True, exist_ok=True)
    engine = spec.get("engine", "cell")
    binary = engine_command(engine)
    version = subprocess.run([*binary, "--version"], capture_output=True, text=True, env=engine_env(engine)).stdout.strip()
    (root / "experiment.json").write_text(json.dumps({
        "name": spec["name"], "registered": not exploratory, "spec_text": text, "spec_sha256": specmod.sha256(text.encode()),
        "base_config": str(base_path), "engine": engine, "lab_binary": " ".join(binary), "lab_sha256": _file_sha256(binary[0]) if engine == "cell" else source_hash(), "lab_version": version, "analysis_sha256": source_hash(), "n_runs": len(runs),
        "primary_outcome": spec["primary_outcome"], "analysis_plan": spec["analysis_plan"]}, indent=1) + "\n")
    work = [(binary, str(root / r["arm"] / r["point"] / f"seed-{r['seed']}"), toml_out.dumps(r["config"]), spec["ticks"],
             spec["series_every"], spec["threads"], spec.get("observe"), spec.get("resilience"), engine) for r in runs]
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        results = list(pool.map(_run_one, work))
    failed = [r for r in results if not r["ok"]]
    rows = []
    for run, result in zip(runs, results):
        if not result["ok"]:
            continue
        last = last_row(Path(result["out"]) / "series.csv")
        # Run-level measures are averages over the observation windows (resilience_*: the whole series); series columns are the last tick.
        measures = {k: ("" if v is None else v) for k, v in result["measures"].items()}
        rows.append({"arm": run["arm"], "point": run["point"], "seed": run["seed"], "final_sha256": result["final_sha256"], **last, **measures})
    if rows:
        write_rows(root / "summary.csv", rows)
    if failed:
        raise SystemExit(f"{len(failed)} of {len(runs)} runs failed; first: {failed[0]['out']}: {failed[0]['error']}")
    return root


def series_rows(series_csv):
    with open(series_csv, newline="") as f:
        return list(csv.DictReader(f))


def last_row(series_csv):
    return series_rows(series_csv)[-1]
