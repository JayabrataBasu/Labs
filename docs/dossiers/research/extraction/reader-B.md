# Reader B: specified vs open model choices (blind extraction)

Sources read: only the five papers in `literature/text/*.txt`, with page images from `literature/pdf/*.pdf` used to confirm pages, symbols and figures. Read in the order Lazer-Friedman, March, Gavetti-Levinthal, Csaszar-Siggelkow, Levinthal.

Conventions:
- **S-items** are specified by the text, each with a verbatim quote and page.
- **O-items** are open or ambiguous. Each has alternatives, and is labelled SILENT (I searched and found nothing; where I searched is stated) or AMBIGUOUS (quote given).
- Page numbers are journal pages. "(img)" means I confirmed the page on a page image. Otherwise the page comes from the footer markers in the text extraction.
- The text extraction drops minus signs and Greek letters. Where that matters I checked the image (for example Csaszar-Siggelkow's breadth symbol is beta, and March's beliefs are 1, 0, -1).
- What I read: Lazer-Friedman pp.667-686 and appendices A and B (discussion and references only skimmed). March pp.73-81 (the competition-for-primacy section is not needed for M1/M2). Gavetti-Levinthal pp.117-128 (changing-landscape section not needed for G1/G2). Csaszar-Siggelkow pp.661-676. Levinthal pp.934-949. The online appendix to Csaszar-Siggelkow (robustness) is not in the corpus, so anything relying on it is UNCONFIRMED.

---

# 1. Lazer & Friedman (2007), ASQ 52(4):667-694

## F1. Fully connected vs linear network over time

**Claim as I read it.** Fig. 4 (p.679, average score over 1000 NK spaces vs time, t = 0 to 100) shows the totally connected network ahead early. The linear network is ahead from about t > 18 and ends far higher. Text, p.678: "the totally connected network finds a good solution quickly and outperforms the linear network in the short run, but in the long run, the linear network performs significantly better." Fig. 5 (p.679) shows the mechanism: the number of unique solutions collapses in the full network and stays higher in the linear one. The p.683 text gives the crossover: "for t > 18, the linear network becomes superior".

**Specified:**
- S1. Population and time. "we assumed a population of 100 actors who interact in discrete time steps" (pp.677-678 img).
- S2. Landscape. "N = 20, and K = 5, except where noted below" (p.678 img). "When N = 20, there are 1,048,576 possible solutions".
- S3. Replication design. "the simulation was run on the same 1000 NK spaces, and we report the average performance across the set of simulations" (p.678). "we used the same random seed of 1000 starting points of solutions on the same NK spaces" (p.678).
- S4. Initial state. "The initial solutions of the actors are randomly generated, and those actors are randomly placed in networks with preexisting configurations" (p.678).
- S5. Round rule. "in each round of the simulation, actors' decisions proceed in two stages. In the first stage, each actor evaluates whether anyone to whom he or she is connected has a superior solution. If so, he or she copies the most successful individual to whom he or she is connected. If no one is more successful, then the agent myopically searches" (p.675).
- S6. Local search. "agents examine the impact of randomly changing one digit of their status quo solution, and if that potential change offers an improvement, they change their solution" (p.675).
- S7. Base-model visibility. "In the base model, actors look at others they communicate with every round" (p.675).
- S8. Copying is perfect in the base model. "In the above simulations, we assumed that emulation, when it occurred, was complete and perfectly accurate." (p.684)
- S9. Linear network. "a set of nodes in which each node, except for two, communicates with two other nodes" (p.676). Totally connected: "every node communicates with every other node" (p.676). Two-way ties: "communication is two way" (p.676).
- S10. Measure. "measured by the average performance of actors as a ratio of the global optimum" (p.678). Reporting is "Average performance over 1000 simulations" (Fig. 4 caption, p.679).
- S11. Landscape construction (App. A, p.692). Score(x) = (1/N) Σ v_i(b_i). "The set of (b_i1,…,b_iK) is selected randomly for each bit b_i but is constant across the space." Contributions are "predetermined draws from the uniform distribution". Score is normalised by the space's global maximum (ratio r_NK). Reported scores are transformed by "a simple exponential function ... r_NK^8" (the notation is r^8; see O-LF-6).
- S12. Run length. "For each simulation, the population was run to the point that it converged on a single solution." (p.678) Fig. 4 is plotted to t = 100.

**Open choices:**
- O-LF-1. Synchronous vs asynchronous updating in the base model. SILENT. The base model says "in each round ... decisions proceed in two stages", but never says whether all actors read the same start-of-round solutions. Asynchrony is mentioned only for the velocity experiment (p.683: "asynchronous communication process ... actual timing for each actor is stochastic"). Alternatives: (a) synchronous, all read the round-start state; (b) sequential in fixed order; (c) sequential in random order each round (Gauss-Seidel). Searched pp.675-678 and p.683.
- O-LF-2. Tie-breaking among several connected actors who share the best score. SILENT (searched p.675). Alternatives: random, lowest index, first neighbour.
- O-LF-3. "Superior" is strict or not, and the comparison value (copy only if strictly better than own). AMBIGUOUS: "has a superior solution ... If no one is more successful". Fig. 5's text implies equal scores trigger exploration: "the actors explore (because their performance is identical)". Alternatives: strict > (implied) or ≥ with a tie rule.
- O-LF-4. What counts as a "solution" when the copier takes the best neighbour's bitstring. Copy the whole string (specified in the base model). But does a copier also skip its own local search that round? The two-stage wording says search happens only "if no one is more successful". When an actor copies, does it still try one bit? SILENT on any second step in the copy round. Alternatives: copy-only round (implied); copy then search.
- O-LF-5. Local search details. Which single bit is chosen: uniform at random, with or without memory of failed bits, one trial per round (text: "randomly changing one digit") or scan all N. Strict improvement or ≥. AMBIGUOUS. The text says "examine the impact of randomly changing one digit", which reads as one random bit per round. Compare March-style or Levinthal-style full neighbourhood scans, which this paper does not use.
- O-LF-6. Is the reported and decided-on score the raw r = score/max or r^8? AMBIGUOUS. Appendix A (p.693): "We used a simple exponential function as a monotonic transformation, r_NK^8". The Fig. A.2 caption says "the monotonic transformation r^8". The text calls this "exponential", but the notation is a power. Decisions are rank-invariant under a monotone map, but ties, averaging and "mean score" are not. Alternatives: report mean of r^8 (plotted y-axes are 0-1 and the full-network plateau is ~0.5-0.6, so r^8 seems likely but is not stated), or mean of r.
- O-LF-7. How the global maximum is found. SILENT (enumeration of 2^20 is implied but not stated). Searched App. A.
- O-LF-8. Which nodes the linear network connects (a path of 100, as implied by "each node, except for two"), and whether agents are assigned to positions uniformly at random. Placement is stated as "randomly placed" (p.678). Ordering of nodes along the line is unspecified beyond that. Low risk.
- O-LF-9. Definition of "converged on a single solution", used as the stop rule. AMBIGUOUS: the full network "bounces" after convergence (p.679), so "converged" cannot mean absorbing. Alternatives: all 100 identical at some step; stop at a fixed T (Fig. 4 uses T = 100, Fig. 11A uses T = 400). How a run that has stopped is carried forward on the plot (held at its last value?) is SILENT. It matters for the averages in Figs. 4, 7 and 9.
- O-LF-10. Time origin: whether t = 0 is the initial random population (the Fig. 4 curve starts near 0.03 at t = 0) and whether "t = 10" means after 10 update rounds. SILENT.
- O-LF-11. "Number of unique solutions" (Fig. 5): counted over all 100 actors at each t. Not defined precisely. Low risk.
- O-LF-12. The NK neighbour sets: "selected randomly for each bit" means without replacement and excluding itself? Interaction-table entries 2^(K+1) per bit. SILENT on exclusion and duplicates.
- O-LF-13. Random number generator or seed scheme. "we used the same random seed of 1000 starting points" (p.678). Only the idea is given: the same 1000 spaces and starting populations across network conditions. Mechanics SILENT. Appendix B: "for the small world, the random network, and the velocity models, the use of a random seed in the network generation or model execution produces non-deterministic results" (p.694).
- O-LF-14. Whether the run-to-convergence average is over the same number of steps for the two networks. Tied to O-LF-9.

Text vs figure notes: (i) the text says Fig. 5 shows "only one or two unique strategies after the first round" for the full network. I did not verify the fine shape. (ii) The text says "by time t = 16, ... approximately 13 solutions left" in the linear network. I read the Fig. 5 axis only coarsely. UNCONFIRMED at the numeric level.

## F2. Performance vs connectedness at intermediate horizons (small-world)

