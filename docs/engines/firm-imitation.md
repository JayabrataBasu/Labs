# Imitation mechanisms (firm engine, DR-031): `imitation.rivkin_error` and `imitation.copy_best_or_flip`

Source: `python/evolab/engines/firm/mechanisms/imitation.py`. Tests: `python/tests/test_firm_imitation.py`. Configs: `configs/firm-imitation-rivkin.toml`, `configs/firm-imitation-lazer.toml`. Exploratory specs: `experiments/firm-imitation-rivkin-explore.toml`, `experiments/firm-imitation-lazer-explore.toml`. Both rules need one landscape for all firms (`world.shared = n`). Neither is registered; nothing here is inference.

These are two different mechanisms under one label ("imitation", "error"): Rivkin's error is a per-decision failure to match a known benchmark in a single jump; Lazer & Friedman's error is bit-wise partial copying (a crossover-like mix of copier and copied) that is undone if it turns out worse. Do not pool them (CLAUDE.md rule 5). The existing `search.local_then_imitate` (Csaszar & Siggelkow) is a third: exact copy when stuck, no acceptance test.

## 1. `imitation.rivkin_error` (Rivkin 2000, heuristic B "follow the leader")

| Item | Source says (`docs/dossiers/specs/imitation-group.md`, Rivkin s1.4, Table 6) | Engine does |
|---|---|---|
| Error | each of J decisions matched correctly with probability theta, independently | each adjusted decision correct with probability `theta_ppm/1e6` (keyed draw, index N+d) |
| What a failure becomes | not stated; Table 6 panel C = N(1-theta) implies the *wrong* value | **`failure`** = `complement` (opposite of the benchmark's value; default reading), `keep_own`, `redraw` (sensitivity arms) |
| Benchmark | best of 100 exploratory hill-climbs (a local peak) | **declared:** `benchmark` = a firm index, or -1 = the fittest firm in the start-of-pass snapshot (ties: lowest index). Not a peak. The benchmark never imitates |
| J < N | which J decisions is not stated | **declared:** keyed random subset per attempt |
| Error on decisions already shared | Table 6 panel C from random starts needs it | applied to all J |
| Acceptance | not stated (Table 6 reports the state right after the jump) | **`accept`** = `always` or `if_better` |
| Timing / order with local search | hybrid C not tabulated | `at_tick`, `repeat_every`; order = listed order of rules |

Not built: hybrid heuristic C's stopping rule, the evolving-benchmark protocol, a benchmark found by search.

**Known-answer tests (exact probabilities).** With `failure = complement`, J = N, a firm's result is independent of its own form, so the number of decisions differing from the benchmark is Binomial(N, 1-theta) and the match probability is theta^N whatever K. Tested for (N, theta) = (4, .9), (8, .9), (12, .9), (8, .7) with 5,999 imitators each: every cell of the distance distribution with expected count >= 5 is within 4.5 standard deviations of the exact binomial probability, the match count within 4.5 sd of theta^N, the mean distance within 4.5 sd of N(1-theta). The *set* of matching firms is identical for K = 0, 3, 7 (same draws, benchmark fixed). The shortfall of imitators rises with K (test at N = 12, 8 spaces). With `keep_own` the match probability is the product over decisions of (theta, or 1 if the firm already agrees), tested against its exact Poisson-binomial mean: a different mechanism, which shows the declared failure rule matters. `redraw` gives half the complement distance.

**Exploratory check** (`experiments/firm-imitation-rivkin-explore.toml`; 720 runs = 3 N x 3 K x 2 theta x 40 landscapes, one jump by 100 imitators per run; 4,000 imitators per cell; the paper used 5,000 for Table 6). Share matching the benchmark, mean (standard error of the 40 landscape means), and the imitators' mean fitness shortfall against the benchmark (raw-fitness ratio; the paper's definition of "percent worse off" is not given, spec s3 item 6):

