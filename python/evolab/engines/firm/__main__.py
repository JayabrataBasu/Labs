"""Command line the experiment layer calls: python -m evolab.engines.firm run CONFIG --ticks N --out DIR --series-every S [--threads T]."""
import argparse
import sys
import tomllib

from . import ENGINE_VERSION
from .engine import run


def main(argv):
    if argv[:1] == ["--version"]:
        print(f"firm-engine {ENGINE_VERSION}")
        return 0
    p = argparse.ArgumentParser(prog="evolab.engines.firm")
    p.add_argument("command", choices=["run"])
    p.add_argument("config")
    p.add_argument("--ticks", type=int, required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--series-every", type=int, required=True)
    p.add_argument("--threads", type=int, default=1)   # accepted for contract compatibility; the engine is single-threaded
    a = p.parse_args(argv)
    with open(a.config, "rb") as f:
        cfg = tomllib.load(f)
    run(cfg, a.ticks, a.series_every, a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