**Claim as I read it.** Fig. 9 (p.683 img) plots score after 10, 15, 25 and 55 rounds against number of rewirings (0-50). t = 10: monotone increasing. t = 15: rises from about 0.59 at 0 rewirings to about 0.68 by roughly 20 and then is flat, a weak inverted U. t = 25: peaks near 5 rewirings at about 0.765, then declines to about 0.72. t = 55: monotone decreasing from 0.80 to 0.70. Text: "In the time scale in between ... the relationship between connectedness and performance is an inverse U, such that the peak of that U depends on the time scale of the problem" (p.683). Fig. 7 (p.681, long-run score falls monotonically as rewirings rise) and Fig. 6 (p.680, random networks) are the companion results.

**Specified:**
- S13. Lattice. "a regular lattice ... each actor talks to his or her immediate two neighbors on either side" (Fig. 3 and text, p.677). The Fig. 3 caption says "connected to its 4 closest neighbors". Density held "constant (p = .04)" (p.681).
- S14. Swept variable. "the density of the graph is held constant (p = .04), but the average path length declines as the number of rewired potential shortcuts increases" (p.681). Fig. 7 and Fig. 9 x-axis is "Number of Rewirings", 0-50.
- S15. Modified rewiring rule. "if a network link selected to be rewired would create an isolated component, that link is passed over, and another is selected" (p.681). Frequency of the exception: "with 10 shortcuts, there were no forced exceptions in 1000 simulations, and with 50 shortcuts, less than 5 percent of the networks generated would have created an isolated component" (p.681). Robust to "Newman and Watts' (1999) small-world model" (p.681).
- S16. Time points. "t = 10, 15, 25, and 55" (p.683). Population and landscape as in F1 (N = 100 actors, NK with N = 20, K = 5, 1000 spaces).
- S17. Random networks. "density parameter that varied from 1 percent to 50 percent, in which density is the probability that an actor has a tie to any other given actor" (p.680), 1000 networks per density.

**Open choices:**
- O-LF-15. How the lattice is built for N = 100: a ring, with each node tied to 2 neighbours on each side (so 4 ties each, 200 links). Caption wording and text wording differ ("two neighbors on either side" vs "4 closest"), but they agree. Low risk.
- O-LF-16. Rewiring mechanics. SILENT. Which end of the chosen edge moves, how the new target is chosen (uniform over all nodes, excluding self and existing neighbours?), whether rewired edges can be re-rewired, whether "number of rewirings" means distinct edges or draw attempts (the passed-over ones?). Alternatives: Watts-Strogatz endpoint rewiring (delete one endpoint); Newman-Watts addition (stated as a checked alternative, but fig. 7/9 use the deletion version); selection of edges with or without replacement. Note that Fig. 9's "0 rewirings" point is the pure lattice.
- O-LF-17. Connectivity check: how "would create an isolated component" is tested (disconnects the whole graph vs isolates a single node). AMBIGUOUS ("isolated component").
- O-LF-18. Whether the networks are regenerated per NK space (1000 per point) or one network reused. SILENT (Appendix B says network generation uses "a random seed", p.694).
- O-LF-19. What "the average long-run performance" of Fig. 7 is measured at: convergence time vs a fixed late t. AMBIGUOUS (see O-LF-9). Compare Fig. 9's t = 55, described as "close to convergence".
- O-LF-20. Fig. 6 (random networks): how disconnected networks are scored (average over actors in all components after convergence of each component?). SILENT. It matters because Fig. 6 compares "all" against "single component" networks.
- O-LF-21. Error and velocity generalisations (Figs. 10-11) are outside the claim, but note the unspecified parts: the asynchronous look-around process ("every actor looks around with the same average frequency, but the actual timing for each actor is stochastic", p.683) and the bitwise error rule (p.684) do not say what a non-looking actor does that round (search? idle?). SILENT.
- O-LF-22. The horizon statement "t" and the definition of "intermediate" are relative to the convergence horizon of these 100-actor runs. The paper chooses 15 and 25 post hoc (p.683). Whether the inverted-U is robust to other t is not shown. Not an implementation choice but a replication risk.

Text vs figure: The text says the peak of the t = 25 curve is left of the t = 15 peak. In the image, the t = 15 curve is nearly flat from about 20 to 50 rewirings, so its "peak" location is weak. The inverted U at t = 15 is a 0.09 rise then a plateau, not a clear downturn. The text's "inverse U" is clear for t = 25 (peak about 0.765 near 5 rewirings). The paper's verbal framing is slightly stronger than the t = 15 curve.

---

# 2. March (1991), Organization Science 2(1):71-87

## M1. Effect of the code learning rate p2 on equilibrium knowledge, and its dependence on the socialization rate p1

**Claim as I read it.** Fig. 1 (p.76 img): average equilibrium knowledge vs socialization rate p1 (0.1-0.9), for p2 = 0.1, 0.5, 0.9, m = 30, n = 50, "80 Iterations". Text p.75: "Slower socialization (lower p1) leads to greater knowledge at equilibrium than does faster socialization, particularly when the code learns rapidly (high p2). When socialization is slow, more rapid learning by the code leads to greater knowledge at equilibrium; but when socialization is rapid, greater equilibrium knowledge is achieved through slower learning by the code." Figure reading: at p1 = 0.1, higher p2 is higher (p2 = 0.9 near 1.0, p2 = 0.1 near 0.855). At p1 = 0.9, p2 = 0.1 (about 0.80) is above p2 = 0.9 (about 0.75). The curves cross and the p2 = 0.1 curve is non-monotone and jagged.

**Specified:**
- S1. Reality. "Reality is described as having m dimensions, each of which has a value of 1 or -1. The (independent) probability that any one dimension will have a value of 1 is 0.5." (p.74 img)
- S2. Beliefs. "each belief has a value of 1, 0, or -1" for each of n individuals and the code (p.74 img).
- S3. Socialization rule. "if the code is 0 on a particular dimension, individual belief is not affected. In each period in which the code differs on any particular dimension from the belief of an individual, individual belief changes to that of the code with probability, p1 ... Changes on the several dimensions are assumed to be independent of each other." (p.74)
- S4. Code learning, general rule. "the organizational code adapts to the beliefs of those individuals whose beliefs correspond with reality on more dimensions than does the code. The probability that the beliefs of the code will be adjusted to conform to the dominant belief within the superior group on any particular dimension depends on the level of agreement among individuals in the superior group and on p2. ... Changes on the several dimensions are assumed to be independent of each other." (p.74)
- S5. Code learning, footnote 1 (p.74 img): "if the code is the same as the majority view among those individuals whose overall knowledge score is superior to that of the code, the code remains unchanged. If the code differs from the majority view on a particular dimension at the start of a time period, the probability that it will be unchanged at the end of period is (1 - p2)^k, where k (k > 0) is the number of individuals (within the superior group) who differ from the code on this dimension minus the number who do not."
- S6. Initial conditions. Reality m-tuple random ±1. "an organizational code m-tuple (m dimensions, each of which is initially 0); and n individual m-tuples (m dimensions, with values equal 1, 0, or -1, with equal probabilities)" (pp.74-75).
- S7. Sizes and replication. "the number of dimensions of reality (m) is set at 30, the number of individuals (n) is set at 50, and the number of repeated simulations is 80" (p.75). "repeated simulations using the same initial conditions and parameters are used to estimate the distribution of outcomes" (p.75).
- S8. Knowledge measures. "the proportion of reality that is correctly represented in the organizational code ... This is the knowledge level of the code" and the same for the average of individuals (p.75).
- S9. Equilibrium. "An equilibrium is reached at which all individuals and the code share the same (not necessarily accurate) belief with respect to each dimension. The equilibrium is stable." (p.75)
- S10. p1 homogeneous in Fig. 1: "Figure 1 shows the results when we assume that p1 is the same for all individuals." (p.75)

