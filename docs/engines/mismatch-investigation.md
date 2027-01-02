# Investigation of the open reproduction mismatches (2027-01-02)

Rule followed: no declared choice was tuned to match a paper; each hypothesis is stated, tested, and reported with what it did, including when it failed. Exploratory runs only (60-100 seeds per cell, `--exploratory`), specs in `experiments/firm-mismatch-*.toml`. Paper values are eye readings from the extracts.

## G&L 2000 Fig 11 (dynamic landscape): drift reduced by about two thirds, not eliminated
Mismatch: the semi-intelligent / fixed ratio kept rising (1.146 at tick 48) instead of converging.
Correction of my first reading: the landscape changes at ticks 5, 10, ..., 45, so a tick's position in the change cycle (its phase) matters: the fixed group's fitness drops at a change and recovers after it. My first comparison used ticks at different phases (6, 10, 16, 30, 48), which mixes the trend with the recovery cycle. The table below compares the SAME phase across time (phase 0 = the change tick; phase 3 = three ticks after it).
Hypothesis H3 (`experiments/firm-mismatch-fig11-constrained-explore.toml`, 60 seeds, joint condition, shift_ppm 0.1 = placeholder): with `constrained = 1` the fixed ("inert") group cannot experientially search its three represented decisions, so after each change they stay stale, the fixed group decays, and the ratio drifts up.

Phase 3 (ticks 8, 13, ..., 48), mean over 60 seeds (standard errors .003-.008, all in `docs/experiments/data/mismatch-firm-mismatch-fig11-constrained.csv`):

| | tick 8 | 18 | 28 | 38 | 48 | change 8 to 48 |
|---|---|---|---|---|---|---|
| constrained = 1: semi/fixed | 1.036 | 1.066 | 1.101 | 1.106 | 1.150 | +.114 |
| constrained = 1: fixed group, absolute | .614 | .593 | .578 | .570 | .549 | -.065 |
| constrained = 0: semi/fixed | 1.037 | 1.042 | 1.051 | 1.055 | 1.071 | +.034 |
| constrained = 0: fixed group, absolute | .614 | .604 | .603 | .600 | .587 | -.027 |
| constrained = 1: random/fixed | .993 | 1.008 | 1.044 | 1.047 | 1.081 | +.088 |
| constrained = 0: random/fixed | .988 | 1.001 | 1.005 | 1.009 | 1.022 | +.034 |

Phase 0 (change ticks 5 ... 45): semi/fixed goes 1.025 to 1.080 (constrained) and 1.030 to 1.041 (unconstrained).
Result: the hypothesis is supported in direction and partly in size. Freeing the fixed group reduces the drift of the semi-intelligent ratio from +.114 to +.034 and the fixed group's own decline from -.065 to -.027, but neither goes to zero: even the unconstrained fixed group and the ratio still drift. The early ratios (about 1.03-1.04) agree with the paper's reading either way. Not reproduced: the paper's spike right after each change followed by decay (here the ratio is higher at phase 3 than at phase 0). The paper does not say whether its inert group searched all decisions; its Fig 7 has both a restricted and an unrestricted subpopulation, so both readings are defensible. I have not found what causes the residual drift.

## G&L 2000 Fig 10 (joint, shifting arms): NOT explained
Mismatch: paper has the semi-intelligent arm at about .60, far below the fixed arm (about .71); here it is .716, above fixed.
Tested and ruled out:
- Shift frequency (`firm-mismatch-fig10-threshold-explore.toml`, 100 seeds): with the trigger threshold at 0 the semi arm shifts about 35 times per firm in 50 periods, and still ends at .705 against fixed .706. More shifting does not reproduce the loss.
- Restricting experiential search (`firm-mismatch-fig10-constrained-explore.toml`, 60 seeds): fixed/random/semi at tick 50 are .701/.693/.711 constrained and .707/.696/.715 unconstrained. No change.
Not ruled out: the paper's cost of a shift may be larger than "re-optimise the new representation and keep the rest". The paper says shifting "negates" the experiential wisdom accumulated on the N-N1 parameters; how much of that is discarded is not specified in the extract. A hypothesis that resets all non-represented decisions at each shift would contradict the paper's own Fig 9 text (policies from earlier cognitions are kept), so I did not adopt it. Status: open; do not cite the Fig 10 semi-intelligent result as reproduced.
Related: the paper says thresholds of 50 or 85 percent change Fig 9 negligibly; here a 50 percent threshold removes the semi-intelligent advantage (.541 against fixed .536) and 10 percent doubles it. The paper's fitness values appear to be more dispersed relative to the maximum than ours (so that even a 50 percent threshold still triggers shifts); I have not found the source of that.

