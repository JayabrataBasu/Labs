"""Fall and recovery after a shock, from a run's series (DR-029). Read-only.

A spec declares the shock's tick and what to compare (there are no defaults):

    [resilience]
    tick = 5000          # every shock.* rule of every arm must act at this tick; an arm may have none
    pre_window = 500     # ticks up to the shock whose mean is the reference
    horizon = 3000       # ticks after the shock that are looked at
    recovered_at = 0.9   # recovered = back to this share of the reference

For `entities` and for `bonded` (the share of entities that have a partner), as `resilience_<which>_*`:
- `pre`: mean over the reference ticks. Everything below is relative to it, and missing if it is 0 or undefined.
- `drop`: 1 - lowest value after the shock / pre. Negative if it never went below the reference.
- `recovered`: 1 if it never fell below `recovered_at`, or fell and came back to it within the horizon; else 0.
- `recovery_ticks`: ticks from the shock to the first recorded value back at `recovered_at` (0 if it never fell below).
  **Missing if it did not recover**, so a comparison of means would leave out exactly the worst runs: test `recovered`, or
  `recovery_ticks_bounded`, which puts the horizon (a lower bound) in their place.
- `end`: mean over the last `pre_window` ticks of the horizon / pre.
The bonded share is undefined once nobody is left, and then all its values but `pre` are missing.

Times are no finer than `series_every`, and a fall that is made good between two records is not seen at all: after a
cull of half the entities, a world with large stocks refilled within about five ticks in a trial run. Record every tick
or two around a cull. A population also drifts without a shock: an arm without one, measured at the same
tick, is the reference for every number here. Near-decomposability (Simon 1962) is the source of the prediction that
worlds made of bonded units lose less or recover sooner; these numbers describe recovery, not modules.
"""
from statistics import fmean

FIELDS = ("tick", "pre_window", "horizon", "recovered_at")


def check(spec):
    """Raises ValueError if the [resilience] section is incomplete or does not fit the run."""
    s = spec["resilience"]
    missing, extra = [k for k in FIELDS if k not in s], [k for k in s if k not in FIELDS]
    if missing or extra:
        raise ValueError(f"[resilience] lacks {missing} and has unknown {extra} (there are no defaults)")
    if any(type(s[k]) is not int for k in FIELDS[:3]):
        raise ValueError("[resilience] tick, pre_window and horizon must be integers")
    if min(s["pre_window"], s["horizon"]) < spec["series_every"]:
        raise ValueError("[resilience] pre_window and horizon must be at least series_every, or they hold no record")
    if s["pre_window"] > s["tick"]:
        raise ValueError("[resilience] pre_window reaches back before the start of the run")
    if s["tick"] + s["horizon"] > spec["ticks"]:
        raise ValueError("[resilience] tick + horizon exceeds ticks")
    if not 0 < s["recovered_at"] <= 1:
        raise ValueError("[resilience] recovered_at must be above 0 and at most 1")


def check_world(config, settings):
    """Every shock of a world must act at the declared tick."""
    for rule in config["rules"]:
        if rule["id"].startswith("shock.") and rule["params"]["tick"] != settings["tick"]:
            raise ValueError(f"{rule['id']} acts at tick {rule['params']['tick']}, but [resilience] declares {settings['tick']}")


def _course(prefix, series, settings):
    """`series`: [(tick, value or None)]. The row of tick t is the state before the step in which a shock at t acts."""
    shock, width, horizon = settings["tick"], settings["pre_window"], settings["horizon"]
    before = [v for t, v in series if shock - width < t <= shock]
    after = [(t, v) for t, v in series if shock < t <= shock + horizon]
    out = dict.fromkeys((f"{prefix}_{k}" for k in ("pre", "drop", "recovered", "recovery_ticks", "recovery_ticks_bounded", "end")))
    if not before or None in before:
        return out
    pre = out[f"{prefix}_pre"] = fmean(before)
    if pre == 0 or not after or any(v is None for _, v in after):
        return out
    mark = settings["recovered_at"] * pre
    fell = next((t for t, v in after if v < mark), None)
    back = shock if fell is None else next((t for t, v in after if t > fell and v >= mark), None)
    last = [v for t, v in after if t > shock + horizon - width]
    out[f"{prefix}_drop"] = 1 - min(v for _, v in after) / pre
    out[f"{prefix}_recovered"] = int(back is not None)
    out[f"{prefix}_recovery_ticks"] = None if back is None else back - shock
    out[f"{prefix}_recovery_ticks_bounded"] = horizon if back is None else back - shock
    out[f"{prefix}_end"] = fmean(last) / pre
    return out


def measure(rows, settings):
    """`rows`: the run's series.csv as dictionaries."""
    if not rows or int(rows[-1]["tick"]) < settings["tick"] + settings["horizon"]:
        raise ValueError("the series ends before the horizon of [resilience]")
    table = [(int(r["tick"]), int(r["entities"]), int(r["bonded"])) for r in rows]
    return {**_course("resilience_entities", [(t, n) for t, n, _ in table], settings),
            **_course("resilience_bonded", [(t, b / n if n else None) for t, n, b in table], settings)}