**Open choices:**
- O-MA-1. Whether "Average equilibrium knowledge" (Fig. 1 y-axis) is the code's or the individuals' knowledge. AMBIGUOUS. At equilibrium they share beliefs on each dimension (S9), so they coincide, but a 0 belief is "not correct" and not "incorrect" (O-MA-2).
- O-MA-2. Whether a belief of 0 counts as correct/incorrect in the knowledge score, both for "proportion of reality correctly represented" and for "individuals whose beliefs correspond with reality on more dimensions than does the code". AMBIGUOUS: S8 and S4 only say "correctly represented" or "correspond with reality". Alternatives: score = number of dimensions with belief = reality (0 counts as 0); score = sum(belief × reality) (wrong counts -1).
- O-MA-3. Tie and empty cases in the code-update rule. SILENT. The superior group is empty: assume no change. Majority ties (including "k = 0"): k > 0 is required by the footnote, so presumably no change. Majority belief equal to 0 when some superior individuals hold 0: AMBIGUOUS ("dominant belief ... on any particular dimension"); the code could take the plurality of {+1, 0, -1}, of the non-zero ones, or of the one that differs from the code.
- O-MA-4. What "the number who do not [differ from the code]" counts, and whether the majority is among those holding non-zero beliefs. AMBIGUOUS (the footnote says k = those who "differ from the code" minus those who "do not", within the superior group; but the text just before says the code compares to "the majority view"). Alternatives: (a) k = count(majority belief) - count(all others); (b) k = count(differ from code) - count(agree with code). These differ when the majority view equals a belief other than the code's and a third group exists.
- O-MA-5. Order of events in a period, and synchronous vs sequential updating. SILENT. Individuals socialise to the code at probability p1 "at the same time" as the code adapts (pp.74-75). Alternatives: both read period-start state (synchronous); code first, then individuals; individuals first. A plausible alternative affects the equilibrium level. Searched pp.74-76.
- O-MA-6. Definition and detection of "equilibrium"; how long a run lasts. AMBIGUOUS: the caption says "80 Iterations" but the text says "the number of repeated simulations is 80". The captions probably mean 80 replicate runs. The time horizon per run is SILENT for Figs. 1-2. Figs. 3-4 use "Period-20" values and Fig. 5 runs to period ~95. Alternatives: run until all 51 belief vectors are identical, or a fixed horizon.
- O-MA-7. The knowledge value plotted: mean over the 80 runs of the final (equilibrium) level. SILENT on whether the equilibrium is averaged at a fixed time or at the run-specific absorption time. Alternatives as in O-MA-6.
- O-MA-8. How p1 and p2 sweeps are gridded. Fig. 1 has 9 x-points (0.1 to 0.9). p2 ∈ {0.1, 0.5, 0.9}. Stated only from the figure, not the text (UNCONFIRMED whether there are other p2 values).
- O-MA-9. Whether the code's p2 applies per dimension independently (stated: "Changes on the several dimensions are assumed to be independent") but the formula's k is per dimension. Fine.
- O-MA-10. The number of "superior" individuals depends on the code at the start of the period. The text says the comparison is "at the start of a time period" for the majority (footnote); whether the "superior group" is defined from the same snapshot is AMBIGUOUS.
- O-MA-11. Random seeds and stream design. SILENT.
- O-MA-12. Jaggedness: Fig. 1 curves are non-monotone and crossing; the text's verbal statements are about the trend. With 80 runs the sampling noise is large (the paper says, p.75, "The quantitative levels of the results and the magnitude of the stochastic fluctuations reported depend on these specifications"). No error bars. So "confirming" the claim needs a stated tolerance. This is a replication-design point, not a model choice.

## M2. Heterogeneous vs homogeneous learning speed

**Claim as I read it.** Fig. 2 (p.77 img): average equilibrium knowledge vs average p1 (0.2-0.8), with p2 = 0.5. The heterogeneous population (mix of p1 = 0.1 and 0.9) is above the homogeneous one at every average. Text, p.77: "for any average rate of learning from the code, it is better from the point of view of equilibrium knowledge to have that average reflect a mix of fast and slow learners rather than a homogeneous population." Fig. 3 (p.78) shows period-20 knowledge by fraction of fast learners.

**Specified:**
- S11. Heterogeneous design. "Suppose the population of individuals in an organization is divided into two groups, one consisting of individuals who learn rapidly from the code (p1 = 0.9) and the other consisting of individuals who learn slowly (p1 = 0.1)." (p.76 img)
- S12. Parameters of the figure. Fig. 2 caption: "M = 30; N = 50; p2 = 0.5; 80 Iterations." (p.77 img). The caption uses M and N for m and n.
- S13. Comparison basis. "For equivalent average values of the socialization learning parameter (p1), the heterogeneous population consistently produces higher equilibrium knowledge." (p.77)

**Open choices:**
- O-MA-13. Mapping from the "average socialization rate" axis to group sizes: average p1 = 0.1 + 0.8 f, so 0.2-0.8 means f = 0.125 to 0.875, i.e. 6.25 to 43.75 of 50. Rounding rule SILENT. Alternatives: round to nearest integer; fix f on a grid of integer counts and plot its resulting averages; randomise group membership each run.
- O-MA-14. Whether the homogeneous comparison uses the same average p1 for everyone (presumably yes, Fig. 1 at p2 = 0.5). AMBIGUOUS: only the caption.
- O-MA-15. All open items O-MA-1 to O-MA-7 apply (measure and equilibrium definition).
- O-MA-16. Group membership is fixed for the whole run (implied), not stated. SILENT.
- O-MA-17. Fig. 3 (period-20 knowledge) is a separate claim; it depends on fixing the period index (does "period 20" mean 20 updates after initialisation?). SILENT.

---

# 3. Gavetti & Levinthal (2000), ASQ 45(1):113-137

## G1. Joint cognitive + experiential search vs experiential-only over time

**Claim as I read it.** Fig. 6 (p.125 img): mean fitness vs period 0-50 for N = 10, K = 3, N1 = 3. Both start at 0.5. The joint group jumps in the first periods (to about 0.545 by period 1-2) and stays above the experiential group until the curves converge at about 0.70 by period ~40-50. Text, p.125: "Most of the performance enhancement ... comes from the subsequent slow but steady improvement associated with the experiential search effort". "Although pure experiential learning approaches the performance of the joint cognitive and experiential search process, there is a considerable period of time during which performance under the two processes substantially differs." (p.126)

**Specified:**
- S1. Landscape. "A policy is characterized as consisting of N attributes where each attribute can take on two possible values." (p.119). "The K variables with which a given element x_i interacts is specified as being the K adjacent elements (x_{i+1}, ..., x_{i+K})". Footnote: "The vector is treated as circular" (p.120). "A random number drawn from the uniform distribution from zero to one is assigned to each of the possible f(x_i | x_{i+1}, ..., x_{i+K}) combination" (p.120). "The overall fitness value ... is simply the sum of these individual contributions divided by N" (p.120).
- S2. Cognitive representation. "actors are assumed to have a representation that consists of N1 dimensions, where N1 < N" (p.121). "each point in the cognitive representation is assigned a fitness value equal to the average fitness value of the set of points in the actual fitness landscape that are consistent with this point. For a point in the N1 dimensional space, there are 2^(N-N1) points" (p.121).
- S3. Cognitive choice. "Organizations are assumed to choose a policy that their cognitive representation suggests maximizes their payoff." (p.122). The unspecified attributes use defaults: "This indeterminacy may be resolved by the use of existing practices as defaults for the N-N1 elements not specified by the cognitive representation." (p.123)
- S4. Experiential search. "Search is local in that only one element of the N dimensional array is varied at a time. The particular policy variable that is experimented with is chosen at random. If the new array of policy choices increases performances, it becomes the basis for subsequent efforts at local search. Alternatively, if the organization's performance declines, then the organization returns to its prior starting point ... The organization is assumed to remember which of the local experiments were unsuccessful. ... after N trials, stops engaging in experiential search and persists in what is a local peak." (p.123)
- S5. Population design. "the results are based on the average behavior of organizations over 100 independent runs of the simulation model. For each of these runs, a distinct landscape is specified." (p.124 img). "When two search modes are being contrasted, the total number of organizations in the population is set at 90, with 45 organizations in each subgroup. The 45 organizations within one subgroup are assigned a location at random within the actual fitness landscape, if these organizations act, in part, on the basis of a cognitive representation of the landscape, they are seeded with a randomly assigned set of N1 dimensions ... the other set of 45 organizations ... are clones of the initial set of 45 in their initial position in the actual landscape. In addition, ... share the same initial cognitive representation (i.e., the set of N1 dimensions are the same)." (p.124 img)
- S6. Joint sequence. "Organizations immediately identify the peak with respect to their cognitive representation. ... Having identified the optimal choice of N1 attributes ... organizations then explore the remaining N-N1 policy variables experientially." (p.124 img). Footnote 6: "The performance reached in period 1 is the result of cognitive search." (p.124 img)
- S7. Parameters. Fig. 6 caption: "N = 10, K = 3, N1 = 3" (p.125 img). Plotted horizon: periods 0-50.
- S8. Reported spread. "For cognitive and experiential search, the average ratio of standard deviation to mean equals 0.099; for experiential search it equals 0.129." (p.125)

