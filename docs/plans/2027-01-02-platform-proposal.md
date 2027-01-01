# Proposal: one experiment layer, several world engines (DR-031)

Status: DRAFT for the owner's approval. Nothing here is built. Dossiers for the first candidate mechanisms are in `docs/dossiers/` (agent drafts, not yet reviewed).

## 1. Purpose
A single person should be able to state a world, its assumptions, rules and variables, run it across seeds against nulls, and get the same registered, replayable analysis, whatever the question:
- **Emergent organization without given forms** (the mission core): the cell kernel engine, as now.
- **Firm-level strategy questions** (search, aspiration, cognition, imitation, learning): a second engine.
- Later worlds: new engines under the same layer.

This adds engines. It drops nothing from the mission.

## 2. Shape
```
spec (TOML): engine, world, arms (transforms/nulls), sweeps, seeds, hypotheses
   |
experiment layer (engine-independent): freeze, registration guard, expand, run, infer, report
   |  engine contract
engines: cell (Rust, exists) | firm (new) | ...
   |
engine-specific measures live with their engine
```
What is engine-independent today: `spec.py`, `stats.py`, `registered.py`, the report and inference code. What is cell-specific: `organization`, `bonds`, `counterfactual`, `resilience`, `flux`, `groups`, `capability`. Only the first group is the layer; the second moves under `engines/cell/` without changing behaviour.

**Engine contract (what any engine must do):**
1. `--version` prints a stable identifier; the manifest records engine id, version and every mechanism's id and version.
2. `run <config> --ticks --seed --out` writes `summary.csv` (one row of named integer or decimal outcomes), optional `series.csv`, and the final state hash.
3. Same config and seed give the same hash on every platform, at any thread count. CI replays pinned worlds.
4. Mechanisms are versioned. Behaviour changes bump the version.
5. The engine states which transforms (nulls, ablations) it supports, by name.

A spec gets `engine = "cell"` by default, so all existing specs and frozen records stay valid.

## 3. Numeric policy (every engine)
- State is integers or declared fixed-point. Floats only in analysis.
- Each formula states its scale, rounding direction and overflow bound. Python engines assert the same 64-bit bounds, so both engines overflow identically.
- RNG is the counter-based scheme of DR-003, key (seed, stream, tick, entity, purpose). The Python version is checked against test vectors generated from the Rust one.
- **Differential tests:** each mechanism has an independently written reference implementation (different structure, ideally written from the primary source, not from the code). They must agree on state hashes over many small random cases.
- **Known-answer tests** come from the dossier (analytic limits, published qualitative results with their conditions).

## 4. Vetting gate (before any mechanism is built)
1. A search agent writes a dossier from primary sources (template `docs/dossiers/TEMPLATE.md`): formulation, concept test, known answers, pitfalls, null fit, translation chain, prior art, verdict. Each claim is tagged verified or unverified.
2. A second agent re-checks every citation and formula against the sources.
3. The owner reviews. Agent verdicts are model output and approve nothing.
4. Only BUILD or BUILD WITH CAVEATS mechanisms enter the build list. Nulls are those the dossier justifies. If none is meaningful, a recorded reason replaces it. This supersedes the blanket "every experiment ships N1 to N5" of DR-007, for the new engines.

## 5. Firm engine, first version (subject to dossiers)
Firms hold a vector of decisions on a seeded landscape; mechanisms decide how a firm searches and updates: local and long-jump search, aspiration, representation-guided search, imitation. One population per run, a small integer outcome set (performance, diversity, time to peak). No market or competition in v0. Mechanism plug-in: a versioned Python class with declared parameters and keyed RNG, so a user adds a mechanism without a rebuild. Performance is adequate for hundreds of firms and thousands of steps; I have not measured it.

## 6. Known gaps and costs
- The cell engine still needs Rust and a rebuild to add a rule, against the "addable without a rebuild" principle in `CLAUDE.md`. This proposal does not fix that; options (declarative rules, a plug-in interface) need their own decision.
- Two engines, two test suites, a risk of drift. Mitigation: one contract, CI replay for both.
- Every mechanism is still an abstraction. Results mean only that the mechanism produced them.
- Tools and literature are checked by agents reading abstracts and open PDFs. Paywalled sources stay "unverified".
- I have not verified novelty. That needs a separate literature check.

## 7. Order (each step needs your approval)
1. This proposal and DR-031.
2. Dossiers and the second-pass check; you review.
3. Layer split (moving cell-specific code, no behaviour change; old frozen hashes must still verify).
4. Engine contract tests, then the Python RNG with Rust test vectors.
5. Firm engine v0 with the mechanisms that got BUILD, each with known-answer tests and a reference implementation.
6. One registered question per principle.

## 8. Open questions for the owner
- Is a Python engine acceptable, or must engines be in Rust for speed?
- Is the layer split worth doing now, or after the first firm result?
- Which three principles first, after you have read the dossiers?
