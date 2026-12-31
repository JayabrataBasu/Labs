# Bug-sweep handoff

For a reviewer who has not seen the build. Read `CLAUDE.md`, then `docs/ODD.md` (what the model is
meant to do), `docs/TESTING.md` (what has been checked) and `docs/DECISIONS.md`. The author of the
code wrote the tests and nobody else has reviewed either.

## Run everything

```
cargo build --release
cargo test --workspace --release
cargo clippy --workspace --all-targets -- -D warnings
PYTHONPATH=python python3 -m unittest discover -s python/tests
PYTHONPATH=python python3 -m evolab run experiments/demo.toml --out results --jobs 4 --exploratory
./target/release/lab studio --port 8787
```

CI (`.github/workflows/replay.yml`) repeats the checks on Linux, macOS and Windows and replays each
`configs/<name>.sha256` at 1 and 4 threads. A changed rule or config must change its pin on purpose.

## Invariants (a violation is a bug)

1. Same config and seed give the same state hash at any thread count, on any platform, whether or not
   the run is observed or watched, and whether or not it was resumed from a checkpoint.
2. Conservation, per resource, after every tick: `total + dissipated + converted_out = initial + influx + converted_in`.
3. No floating point in `lab-core` or `lab-rules`; no hash-ordered iteration.
4. One rule's random draws never depend on which other rules exist.
5. Containment is one level; a host is alive, free and on its guest's site.
6. A config has no silent defaults; an unknown or missing setting is an error.
7. Observation never changes state; its totals reconcile with the ledgers for what it records.

## Riskiest code, most to least

| Area | Where | What to attack |
|---|---|---|
| Apply semantics | `crates/lab-core/src/apply.rs` | Order of transfers, conversions with leaks, moves with guests, attach/detach, deaths and births in one step; index validity after removals; overflow paths |
| Analysis measures | `python/evolab/{capability,flux,assortment,price,counterfactual,metrics}.py` | Any measure that is fixed by construction in some world (this already happened once, below); empty populations; cycles in the chemistry |
| Containment | `crates/lab-rules/src/containment.rs`, `lifecycle.rs` (`Room`) | Capacity with guests, partition after births, binding two bodies in one step |
| Checkpoint decoder | `crates/lab-core/src/codec.rs` | Hostile or truncated input (hand-written cases only; fuzz it) |
| Studio server | `crates/lab-cli/src/studio/`, `edit.rs`, `live.rs` | Path and name checks, Host and Content-Type checks, requests during run replacement, large worlds, slow clients (one request thread) |
| Observer | `crates/lab-core/src/observe.rs`, `crates/lab-cli/src/observe.rs` | Windows at the end of a run, host-guest exchange |
| Experiment runner | `python/evolab/{runner,spec,transforms,calibrate,stats,registered}.py` | Frozen-spec checks that can be bypassed; partial reruns into an old results folder |

## Decisions taken on the owner's behalf

Records DR-014 to DR-024 and the rulings in `docs/plans/2026-11-26-completion.md`. The ones most worth
challenging:

| Ruling | Cost if wrong |
|---|---|
| Older entities take precedence when a site is nearly full at division | A hidden age advantage shapes selection |
| Division spends half of each threshold; end products decay on sites (DR-024); values not tuned | Dependence results are specific to these numbers |
| "Dependence" = needs and takes up a product it cannot build from outside supply; sensing gates ignored; level 0 means absent | Gated or very weak genes are misclassified |
| Flux attribution splits uptake among nearby releasers in proportion to release | Who-fed-whom is wrong when several donors mix |
| Group detectors failed their check and are not outcomes | None, unless someone reads those columns as results |
| One level of containment; `site_capacity` also bounds guests per host | Limits what containment can become |
| Neutral null matched on population size and death rate only | N3 differs in age structure and crowding |

## Faults already found after tests passed (look for relatives)

- The dependence measure read zero **by construction** in the symmetric world, and a never-consumed
  resource piled up until nobody had to make it. Found by inspecting final genomes, not by tests.
- The command-line report table rounded every fraction to 0. Found by following the README.
- An experiment spec had been committed empty. Found by loading every spec.
- Arm and sweep names could place results outside the results folder.
- A report test used a folder name Windows forbids. Found by CI.
- `dependent_fraction_leaked` and `complementary` were 0 by construction in the symmetric neutral arm, because only
  division needed those products. Now missing when no leaked product is needed or consumed
  (`capability.summary`, test `test_leaked_dependence_is_not_defined...`). The registered result files predate
  the fix and still show 0 there; no registered test used it.
- Studio charts could stop short of the last tick (redraw throttle dropped the final draw). Found in Firefox.
- Analysing a well-mixed world needed over 9 GB per run (43.5 million donor-taker pairs in one window);
  the out-of-memory killer ended a sweep. `max_flux_pairs` now bounds it. Found by running the sweep.

## Second sweep (2027-01-01, independent Opus agent) and what was done

Fixed, each with a test: the random partition control (it left about 90% of guests in the lineage); a 97-byte checkpoint could
exhaust memory; `freeze` overwrote frozen records; analysis code could change after freezing; exploratory runs accepted
registered seeds; results folders could be reused and old observation windows were read into new runs; `infer` ignored failed
runs; registered runs did not require the spec and its record to be committed; the tie tolerance of the permutation test was
absolute; an extinct population scored 0; undefined hypotheses left the Holm family; exploratory test sections were titled
"Registered"; the symmetric world had no CI replay pin. Synergy now uses control pairs and several horizons.
Minor findings, resolved 2027-01-01:
- **Stalled request blocked the studio and the editor.** Reproduced only with a chunked body (tiny_http holds back a request with a declared length until it is complete). Fixed: POST bodies are read on their own thread with a 2-second deadline (`edit::intake`). Test `a_stalled_upload_does_not_block_other_requests` failed before the fix.
- **"Step" was banked while running**, giving a free tick after the next pause. Fixed: a step counts only while paused. Unit tests in `live.rs`.
- **TOML output of characters above U+FFFF** (Python `toml_out`) wrote surrogate pairs that TOML rejects, and left DEL bare. Fixed, with a round-trip test. The Rust editor's writer was not affected (a regression test was added).
- **ODD said a removed entity's stocks go to a living host first even with `recycle = false`.** The code dissipates them. The code is right and tested; ODD corrected.
- **Not changed, deliberately:** the partition rule does not decrement the old host's guest count within one tick, so the `max_guests` cap is slightly conservative there. Changing it would alter registered containment runs and their replay pins, for a small effect; it needs a new rule version and a new registration if ever wanted. `null.neutral` keeps `containment.partition`, which is then inert because N3 has no division events (by design). `git_dirty` stays recorded, not enforced: registered runs do require the spec and its frozen record to be committed, and the binary's hash is recorded.

## Known gaps

- An experiment started in the studio keeps running if the studio is closed.
- An interrupted experiment cannot resume; rerun it (results are deterministic).
- A run that fails analysis fails the whole experiment after all runs finish.
- Large analyses hold a whole observation window in memory. If a worker process dies, the runner
  reports only `BrokenProcessPool`, and finished runs are not collected.
- Studio map shows metabolic types and hosts, not detected groups (they failed their check).
- Not tested: Safari, macOS and Windows browsers, small screens, screen readers. No automated browser tests.
- Not tested: worlds far larger than 512 × 512 or genomes near the 4096-gene limit.
- Performance measured on one laptop.
- `docs/experiments/RQ1-REPORT.md` is provisional until this sweep is done. A fix that changes a measure or a
  rule means rerunning the registered experiments under a new registration.