**Open choices:**
- O-GL-1. Does the joint group's experiential search (after the cognitive choice) vary any of the N attributes (unconstrained), or only the N-N1 non-cognitive ones? AMBIGUOUS. p.124 says "then explore the remaining N-N1 policy variables experientially". Fig. 7 (p.126) compares "constrained" vs "unconstrained" joint searchers, and Fig. 6 does not say which joint variant it is. Alternatives: constrained (only N-N1 attributes; consistent with the quote); unconstrained (all N). It changes Fig. 6's joint curve (Fig. 7 shows a gap of about 0.015).
- O-GL-2. Experiential search mechanics. SILENT or AMBIGUOUS: one trial per period (implied by "after N trials" counting) vs all N trials per period; memory of failed moves is stated, but whether memory resets after an accepted move or after the landscape changes is SILENT. Alternatives: a tried-and-failed list cleared on every accepted move (the natural reading of "remember ... unsuccessful" local experiments) or never cleared; sampling without replacement among untried bits. "after N trials" is consistent only if memory is kept per local-peak search. Searched p.123.
- O-GL-3. Acceptance rule equality. SILENT: "increases performances" (strict) vs ≥. Continuous draws make ties almost never occur, except that the flip of a bit whose contribution and dependents are unchanged cannot occur with K = 3, N = 10.
- O-GL-4. Timing: does cognitive choice use period 1 only (yes, footnote 6), and do the experiential trials start in period 1 or in period 2? AMBIGUOUS. "The performance reached in period 1 is the result of cognitive search." Fig. 6 shows the experiential curve also at 0.5 at period 0 and rising from period 1 or 2. Alternatives: the joint group's first experiential trial is in period 2; or both in period 1 (then "performance reached in period 1" includes one trial).
- O-GL-5. Choice of the defaults for the N-N1 attributes: "existing practices" = the organization's current (initial random) values, stated. But whether the cognitive maximiser picks among equal-valued cognitive points at random SILENT (ties have probability zero).
- O-GL-6. Cognitive landscape values are exact averages over 2^(N-N1) points (S2). Computation is exact, not sampled: AMBIGUOUS in wording ("average fitness value of the set of points ... consistent"), though the text calls the representation "an unbiased estimate of the payoff" (p.121). Alternatives: exact mean (implied); sample estimate.
- O-GL-7. The N1 dimensions are "randomly assigned" (S5); sampled without replacement, uniformly, per organization-pair, but are cognitive dimensions the same for all orgs or different per pair? Stated: different per matched pair, identical across the two subgroups for that pair. Whether all 45 pairs get different dimension sets: AMBIGUOUS ("each ... seeded with a randomly assigned set").
- O-GL-8. Whether the "experiential" subgroup's initial position equals the joint subgroup's initial position before the cognitive choice (clones of "initial position", S5). Yes, stated. But then whether fitness at period 0 (both 0.5) is the initial random draw. Fig. 6 shows 0.5 at t = 0. Consistent; no choice needed.
- O-GL-9. Aggregation: mean across 90 organizations in each run, then across 100 runs. SILENT on whether the mean within a run weights survivors only (relevant to G2), and whether the 0.099/0.129 ratio is across runs or within runs.
- O-GL-10. Landscape sampling: one landscape per run shared by both subgroups (stated: "a population of organizations with distinct search strategies operating on the same fitness landscape", p.124). Random number scheme SILENT.
- O-GL-11. Experiential search after reaching a local peak: the organization "stops" (S4); whether it re-starts if its environment changes is outside this claim.
- O-GL-12. Fig. 6's "Experiential" curve starts at exactly 0.5 = mean of a random point. The tabulated value depends on the N = 10 table draw; no specification issue.

## G2. Survival comparison of cognitive vs non-cognitive groups

**Claim as I read it.** Fig. 8 (p.128 img): proportion of cognitive organizations in the population, starting at 0.5 and rising over periods 0-50, for three parameter sets. Curves: (N = 10, K = 3, N1 = 3) ends near 0.74; (K = 6, N1 = 3) dips slightly below 0.5 early, crosses the K = 3 curve near period 22 and ends near 0.84; (K = 6, N1 = 6) rises fastest to about 0.99. Text, p.127: "organizations engaged in cognitive search tend to dominate the population of organizations" and "the superiority of joint cognitive and experiential search ... is enhanced for landscapes with a higher K value."

**Specified:**
- S9. Selection rule. "the probability of mortality is 1 - F/F_Max, where F is the focal organism's fitness level, and F_Max is the fitness value of the maximally fit organism in the population" (pp.126-127 img). "This F_Max value need not be the highest possible fitness value in the landscape but, rather, corresponds to the maximal fitness value obtained by an organization within the population." (p.127)
- S10. Replacement. "Organizations that exit are replaced by replicating a randomly chosen organization from the population of surviving organizations in that period." (p.127 img)
- S11. Starting mix. "the initial population is seeded with equal numbers of the two types" (p.127) i.e. 45/45 as in S5.
- S12. Selection enters only as relative fitness: footnote 5, "the analysis of selection pressure does consider diffuse competitive interaction in the form of the effect of relative fitness values on survival rates" (p.124 img).
- S13. Reported parameters: caption "N = 10, K = 3, N1 = 3" and the legend (three sets: N = 10, K = 3, N1 = 3; N = 10, K = 6, N1 = 3; N = 10, K = 6, N1 = 6) (p.128 img).

