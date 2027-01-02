# Declared-choice table, version 1 (rebuilt after the two-reader extraction; DRAFT, not frozen)

Status: rebuilt on 2027-01-02 from `extraction/reader-A.md`, `extraction/reader-B.md` and the comparison in `extraction/comparison.md`, replacing section 4.3 of `model-robustness.md`. It is not registered, nothing has been run from it, and the pilot has not started. Item ids (A: L-O1 ... F-O15; B: O-LV-1 ... O-LF-22) point at the readers' files. "Both" means both readers flagged it; "A" or "B" means one only (lower confidence, still included by the union rule).

## Rules used
- **Core** (varied, enters the classification): the paper is silent or ambiguous, no quoted sentence contradicts the level, and some defensible implementer would choose it.
- **Stress** (run and reported, excluded from the classification): a level the paper's own text contradicts or fixes, or a choice with no effect at our resolution (exact ties with continuous contributions).
- **Analysis variant**: a choice about how an outcome is measured or aggregated; both levels are computed from the same runs, so it adds no universes.
- **Fixed**: stated by the paper with a quote (readers' S items); one level only.
- Levels marked **[engine]** need engine work that does not exist yet.

## Levinthal 1997 (L1, L3)
| Factor | Core levels | Source | Notes |
|---|---|---|---|
| Neighbour scan for "first superior form" | random permutation each move; fixed ascending | A L-O1, B O-LV-2 | decides basin sizes |
| Moves per period | one step; climb to the local optimum within the period | A L-O2, B O-LV-1 | p. 940 "continues until ... local optimum" is ambiguous |
| Order of local search and long jump | local then jump; jump then local | B O-LV-15 | |
| Long jumps active in Fig 6 (L3 only) | on; off | A L-O9 | |
| Survival probability | F/Fmax; (F/Fmax)^2 | Both (A L-O12, B O-LV-10) | threshold and rank-cut: stress |
| Survival draw | Bernoulli; deterministic expected share | A L-O14, B O-LV-10 | |
| Order of landscape change and survival draw in period 25 (which landscape sets Fmax) | change before the draw (Fmax on new landscape); after (Fmax on old) | Both (A L-O11, L-O13; B O-LV-11, -12) | one factor, two coupled questions |
| How the changed element is respecified (L3) | redraw its whole table; perturb entries [engine] | Both (A L-O15, B O-LV-18) | our `world.landscape_change` is the full redraw |
| Stress | random interaction partners (paper fn 4 claims "similar behavior", no data); genetic load x 0.5 and x 2 (rule stated p. 940); threshold and rank-cut survival; weak versus strict "superior" | both readers: specified | moved here from the core space |
| Fixed | circular adjacent interaction set; birth probability equals genetic load (p. 940, with a p. 939 wording conflict; follow p. 940); N = 10, 100 firms, change at period 25 | quotes in readers' files | |
| Analysis variants | incumbent definition (100 alive at 24; whether replicas of incumbents count); count before or after search; run length 48 or 50 | A L-O4, L-O5, L-O16; B O-LV-17 | |
Full factorial of the eight core factors: 256. Not every claim uses every factor (L1, local adaptation alone, involves only the scan order and moves per period, so 4 of those cells; the survival, change and respecification factors apply to L3 only), so the runs needed are fewer than 256 x claims; the exact count is left to the pilot.

## Csaszar and Siggelkow 2010 (C1, C2)
| Factor | Core levels | Source | Notes |
|---|---|---|---|
| Template timing | start-of-period snapshot; sequential | Both (A C-O4, B O-CS-4) | |
| Stuck detection | check costs a period (imitate next); detect and imitate in the same period | Both (A C-O3, B O-CS-2) | |
| Copied subset | drawn from all N practices; drawn from the differing practices only | Both (A C-O6, B O-CS-5) | source-fixed random subset is fixed |
| Scaling and choice of best on different landscapes | raw contributions; 0-1 scaled | A C-O8, B O-CS-3 | |
| K-sets of the shared contribution functions | common to firms sharing a contribution; firm-specific | A C-O7, B O-CS-6 | |
| Stress | lowest-indexed practices copied (flips the claim, `firm-sensitivity.md`); best-firm and local tie rules; T = 100 versus 1,000 | | |
| Fixed | K partners random ("randomly chosen practices", p. 665); 5 firms; 12 practices | | |
| Analysis variants | aggregation over the 5 firms (mean of all; best firm); T indexing (end versus start of period T); paired versus fresh landscapes across breadth | Both (A C-O2, C-O1, C-O10; B O-CS-1, O-CS-9) | computed from the same runs |
Full factorial of the five core factors: 32.

## Gavetti and Levinthal 2000 (G1, G2)
| Factor | Core levels | Source | Notes |
|---|---|---|---|
| Joint group's experiential search | restricted to the N - N1 free decisions; all N | Both (A G-O4, B O-GL-1) | Fig 7 shows it changes the result |
| Experiential trials per period | one; all untried | Both (A G-O1, B O-GL-2) | |
| Memory of failed trials | cleared on a move; retained | Both (A G-O2, B O-GL-2) | |
| First experiential trial of joint firms | period 1; period 2 | Both (A G-O5, B O-GL-4) | sign of J - E flips at T = 1-2 for K = 7 in our earlier check |
| Representation set N1 | one per organization; shared by clone pairs | Both (A G-O12, B O-GL-7) | |
| Dimension choice for trials | without replacement; with replacement | A G-O3 | |
| G2 only: order of mortality and search | mortality first; search first | Both (A G-O6, B O-GL-13) | |
| G2 only: replicate inherits | type only; type and position | Both (A G-O7, B O-GL-14) | |
| G2 only: replicate chosen | uniformly; fitness-weighted | B O-GL-15 | |
| G2 only: Fmax scope | whole population; within type | Both (A G-O8, B O-GL-16) | |
| G2 only: mortality draw | Bernoulli; deterministic | A G-O10 | |
| Stress | cognitive values sampled instead of exact; tie rules on the cognitive landscape | B O-GL-6; A G-O13 | |
| Analysis variants | aggregation over runs and survivors; what the plotted ratio is | A G-O11, B O-GL-9 | |
Full factorial: G1 six core factors = 64; G2 adds five more = 2,048. G2 is **cost-gated**: selection combined with cognitive search is built (`configs/firm-selection.toml` runs it), but six of the eleven G2 factors need engine options, and 2,048 universes will be dropped or fractionated after the pilot.

## March 1991 (M1, M2)
| Factor | Core levels | Source | Notes |
|---|---|---|---|
| Knowledge measure | count of correct beliefs; correct minus wrong | Both (A M-O2, B O-MA-2) | |
| Zero beliefs in the superior-group vote | abstain; random plus or minus one | Both (A M-O3, B O-MA-3) | `zero_score` is conditional on this; no longer tuned |
| Member update | one step; two step | A M-O3 (partial) | |
| k in (1 - p2)^k | margin; number of voters | B O-MA-4, A M-O3 (partial) | |
| Order of events | snapshot, synchronous; sequential | Both (A M-O1, B O-MA-5) | |
| M2 only: group sizes at non-integer fractions | round; floor | A M-O8, B O-MA-13 | |
| Analysis variants | equilibrium as the state at tick 250 or at an absorbing state (A M-O4, B O-MA-6, -7: read from the same series); code knowledge versus individual mean; homogeneous comparator definition; reality redrawn per repetition; aggregation over 80 runs | both readers (A M-O5, M-O9, M-O6, M-O10; B O-MA-1, -14) | |
| Note | "80 Iterations" in the captions means 80 repeated simulations, not ticks | both | |
Full factorial of five core factors: 32 (M2 adds the rounding factor: 64).

## Lazer and Friedman 2007 (F1, F2)
| Factor | Core levels | Source | Notes |
|---|---|---|---|
| Updating | synchronous; asynchronous | Both (A F-O1, B O-LF-1) | text hints at synchrony (Fig 5: 99 actors converge after the first round) |
| Does a copier also search that round | copy only; copy then try one bit | B O-LF-4 | |
| Local search | one random bit per round, no memory; full scan or with memory | Both (A F-O4, B O-LF-5) | |
| F2 only: shortcut mechanics | rewire endpoints, links constant; add shortcuts | Both (A F-O8, F-O9; B O-LF-16) | Appendix B ("10 added") contradicts the text |
| Stress | tie among equally good neighbours (exact ties need identical scores with different strings: essentially never); isolated-component test | A F-O2, B O-LF-2, -17 | |
| Fixed | N = 20, K = 5, 100 actors; stage 1 copy the strictly best visible, stage 2 one random bit flip kept if better | quotes in `firm-imitation.md` | |
| Analysis variants | score r versus r^8; time indexing; runs converged before the horizon (carry last value or drop); network realisation per NK space; paired seeds | Both (A F-O5, F-O6, F-O7, F-O10; B O-LF-6, -9, -10, -13) | |
Full factorial: F1 eight, F2 sixteen.

## Audit of the core levels against the code (2027-01-02)
All 34 core factors were read against `python/evolab/engines/`; `experiments/robustness/choice-table.toml` records a status per level. Result: **22 core levels need engine work, none is unaudited.** Three "ready" claims were checked by running (swapping the listed rule order and comparing state hashes): change before or after the survival draw (`lev.change_order`: both levels are expressible, so no engine work; earlier I had marked one as engine), local search before or after the long jump (`lev.order_local_jump`), and mortality before or after the cognitive rule (`gl.mortality_order`). The other "ready" levels were read in the code, not run.
- Levinthal, 4: fixed ascending scan order, climb within the period, deterministic expected survival, perturbing (instead of redrawing) the changed element.
- C&S, 5: sequential template timing, same-period imitation after being stuck, copying from the differing practices only, ranking by raw instead of scaled performance, firm-specific partners for a shared table.
- G&L, 8: all untried trials per period, retained failed-trial memory, a first experiential trial at tick 1 for joint firms, trials with replacement, type-only replicas, fitness-weighted replica choice, Fmax within type, deterministic mortality.
- March, 1: sequential member updating. Lazer and Friedman, 4: sequential updating, copy-then-try, scan or memory for local search, added shortcuts.
Corrections the audit made to this file: `gl.tick1` levels are renamed (cognitive only at tick 1 is what the code does); `gl.replicate_inherits` level "type and position" is renamed `full_replica` (the copy includes representation, search mode and memory); the C&S "stuck" level "imitate next period" is the code's behaviour. Note for analysis: the series column order follows the listed rule order, so scripts must read columns by name.

## Approximate universe counts (core, full factorial; the decision is left to the pilot)
Levinthal 256, C&S 32, G&L G1 64 (G2 gated, 2,048 if kept), March 32-64, L&F 8-16: about 390-430 without G2, against 340-420 in the first table (the readers added factors; moving two measurement choices to analysis variants removed some). A fraction (for example a strength-3 orthogonal array per paper) is an option if the pilot shows full factorial is too costly; fractioning must be fixed before any confirmatory run and the aliasing reported.

## Claim wordings after the readers (each is one falsifiable sentence, to be frozen with the table)
| ID | Wording v1 | Change from v0 |
|---|---|---|
| L1 | Under local adaptation alone, distinct forms at period 48 rise with K; K = 0 gives one form. | none |
| L3 | After the period-25 change, the share of period-24 incumbents still alive falls with K. | Depends on the survival formula; expected to be fragile |
| C1 | With K = 10 and a long horizon, some imitation beats none and performance peaks at a small-to-intermediate breadth (Fig 2 peak near 2 of 12). | reworded: "broader is better" is not what the figure shows |
| C2 | With K = 10 and T = 4, intermediate breadth performs worse than both no imitation and full copying. | none; check against reading of Fig 3 |
| G1 | Joint cognitive-plus-experiential firms lead experiential-only early, and the gap closes later. | wording conflict with the paper's Discussion recorded |
| G2 | In Fig 8's population, the proportion of cognitive organizations rises over time. | reworded: plotted quantity is composition, not survival time |
| M1 | The ordering of equilibrium code knowledge over p2 at p1 = 0.1 differs from the ordering at p1 = 0.9. | measured on code knowledge |
| M2 | At equal average p1, a mix of fast and slow learners gives higher equilibrium knowledge than a homogeneous population. | none |
| F1 | A fully connected network beats a linear one early and is beaten later. | text says about 13 solutions at t = 16, Fig 5 about 20: check |
| F2 | Performance is an inverted U in connectedness at t = 15 and 25. | the paper's own Fig 9 is weak at t = 15; pre-registered as possibly not evaluable even in the source |
L4, L2 and M3 stay reserve claims; the Fig 9 noise claim stays the predicted-failure claim.

## What is still not settled
1. Whether a human domain reader will check at least one paper (the two readers are the same model family).
2. Which universe counts are affordable (full factorial or fraction): decided by the pilot, which has not started.
3. Whether G2 is kept.
4. Fig 7 in Levinthal: caption says five dimensions changed, text describes one; the table leaves the size of the change at one decision (our implementation) with the caption reading as a stress.
5. The Csaszar and Siggelkow online robustness appendix is not in the corpus.
6. Engine work implied by [engine] levels, sequential template timing, asynchronous updating, 32-bit contributions and the universe generator: none started.

## Proposed decision record (text for the owner; NOT appended to `docs/DECISIONS.md`, which is append-only and needs approval first)
DR-032 (proposed). The first research question is a registered declared-choice robustness study: which headline computational claims of five classic strategy papers (Levinthal 1997, Csaszar and Siggelkow 2010, Gavetti and Levinthal 2000, March 1991, Lazer and Friedman 2007) survive the space of defensible implementation choices. The choice table is built from two blind readers and frozen with its hash before any confirmatory run; a claim's label (robust, conditional on a named factor, fragile, not supported, reversed in part, not evaluable) follows a decision rule stated in advance; results say only that the enumerated implementations do or do not produce the claim, not anything about real organizations. Reason: the lab's own sensitivity work showed published results depend on choices the papers leave open; a null or negative outcome is acceptable. Source: `docs/dossiers/research/model-robustness.md`, `extraction/comparison.md`, this file. Approval: pending.
