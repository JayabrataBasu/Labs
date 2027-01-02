#!/usr/bin/env python3
"""Levinthal (1997) Figure 8: mean and SD of the number of local peaks of an NK landscape, N = 10, K = 0..8. Stdlib only.

Every one of the 2^N forms is enumerated with the firm engine's integer-fitness Landscape (python/evolab/engines/firm/world.py).
A form is a peak when no one-attribute change has STRICTLY higher fitness (the engine's `is_local_optimum`: ties count as peaks);
`strict` counts forms whose fitness is strictly above all N neighbours. With 16-bit contributions summed over N loci the two differ
rarely (reported).

    python3 scripts/levinthal_fig8.py [--landscapes 1000] [--first-seed 1] [--neighbours successive] [--n 10] [--kmin 0] [--kmax 8] [--procs 4]
"""
import argparse
import multiprocessing
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))

from evolab.engines.firm import world as W   # noqa: E402


def count_peaks(n, k, seed, neighbours="successive"):
    """(weak peaks, strict peaks) over all 2^n forms of the landscape with this seed."""
    land = W.Landscape(n, k, neighbours, seed)
    fit = [land.fitness(b) for b in range(1 << n)]
    weak = strict = 0
    for b, f in enumerate(fit):
        best = max(fit[b ^ (1 << d)] for d in range(n))
        weak += best <= f
        strict += best < f
    return weak, strict


def _job(args):
    return count_peaks(*args)


def study(n, k, seeds, neighbours, procs=1):
    jobs = [(n, k, s, neighbours) for s in seeds]
    if procs > 1:
        with multiprocessing.Pool(procs) as pool:
            out = pool.map(_job, jobs, chunksize=8)
    else:
        out = [_job(j) for j in jobs]
    return [w for w, _ in out], [s for _, s in out]


def summary(counts):
    return statistics.mean(counts), statistics.stdev(counts) if len(counts) > 1 else 0.0


def main(argv):
    p = argparse.ArgumentParser()
    p.add_argument("--landscapes", type=int, default=1000)
    p.add_argument("--first-seed", type=int, default=1)
    p.add_argument("--neighbours", default="successive", choices=["successive", "random"])
    p.add_argument("--n", type=int, default=10)
    p.add_argument("--kmin", type=int, default=0)
    p.add_argument("--kmax", type=int, default=8)
    p.add_argument("--procs", type=int, default=4)
    a = p.parse_args(argv)
    seeds = range(a.first_seed, a.first_seed + a.landscapes)
    print(f"N={a.n} neighbours={a.neighbours} landscapes={a.landscapes} seeds={seeds.start}..{seeds.stop - 1}")
    print("K | mean peaks | SD | SE of mean | mean strict peaks | landscapes with a tie-peak difference")
    for k in range(a.kmin, a.kmax + 1):
        weak, strict = study(a.n, k, seeds, a.neighbours, a.procs)
        m, sd = summary(weak)
        ms, _ = summary(strict)
        diff = sum(w != s for w, s in zip(weak, strict))
        print(f"{k} | {m:.2f} | {sd:.2f} | {sd / len(weak) ** 0.5:.2f} | {ms:.2f} | {diff}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