**Open choices:**
- O-GL-13. Order of events in a period (search, then selection, then replacement, or selection first). SILENT. Alternatives: mortality draw from fitness after this period's search; from the prior period's fitness; replacement before the next search. Searched pp.126-127.
- O-GL-14. What "replicating" copies: the type (joint or experiential), the position, the cognitive dimension set N1, and the experiential memory of failed trials. AMBIGUOUS ("replicating a randomly chosen organization"). Alternatives: copy type only and start at a random location; copy type and position; copy everything including search memory; copy the cognitive template but give the replica a cognitive choice again at its first period.
- O-GL-15. "randomly chosen" among survivors: uniform (implied, unlike Levinthal 1997's fitness-proportional replication) vs fitness-weighted. AMBIGUOUS; uniform is the natural reading of "randomly chosen".
- O-GL-16. Whether mortality is evaluated on all organizations every period including period 1, and whether F_Max is computed over both subgroups together (implied by "in the population"). The latter is AMBIGUOUS-to-likely. The former is SILENT.
- O-GL-17. Population size stays 90 (implied by one-for-one replacement); stated only as "exit and enter". SILENT on cases where all die. Probability of all dying is zero at F_Max (the best always survives with probability 1).
- O-GL-18. The y-axis metric "proportion of cognitive organizations" per period averaged over 100 runs. SILENT on whether it is averaged as a ratio of means or mean of ratios (90 constant, so they agree).
- O-GL-19. Experiential-only subgroup in the selection runs: is there any cognitive step for replicates (cloned from a joint organization) when they join? Related to O-GL-14.
- O-GL-20. Text vs figure disagreement. The Fig. 8 caption gives only "(N = 10, K = 3, N1 = 3)" but the legend shows three parameter sets. The text's K claim ("generated with a landscape with a K value of 3, is enhanced for landscapes with a higher K value") is matched by the K = 6, N1 = 6 curve but only late by the K = 6, N1 = 3 curve, which lies below the K = 3 curve until about period 22 (image). The text does not say which N1 accompanies the higher-K result.
- O-GL-21. Fig. 8 (proportion) vs the text's phrase "survival rates": the plotted quantity is the composition of the population, not survival probability or survival time. A later study defining "survival" differently (for example, cohort survival of initial organizations) would not reproduce this figure. AMBIGUOUS (title says "Survival rates").
- O-GL-22. Whether the cognitive-only control (footnote 6) is run: "embedded in the results for the subpopulation engaged in joint cognitive and experiential search". No separate curve.

---

# 4. Csaszar & Siggelkow (2010), Organization Science 21(3):661-676

## C1. Benefit of broad imitation under high interdependence with a long horizon

**Claim as I read it.** Fig. 2 (p.668 img; S = 12, K = 10, breadth beta = 0..12): the long-run curves (T = 100, T = 1000) are non-monotone. Performance rises steeply from beta = 0 (about 0.80) to a maximum at small or intermediate beta (T = 1000 about 0.94 at beta = 2; T = 100 about 0.925 at beta = 2-3), then declines to about 0.89 at beta = 12. Text: "what is worst for short time horizons (an intermediate breadth of imitation) is what is best for long time horizons" (p.668), and "increasing imitation breadth beyond an intermediate level may not be beneficial in the long run, and actually be harmful to performance" (p.669). So the headline is that small-to-intermediate breadth is best, and broad imitation (beta near 12) is not the best. Hypothesis 1(b) (p.673): "in the presence of high complexity and with a long time horizon, increases in imitation breadth at very high levels are harmful." Fig. 4 (p.669) shows exploration, the mechanism.

**Specified:**
- S1. Firm. "Each modeled firm is assumed to make N binary decisions ... d = d1 d2 ... dN with each di either 0 or 1." (p.665 img). "the payoff or contribution of a practice is modeled as a function of the practice itself and the resolution of K other, randomly chosen practices." (p.665)
- S2. Payoff. "The firm's overall performance P is then given by the average across the contributions ... all entries of c_i(.) for each contribution function are drawn independently from a uniform distribution over the unit interval. To compare the performances of firms that live on different landscapes, performance is linearly scaled to the range 0-1, where 1 is the global peak of that landscape, and 0 is the global minimum of that landscape." (p.665 img)
- S3. Parameters. "we keep the number of decisions (N) fixed at 12, the number of firms (M) fixed at 5, and landscape complexity (K) and context similarity (S) take a low and a high value (2 and 10 for K, and 4 and 12 for S). The parameter of central interest, the extent of imitation (beta), is varied over its entire range" (p.667 img).
- S4. Replication. "the results for each set of parameters were computed by averaging 1,000 simulation runs. All reported results are significant at the 5% level." (p.667 img)
- S5. Local search. "we model local search as testing all local alternatives, i.e., alternative practice configurations that differ in only one practice, and choosing the one with the highest performance. ... If the firm does not find any alternative with higher performance, it retains the status quo practices." (p.666 img)
- S6. Imitation. "the best performing firm among the M simulated firms is chosen as the template firm" (p.666). Discriminant: "it will randomly select beta practices from the S shared dimensions and copy them." Nondiscriminant: "randomly chooses beta practices from the N practices of the template firm and copies them." "either way of imitating takes one time period to happen." (p.666 img)
- S7. Schedule. "firms perform a local search in each time period until they cannot improve their performance, i.e., get stuck. Once stuck, a firm will perform an imitative search in the following period; that is, the firm will copy beta practices from the highest performing firm. After this imitation, the firm continues to perform local search until stuck again, at which point it would imitate again" (p.666 img).
- S8. Initial state. "At the beginning of each simulation run, new landscapes are created and firms are placed on random locations, i.e., are endowed with random practice configurations." (p.666 img)
- S9. Measurement times. "we measure the performance of firms at four different time periods, after 4, 10, 100, and 1,000 periods" (p.666 img). Near-steady state: "practically all firms achieve a steady state by period 100 (they are either stuck or they engage in a repetitive cycling behavior)" (p.666).
- S10. Imitated practices are applied unconditionally: "imitation can lead to the implementation of practices that turn out to be detrimental to performance. (Recall that with local search, firms assess alternatives before implementing them)" (p.666).
- S11. Context similarity: "S contribution functions are randomly picked and shared by all firms" (p.665 img), so with S = N = 12 all landscapes are identical.

**Open choices:**
- O-CS-1. Meaning of "performance" at T: mean over the M = 5 firms (all firms, or the recipients only?), the best firm, or a single focal firm. AMBIGUOUS: "we measure the performance of firms" (p.666). The template (best) firm does it imitate itself, or is it excluded from imitation? SILENT. Alternatives: mean of all 5; mean excluding the best firm; best-firm-only.
- O-CS-2. Detecting "stuck", and the period counting. AMBIGUOUS: "perform an imitative search in the following period". Alternatives: a firm that finds no improving neighbour in period t spends period t on the failed check and imitates in t + 1 (as the text says, costing a period), or imitates in t directly. The text's T = 4 claim ("By T = 4, firms have engaged in (at most) one imitative attempt") fixes the cost at about one period for the stuck check, but the time origin (is period 0 the initial state?) is SILENT.
- O-CS-3. Choice of the best performer: by own-landscape performance or by one common landscape, when S < N. AMBIGUOUS (each firm has "its own landscape", p.665; "best performing firm among the M" p.666). Alternatives: raw own payoff; 0-1 scaled own payoff (each landscape is scaled by its own min and max, so the scaled values are comparable). Ties: SILENT.
- O-CS-4. Whether "highest performing firm" is evaluated at the time of imitation using current state (implied), and whether all firms' moves in a period are synchronous (simultaneous reading of the best's configuration) or sequential. SILENT.
- O-CS-5. Which beta practices are copied under discriminant imitation: uniformly random subset (stated "randomly select"), without replacement (implied, beta distinct practices). Whether practices where the recipient already equals the template count toward beta (so copying can be a no-op): AMBIGUOUS. In the main runs, the phrase is "copy beta practices from the highest performing firm" (p.666). Only in the firm-similarity study (p.670) is it explicit: "a firm imitates beta of the practices that are different between itself and the highest performing firm". Alternatives: beta drawn from all N (as in the main runs) vs from the differing practices only.
- O-CS-6. Landscape construction with shared contribution functions. AMBIGUOUS/SILENT. "S contribution functions are randomly picked and shared by all firms." Does sharing a function include sharing its K dependency set? Are the unshared functions drawn independently per firm (stated: each firm lives on "its own landscape")? Are the K "randomly chosen" interacting practices fixed per practice and per firm, and different across firms? Alternatives: dependency sets common to all firms; dependency sets firm-specific for unshared functions only.
- O-CS-7. The K dependency sets: random without replacement from the other N - 1 practices (implied); adjacent vs random. Stated: "randomly chosen practices" (p.665).
- O-CS-8. Scaling "0-1 ... global peak ... global minimum": computed by enumerating all 4096 states per landscape (implied), per firm. Low risk.
- O-CS-9. Random seed and landscape reuse across beta values. SILENT on whether the same 1,000 landscapes and starting points are reused across beta (paired design) or redrawn.
- O-CS-10. The significance test behind "All reported results are significant at the 5% level". SILENT (test, what pairs, multiple comparisons).
- O-CS-11. What "T = 1,000" adds over T = 100. The text says T = 100 and T = 1,000 are "essentially identical". In Fig. 2 (img) they are not identical at small beta (beta = 2: about 0.885 vs 0.94; beta = 3: 0.925 vs 0.935). Text vs figure disagreement. Whether the model includes any mechanism that lets the population keep improving after T = 100 (repetitive cycling, "stuck" then imitate) is not documented. UNCONFIRMED whether the plotted T = 100 point for beta = 2 is correct or the markers overlap.
- O-CS-12. The paper mentions theta ("the probability that any individual practice is faithfully copied", pp.662-663, 668) and E (the number of practices imitated) from Rivkin. The simulation section defines only beta. The relation beta vs theta is "equivalently" in the text (p.668), but the model does not use theta. AMBIGUOUS. Alternative implementations: beta exact count (stated) vs each practice copied independently with probability theta (binomial breadth).
- O-CS-13. Whether a firm can imitate while it is itself the best performer. SILENT (see O-CS-1).
- O-CS-14. Loops/cycling: what happens when the imitation returns the firm to a state from which local search immediately returns it (implied cycling, "repetitive cycling behavior"). SILENT on cycle detection. Not needed unless stopping early.
- O-CS-15. Robustness results (varying K, M, N, S, local-search assumption, turbulence) are in the online appendix, which is not in the corpus. UNCONFIRMED.
- O-CS-16. How "the long-run nonmonotonicity" is summarised (which beta maximises performance). Fig. 2 shows the maximum at beta = 2 for T = 1000 and beta = 2-3 for T = 100. No text statement of the exact peak (text says only "intermediate-sized"; the nondiscriminant section says "around 3" for a different panel, p.672).

Text vs figure: the text calls the mid-range "intermediate" and the Fig. 4 curve "maximised in the long run by intermediate-sized imitations" (p.669), but the Fig. 2 long-run maximum is at beta = 2 of 12, which is small rather than intermediate. The claim as a lab test: "broad (beta near 12) is below the maximum and near the local-search-only level (about 0.89 vs 0.80 at beta = 0)". Broad is still better than none at T = 100 (0.89 vs 0.80), so "benefit of broad imitation" is true against beta = 0 but not against small beta.

## C2. Performance vs imitation breadth at a short horizon with high interdependence

**Claim as I read it.** Fig. 2 (p.668 img), T = 4 and T = 10, S = 12, K = 10. T = 4: performance falls from about 0.80 at beta = 0 to a minimum of about 0.72 at beta = 5-6, then rises to about 0.87 at beta = 12. T = 10: falls from 0.80 to about 0.77 at beta = 2-4, then rises steadily to about 0.89 at beta = 11-12. Text: "a marked non-monotonicity: a moderate level of imitation is worse than both no imitation at all and a high breadth of imitation" (p.668). Fig. 3 (p.668) shows the percentage of first imitations that end up decreasing performance, peaking at about 22% at beta = 6, zero at beta = 0, 1, 11, 12.

**Specified:** S1-S11 above (same model), plus:
- S12. Fig. 3 measure. "Performance is measured from just before the first imitation to just before the second imitation." and "The measure includes not only the performance change due to the imitation, but also due to the subsequent local searches (until the next imitation)." (pp.668, Fig. 3 note)
- S13. Short-run interpretation. "By T = 4, firms have engaged in (at most) one imitative attempt; by T = 10, many firms have had time to engage in two or three imitation attempts." (p.666 img). Endnote 1 (p.675): "with high complexity almost all firms have completed at least one imitation attempt by T = 4."
- S14. Robustness (mentioned, not shown): turbulence modelled to show "our short-horizon results are indeed representative of turbulent environments" (p.673), results in the online appendix.

