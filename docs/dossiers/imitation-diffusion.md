# Dossier: imitation / diffusion of strategies between firms

Status: DRAFT by a search agent. Not approved. Every claim below is either tagged [verified: <url or citation, what was read>] or [unverified: why]. Never state a citation, equation or result you did not read in a source; write "unverified" instead.

Reading coverage (be honest about it):
- Lazer & Friedman 2007 (ASQ): FULL TEXT read (PDF text extracted from https://ndg.asc.upenn.edu/wp-content/uploads/2016/04/Lazer-Friedman-2007-ASQ.pdf). Section 2 is built on this.
- Rivkin 2000 (Mgmt Sci): ABSTRACT-level only (EconPapers/IDEAS record via search + fetch summary). Full text, N/K values and the error model NOT read.
- Csaszar & Siggelkow 2010 (Org Sci): ABSTRACT-level only (search-result summaries of INFORMS/Penn/RePEc records). Full text NOT read (core.ac.uk and repository.upenn.edu returned 403 to fetch and curl).
- Fang, Lee & Schilling 2010 (Org Sci): ABSTRACT-level only. Full text NOT read.
- Nelson & Winter 1982: only secondary descriptions seen. NOT read.

## 1. Question served
Research question: when do strategies/practices that are observable in other firms spread, and when does interdependence (complexity) make copying ineffective or harmful? Sub-questions: (a) does copying whole bundles beat copying parts, and how does that depend on interdependence K? (b) does the structure of who can see whom trade short-run performance against long-run diversity and performance? (c) does a lab-grown population keep diversity, or collapse to one strategy?
Audience: strategy / organization-design researchers (imitation barriers, exploration-exploitation, network structure of learning). This is the mechanism with the most direct published lineage in the strategy/organization-science ABM literature. It also supplies a natural non-genetic "inheritance" channel (horizontal transfer) alongside selection-and-reproduction mechanisms.

## 2. Formulation

### 2.1 Lazer & Friedman (2007) — read in full
Citation: Lazer, D. & Friedman, A. 2007. "The Network Structure of Exploration and Exploitation." Administrative Science Quarterly 52(4): 667-694 [verified: PDF full text, header and pagination 675-693 of ASQ Dec 2007 seen; 52(4), pp. 667-694 also matches the search result listing].

Model as published [verified: full text, "Model" and "Data Generation and Analysis" sections]:
- Problem: an NK landscape, N = 20, K = 5 (base case), 2^20 = 1,048,576 solutions, "a few hundred local optima". K = 0 and K = 1 also run.
- Agents: 100 actors, discrete time steps, random initial bit-strings, randomly placed in a fixed network.
- Observability: an actor can see the PERFORMANCE of, and copy the solution of, network neighbors only. All else is myopic.
- Each round, two stages: (1) "each actor evaluates whether anyone to whom he or she is connected has a superior solution. If so, he or she copies the most successful individual to whom he or she is connected." (2) Otherwise the actor flips ONE randomly chosen bit and keeps it only if it improves performance.
- Whole-solution copy in the base model ("perfect copying of all the bits").
- Parameter "velocity": probability per round that an actor looks at its network at all (base = 1). 
- Parameter "error rate" e: when copying, each bit that DIFFERS is replaced with probability (1-e) and stays with probability e; P(no error) = (1-e)^d with d the Hamming distance. The copier reverts to its status-quo solution if the error-produced state is worse. Results say the long-run performance of every network "is increasing in e" (up to the values tried; see figure 11, 0 and 20% shown in the text I saw) and short-run performance falls with e.
- Networks: linear (ring-like line; minimum ties to be connected), totally connected, random (density p), hub-spoke, caveman, rewired lattice with shortcuts.
- Outcome measure: mean actor performance as a ratio to the space's global maximum; a monotone transform r^8 is applied "to skew normalized scores" [verified: Appendix A footnote]. The same 1000 NK spaces and the same 1000 starting populations are reused across network conditions (paired design). Runs continue until the population converges on one solution.

Reported results and conditions [verified: full text, Results and abstract]:
- Rugged problem (K = 5): totally connected network is better in the short run, a linear (inefficient) network is significantly better in the long run; mechanism = the inefficient network keeps more unique solutions for longer (Fig. 5).
- Random networks: inverted-U in density; very low density disconnects the graph into isolated components.
- K = 0 (single peak): both networks reach the global maximum, totally connected faster. Advantage of inefficiency depends on ruggedness; at K = 1 the linear network already beats the totally connected one on average.
- Hub-spoke: 99 agents converge on the best initial performer; the system can only reach the local optimum reachable from it.
- Lowering velocity (looking less often) and raising copy error both preserve diversity and raise long-run, lower short-run, performance.

Ambiguities left by the text I read [verified that the text does not say; I searched for tie/simultaneous terms]:
- Whether updates within a round are synchronous (all actors read last-round state) or sequential in some order: NOT stated in the text I extracted.
- Tie-breaking among several equally best neighbors, and among equal-performance (but different) solutions: NOT stated.
- Whether "superior" is strict: text says "superior solution"; strictness at equality is not stated.
- Full appendix definitions of the NK contribution draws are in Appendix A (normalization described; I did not transcribe its RNG details).

### 2.2 Rivkin (2000) — abstract level only
Citation: Rivkin, J.W. 2000. "Imitation of Complex Strategies." Management Science 46(6): 824-844, DOI 10.1287/mnsc.46.6.824.11940 [verified: EconPapers/IDEAS bibliographic records from search; fetch of the EconPapers page returned only the abstract, summarized].
What the abstract says (paraphrase) [verified: EconPapers abstract via fetch summary]: complexity is modeled as number of elements in a strategy and the interactions among them; conventional resource-based and game-theoretic barriers are deliberately excluded; finding the optimal strategy is NP-complete, so imitators must use search or learning; hill-climbing gets trapped on local peaks; a firm trying to copy a high performer's entire strategy suffers large penalties from small errors; the paper uses this to explain unmatched visible strategies and slow spread of practice bundles.
NOT read: the model's N, K, the exact error process, the number of firms, the timing, the results tables [unverified: full text inaccessible]. Do not implement "Rivkin's model" from this dossier; implement the mechanism described in 2.1 and label it as such.
Related: Rivkin 2001, "Reproducing Knowledge: Replication Without Imitation at Moderate Complexity," Organization Science 12(3): 274-293 [verified: title and volume/page seen in RePEc listing URLs from search; content unverified: not read].

### 2.3 Csaszar & Siggelkow (2010) — abstract level only
Citation: "How Much to Copy? Determinants of Effective Imitation Breadth." Organization Science 21(3): 661-676, DOI 10.1287/orsc.1090.0477 [verified: INFORMS/Penn/RePEc records via search snippets].
Abstract-level content [verified: search-result summaries of the abstract]: an NK simulation; asks what BREADTH of imitation (how many practices to copy) is effective; payoffs depend jointly on context/firm similarity, interdependence among practices, and time horizon; imitation has two functions, mimicking high performers and generating search by dislodging the firm from its current practices.
NOT read: the model, the copying rule, error specifics, and the conditional results [unverified: full text returned 403]. This is the primary source for "copy whole vs some decisions" and must be read before any implementation claims about it.

### 2.4 Fang, Lee & Schilling (2010) — abstract level only
Citation: Organization Science 21(3): 625-642, DOI 10.1287/orsc.1090.0468 [verified: RePEc/INFORMS/DBLP records via search].
Abstract-level [verified: search summary]: simulates a firm divided into semi-isolated subgroups; moderate cross-group linking gives the highest equilibrium performance; result said to hold across a range of problem complexity, environmental dynamism and turnover. Model details (learning rule, groups' sizes, how turnover enters) NOT read [unverified].

### 2.5 Nelson & Winter (1982)
An Evolutionary Theory of Economic Change (Harvard UP). [verified: secondary summaries from search: economic change as organizational evolution of routines, search, and selection; routines as heritable units, described by later authors as analogous to genes]. Their own imitation/replication simulation rules were not read [unverified]. Whether a "copying" rule in N&W matches the Lazer-Friedman-type rule is unknown to me.

### 2.6 Reported dispute on network structure
Mason & Watts (2012) reportedly reach a different conclusion (inefficient networks with high local clustering explored less), and Shore, Bernstein & Lazer (2015, Organization Science, DOI 10.1287/orsc.2015.0980) tried to reconcile the two [verified: stated in a search-result summary; the Shore et al. PDF itself returned 403 and was NOT read]. Treat the Lazer-Friedman network result as contested on conditions, not settled.

## 3. Concept test (CLAUDE.md rule 2)
- Mathematical meaning: a population of bit-strings on a fixed fitness map f: {0,1}^N -> R; a copy operator maps (own, target, e) to a new string on the segment between them in Hamming space; an accept rule (keep if not worse in the LF variant); a visibility graph G. It is a discrete-time Markov chain on population configurations given the landscape.
- Computational meaning: deterministic given the landscape, the graph, update ordering, tie rules and RNG streams. The copy step needs per-bit random draws only if e > 0.
- Theoretical correspondent: imitation/diffusion of practices; "imitation barriers" literature; March's exploration/exploitation tradeoff. The bit-string is a *strategy as a bundle of binary choices*, NOT a firm with resources. [unverified whether any empirical measure maps to "bits"]
- Observable (in-model): per-agent fitness; population diversity (count of unique strings, or mean pairwise Hamming distance); time to convergence; final/best fitness relative to landscape optimum; which agent copied which (copy events).
- Predictions: (P1) at K=0 full visibility is at least as good as sparse; (P2) at high K, sparse/slow/noisy copying gives higher long-run fitness and lower short-run fitness [published in LF 2007 for their setup]; (P3) copy breadth interacts with K (abstract-level for Csaszar-Siggelkow; direction unverified).
- Falsification in-lab: if P2 does not appear in a faithful replication of LF's rule, either the implementation deviates (ordering, ties) or the published effect depends on unstated details. That is itself a useful finding. A replication can only confirm the *mechanism's behavior*, not that real firms behave so (CLAUDE.md rule 4).

## 4. Known answers usable as tests
1. Degenerate network: with no edges nobody copies; the dynamics reduce to independent one-bit hill climbers. Each must end at a local optimum under single-flip; assert that exactly. [derived from the update rule in 2.1; checkable by enumeration for small N]
2. K = 0 with any connected graph: single global optimum, and each actor's hill climb reaches it without copying, so all must end at optimum; LF report both networks reach the global max [verified: LF 2007 text, K=0 paragraph]. Use N small (e.g. 8) and exhaustive check.
3. Monotonicity: under the keep-if-better rule, an agent's own fitness should never decrease in a round [derived; testable as a property]. Caveat: the copy step picks a better neighbor, so it is also non-decreasing.
4. Hub-spoke with perfect copying: after round 1 all spokes hold the hub's starting string if the hub is best-of-neighbors for them [derived from the rule; LF say 99 converge on the best-performing actor's strategy; verified in LF text].
5. Copy with e = 1: no bit is replaced, so copying is the identity; the system reduces to case 1 [derived from the error formula P(replace)=1-e in LF text].
6. Copy with e = 0 and distance d: the new string equals the target exactly. Error of (1-e)^d is the probability that NO bit stays unreplaced, as LF phrase it (note their wording is confusing, see Pitfalls).
7. Hand case: N = 3, K = 0 contributions given explicitly, ring of 3 agents, run by hand for 2 rounds (write it in the test from the rules, with the chosen tie rule documented).
8. Qualitative (stochastic, not exact): LF Fig. 4-5: totally connected leads early; linear leads late; diversity (unique solution count) higher in linear throughout. Use as a multi-seed regression test with tolerance, not a known answer. N=20,K=5,100 agents,1000 spaces reported; a smaller replication is a check of direction only. Exact numeric curves were seen as plots only, not read as numbers [unverified numbers].
9. Rivkin-type claim (qualitative, abstract-level): copying an entire strategy when interdependence is high and copying is imperfect produces large losses relative to the model's owner's payoff. Not testable precisely until the model is read [unverified].

## 5. Pitfalls
Critiques and disputes:
- Conditions of the LF result are contested (Mason & Watts 2012 vs Lazer & Friedman; reconciliation by Shore et al. 2015) [verified: secondary summary only; primary texts not read].
- LF's performance metric applies a r^8 transform "to skew normalized scores"; comparisons of means across papers depend on whether it is applied. An implementation must report the raw and the transformed metric separately [verified: Appendix A footnote].
- LF run to convergence on one solution, so "long run" is the converged value. With an error-free, connected network the population always collapses to a single string; diversity measures then go to 1 by construction. Interpreting "maintains diversity" requires a time axis, not just the end state.
- Conceptual: LF "error in copying" is bit-wise partial copying ("strategy mixing", crossover-like) rather than noise on a whole copy; Rivkin's "error" concerns errors in observing/copying a strategy's elements. These are different mechanisms under one label (CLAUDE.md rule 5). Rivkin's exact error model was not read [unverified].
- Error formula wording: LF write that each bit is replaced with probability (1-e) and stays with probability e, and then "the likelihood of no error occurring ... is (1-e)^d". Read literally, e is a per-bit *retention* probability. Confirm direction before using the name "error rate"; it is the probability of failing to copy a differing bit [verified: text as quoted, wording ambiguous].
- Copy-then-revert (LF "revert to status quo if error-induced state is inferior") means an errored copy can never lower fitness for the copier; this makes error purely exploratory. A variant without revert would behave very differently. This is a design choice to pin, not a given.

Numeric / ordering hazards for an integer-only deterministic engine (these are what the implementer must decide explicitly; none are settled by LF's text):
1. Simultaneity. Synchronous (all read prior-round state, apply together) vs sequential (later actors see earlier actors' new strings). LF do not say [verified: searched; not stated]. Results can differ. Recommendation: synchronous with a double buffer, stated in config; test that results are invariant to agent index permutation.
2. Tie-breaking among best neighbors with equal fitness but different strings: choose and record a rule (e.g. lowest neighbor id; or uniform random via a dedicated RNG stream). LF do not say. If payoffs are integers this is frequent.
3. Strictness: copy only if neighbor fitness STRICTLY greater; with equal fitness and different strings no copy (preserves diversity). Make it a parameter; record it.
4. Fitness arithmetic. NK fitness is a mean of N random contributions in [0,1). Integer engine: draw contributions as integers in [0, 2^B) and use the SUM (not the mean), so comparisons are exact and ties are exact integer ties. Normalization by global optimum (LF's ratio, plus r^8) is a reporting-time float step and must not enter dynamics. Exact global optimum needs enumeration (2^20 feasible; larger N needs a stated bound, not a guess).
5. The one-bit-flip search: selection of which bit must use an unbiased integer method (rejection sampling / Lemire-style unbiased range), not modulo of a 64-bit draw when N does not divide 2^64.
6. Probabilities in integers. velocity and e are probabilities: represent as integer numerators over a fixed power-of-two denominator; a Bernoulli draw compares an integer draw to the threshold. Document rounding of the user-facing decimal to threshold (values like 0.2 are not exact in binary).
7. Per-bit error draws: number of RNG draws per copy depends on d; to keep RNG streams isolated (CLAUDE.md), derive a per-(agent, round) sub-stream rather than consuming a shared stream, otherwise adding one neighbor changes every later draw.
8. Landscape reproducibility: the K interacting bit sets and the contribution table must come from a stream separate from the dynamics stream. Paired designs (same landscape and same start across conditions) require this. Lookup table size is N * 2^(K+1) entries; fine at N=20,K=5.
9. Overflow: with integer sums bounded by N * 2^B this is trivial, but assert it.
10. Network generation (random density p, rewiring) uses its own stream; an edge list must be canonically ordered so iteration order cannot leak.

## 6. Null and ablation fit
All candidates below are meaningful; none was taken from a source as "the published null" (I read none).
- No imitation (velocity = 0 or empty graph): removes all social transmission; leaves independent hill climbers. Meaningful, and is test 1. The difference from the full model is the effect of the copying channel.
- Random copying (copy a uniformly random neighbor regardless of payoff, whole string): removes payoff-directed selection of whom to copy while keeping transmission and convergence pressure. Isolates "copying the better" from "copying". Meaningful. Note: with no direction, the population still drifts to fixation (like a voter model); diversity loss is then a pure drift baseline, which is informative for LF's "efficiency reduces diversity" claim.
- Shuffled payoffs: each agent sees neighbors' payoffs permuted across agents each round (observed fitness decoupled from true fitness of the string). Removes the information content of observations while preserving the graph and the copy rule. This is the correct control for "the result depends on payoff visibility". Caveat: still copies a real string, so the copied string's true fitness is unaffected; only the choice is randomized. Partly overlaps random copying; keep both only if the experiment needs to separate "who" from "which payoff signal".
- Copying only when strictly better vs at ties: tests the strictness choice (pitfall 3).
- Landscape null: K = 0 removes interdependence; the published result depends on ruggedness, so K=0 acts as the natural control [verified: LF K=0 result].
- Topology nulls: same density, rewired graph (degree-preserving), to separate degree from structure. Important given the Mason-Watts dispute.
- Copy breadth ablation (Csaszar-Siggelkow-style: copy a subset of m of N bits): the control is m = N (whole copy) and m = 0. This ablation exists only at abstract level; its exact form is unverified.
No null was invented for mechanisms I have not read (Rivkin's error model, Fang-Lee-Schilling group structure).

## 7. Translation chain
- Biological/behavioural: social learning / horizontal transfer; in biology, closest are horizontal gene transfer and cultural transmission; here behavioural: one decision-maker adopts observed practices of another that appears better.
- Abstract: a copy operator on strategy vectors, conditioned on observable payoffs, over a visibility graph, with partial fidelity.
- Organizational construct: imitation of competitors' strategies or practices; benchmarking; diffusion of practices across firms or across subunits (Fang et al.).
- Empirical prediction: (as published, simulation-level, not empirical) more complex/interdependent strategies are harder to imitate; looser connectivity preserves diversity and long-run performance. Empirical tests of these are NOT verified by me.
- Where it breaks: (1) real firms do not observe bits; they observe partial, noisy outcomes and a few practices. (2) A single static landscape shared by all agents means all firms face the same payoff function, i.e. no competition, no resource limits, no market-share interaction; LF "contest" is one environment, not rivals [verified: LF setup uses one NK space per run]. (3) Payoffs do not depend on what others do, so imitation does not erode the payoff (no congestion, no competitive advantage loss); this is a huge difference from Rivkin-style competitive-imitation reasoning and must be flagged in any organizational claim. [verified for LF; unverified for Rivkin]. (4) Copying is free and instantaneous in the base model. (5) Whole-vector copying implies perfect knowledge of the other's configuration.

## 8. Prior art and novelty
No novelty claim. Existing implementations seen in search results (not inspected or run by me):
- A GitHub reimplementation: https://github.com/njrenaissance/nk-network-search [verified: appeared in search results with description "implementation of the simulation found in Friedman/Lazer's paper from 2007"; code not read, correctness unknown].
- A NetLogo model "Problem Solving in Networks" (Network Dynamics Group, Modeling Commons model 5219) [verified: appeared in search results; content summarized by the search tool, not read by me].
- A student Medium replication reportedly used smaller populations than the paper's 100 [verified only as a search-result remark; do not rely on it].
- Mason & Watts 2012 and Shore, Bernstein & Lazer 2015 as follow-ups (see 2.6).
Not searched: a standard open-source ABM/strategy framework offering imitation-on-NK as a library component [unverified: not searched].

## 9. Verdict
BUILD WITH CAVEATS (and a required primary-source read before building beyond the Lazer-Friedman core).
Reasons:
- The core mechanism (payoff-directed copy of the best visible neighbor, optional partial copy, one-bit local search) is precisely specified in a source I read in full, is cheap, and has hand-checkable limits, exact integer arithmetic is straightforward, and meaningful nulls exist (no imitation, random copying, shuffled payoffs, K = 0).
- The organizational interpretation is weak as stated (single shared static landscape, no competition, no cost of copying); treat outputs as statements about a specified stochastic process only.
- The Rivkin (whole-strategy vs error) and Csaszar-Siggelkow (breadth) parts are known only at abstract level; do not build them until the full texts are read by a human or a tool with access.
Smallest first version: N-bit NK landscape (integer contributions, sum-based fitness), population on a configurable graph, synchronous double-buffered update, strict-better copy of lowest-id best neighbor, one-bit flip otherwise, velocity and e as integer-threshold probabilities, copy-revert rule as a flag; metrics = mean fitness (raw integer), unique-string count, mean Hamming distance, time to convergence; controls = empty graph, random copy, shuffled payoffs, K = 0; paired landscapes/starts across conditions via separate RNG streams; regression test on direction of the LF short-run/long-run crossover with many seeds.

Three biggest uncertainties:
1. Unstated LF details (synchronous vs sequential updating, tie-breaking, strictness, exact meaning of e): results may depend on them, and I could not check against the authors' code.
2. Rivkin 2000 and Csaszar & Siggelkow 2010 were read only at abstract level, so the "whole strategy vs breadth, with copying error" part of the mechanism is not specified here.
3. The network-structure conclusion is disputed (Mason & Watts vs Lazer & Friedman; Shore et al. reconciliation) and I read only a summary of the dispute, so the conditions under which it holds are unknown.

## 10. Corrections from the second-pass review (see imitation-diffusion.review.md)
- Known-answer test 4 (hub-spoke: 99 agents converge on the best initial performer) is DERIVED, not verified: in Lazer & Friedman that sentence describes the totally connected network. For hub-spoke the paper says only slightly worse in the short run and slightly better in the long run than totally connected.
- "Asynchronous" in the paper refers to the timing of looking at the network; within-round order and ties are unstated. "Dislodging" (Csaszar & Siggelkow) is not in the abstract. The NetLogo model is credited to Joshua Becker, not the Network Dynamics Group. The GitHub reimplementation's runner scripts are not implemented. Shore et al. 2015 is readable at arXiv 1406.7586.

## 11. Corrections after reading the papers (2027-01-02; see specs/ and the second-pass review)
- Reverses section 10: "dislodging" IS in the Csaszar & Siggelkow abstract. Rivkin 2000 (error model theta, J decisions) and Csaszar & Siggelkow 2010 (exact copy of beta practices from the best of M = 5 firms when stuck, no accept test, never reverted) are now read: specs/imitation-group.md. That rule is the opposite of Lazer & Friedman copy-and-revert: two mechanisms. None of the three papers models competition. Lazer & Friedman text is not in literature/.

## 12. Lazer & Friedman text now in literature/ (2027-01-02)
- Read from the paper itself (31 quotes machine-checked in docs/engines/firm-imitation.md): two exclusive stages (copy the strictly best connected actor, else ONE random bit flip kept only if better); copying error e replaces each differing bit with probability 1-e and reverts if the mixed state is inferior; velocity is the probability of looking; networks linear, complete, random(p), small-world; NK with K other randomly chosen bits per bit, N=20, K=5, 100 actors, 1000 spaces, run to convergence. Left open by the paper and declared in the engine: synchrony, tie rule, behaviour when not looking, rewiring procedure.
- Not reproduced in our exploratory run (N=12, K=4, 30 spaces): long-run gain from e on the linear network.
