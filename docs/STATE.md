# Project state

The one place that says where everything stands. It links to evidence and does not repeat it. Updated 2027-01-02. If this file and another disagree, this file is wrong: fix it.

**Stage:** the instrument is built and tested. Two rounds of registered experiments are done on two worlds. Partnership mechanisms (`bond.pair`, `bond.joint_division`) exist; both have now had a registered round (`experiments/RQ2-REPORT.md`): no effect of bonds outside the positive control and rule-imposed matching. Nothing here is a claim about real organisms or organizations (CLAUDE.md, model discipline).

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
| `bond.pair` can matter at all (positive control) | Exploratory, by construction | `EXPLORATION.md`, `data/bonds-control-explore-*` | The bond was the only supply route. Shows the instrument works, nothing more. |
| Bonds and sharing raise population, buffer a shock or show pair synergy where other routes exist (DR-030, rq2a to rq2e) | **Not supported** | `RQ2-REPORT.md`, `data/rq2*` | Entities unchanged (A1, A2, B3, B4, C1, C2); cull drop and recovery differ by a few percent or ticks (D); forked bonded pairs do worse at 400 ticks (E2, -25). Evolved bonds are rare (about 1%). Cause of E2 untested. |
| Bond positive control and complement matching (rq2g, rq2b B1/B2) | Registered, done, **by construction** | `RQ2-REPORT.md` | Instrument works; matching rule pairs complementary tags. Not discovery. |
| Interdependence, specialization, boundary, recovery and bonded-pair synergy measures (DR-029) | Used in a registered round; discriminate where the rule forces structure | `RQ2-REPORT.md` | Recovery measure hit a ceiling (all runs recovered, D2 not evaluable). Reciprocal fraction from few bonds is noisy. |
| Firm engine v0 (DR-031) and March engine: NK landscape, local search, long jumps, C-S / Rivkin / Lazer-Friedman imitation, G-L cognitive search, aspiration, survival and births; separate `march` engine | **Built, tested, exploratory only** | `docs/engines/firm.md`, `experiments/firm-*-explore.toml` | Directions match the papers' text; figure values not compared; March Figs 3-4, Levinthal Figs 6-9 not built; representation shifting (G-L Figs 9-10) built as `cognition.representation_shift` (`docs/engines/firm-representation-shift.md`: Fig 9 ordering reproduced, Fig 10 semi-intelligent cost NOT reproduced), Fig 11 not built; every mechanism has declared choices the papers leave open. Nothing registered. |

## What exists

- **Kernel and rules:** 21 rules, integer-only and deterministic, same hashes at any thread count. Catalog in `docs/ODD.md`; decisions DR-001 to DR-030 in `docs/DECISIONS.md`.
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

1. Do partnerships arise and pay where other supply routes exist (`bonds.toml`, `bonds-lock.toml`)?
2. Do pairs that divide together do better than pairs that do not (`bonds-joint.toml` against `null.no_joint_division`)? Whether they are units of selection needs a further measure.
3. Do bonded populations recover from shocks better than bond-free ones?
4. Nested groups (`bond.group`): only if pairs show an effect. What it would need is in DR-029.
5. A literature check for prior art before any novelty claim (CLAUDE.md rule 9).

## Where things are

`CLAUDE.md` rules and mission. `docs/PROPOSAL.md` scope. `docs/ODD.md` model. `docs/DECISIONS.md` decisions. `docs/experiments/` reports, exploration log and data. `experiments/` frozen designs. `docs/plans/` finished plans.
