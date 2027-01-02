# Testing and evaluation log

Organised along the TRACE elements (Grimm et al. 2014). It says what has been checked, how, and what
has not. Run the checks with:

```
cargo test --workspace --release
cargo clippy --workspace --all-targets -- -D warnings
PYTHONPATH=python python3 -m unittest discover -s python/tests
```

## Problem formulation and model description

Question and scope: `docs/PROPOSAL.md` §3. Model: `docs/ODD.md`.

## Conceptual model

Assumptions that shape results, stated so they can be attacked: conservation with a yield below one;
costs per gene; leaks as a fixed share of product; division precedence by age; threshold sensing as
the only information channel; one level of containment.

## Implementation verification

| Property | How it is checked |
|---|---|
| Random generator is Philox4x32-10 | Known-answer vectors from the Random123 distribution (`crates/lab-rng/tests/kat.rs`) |
| Matter is conserved | Exact identity checked by the kernel after every tick; property test over random worlds |
| Result independent of thread count | Property test; CI replays pinned worlds at 1 and 4 threads |
| One rule's randomness cannot disturb another's | Property test inserting a rule that only draws numbers |
| Resume equals a straight run | Property test and command-line test |
| Observation changes nothing and matches the ledgers | Property test and command-line test |
| Containment stays one level, hosts exist and share the site | Property test; ten behaviour tests |
| Bonds are mutual, one each, between living entities that are neither host nor guest | Kernel refusals and property test |
| Worlds without bonds keep their bytes and hashes | Format 3 is written only when a bond exists; all nine older pins replayed unchanged at 1 and 4 threads |
| Bonds that share nothing and move nobody change nothing else | Same trajectory with `bond.pair` inserted at every position of the rule list |
| Joint division: both or neither, one site, room for two, one route to divide, daughters bonded | Kernel refusals; behaviour tests; all core properties over random worlds (28 of 200 sampled ones contain a joint division) |
| Undoing a bond in a fork lasts | Command-line test in a world where free entities bond at once |
| Each rule does what the model description says | Hand-computed examples per rule (`crates/lab-rules/tests/`) |
| Live viewing and the studio do not change a run | Tests comparing hashes with the headless run |
| Same result on Linux, macOS, Windows | CI workflow `replay`: pinned state hash per example world (`configs/*.sha256`) |
| Analysis formulas | Hand-computed unit tests (`python/tests/test_analysis.py`) |
| Randomization tests, bootstrap, Holm adjustment, verdict rules | Hand-computed unit tests (`test_stats.py`, `test_registered.py`) |

**Can the tests fail?** At M1 the kernel was deliberately broken five ways and each property test
caught its fault (`docs/M1-REPORT.md`). The containment tests were checked against deliberately broken
rules; several first drafts passed regardless of the behaviour and were rewritten. The bond tests were written before the
rule and failed against a stub, then checked against eight deliberate faults: two survived (breaking drawn per partner, pairing order
not random) and got tests of their own. All eight are now caught. The DR-029 tests were written against stubs and failed first. Of 13
deliberate faults in joint division, lock-and-key matching and the record of handovers, one survived (a pair counted as one place);
of 15 in the new measures, two did (the record at the shock's own tick; a control pair used twice). Those tests were tightened and
now catch them.

**Faults found by tests during the build** (kept as a record that the checks bite):

| Fault | Found by |
|---|---|
| A rewrite of conversion dropped the converted-in/out ledger entries | Conservation check in an editor round-trip test |
| A new gene kind was missing from the name table (would have crashed on output) | Test of containment worlds |
| Random test worlds omitted a new required setting | Property tests |
| The dependence measure was zero by construction in one world; a never-consumed resource piled up | Inspecting final genomes of exploratory runs (DR-024) |
| Command-line report rounded fractions to zero; an experiment spec had been committed empty | Following the README; loading every spec |
| Studio charts could stop short of the last tick; the page stayed blank until a first request returned | Browser check in Firefox |
| Analysis of well-mixed worlds ran the machine out of memory | The exploratory sweep itself |
| The random partition control left about 90% of guests in the lineage; synergy had no control pairs; re-freezing overwrote registrations | Independent bug sweep and review, 2027-01-01 (fixed, with tests) |
| A daughter who bonded in the tick of her birth was offered guests by `containment.partition`, which stopped the run (fixed before any commit) | Property test over random worlds |
| Cargo reused stale builds after the system clock was set back (2027-01-01); a replay check could have tested old code | Clippy rejecting code the tests accepted; cleared with `cargo clean -p` |
| Leaked dependence was zero by construction in the symmetric neutral arm (fixed afterwards: now missing; no registered test used it) | Reading the registered results |
| A registered spec could not be rerun once any analysis file changed (the hash covers the whole package) | Review of reproducibility, 2027-01-01 (fixed: DR-028, `evolab analysis`, tested on a scratch repo and on the committed second-round specs) |

| Nulls that missed a new route: `null.neutral` and `null.no_mutation` would have left joint division untouched | Writing the transform tests (fixed: one refuses, the other covers it) |
| A cull of half the entities was invisible in a series of 10-tick steps, because the population refilled within about five ticks | End-to-end test of the recovery measure (documented in `resilience.py`) |
| Two first-draft tests and the random-world generator were themselves wrong (stock changed without its conservation anchor; a world left without rules; "one bond" where the pair had already divided) | The checks they tripped |

## Instrument verification

`docs/experiments/CONSTRUCT-CHECK.md`. In short: the capability measures and same-site assortment
passed; **both group detectors failed** (they disagree, depend on the threshold and sit near the
shuffled null) and are not used as outcomes. The flux estimator's controls are partly true by
construction: they show it does not invent exchange, not that it attributes mixed supply correctly.

## Output verification and sensitivity

Registered RQ1 (two worlds, five arms, 30 seeds) and a 2 x 2 x 2 sensitivity design:
`docs/experiments/RQ1-REPORT.md`. One direction (H4, Black Queen world) was not stable across the sensitivity
cells. A fresh build of the registration commit replayed one registered run per world to the same state hash on
the same machine. Exploration is logged in `docs/experiments/EXPLORATION.md`. No parameter was fitted to data.

## Corroboration

None. The model has not been compared with any empirical system, and no result here is a claim about one.

## Interface checks

The studio and the report were opened in headless Chromium and driven by a script (start a run, change
the map, inspect a site, copy a world, edit and save it); screenshots were inspected. In headless
Firefox a run was started from the page, the map recoloured, the editor and experiment tabs opened
(no console errors) and a report rendered. The README commands were followed in a fresh clone on this
machine. **Not checked:** Safari, Windows or macOS browsers, screen readers, small screens.

## Not yet done

- `bond.pair`, `bond.joint_division`, lock and key: pinned on Linux only until CI runs; not shown in the studio; never run with a registered design.
- The DR-029 measures are checked on hand-built examples and for wiring only. Whether they discriminate (arms against nulls) is not known.
- No independent review of the code (a separate bug sweep is planned; see `docs/BUG-SWEEP.md`).
- Hostile-input testing of the checkpoint decoder is limited to hand-written cases (no fuzzing).
- Performance measured on one laptop.
- Firm engine (DR-031): Python only; checked against a second implementation written in the tests and against Levinthal's qualitative pattern, not against his published curves. Survival and births are not built. Cross-platform hashes are not yet in CI (the engine has a pinned hash test, run by the Python suite).