**Open choices:** O-CS-1 to O-CS-16 apply. Additionally:
- O-CS-17. In Fig. 3, the set of "first imitations" and "second imitation" (the firm-specific timing); the note states only "from just before the first imitation to just before the second imitation". How firms that never imitate twice within the horizon are handled: SILENT (T horizon for Fig. 3 not given; might be T = 1000).
- O-CS-18. Whether the T = 4 number depends on the exact count of local-search steps before "stuck" (with K = 10, N = 12, a hill-climb from a random start takes some periods). The text's "almost half of all firms have only engaged in local search" (p.667, for K = 2 at T = 4) implies about 1-3 local steps. SILENT on the number of local steps per period (one move per period is implied by "perform a local search in each time period").
- O-CS-19. The local move is one accepted best-neighbour move per period (S5: "choosing the one with the highest performance", steepest ascent), in contrast with Levinthal 1997's first-superior rule. So "steepest" is specified; ties SILENT.
- O-CS-20. At T = 4 with beta = 12, the whole best firm's configuration is copied. If a firm is itself the best (no one to copy), SILENT.

---

# 5. Levinthal (1997), Management Science 43(7):934-950

## L1. Number of distinct organizational forms under local adaptation as a function of K

**Claim as I read it.** Fig. 1 (p.940 img): number of distinct forms (of 100 organisations) vs time (0-48) for K = 0, 1, 5 under local adaptation alone (no long-jumps, no selection). Initial diversity "an average of 95.44, 95.57, and 95.61 distinct organizational forms, respectively, for the K = 0, K = 1, and K = 5 settings" (p.940 img). It collapses quickly; K = 0 goes to a single form (the one peak); K = 1 and K = 5 plateau at higher values, K = 5 highest (about 30+ from the image; the exact level UNCONFIRMED, I read it from a small line plot). Text: "as K increases and the landscape becomes less correlated, the number of local optima increases. As a result, the curve for K = 5 in Figure 1 asymptotes at a higher number of distinct organizational forms then the curve for K = 1 and, in turn, the curve for K = 0." (p.940 img)

**Specified:**
- S1. Landscape. "An entity ... is characterized as consisting of N attributes where each attribute can take on two possible values." "the contribution of a given attribute of the organization to the organization's overall fitness is assumed to be influenced by K other attributes" (p.936). Worked example: "The value of 1 in the first element of the string depends on the value of the second through fourth elements" and "the string is treated as circular for the purposes of determining fitness values" (footnote 4, p.937). "A random number, generated from an uniform distribution ranging from 0 to 1, is assigned" to each contribution; overall fitness "is simply the average for the N attributes" (p.937).
- S2. Size. "Within the simulation, the value of N is set at 10." (p.939 img). Population: "that number is set at 100" (p.939).
- S3. Initial population. "choosing each of the N attributes (either a one or zero) at random, where there is an equal probability associated with the two possible values." (p.939 img)
- S4. Local adaptation. "A neighborhood is defined as those forms that vary from the current organization by only one attribute." Organizations "are assumed to be able to identify alternative forms in their immediate neighborhood whose fitness value is superior to their current level of fitness ... The organization is not assumed to choose the steepest gradient ... but merely the first superior form that it discovers." (pp.937-938)
- S5. The local-adaptation-only run. "consider the 'order' represented by the reduction in organizational forms that results from a process of local adaptation alone (i.e., no long-jumps and no selection pressures)" (p.940 img). "An hundred different landscapes and population histories were generated for each parameter setting. For each landscape, a population of 100 organizations was specified at random. The results reported are an average over these hundred runs" (p.940 img).
- S6. Landscape fixed. "The fitness landscape, once specified, is fixed." (p.939 img)
- S7. K values in Fig. 1: K = 0, 1, 5 (legend, p.940 img); x-axis 0-48.
- S8. Measure. "Organizational Forms" = distinct bitstrings in the population at time t (y-axis label and text "number of distinct organizational forms", p.940).

**Open choices:**
- O-LV-1. How many local moves per period. AMBIGUOUS: "Organizations search in their immediate neighborhood for superior alternatives. This search process continues until organizations reach a local optimum." (p.940) and "the first superior form that it discovers" (p.938). Alternatives: (a) one accepted move per period after scanning neighbours in random order until the first superior is found; (b) one single random neighbour trial per period (which may fail); (c) climb to the peak within one period. They give different time scales for Fig. 1 (the curve flattens by about period 15).
- O-LV-2. Order in which neighbours are scanned. SILENT ("the first superior form that it discovers"). Alternatives: random permutation each period; fixed order 1..N; random with replacement. This changes which local peak is reached, hence the count of distinct forms.
- O-LV-3. Strict or weak improvement: "superior". Ties have probability zero with continuous draws.
- O-LV-4. Landscape generation for K > 0 uses adjacent (circular) interacting neighbours (S1). Fine, specified (the footnote says the random-neighbour alternative "results in similar behavior"). Do not mix.
- O-LV-5. Time origin. Fig. 1 starts at t = 0 with about 95 forms; "the initial specification" is t = 0. Whether the first search occurs at t = 1. SILENT (consistent with Fig. 1 at t = 0).
- O-LV-6. Run/aggregation design: 100 landscapes, each with its own random 100-organism population (S5), i.e. independent landscapes per run (stated). Random stream separation SILENT.
- O-LV-7. Synchronous vs sequential search within a period. In this pure-local case organisms do not interact, so the choice is immaterial. It matters later (L3).
- O-LV-8. The exact asymptotes for K = 1 and K = 5. The paper does not tabulate them. UNCONFIRMED. The printed values are only the initial counts; asymptote levels are read off a small figure. A lab replication should compare with the expected number of distinct local peaks reached, and check the initial 95.4-95.6 as a sanity check (a birthday-style check: 1024 (1 - (1 - 1/1024)^100) ≈ 95.4).
- O-LV-9. Fig. 3 (radiation of forms) and Fig. 4 (selection only) are separate claims, not in scope. Their K = 1 and K = 5 series and the "roughly half of the organizations are able to identify an attractive long-jump" remark (p.942) are not needed for L1.

Text vs figure: the text says local adaptation leads to "a hundred different landscapes", and the figure legend uses K = 0, 1, 5 only. The abstract-level claim of a monotone increase with K is therefore supported by three values only. The paper's Fig. 8 (p.946) gives the number of peaks for K up to 8.

## L3. Survival of incumbents after a landscape change, as a function of K (selection plus adaptation)

**Claim as I read it.** Fig. 6 (p.945 img): "% Surviving Incumbents" from period 24 to 50 for K = 0, 1, 5. Text: "half-way through the simulation (i.e., period 25), the fitness landscape was respecified. In the analysis underlying Figure 6, only the fitness contribution of the first element of the N-vector array that characterizes an organization is respecified." (p.944 img). K = 0 stays at 100%; K = 1 declines to about 85%; K = 5 declines to about 50% by period 50. "Despite the fact that the immediate impact of the change in the environment on organizational fitness is independent of K, the likelihood of an organization surviving such a change is quite sensitive to the intensity of epistatic interactions" (p.944). Fig. 9 (p.948) repeats it with search noise (epsilon = 0.025).

**Specified:**
- S9. Step sequence per period. "the following sequence of steps is repeated for the number of time periods of the simulation. First, it is determined which of the organizations that existed in the prior period survive. Second, those organizations that survive engage in both local and distant (i.e., long-jump) search efforts. Organizations that discover a superior form adopt that new form. Finally, new organizations are specified to replace those that did not survive from the prior period." (p.939 img)
- S10. Population size constant at 100, single niche (p.939 img). "the total number of organizations in the population is assumed to remain constant over time" (p.938).
- S11. Survival pressure. "the rate of survival for a particular organization is determined by its fitness level relative to the most fit organization in the population" (p.938).
- S12. Long-jump. "each of the N attributes of the organization are specified anew at random ... Each period, an organization draws at random a new organizational form in the space of 2^N alternatives. The organization then compares the fitness value of this new organizational form with its current form and adopts the new form if it is superior to its current one." (p.938)
- S13. Births. "the probability of a random birth or of birth via replication is assumed to equal the genetic load of the population." "The genetic load ... is defined as one minus the ratio of the average fitness value in the population to the maximum fitness value" (p.939 img). "the probability that a given new organization replicates an existing organizational form equals 1 minus the genetic load of the surviving set of organizations and the probability that a given new organization is specified at random equals the genetic load." (p.940 img). Replication: "the probability that a particular organization is replicated is equal to its fitness value divided by the total fitness values of the set of surviving organizations." (p.940 img)
- S14. Change. "half-way through the simulation (i.e., period 25), the fitness landscape was respecified. ... only the fitness contribution of the first element ... is respecified. Since only one element has been changed, the greatest possible immediate impact on the overall fitness of the organization can only be 1/N, or .1" (p.944 img).
- S15. Incumbents. "Figure 6 indicates the proportion of organizations that exist at the 24th time period that continue to survive in a given period. Organizations that exist prior to the change in the environment represent established or incumbent enterprises." (p.944 img). "By period 24 in the analysis characterized here, all organizations are located on a local peak in the landscape." (footnote 10, p.944 img)
- S16. K values: K = 0, 1, 5 (legend p.945 img).
- S17. Replication. "a hundred different landscapes and population histories are examined" and results "reflect the average behavior of a hundred runs ... for each run there is a distinct fitness landscape and a distinct population of a hundred organizations" (p.940 img).
- S18. Noise variant (Fig. 9). "Perceived fitness equals the actual fitness plus an error term. The error term is distributed uniformly from -E to E, where E = Ae and A is the number of attributes by which the proposed form differs from the current organizational form and e is a parameter" (p.947); epsilon 0.025 for "relatively noisy" (p.947).

