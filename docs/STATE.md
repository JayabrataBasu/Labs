# Project state

The one place that says where everything stands. It links to evidence and does not repeat it. Updated 2027-01-01. If this file and another disagree, this file is wrong: fix it.

**Stage:** the instrument is built and tested. Two rounds of registered experiments are done on two worlds. A partnership mechanism (`bond.pair`) exists and has had an exploratory run only. Nothing here is a claim about real organisms or organizations (CLAUDE.md, model discipline).

## Claims and their status

"Supported" means a non-zero effect larger than the threshold. It carries no direction, so read the sign in the report.

| Claim | Status | Evidence | Caveat |
|---|---|---|---|
| RQ1 H1 to H5 in the Black Queen and symmetric worlds (10 tests, 30 seeds) | Registered, done | `experiments/RQ1-REPORT.md`, `data/rq1-*` | Symmetric H3 is a transient of run length. Hoarding and drift are open rival explanations for H1. Sensitivity "8 of 8" overstates independence. |
| Containment: between-host excess and sharing (RQ1b2) | Registered, done | `RQ1-REPORT.md` "Second round", `data/rq1b2-*` | Excess is near-guaranteed by the rules. The no-sharing arm holds about 20 times as many guests. Inheritance of guests: smaller than the threshold. |
| Synergy by forked pairs, symmetric world (RQ1c2) | Registered, done | same, `data/rq1c2-*` | Positive at 400 and 1,000 ticks **by construction**. Not evidence of emergent synergy. |
| Capped storage (RQ1d) and 40,000-tick length (RQ1e) | Registered, done | same, `data/rq1d-*`, `rq1e-*` | Black Queen H3 negative, symmetric positive at 10,000 ticks and gone at 40,000. |
| First RQ1b and RQ1c attempts | **Withdrawn** as tests | `data/*-withdrawn-*`, DR-026 | Faulty random control; single synergy horizon. |
| Group and coalition detection | Failed its construct check | `experiments/CONSTRUCT-CHECK.md` | RQ1 H2 became "partner association" (DR-019 deviation, owner approved). |
| Who-fed-whom | Descriptive only | DR-021, `EXPLORATION.md` | `cross_supply_share` does not discriminate from the neutral arm. |
| `bond.pair` sharing has an effect | **Not shown** (exploratory, 5 seeds) | `EXPLORATION.md`, DR-027, `data/bonds-explore-*` | Intact equals no-sharing; partners are no more complementary than co-located pairs. Not registered. |

## What exists

- **Kernel and rules:** 20 rules (19 plus `bond.pair`), integer-only and deterministic, same hashes at any thread count. Catalog in `docs/ODD.md`; decisions DR-001 to DR-027 in `docs/DECISIONS.md`.
- **Python layer:** freeze, run, report, infer, check, calibrate, and now `analysis` (below). Tests in `docs/TESTING.md`.
- **Studio and editor:** local web pages. Not tested on macOS, Windows browsers, or small screens.
- **Reviews:** independent review and two bug sweeps, `docs/BUG-SWEEP.md` (every finding is fixed or recorded as left alone, with a reason).

## Reproducing a registered result

A frozen record stores the spec, the run configs, the analysis-code hash and (from 2027-01-01) the analysis commit. The analysis code keeps changing, so rerun a registered spec with the code it was registered with:

```
PYTHONPATH=python python3 -m evolab analysis experiments/<spec>.toml --out /tmp/reg
PYTHONPATH=/tmp/reg/python python3 -m evolab run experiments/<spec>.toml --out <folder> --jobs 4
```

The export is checked against the recorded hash and refuses on a mismatch. The RQ1 specs (`rq1-*`) were frozen before hashes were recorded: check out commit `2c0cd7d`. The second-round specs export from their own freezing commit. Use the `lab` binary of that commit too (`lab_sha256` is in each `experiment.json`).

## Open questions, in order

1. Can bonds work here at all? A positive control with forced complementary pairs would tell whether the world or the mechanism is at fault.
2. Do bonded pairs recover from shocks better (modularity)? Needs a recovery measure, no new rule.
3. A specialization (division-of-labor) measure, separate from dependence.
4. Option B (joint division, DR-027 extension point) only if bonds show an effect.
5. A literature check for prior art before any novelty claim (CLAUDE.md rule 9).

## Where things are

`CLAUDE.md` rules and mission. `docs/PROPOSAL.md` scope. `docs/ODD.md` model. `docs/DECISIONS.md` decisions. `docs/experiments/` reports, exploration log and data. `experiments/` frozen designs. `docs/plans/` finished plans.
