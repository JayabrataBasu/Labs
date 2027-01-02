# March engine v1 (DR-031): mutual learning between an organizational code and its members

Source: `python/evolab/engines/march/`. Configs: `configs/march-replication.toml` (the three program features of Chanda & Miller 2019 on), `configs/march-text.toml` (all three off: the model as March's text describes it). Specification and every quote: `docs/dossiers/specs/march-group.md` (section numbers below refer to it). Research question served: how do the rates of socialization (p1), code learning (p2), turnover (p3) and turbulence (p4) trade exploration against exploitation in an organization's knowledge, and how much of a published result depends on implementation choices the text does not state.

Model. Reality is a vector in {-1,+1}^m; the code is a vector in {-1,0,+1}^m (all zero at the start); n members hold beliefs in {-1,0,+1}^m drawn uniformly (1/3 each). Each period, members copy the code with probability p1 per dimension; the code moves to the majority view of the *superior group* (members scoring strictly above the code) with probability 1-(1-p2)^k (March footnote 1); each member leaves with probability p3 and is replaced by a naive one; each reality dimension flips with probability p4. Config and command line follow DR-031; no default exists for any key.

## The three program features (Chanda & Miller 2019, discrepancies 1 to 3)

| Switch | Value "none" (March's text) | Value "all" (his program, per C&M) |
|---|---|---|
| `knowledge_measure` | `count`: dimensions where belief = reality | `net`: matches minus wrong nonzero beliefs; also scores the superior-group test |
| `zero_votes` | `abstain`: a zero belief does not vote | `random`: each zero belief of a superior member votes +1/-1 by a fair fresh draw, each period and dimension; stored beliefs unchanged |
| `member_update` | `one_step`: belief := code with probability p1 when they differ | `two_step`: with probability p1, 0 -> code, opposed -> 0, equal -> stays |

Other variants the switches expose: all 2^3 combinations are valid, so C&M's single-feature figures can be re-run.

## Declared choices (each is in the module docstring; the paper or C&M leaves it open)

| # | Open item (spec section 4) | Engine does | Alternative available | Sensitivity test |
|---|---|---|---|---|
| 1 | Order of events (4.7) | Code and members learn synchronously from the start-of-period state; turnover and turbulence after (`env_timing = "end"`) | `"start"`: environment first | `Sensitivity`; reference checks both |
| 2 | Which score picks the superior group (4.1, 4.2) | The same score as the reported knowledge (`net` or `count`); strictly greater than the code's | none | `test_net_and_count_choose_different_superior_groups` |
| 3 | Do random +-1 fill-ins enter the score (4.2, 4.3)? C&M: "not stated" | `zero_score`: `stored` (score of stored beliefs) or `randomized` (score of the randomized vector that also votes). **The shipped "all" config uses `randomized`**, see the levels below: it is the only choice of the two that reproduces March's Figure 1 level, so it was selected by matching, not derived from the sources | `stored` | `test_zero_score_randomized_...`; refused with `zero_votes = "abstain"` |
| 4 | Majority (4.5) | Sign of the sum of the superior members' +-1 votes (plurality among nonzero votes) | none | `test_a_tied_vote_...` |
| 5 | Ties, empty group, k <= 0 (4.4) | Tied sum, empty group, or code already equal to the majority: code unchanged | none | same |
| 6 | k when the code is zero (4.6) | `margin`: k = votes for the majority minus votes against (for a nonzero code this equals "differ minus do not differ", checked by the reference) | `voters`: k = number of nonzero votes (literal reading: all of them differ from a zero code) | `test_k_when_code_is_zero_margin_or_voters`: P = 1/2 vs 31/32 |
| 7 | Probability 1-(1-p2)^k | Exact big-integer comparison of a 32-bit uniform word; granularity 2^-32 | none | exact threshold test |
| 8 | Two-step details (4.8) | Each step has probability p1, one Bernoulli per dimension per period; the opposed -> 0 step is not certain | none | `test_one_step_and_two_step_socialisation` |
| 9 | Initial conditions (4.9) | Reality and beliefs redrawn per run (seed) | none | `test_reality_and_initial_beliefs_are_redrawn...` |
| 10 | Stopping (4.10) | Fixed horizon `--ticks`; "equilibrium" is the last tick (C&M: 250) | user's `--ticks` | none (a horizon is a parameter) |
| 11 | Turnover (4.12) | Replacement beliefs iid uniform on {-1,0,1}; the slot keeps its p1; replacement after learning | `env_timing` | `test_turnover_replaces_...` |
| 12 | Heterogeneity (4.11) | `fast_count` members have `p1_fast_ppm`, the rest `p1_slow_ppm`; the count is explicit so rounding is the experimenter's | none | reference |
| 13 | Record timing | Series rows are the state after each tick; tick 0 = initial state (code 0) corresponds to March's "period 1" in Figure 5 (C&M footnote 4) | none | `test_the_first_tick_record_is_the_empty_code` |

Not modelled: the competition model (March Fig. 6), Rodan's extensions.

Numeric policy. State is integers. Probabilities are parts per million and are applied as `word * 10^6 < ppm << 32` (exact). The code-update comparison uses Python big integers (10^(6k) with k up to n), larger than 64 bits by design; it is exact and never rounds. Knowledge averages are computed only in analysis.

RNG layout (Philox4x32-10; `evolab.engines.philox.draw(seed, stream, tick, subject, index)`); dimension j uses word `j & 3` of the draw with index `j >> 2`, so m <= 4096 (index < 1024, far inside 16 bits):

| stream | purpose | tick | subject |
|---|---|---|---|
| 0 | set-up: reality (high bit set -> +1), initial beliefs (`below(word,3)-1`) | 0 | 0 = reality, 1+i = member i |
| 1 | socialization Bernoulli p1 | t | member i |
| 2 | code update Bernoulli | t | 0 |
| 3 | random zero vote (high bit set -> +1) | t | member i |
| 4 | member leaves (word 0 of index 0) | t | member i |
| 5 | replacement beliefs | t | member i |
| 6 | turbulence flip | t | 0 |

Draws are pure functions of their key, so the order in which members or dimensions are processed cannot matter.

## Series columns
`tick, n, m, code_correct, code_net, code_nonzero, members_correct, members_net` (sums over members), `slow_*`/`fast_*` (sums over the two socialization groups, with counts), `superior` (size of the superior group in the last tick), cumulative `code_changes, member_changes, turnovers, flips`. Knowledge levels are `code_net / m`, `members_net / (n m)`, `code_correct / m` etc., computed in analysis.

## Tests (`python/tests/test_march_engine.py`)
- **Independent reference** (plain lists, dicts, `Fraction` probabilities, footnote-1 k computed as "differ minus do not differ"): trajectories (reality, code, every belief) equal at every tick for all valid 2^6 switch combinations (turnover and turbulence on), heterogeneous populations at m = 30, n = 50, extreme probabilities, and twelve seeds; the pinned hash is confirmed by the reference.
- Known answers built by hand: exact update threshold 1-(1-p2)^k at the boundary word; strict superiority; ties; zero votes abstain vs random (random votes are temporary; they never enter a member's stored beliefs); net vs count select different groups; one- and two-step paths (-1 -> 0 -> 1); synchronous reads of the previous-period code and members; k for nonzero and zero code (frequencies against 7/8 and 1/2 vs 31/32 within 5 sigma); turnover/turbulence at 0, 1 and at 2% / 10% (5 sigma); initial-condition uniformity; the empty code at record 0.
- Direction of March's Figure 1 (p2 = 0.9 above p2 = 0.1 at p1 = 0.1) on 12 runs.
- Strict config, determinism, the command line, the experiment layer (a 2 x 2 x 2-seed spec through `python -m evolab run`).

## What reproduced and what did not (exploratory, not registered)
Specs: `experiments/march-levels-replication-explore.toml` (60 runs per point), `experiments/march-levels-text-explore.toml` (30 runs per point); 250 periods; m = 30, n = 50, closed system. Other checks below were run with small scripts (not kept as specs) and are marked. "Read" values are eyeball readings of March's Figure 1 from the dossier (+-0.01); our +-values are standard errors of the mean over runs. March averaged 80 runs, Chanda & Miller 10,000.

**All three features on** (`configs/march-replication.toml`: net, random zeros, two-step, `zero_score = "randomized"`), mean of `code_net / 30` at period 250:

| p2 \ p1 | 0.1 | 0.5 | 0.9 |
|---|---|---|---|
| 0.9 | .977 +-.005 (March .977) | .851 +-.010 (.854) | .721 +-.013 (.750) |
| 0.5 | .943 +-.007 (.955) | .810 +-.012 (.795) | .733 +-.012 (.745) |
| 0.1 | .867 +-.010 (.857) | .806 +-.015 (.800) | .819 +-.012 (.793) |

Seven of nine cells are within about one standard error plus the reading error of March's curve; two (p1 = 0.9 with p2 = 0.9 and 0.1) differ by 2.2 standard errors. The qualitative features all appear: the p2 = 0.9 curve is highest at p1 = 0.1 and falls with p1; the p2 = 0.1 curve is the lowest at p1 = 0.1 and the highest at p1 = 0.9; the curves cross. The levels .977/.943/.867 also match Chanda & Miller's all-three panel (about .97/.95/.86).

**The choice that made this work is declared choice 3, not a source.** With `zero_score = "stored"` (random fill-ins vote but do not enter the score), the same three features give .860 / .836 / .736 at p1 = 0.1 (100 runs, p2 = 0.9 / 0.5 / 0.1, exploratory script), which is the level C&M report for the text model without the features, and not March's. Judging the superior group on the randomized vectors gives March's level (.977 at 60 runs in a first check, .977 in the table). Both readings are consistent with C&M's text, which does not say which March's program uses; I chose `randomized` because it reproduces the published figure. That is a fit to the target and is therefore not independent evidence that March's program does this. It is a testable hypothesis about the original code, which I cannot see.

**No features** (`configs/march-text.toml`, 30 runs), mean `code_correct / 30` (proportion correct, the measure that model uses): p1 = 0.1: .867 / .848 / .732 for p2 = 0.9 / 0.5 / 0.1; p1 = 0.5: .774 / .730 / .689; p1 = 0.9: .696 / .696 / .679. Chanda & Miller's conceptual replication reads about .86 / .835 / .745 at p1 = 0.1 and .67 to .69 at p1 = 0.9: agreement within about .015 (their readings are +-.01; ours have standard errors .02 to .04 at 30 runs). The text model does not reach March's .977: reproduced as C&M found.

**Single features** at p1 = 0.1, p2 = 0.9, 60 runs, `zero_score = "stored"`, `code_correct / 30` (exploratory script, code_net / 30 in brackets): none .857 (.714); random zeros only .885 (.770); two-step only .779 (.559); net only .932 (.863); net + two-step .891 (.782); count + random + two-step .788 (.577). C&M's net-only panel reads about .85 for the net measure; ours .863. I did not run the remaining cells.

**Other figures** (small scripts, all three features, 40 to 60 runs, not kept as specs):
- Figure 2 at average p1 = 0.5, p2 = 0.5 (40 runs): heterogeneous 25 slow (p1 = 0.1) + 25 fast (0.9) gives .908; homogeneous p1 = 0.5 gives .817. March reads .898 and .796. The heterogeneous advantage reproduces.
- Figure 5 (p1 = p2 = 0.5, p4 = 0.02), mean `code_net / 30` over periods 1-10 / 11-20 / 31-40 / 61-70 / 91-100 (60 runs, seeds 1000 to 1059): no turnover .544 / .548 / .253 / .070 / .030; with p3 = 0.1 (40 runs, seeds 1 to 40) .538 / .603 / .567 / .564 / .527. March: the no-turnover curve peaks near .6 and decays to about .30 (period 30), .15 (48), .05 (67), 0 to .03 (90 to 100); the turnover curve stays near .52 to .60. Agreement. An earlier 40-run batch gave .107 for periods 91-100 (no turnover); the 60-run batch on other seeds gave .030, so the tail mean has a large run-to-run spread and 40 runs were too few to read it. `env_timing = "start"` gave the same block means (.553 / .552 / .250 / .072 / .026).
- Figures 3 and 4 were not run.

Not established: that March's program does what the `randomized` choice says (fit, see above); that any level here holds outside this parameter set; anything about real organizations (results mean only that this mechanism produced them). The tests check the code against the declared rules, not against March's program.

## Fault checks
A script copied the tree to a scratch directory, applied one deliberate fault at a time and ran the suite (`unittest -f`). 27 faults tried: superior group `>=` instead of `>`; tie not skipped; k always the number of votes; the k switch inverted; Bernoulli `<=`; update exponent k+1; two-step opposed belief jumping to the code; members reading the new code; the code reading members' new beliefs; random zero votes always +1; random votes biased; random fill-ins written back to stored beliefs; `zero_score` ignored; turbulence a no-op; replacements never zero; `env_timing` inverted; every member using member 0's p1; initial beliefs never zero; net score ignoring wrong beliefs; k fixed at 1; a code already at the majority counted as updated; socialization ignoring the empty-code rule; streams 1 and 2 colliding; turnover using p4; the strict check allowing `randomized` with `abstain`; `fast_count` unbounded; the hash ignoring the code. All 27 are caught by the full suite. Without the reference-trajectory tests, six survived at first (tie rule with `voters`, never-zero replacements, a single p1 for all members, counting an unchanged code as changed, colliding streams, a hash that ignores the code); a test was added for each (`voters` made the tie case non-equivalent; the tie fault is equivalent for `margin` because k = 0 then gives update probability 0). After adding them all six are caught by the tests that do not involve the reference, and all 27 by the full suite (last re-run with the final test file).