**Open choices:**
- O-LV-10. Survival probability function. AMBIGUOUS. Only "rate of survival ... determined by its fitness level relative to the most fit organization" (p.938). Not stated: survival probability = F/F_max (the form the later Gavetti-Levinthal paper states: mortality 1 - F/F_max), a different function such as (F/F_max)^a, or a deterministic threshold. Stochastic draw vs expected-value proportional removal: SILENT.
- O-LV-11. F_max definition: max over the population at the start of the survival step, using the current landscape (so the value after the change is evaluated on the new landscape at period 25?). SILENT. It is decisive for the immediate shock. Alternatives: F_max from the pre-change landscape (stale); recomputed on the new landscape for all organisations before the survival draw at period 25.
- O-LV-12. Timing of the landscape change relative to the step sequence. AMBIGUOUS. "half-way through the simulation (i.e., period 25)". The sequence is survival, search, births. Alternatives: change applied at the start of period 25 (before the survival draw); after period 25's search; between 24 and 25. Fig. 6's x-axis starts at 24 (= 100%), which suggests period 24 is the last pre-change observation.
- O-LV-13. Total run length. Fig. 6 is plotted to period 50 and the local-adaptation figures run to 48. The total horizon is SILENT (50 is implied by the axis).
- O-LV-14. Local search per period and neighbour scanning order (see O-LV-1, O-LV-2). In this claim the behaviour matters: how fast incumbents re-climb after the shock.
- O-LV-15. Order of local search and long-jump within the same period. AMBIGUOUS: "engage in both local and distant (i.e., long-jump) search efforts" (p.939). Alternatives: local first, then long-jump; long-jump first; both evaluated and the better taken; the long-jump compared against the fitness after the local move vs before it.
- O-LV-16. Whether long-jump and local search are both attempted in every period for every survivor (long-jump: "Each period", stated; local: presumably as long as not on a peak). A consequence stated in the text: adaptation stops at a peak ("almost no adaptation at later stages", p.947). Whether the organisation that is on a peak still tries a long-jump each period: stated yes ("Each period, an organization draws at random a new organizational form").
- O-LV-17. Definition of "surviving incumbent" tracking. Incumbents are the 100 organisations alive at period 24. An incumbent is "surviving" at t if it has not exited in any earlier period; new births are excluded (S15). Whether a replicated newborn with the same form counts as an incumbent: SILENT (presumably not). Whether organisations that die are replaced in the same period before the next survival step (S9) but are not counted: SILENT, but implied.
- O-LV-18. How the first-element contribution is "respecified": redraw all 2^(K+1) table entries of f_1 (implied by "respecified"), redraw only the entries that matter, or perturb slightly (the text calls it a "modest" change). AMBIGUOUS. Note that with K > 0 the first attribute's contribution also depends on attributes 2..K+1, but the text claims "the expected impact of the respecification ... is independent of the value of K". That holds if f_1 is completely redrawn. It matters that only f_1 changes, not the f_j (j ≠ 1) that depend on x_1. Whether x_1 itself appears in other attributes' dependency windows (it does for circular wrap-around with K = 1 and K = 5, for j = N, N-1, ...) is irrelevant because only table f_1 is redrawn, but this should be implemented as such.
- O-LV-19. Tie and zero-fitness cases: the survival draw when F = F_max (always survives) and the K = 0 result of exactly 100% in Fig. 6 requires every incumbent to be identical at the single peak (or at least to have F = F_max) and to re-adapt without any organisation's fitness being below the population maximum at a survival step. Any nonzero mortality for K = 0 indicates a different rule. Not stated; the 100% result is a test of the implementation (and needs a specific ordering: see O-LV-11, O-LV-12).
- O-LV-20. Random-number usage: random births use uniform random strings. Replication births copy the form only (not search state; no other state exists). Fine.
- O-LV-21. Whether the newborns' initial forms can appear in the same period's search (S9 puts births last, so they search the next period). Stated by sequence. Fine.
- O-LV-22. Figure 7 (long-jumps of survivors vs nonsurvivors) is outside the claim but has a mismatch: its caption says "Change in Fitness Contribution of Five Dimensions" whereas the text describes only the one-dimension (first element) change for Fig. 6, and never says how the five dimensions are chosen or respecified. SILENT (searched pp.944-946).
- O-LV-23. Fig. 6 is "proportion of organizations that exist at the 24th time period that continue to survive in a given period". Whether survivors are counted at the end of each period's survival step or after births: SILENT.
- O-LV-24. Text vs figure: the text says the respecification is at "period 25" and the incumbents are those "at the 24th time period"; Fig. 6's axis labels start at 24. Consistent within one period. Fig. 6 in the text extraction is labelled "Change in Fitness Contribution of One Dimension"; Fig. 7's labelled five dimensions. The text's K = 1 curve (about 85%) and K = 5 (about 50%) are read from the image and not quoted in the text. UNCONFIRMED numerically.
- O-LV-25. For noisy search (Fig. 9) the per-period "noise" draws, which candidate(s) are perceived, and whether the perceived fitness is used for adoption only (implied: "adopts the form if perceived superior") are AMBIGUOUS. The text also says noise applies to local search where A = 1.

---

# Counts (specified S-items / open O-items), by paper, for the claims listed

These are the counts of items as itemised above. I did not de-duplicate items shared between the two claims of one paper.

| Paper | S-items | O-items |
|---|---|---|
| Lazer-Friedman (F1, F2) | 17 | 22 |
| March (M1, M2) | 13 | 17 |
| Gavetti-Levinthal (G1, G2) | 13 | 22 |
| Csaszar-Siggelkow (C1, C2) | 14 | 20 |
| Levinthal (L1, L3) | 18 | 25 |

---

# Final table of open choices

S/A = SILENT (S) or AMBIGUOUS (A). "Where searched" refers to the pages listed in the item.