## Levinthal 1997 Fig 9 (noise): open, partly explained by a declared choice
The paper's noise is as implemented (perceived fitness of the proposed form = true + uniform(-E, E), E = (attributes changed) x epsilon, epsilon 0.025 in units where fitness is the mean of the N contributions and its standard deviation is .09). The paper also says that with high noise K=0 firms wander off their peak more often than high-K firms ("a cloud around local peaks"), which is the mechanism that lowers K=0 survival in our runs; the paper's claim that K=0 and K=1 are nevertheless indistinguishable is not reproduced here (55.6 vs 64.6 at period 50, linear survival; 37.0 vs 50.4 with squared survival; re-run by me from `experiments/firm-levinthal-fig9-explore.toml`, 100 seeds, and identical to the landscape agent's report). The paper's own "about 80 percent of the population adapting locally at late stages" matches K=0 (0.79 per firm-period here) but not K=1 (0.49) or K=5 (0.13); the paper does not say which K that statement is about. The survival formula is not given in the paper and the result depends on it (linear versus squared changes the K=0 level from 55.6 to 37.0). Without the survival formula I cannot separate our model from theirs here. Status: open; needs either the survival formula or the authors' code.

## Accounting of the three exploratory specs
All three are exploratory (not registered), were run after seeing the mismatches, and test hypotheses I formed after the fact; no correction for the number of comparisons was made. All runs use `--exploratory`, engine `firm` version 1, code at commit 0e8ead8 with no uncommitted change under `python/` (the manifests report `git_dirty: true` only because these docs, specs and the script were uncommitted). Engine source hash (`analysis_sha256` in `experiment.json`): 079d39a3f2718479bc0aa1e7218fabe4e59f6031e8fcc252b57e9c4dfb950428 in all three.

| Spec | Question | Base config | Cells (sweeps) | Seeds x ticks | Runs | spec sha256 (first 16) | Output |
|---|---|---|---|---|---|---|---|
| `firm-mismatch-fig10-threshold-explore.toml` | Does shift frequency explain Fig 10's semi-intelligent arm? | `configs/firm-representation-shift.toml` (stream 5 rule `cognition.representation_shift`, mode mixed, shift_ppm 100000) | `rules.5.params.threshold_ppm` in {0, 100000, 250000, 500000} x `experiential` in {1, 0} = 8 | 1-100 x 50 | 800 | 7cd32e45e09ba441 | `runs/mismatch/firm-mismatch-fig10-threshold/`, summary `docs/experiments/data/mismatch-firm-mismatch-fig10-threshold.csv` |
| `firm-mismatch-fig10-constrained-explore.toml` | Does restricting experiential search explain it? | same | `constrained` in {1, 0}, `experiential` = 1 | 1-60 x 50 | 120 | 4c2b0af53372c1c1 | `runs/mismatch/firm-mismatch-fig10-constrained/`, `.../mismatch-firm-mismatch-fig10-constrained.csv` |
| `firm-mismatch-fig11-constrained-explore.toml` | Does restricting the fixed group explain Fig 11's drift? | `configs/firm-shift-dynamic.toml` (adds `world.landscape_change`, stream 3, 8 of 10 decisions every 5 ticks from tick 5) | `constrained` in {1, 0}, `experiential` = 1 | 1-60 x 48 | 120 | 46aadf02bcb8d234 | `runs/mismatch/firm-mismatch-fig11-constrained/`, `.../mismatch-firm-mismatch-fig11-constrained.csv` |

- **Reproduction:** `PYTHONPATH=python python3 -m evolab run experiments/<spec>.toml --out runs/mismatch --jobs 4 --exploratory`, then `python3 scripts/mismatch_tables.py` (prints every number quoted here and rewrites the CSVs). `runs/` is git-ignored, so the raw runs stay local; the CSVs are the tracked record.
- **Equivalence with my first runs:** I first ran the same sweeps from temporary spec files in a scratch folder; after rewriting the specs (relative paths, corrected question text, no change to any sweep value) I re-ran all 1,040 runs from the repo files. All 1,040 final-state hashes and configuration hashes are identical to the first runs.
- **Not in these specs:** the random-shift probability (0.1) is a placeholder, not from the paper; only the thresholds in H1 were varied. The Levinthal Fig 9 numbers above come from `experiments/firm-levinthal-fig9-explore.toml` (a different spec, not one of these three).
- **What these runs cannot show:** they cannot say what the paper's authors did; they test whether one declared choice could account for a difference.
- **Errors found on the way and corrected:** the specs' `aim` and `estimand` text had been copied from another spec; and my first Fig 11 comparison mixed phases (above).

## March 1991 (Figs 3-4 small bias): not investigated further
The engine is above the paper by about .015 on average in Fig 4 and by .03-.04 for slow learners in Fig 3. Paper values are eye readings with an error of .01-.02, March used 80 runs per cell, and his code is not available; the differences are of the order of the reading error. I tested nothing further and make no claim about a cause.