| N | K | theta = 1 match | theta = .9 match (theta^N) | shortfall | Rivkin Table 6: match % / shortfall % |
|---|---|---|---|---|---|
| 8 | 0 | 1.000 | .437 (.008) (.430) | .045 | 43.8 / 4.9 |
| 8 | 3 | 1.000 | .437 (.008) | .115 | 42.7 / 11.3 |
| 8 | 7 | 1.000 | .436 (.008) | .168 | 43.0 / 15.9 |
| 12 | 0 | 1.000 | .276 (.008) (.282) | .042 | 28.1 / 4.6 |
| 12 | 3 | 1.000 | .277 (.007) | .111 | 30.9 / 11.4 |
| 12 | 7 | 1.000 | .277 (.008) | .166 | 28.4 / 17.8 |
| 24 | 0 | 1.000 | .084 (.004) (.080) | .033 | 11.6 / 4.7 |
| 24 | 3 | 1.000 | .084 (.004) | .084 | 10.3 / 10.6 |
| 24 | 7 | 1.000 | .084 (.004) | .127 | 9.8 / 15.4 |

Reading, narrowly: the match share follows theta^N and does not move with K; the shortfall rises with K; the theta = 1 control matches every imitator. Same direction as the paper's Table 6. The last column is the paper's numbers, shown for orientation only: our benchmark is the fittest of 101 random forms, not a local peak, the shortfall definition is ours, and I did not test agreement. The paper's N = 24 match shares (8.9-11.6%) exceed 0.9^24 = 8.0%, as its own numbers (not ours) do; the spec does not explain it and neither do I.

## 2. `imitation.copy_best_or_flip` (Lazer & Friedman 2007, ASQ 52(4): 667-694)

Verified against the paper's full text (`literature/text/lazer-friedman-2007-network-structure-exploration-exploitation.txt`); the passages relied on are quoted verbatim in section 4 and machine-checkable. Only the parts below marked **declared** go beyond the paper. Earlier drafts of this mechanism were built from a secondary summary; that is superseded.

| Item | Paper | Engine |
|---|---|---|
| Round | two stages: copy the most successful connected actor if anyone is superior; otherwise examine one randomly changed digit and keep it if it improves | stage 1 / stage 2, exclusive; stage 2 = **one** keyed random bit, single trial, not a scan |
| Copy | complete in the base model | complete (`error_ppm = 0`) |
| Error e | each differing bit is replaced with probability 1 - e, stays with probability e; revert to status quo if the error-induced state is inferior | `error_ppm` = e (probability a differing bit STAYS; 0 = perfect copy). Revert if strictly inferior |
| Velocity | probability an actor looks at its network each round; timing "asynchronous ... stochastic" | `velocity_ppm`: keyed Bernoulli per actor per round |
| Networks | linear, totally connected, random (each pair linked with probability p), small world (lattice of four closest neighbours, then rewirings), ties two-way | `graph` = `linear`, `complete`, `random` (`edge_ppm`), `small_world` (`radius`, `rewirings`); symmetric by construction |
| Landscape | NK, K partners random per bit, score = mean of N contributions, reported as ratio to the global maximum, r^8 for reporting | world `neighbours = "random"`; score = SUM of integer contributions; ratio and any transform are computed at reporting time (`fitness_total`, `global_fitness`); r^8 not used |
| Scale | N = 20, K = 5, 100 actors, 1000 spaces, run to convergence | config N = 12, K = 4, 100 actors (enumerating 2^20 optima per space is slow in Python); exploratory 30 spaces |

**Declared (the paper leaves open, or the integer engine needs a rule):**
1. Synchrony: updates are synchronous; superiority, the best neighbour and the copied string come from the start-of-pass snapshot. The paper does not say (its Appendix B says only that velocity models are non-deterministic).
2. Ties for "most successful": lowest firm index. "Superior" is strictly higher fitness.
3. The flip keeps only a strict improvement.
4. The error test: "inferior" = strictly lower fitness; equal is adopted.
5. A reverted copy ends the round (no flip after it): stage 2 runs only when nobody visible is superior.
6. Not looking (velocity): `not_looking` = `search` (skip stage 1, do stage 2) or `idle`. The paper says only that actors "look around less frequently".
7. Graph generation: `linear` has no wrap-around; `random` pairs by keyed draw (seed, stream, tick 0, i, j), so a pair keeps its tie when more firms are added (tested); `small_world` moves `rewirings` distinct lattice links, chosen by keyed partial Fisher-Yates over the lattice, at one end to a uniformly chosen node that is neither that end nor already tied to it. The paper gives no rewiring procedure and describes Fig. 9 by "number of rewirings". Rewiring can disconnect the graph; `components()` counts it. Unused graph parameters must be 0.
8. Hub-spoke and caveman networks are not built.
9. The paper's "error rate" label is contradictory on its face (it is "implemented as the probability of accurately copying" while the formula gives e as the probability a bit is NOT copied). The engine follows the formula; the quote list contains both sentences.