| paper | claim | choice | alternatives | S/A | quote / where searched |
|---|---|---|---|---|---|
| Lazer-Friedman | F1,F2 | synchronous vs asynchronous updating in base model (O-LF-1) | synchronous; sequential fixed order; random order | S | only velocity model is "asynchronous"; searched pp.675-678, 683 |
| Lazer-Friedman | F1 | tie among equally best neighbours (O-LF-2) | random; lowest index | S | p.675 |
| Lazer-Friedman | F1 | strict vs weak "superior" (O-LF-3) | > ; ≥ | A | "anyone ... has a superior solution"; "If no one is more successful" p.675 |
| Lazer-Friedman | F1 | whether a copier also searches that round (O-LF-4) | copy only; copy then try one bit | S | p.675 |
| Lazer-Friedman | F1,F2 | local search: one random bit per round vs scan; with/without memory (O-LF-5) | one trial; full scan; memory | A | "randomly changing one digit" p.675 |
| Lazer-Friedman | F1,F2 | reported score r vs r^8 (O-LF-6) | mean r; mean r^8 | A | App. A p.693 "r_NK^8" |
| Lazer-Friedman | F1,F2 | global maximum computation (O-LF-7) | enumerate 2^20 | S | App. A |
| Lazer-Friedman | F1 | linear network ordering/placement (O-LF-8) | random placement | S | p.676, p.678 |
| Lazer-Friedman | F1,F2 | meaning of "converged on a single solution" and handling of stopped runs (O-LF-9, -19) | fixed T; all-identical; hold last value | A | "run to the point that it converged" p.678; bouncing p.679 |
| Lazer-Friedman | F1,F2 | time origin (O-LF-10) | t=0 initial population | S | Fig. 4 axis p.679 |
| Lazer-Friedman | F1 | NK neighbour set details (O-LF-12) | w/o replacement, excluding self | S | App. A |
| Lazer-Friedman | F1,F2 | RNG and pairing of spaces/starts/networks (O-LF-13, -18) | paired seeds; fresh networks per space | A | "same random seed of 1000 starting points" p.678; App. B p.694 |
| Lazer-Friedman | F2 | rewiring mechanics (O-LF-16) | endpoint rewiring; Newman-Watts; with/without replacement | S | p.677, p.681 |
| Lazer-Friedman | F2 | isolated-component test (O-LF-17) | whole graph disconnect vs isolated node | A | "would create an isolated component" p.681 |
| Lazer-Friedman | F2 | scoring of disconnected random graphs (O-LF-20) | mean over all actors at convergence | S | p.680 |
| Lazer-Friedman | F2 | behaviour of non-looking actors under velocity (O-LF-21) | search; idle | S | p.683 |
| Lazer-Friedman | F2 | choice of "intermediate" t (O-LF-22) | 15, 25 chosen post hoc | A | p.683 |
| March | M1,M2 | which knowledge (code vs individuals) is plotted (O-MA-1) | code; individual mean | A | Fig. 1 y-axis; p.75 |
| March | M1,M2 | does belief 0 count as incorrect/neutral in "knowledge" (O-MA-2) | match count; signed sum | A | p.75, p.74 |
| March | M1,M2 | tie/empty/zero-majority cases of code update (O-MA-3) | no change; plurality of non-zero | S | fn. 1 p.74 |
| March | M1,M2 | definition of k in (1-p2)^k (O-MA-4) | majority count minus rest; differ minus agree | A | fn. 1 p.74 |
| March | M1,M2 | order of events / synchronous (O-MA-5) | synchronous; code first; individuals first | S | pp.74-76 |
| March | M1,M2 | horizon and equilibrium detection; "80 Iterations" (O-MA-6, -7) | absorbing state; fixed T | A | caption vs text p.75 |
| March | M1 | sweep grid of p1, p2 (O-MA-8) | 9 p1 values; p2 in {0.1, 0.5, 0.9} from figure only | S | Fig. 1 p.76 |
| March | M1,M2 | which superior-group snapshot (O-MA-10) | start-of-period | A | fn. 1 |
| March | M1,M2 | RNG streams (O-MA-11) | - | S | p.75 |
| March | M2 | group sizes at non-integer fractions (O-MA-13) | round; integer grid | S | Fig. 2 p.77 |
| March | M2 | homogeneous comparison spec (O-MA-14) | p1 for all = average | A | Fig. 2 caption |
| March | M2 | group membership fixed (O-MA-16) | fixed; random each run | S | p.76 |
| Gavetti-Levinthal | G1 | constrained vs unconstrained joint experiential search (O-GL-1) | N-N1 only; all N | A | "explore the remaining N-N1 policy variables" p.124; Fig. 7 p.126 |
| Gavetti-Levinthal | G1 | experiential trials per period; memory reset (O-GL-2) | one per period; all N; clear on success | A | p.123 |
| Gavetti-Levinthal | G1 | acceptance equality (O-GL-3) | >; ≥ | S | "increases performances" p.123 |
| Gavetti-Levinthal | G1 | first experiential trial period (O-GL-4) | period 1; period 2 | A | fn. 6 p.124 |
| Gavetti-Levinthal | G1 | cognitive values exact vs sampled (O-GL-6) | exact mean | A | p.121 |
| Gavetti-Levinthal | G1 | N1 set per organisation/pair (O-GL-7) | one per pair; shared | A | p.124 |
| Gavetti-Levinthal | G1,G2 | aggregation over survivors; what the 0.099/0.129 ratio is (O-GL-9) | across runs; within runs | S | p.125 |
| Gavetti-Levinthal | G2 | order of events in a period (O-GL-13) | search then mortality; mortality then search | S | pp.126-127 |
| Gavetti-Levinthal | G2 | what replication copies (O-GL-14) | type; type+position; all | A | "replicating a randomly chosen organization" p.127 |
| Gavetti-Levinthal | G2 | replicate chosen uniformly vs by fitness (O-GL-15) | uniform; fitness-weighted | A | p.127 |
| Gavetti-Levinthal | G2 | F_max over both subgroups; mortality every period (O-GL-16) | whole population | A | p.127 |
| Gavetti-Levinthal | G2 | caption vs legend mismatch; which N1 for higher K (O-GL-20) | K = 6, N1 = 3 or 6 | A | Fig. 8 p.128 |
| Gavetti-Levinthal | G2 | "survival rates" = composition of population, not survival time (O-GL-21) | cohort survival | A | Fig. 8 title |
| Csaszar-Siggelkow | C1,C2 | what "performance of firms" aggregates (O-CS-1) | mean of 5; mean of non-best; best | A | p.666 |
| Csaszar-Siggelkow | C1,C2 | stuck detection and period counting (O-CS-2) | check costs a period; immediate | A | "in the following period" p.666 |
| Csaszar-Siggelkow | C1,C2 | best performer with different landscapes (O-CS-3) | raw; 0-1 scaled | A | p.665-666 |
| Csaszar-Siggelkow | C1,C2 | synchronous imitation; tie for best (O-CS-4, -13, -20) | synchronous; sequential; best does not imitate | S | p.666 |
| Csaszar-Siggelkow | C1,C2 | copied subset from all N vs differing only (O-CS-5) | N; differing practices | A | p.666 vs p.670 |
| Csaszar-Siggelkow | C1,C2 | shared contribution function includes its K-set (O-CS-6) | common sets; firm-specific | S | p.665 |
| Csaszar-Siggelkow | C1,C2 | paired landscapes across beta; seeds (O-CS-9) | paired; fresh | S | p.667 |
| Csaszar-Siggelkow | C1,C2 | significance test (O-CS-10) | - | S | p.667 |
| Csaszar-Siggelkow | C1 | T = 100 vs T = 1,000 "essentially identical" (O-CS-11) | mismatch at beta = 2-3 | A | text p.666 vs Fig. 2 p.668 |
| Csaszar-Siggelkow | C1,C2 | theta vs beta (count vs per-practice probability) (O-CS-12) | exact beta; binomial | A | "probability that any individual practice is faithfully copied (theta)" p.668 |
| Csaszar-Siggelkow | C1,C2 | robustness appendix (O-CS-15) | unavailable | S | online appendix not in corpus; UNCONFIRMED |
| Csaszar-Siggelkow | C2 | Fig. 3 horizon and firms with one imitation (O-CS-17) | T = 1000? | S | Fig. 3 note p.668 |
| Csaszar-Siggelkow | C2 | tie in steepest ascent (O-CS-19) | random | S | p.666 |
| Levinthal | L1,L3 | moves per period in local adaptation (O-LV-1, -14) | 1 scan-until-first-better; 1 random trial; climb fully | A | "first superior form that it discovers" p.938; "continues until" p.940 |
| Levinthal | L1,L3 | neighbour scan order (O-LV-2) | random permutation; fixed | S | p.938 |
| Levinthal | L1 | exact asymptote for K = 1, 5 (O-LV-8) | read from Fig. 1 | S | p.940 figure only |
| Levinthal | L3 | survival probability function (O-LV-10) | F/F_max; power; threshold; stochastic vs expected | A | "determined by its fitness level relative to the most fit" p.938 |
| Levinthal | L3 | F_max on which landscape at the change (O-LV-11) | old; new | S | p.938-940 |
| Levinthal | L3 | timing of change within period 25 (O-LV-12) | before survival; after search | A | "half-way ... (i.e., period 25)" p.944 |
| Levinthal | L3 | total run length (O-LV-13) | 50 from axis | S | p.945 figure |
| Levinthal | L3 | order of local vs long-jump in a period (O-LV-15) | local then jump; jump then local; both | A | "engage in both local and distant" p.939 |
| Levinthal | L3 | incumbent identity tracking; newborns excluded (O-LV-17) | replicas with same form counted? | S | p.944 |
| Levinthal | L3 | how f_1 is "respecified" (O-LV-18) | redraw whole table; perturb | A | p.944 |
| Levinthal | L3 | K = 0 at exactly 100% as an implementation check (O-LV-19) | - | S | Fig. 6 p.945 |
| Levinthal | L3 | Fig. 7 "five dimensions" (O-LV-22) | which five | S | p.946; text silent |
| Levinthal | L3 | noise variant details (O-LV-25) | - | A | p.947 |

**Key text vs figure disagreements noted:** (1) Gavetti-Levinthal Fig. 8 caption gives one parameter set but the legend has three. (2) Csaszar-Siggelkow says T = 100 and T = 1000 are "essentially identical", but Fig. 2 shows a gap at small beta. (3) Lazer-Friedman's "inverse U" at t = 15 is weak in Fig. 9. (4) Lazer-Friedman says "exponential function" but writes r^8. (5) March's captions say "80 Iterations" while the text says 80 repeated simulations. (6) Levinthal's Fig. 7 caption says five dimensions changed while the text describes only one.