**Tests.** Independent reference stepper (own landscape, own graph builder) agrees on five configs x 25 ticks covering all four graphs, e > 0, velocity < 1 with both not-looking rules; firm-order independence; graph symmetry/keyed/determinism/density/rewiring invariants; stage 1 copies the best visible firm completely and does not also flip; a visible firm set limits the choice (linear ends); stage 2 is a single trial (probability 1/8 of moving when exactly 1 of 8 flips improves); the replaced share of differing bits and the exact-copy share by distance d match 1-e and (1-e)^d (K = 0, so no reversion interferes); reversion on an inferior partial copy (no (1,0) outcome, three outcomes at the expected 1/2, 1/4, 1/4); tie with the status quo is adopted; e = 1 changes nothing; fitness never falls; velocity is the looking probability; an empty network equals never looking; K = 0: every firm reaches the global optimum on both networks (the paper's K = 0 result).

**Direction test (in the suite; N = 10, K = 4, 60 actors, 8 spaces paired by seed, 70 ticks):** complete ahead of linear at tick 3 by > .05; linear ahead of complete at tick 70 by > .01; error e = .5 on the complete network lowers tick 1 by > .05 and raises tick 70 by > .01.

**Exploratory run** (`experiments/firm-imitation-lazer-explore.toml`; N = 12, K = 4, 100 actors, **30 spaces** paired by seed, 150 ticks; the paper: 1000 spaces). 180 runs. Mean over spaces of mean score / global maximum (no r^8):

| network | e | t=1 | t=3 | t=10 | t=20 | t=40 | t=150 | unique strings t=10 / 40 / 150 | converged by 150 |
|---|---|---|---|---|---|---|---|---|---|
| complete | 0 | .919 | .946 | .958 | .958 | .958 | .958 | 1.0 / 1.0 / 1.0 | 30 of 30 |
| linear | 0 | .745 | .826 | .935 | .968 | .984 | .993 | 15.6 / 2.7 / 1.0 | 30 of 30 |
| complete | .2 | .814 | .950 | .966 | .966 | .966 | .966 | 1.1 / 1.0 / 1.0 | 30 of 30 |
| linear | .2 | .728 | .814 | .922 | .959 | .978 | .994 | 25.1 / 4.8 / 1.8 | 14 of 30 |
| complete | .5 | .736 | .860 | .967 | .978 | .980 | .981 | 10.6 / 1.7 / 1.0 | 29 of 30 |
| linear | .5 | .710 | .781 | .888 | .932 | .955 | .978 | 48.5 / 13.9 / 6.0 | 1 of 30 |

Paired differences (30 spaces, mean difference, standard error, counts): linear - complete (e = 0): tick 1 -.174 (.007), linear lower in 30 of 30; tick 10 -.023 (.006), lower in 24 of 30; tick 20 +.010 (.006), higher in 16, lower in 14; tick 150 +.036 (.007), higher in 25, lower in 0 (5 ties). The mean curves cross at tick 16. Complete, e = .5 minus e = 0: tick 1 -.183 (.006), lower in 30 of 30; tick 150 +.023 (.005), higher in 19, lower in 0.

What this shows, narrowly: the paper's Fig. 4/5 direction (the totally connected network is ahead early and stops improving when the population collapses to one string; the linear network keeps diversity longer and ends higher) and Fig. 11's error trade-off on the complete network, at N = 12 with 30 spaces. What it does not show: (a) the paper's claim that long-run performance of *any* network is increasing in e is **not** reproduced for the linear network here: e = .2 gives +.0004 (se .0024, 8 up / 10 down) at tick 150, and e = .5 is lower at tick 150 (.978 vs .993) because only 1 of 30 runs has converged by then (run longer to compare at convergence, which the paper does); (b) no magnitude is compared with the paper's figures, and N, K and the number of spaces differ; (c) velocity and the small-world and random networks are tested for mechanics, not run as an experiment. The crossover tick (16) is near the paper's "t > 18" for a comparison I did not identify with certainty, so I do not claim agreement.

To reproduce the table: `PYTHONPATH=python python3 -m evolab run experiments/firm-imitation-lazer-explore.toml --out <dir> --jobs 4 --exploratory`, then per run `series.csv` column `fitness_total / (firms * global_fitness)` per tick.

## 3. Deliberate faults

Thirty-five single-line mutations of `imitation.py` were applied one at a time and the file `test_firm_imitation.py` run. First pass: 28 caught at once; survivors were the 1-ppm boundary faults (theta and velocity and edge probability with `<=` for `<`), weak acceptance in `if_better`, and the four counters (matches, adopted, copies, flips), each of which a test now pins (extreme-random-word boundary tests, an equal-fitness test, and a counters-add-up-to-changed-firms test). Second pass: all caught except two that are **equivalent mutants**, not test gaps: (R7) reading the benchmark from the live forms instead of the start-of-pass snapshot (the benchmark never imitates in its own rule, so the two are equal), and (L19) building the fitness cache from the live forms (it is built at the first firm's turn, before any firm has moved). Faults caught include: wrong failure value, wrong decision subset, benchmark imitating itself, tie direction of benchmark and of best neighbour, timing, RNG index collisions (error draw with the permutation; copy-bit draw with the flip draw), target read live (firm-order dependence), tie-with-status-quo treated as inferior, no reversion, weak superiority, copy also flipping, velocity ignored, linear network wrapping into a ring, one-way random links, rewiring that keeps the old link, flip never reaching the top bit, a visibility set that sees everyone.

## 4. What remains unverified
- Against the source: the declared items above (the paper leaves them open, so they cannot be verified, only varied). Lazer & Friedman's own results at N = 20, K = 5, 1000 spaces were not reproduced in magnitude. The paper's code (linked in its footnote) was not consulted.
- Rivkin: magnitudes in Table 6 are not claimed to match; the benchmark differs (fittest of 101 random forms vs a hill-climbed peak).
- Sensitivity of the Lazer & Friedman direction to the declared choices (synchrony, tie rules, not-looking rule) was not swept; only the tests pin each choice.

## 5. Passages relied on (Lazer & Friedman 2007; verbatim, single-line, machine-checkable with `docs/dossiers/check_quotes.py`)
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: In the first stage, each actor evaluates whether anyone to whom he or she is connected has a superior solution. If so, he or she copies the most successful individual to whom he or she is connected.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: If no one is more successful, then the agent myopically searches for a better strategy than he or she has in the status quo strategy.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: we assumed that agents examine the impact of randomly changing one digit of their status quo solution, and if that potential change offers an improvement, they change their solution.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: actors can see the performance level of those agents to whom they are connected.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: is simply the probability that an agent will look at his or her network each round.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: we assumed that agents look around less frequently, for example, every other round, every fifth round, or every tenth round.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: We implemented error in copying with parameter e affecting dissimilar bits.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: Imitation in the basic model involves perfect copying of all the bits in the superior solution.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: it will replace each bit in its solution with the corresponding bit with a probability (1 – e).
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: The rest of the time, the bit will remain in its original state, with probability e, meaning that an error has occurred.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: we assumed that actors revert to their status quo solution if an error-induced state is inferior.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: because it is implemented as the probability of accurately copying another actor’s strategy.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: The high-error systems outperform the perfect fidelity systems in the long run for both the networks.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: In fact, the long-run performance of any network presented here is increasing in e.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: error in copying reduces performance in the short run,
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: We assumed in all of these networks that communication is two way.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: Each node in the network has a probability p of being connected to each other node.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: each actor talks to his or her four closest neighbors), small world with 10 extra ties
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: we assumed a population of 100 actors who
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: we assumed N = 20, and K = 5, except where noted below.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: For each simulation, the population was run to the point that it converged on a single solution.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: The set of (bi1,…,biK) is selected randomly for each bit bi but is constant across the space.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: For the initial periods, the fully connected network dominates, but for t > 18, the linear network becomes superior.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: Facing a simple problem, both the linear and totally connected networks find the global maximum in the long run
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: modeled this velocity of information diffusion as an asynchronous communication process in which every actor looks around with the same average frequency, but the actual timing for each actor is stochastic.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: we normalize the score against the global maximum for that space with the ratio rNK.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: A linear network, shown in figure 2, A, is simply a set of nodes in which each node, except for two, communicates with two other nodes
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: A totally connected network (figure 2, B) is one in which every node communicates with every other node.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: the number of links is held constant, and thus density is held constant.
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: each actor talks to his or her immediate two neighbors on either side
QUOTE[lazer-friedman-2007-network-structure-exploration-exploitation]: Number of Rewirings
