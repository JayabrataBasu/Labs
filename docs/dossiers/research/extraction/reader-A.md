# Reader A: specified vs open choices for ten headline claims

Sources read in full (text) with page images checked for the figures and the symbols cited: Levinthal 1997, Csaszar & Siggelkow 2010 (C&S), Gavetti & Levinthal 2000 (G&L), March 1991 (JSTOR copy), Lazer & Friedman 2007 (L&F). Nothing else was consulted.

Conventions:
- "p." is the journal page; it is confirmed against the page image unless marked otherwise.
- Quotes are verbatim from the text extraction. Where the extraction dropped spaces or ligatures (March, C&S) I restored them and changed no words.
- **SILENT** means I read the whole paper and found no statement; I also grepped for tie / simultaneous / synchron / seed / order. **AMBIGUOUS** means the text says something, which I quote.
- Item IDs: `X-Sn` is specified, `X-On` is open. The final table lists every open item.
- Figure values read off images are approximate and marked "≈".

---

# 1. Levinthal 1997 (Management Science 43(7): 934–950)

## Shared model (applies to L1 and L3)

**Specified** (verbatim quotes):

- **L-S1** N binary attributes. "An entity, an organization for our purposes here, is characterized as consisting of N attributes where each attribute can take on two possible values." (p. 936)
- **L-S2** Each attribute's contribution depends on itself and K following attributes, circularly. "This value depends on the K successive elements in the string." Footnote 4: "The string is treated as circular for the purposes of determining fitness values." (p. 937). Footnote 4 also says the alternative of K randomly chosen elements "results in similar behavior".
- **L-S3** Contribution values are i.i.d. U(0,1), one per combination of own value and K partner values. "A random number, generated from an uniform distribution ranging from 0 to 1, is assigned…" (p. 937). "each element in the N-length string may take on 2^(K+1) values" (p. 939).
- **L-S4** Fitness is the raw, un-normalised mean. "The overall fitness for a particular organization is simply the average for the N attributes that comprise it." (p. 937)
- **L-S5** Sizes: "the value of N is set at 10" and "that number is set at 100" (p. 939). Runs: "the average behavior of a hundred runs of the simulation where for each run there is a distinct fitness landscape and a distinct population of a hundred organizations." (p. 940)
- **L-S6** The landscape is frozen. "The fitness landscape, once specified, is fixed." (p. 939)
- **L-S7** The initial population is uniform random. "choosing each of the N attributes (either a one or zero) at random, where there is an equal probability associated with the two possible values." (p. 939). The reported initial distinct-form counts of 95.44 / 95.57 / 95.61 (p. 940) are consistent with 100 i.i.d. uniform draws from 1024 strings (expected ≈95.3; my arithmetic, no simulation).
- **L-S8** Neighbourhood = one attribute. "A neighborhood is defined as those forms that vary from the current organization by only one attribute." (p. 937)
- **L-S9** Local search is first-improvement, not steepest. "not assumed to choose the steepest gradient … but merely the first superior form that it discovers." (p. 938). Only improvements are adopted: "only desirable changes are executed … there is no direct cost" (p. 938).
- **L-S10** Long jump. "Each period, an organization draws at random a new organizational form in the space of 2^N alternatives. The organization then compares the fitness value of this new organizational form with its current form and adopts the new form if it is superior to its current one." (p. 938)
- **L-S11** Order of events. "First, it is determined which of the organizations that existed in the prior period survive. Second, those organizations that survive engage in both local and distant (i.e., long-jump) search efforts. … Finally, new organizations are specified to replace those that did not survive" (p. 939). Population is constant at 100.
- **L-S12** Survival depends on fitness relative to the population maximum. "the rate of survival for a particular organization is determined by its fitness level relative to the most fit organization in the population" (p. 938). The functional form is not given (see L-O12).
- **L-S13** Births. "the probability that a given new organization replicates an existing organizational form equals 1 minus the genetic load of the surviving set of organizations and the probability that a given new organization is specified at random equals the genetic load" (pp. 939–940). Genetic load is "one minus the ratio of the average fitness value in the population to the maximum fitness value" (p. 939). Replication probability is "its fitness value divided by the total fitness values of the set of surviving organizations" (p. 940).

## L1: number of distinct organizational forms under local adaptation, as a function of K

**Claim as read.** Under local adaptation alone (no long jumps, no selection), the number of distinct forms falls quickly from ≈95 and then plateaus. The plateau is 1 for K=0 and higher for larger K, because K>0 landscapes have multiple local optima. Fig. 1, p. 940 (image checked: K=5 plateau ≈35, K=1 low single digits, K=0 →1; x-axis 0–48); text pp. 940–941. The related selection-only result is Fig. 4, pp. 943–944 (number of forms insensitive to K).

**Specified for L1:**

- **L-S14** "consider the 'order' represented by the reduction in organizational forms that results from a process of local adaptation alone (i.e., no long-jumps and no selection pressures)" (p. 940). K ∈ {0,1,5} appears in the Fig. 1 legend.
- **L-S15** Because there is no selection and no interaction among organizations in this configuration, synchronous versus asynchronous updating cannot matter.

**Open or ambiguous:**

- **L-O1** Order of scanning neighbours for "the first superior form". Alternatives: uniform random order per period; fixed index order 1..N; random permutation without replacement, with memory. SILENT. Searched p. 937–938 and the whole text. It matters: the path rule determines basin sizes and therefore the plateau count.
- **L-O2** Moves per period: one improving step per period versus climbing to a peak within a period. AMBIGUOUS: "Organizations search in their immediate neighborhood for superior alternatives. This search process continues until organizations reach a local optimum." (p. 940). The time axis (0–48) and the decay over ≈15 periods suggest one step per period, but this is not stated.
- **L-O3** Strictness of "superior". Ties have probability zero with continuous U(0,1) draws, except identical forms. Low impact. SILENT.
- **L-O4** Definition of "distinct organizational forms": the count of distinct bit strings in the population at time t. The time indexing (t=0 = initial population, and the count is taken after that period's search) is SILENT. Fig. 1 starts at t=0 with ≈95.
- **L-O5** Run length for Fig. 1. The axis ends at 48; no stated end. SILENT. (Fig. 6 runs to 50.)
- **L-O6** Whether landscapes and initial populations are shared across K (common random numbers) or drawn independently. SILENT. Only "a hundred different landscapes and population histories were generated for each parameter setting" (p. 940).
- **L-O7** RNG and implementation (Turbo Pascal, fn. 12, p. 946). The RNG is unstated. SILENT.
- **L-O8** K partner selection is circular adjacent (specified, L-S2). The paper claims the random-partner alternative behaves similarly, but with no data. Do not treat the two as equivalent. Note only.

## L3: survival of incumbents after a landscape change, as a function of K (selection plus adaptation)

**Claim as read.** The landscape changes mid-run by respecifying one element's contribution. The change's immediate fitness impact is independent of K, yet the share of incumbents that survive is K=0 ≈100%, K=1 ≈88% and K=5 ≈50% by t=50. Tightly coupled organizations fail more because local adaptation is ineffective. Fig. 6, p. 945 (image checked; x-axis 24–50). Text pp. 944–945. The noisy-search variant is Fig. 9, p. 948.

**Specified for L3** (besides L-S1–L-S13):

- **L-S16** "half-way through the simulation (i.e., period 25), the fitness landscape was respecified. In the analysis underlying Figure 6, only the fitness contribution of the first element of the N-vector array that characterizes an organization is respecified." (p. 944)
- **L-S17** "Figure 6 indicates the proportion of organizations that exist at the 24th time period that continue to survive in a given period." (p. 944). Footnote 10: "By period 24 … all organizations are located on a local peak in the landscape."
- **L-S18** K ∈ {0,1,5} (Fig. 6 legend). Noise ε=0 for Fig. 6. Fig. 9 is the ε=0.025 variant: "Noise = 0.025" in its caption.

**Open or ambiguous:**

- **L-O9** Whether long jumps are active in Fig. 6. The baseline model includes them (L-S11) and the next paragraph discusses long jumps among incumbents, but the Fig. 6 text does not say so. AMBIGUOUS.
- **L-O10** Total run length. 50 is inferred from the Fig. 6 axis and from "half-way". SILENT as text.
- **L-O11** Whether the period-25 survival step uses the new or old landscape. Alternatives: change before the period-25 survival draw, or after. AMBIGUOUS: "half-way through the simulation (i.e., period 25)". SILENT on the order.
- **L-O12** Survival function. Alternatives: P(survive)=F/F_max; a threshold rule; rank truncation. AMBIGUOUS: only "determined by its fitness level relative to the most fit organization" (p. 938). Only G&L 2000 spells out "the probability of mortality is 1 − F/F_max" (p. 127). A consistency check supports F/F_max: K=0 incumbents survive at 100% once all sit on the single optimum, because F = F_max.
- **L-O13** Which set defines F_max, and when. Alternatives: all current organizations before search; after search; including newborns; survivors only. AMBIGUOUS: "the maximum fitness value in the population of organizations" (p. 944, sect. 3.3).
- **L-O14** Whether survival is an independent Bernoulli draw per organization each period or a deterministic cull. Bernoulli is implied by "probability of surviving" (p. 945) but not stated.
- **L-O15** How the first element is "respecified". Alternatives: redraw all 2^(K+1) table entries of element 1 independently; perturb them; redraw only the entries of the current forms. AMBIGUOUS: "only the fitness contribution of the first element … is respecified" (p. 944).
- **L-O16** Denominator and identity of incumbents. Incumbents are those alive at period 24. A newborn copy of an incumbent's form is a new organization, and incumbent identity persists through adaptation. It follows that the denominator is 100 per run, but the text does not state it. SILENT.
- **L-O17** Whether newborns are subject to survival before ever searching. By the L-S11 order, newborns first face survival at the start of the next period. This is inferred, not stated.
- **L-O18** The random and replicate birth choices are independent per newborn. This is implied, and the p. 939 wording is garbled: "the probability of a random birth or of birth via replication is assumed to equal the genetic load". It is resolved on p. 940. Note only.
- **L-O19** Pre-change history: 24 periods with selection, adaptation and long jumps. The text implies the burn-in is the same model. Unstated whether K differs.

**Text versus figure disagreements noticed.** None substantive for L1 or L3. Minor: the text of 3.4 describes adaptation dominating selection; I did not check Fig. 5. Separately, the genetic-load sentence on p. 939 (load = probability of random birth *or* of replication) is contradicted by the operational statement on p. 940. The p. 940 version is the one to follow.

---

# 2. Csaszar & Siggelkow 2010 (Organization Science 21(3): 661–676)

## Shared model (C1 and C2)

**Specified:**

- **C-S1** Landscape. "Each modeled firm is assumed to make N binary decisions" and a practice's payoff is "a function of the practice itself and the resolution of K other, randomly chosen practices." (p. 665)
- **C-S2** Contribution entries i.i.d. U(0,1); performance is the mean of contributions; scaled per landscape. "all entries of c_i(·) for each contribution function are drawn independently from a uniform distribution over the unit interval. … performance is linearly scaled to the range 0–1, where 1 is the global peak of that landscape, and 0 is the global minimum of that landscape." (p. 665)
- **C-S3** Parameters. "we keep the number of decisions (N) fixed at 12, the number of firms (M) fixed at 5, and landscape complexity (K) and context similarity (S) take a low and a high value (2 and 10 for K, and 4 and 12 for S). The parameter of central interest, the extent of imitation (β), is varied over its entire range in every model that we analyze." (p. 667)
- **C-S4** Context similarity. "if S = N, landscapes are identical." (p. 665). S=12, N=12 gives one shared landscape for all 5 firms.
- **C-S5** Local search. "we model local search as testing all local alternatives, i.e., alternative practice configurations that differ in only one practice, and choosing the one with the highest performance. … If the firm does not find any alternative with higher performance, it retains the status quo practices." (p. 666)
- **C-S6** Imitation. "the best performing firm among the M simulated firms is chosen as the template firm." "if the recipient firm copies β practices, it will randomly select β practices from the S shared dimensions" (discriminant); under nondiscriminant "it randomly chooses β practices from the N practices of the template firm and copies them." For S=N the two coincide (p. 671). β ∈ [0, S] or [0, N]. "either way of imitating takes one time period to happen." (p. 666)
- **C-S7** Protocol. "firms perform a local search in each time period until they cannot improve their performance, i.e., get stuck. Once stuck, a firm will perform an imitative search in the following period; that is, the firm will copy β practices from the highest performing firm. After this imitation, the firm continues to perform local search until stuck again" (p. 666). Imitation is unconditional: "imitation can lead to the implementation of practices that turn out to be detrimental to performance." (p. 666)
- **C-S8** Initial conditions and timing. "At the beginning of each simulation run, new landscapes are created and firms are placed on random locations, i.e., are endowed with random practice configurations." Measured "after 4, 10, 100, and 1,000 periods." "the results for each set of parameters were computed by averaging 1,000 simulation runs." (pp. 666–667)

## C1: benefit of broad imitation under high interdependence with a long horizon

**Claim as read.** With S=12, K=10 and T=100 or 1,000, performance is non-monotone in β. It rises steeply to a maximum at a small β (≈2–3) and then declines for larger β, ending near ≈0.89 at β=12. Intermediate breadth is best in the long run; broad imitation is not valuable. Fig. 2, p. 668 (image checked). Mechanism text p. 668–669 (Fig. 4, p. 669, visited locations). Hypothesis 1(b), p. 673.

**Specified beyond shared items:** K=10 and S=12 (Fig. 2 caption). Steady-state claim: "performances achieved by period 1,000 are essentially identical to performances achieved by period 100" (p. 666).

## C2: performance versus imitation breadth at a short horizon with high interdependence

**Claim as read.** At T=4 (and T=10), S=12, K=10, performance is non-monotone. Moderate β is worse than both no imitation and very broad imitation: T=4 is ≈0.80 at β=0, a minimum ≈0.72 near β=6 and ≈0.87 at β=12. Fig. 2 and Fig. 3 (share of first imitations that decrease performance, an inverted U peaking at β≈6, ≈22%), p. 668. Hypothesis 1(a), p. 673.

**Specified beyond shared items:** Fig. 3's definition: "Performance is measured from just before the first imitation to just before the second imitation." (p. 668, Fig. 3 note). The T=4 calibration statement: "By T = 4, firms have engaged in (at most) one imitative attempt" (p. 666), and for K=10 "almost all firms have completed at least one imitation attempt by T = 4" (p. 668, fn. 1).

## Open or ambiguous for C1 and C2

- **C-O1** Time indexing of T: performance after T periods means after the T-th period's action, or before it. AMBIGUOUS. "after 4, 10, 100, and 1,000 periods" (p. 666). The calibration remarks are hard to reconcile with a strict reading of the stuck-then-imitate sequence (C-O3): under it a firm that is stuck at period 1 could imitate at period 2 and again at period 4, which conflicts with "at most one imitative attempt" by T=4. Unless initial stuck states are ignored, T may be counted at the start of period 4.
- **C-O2** Aggregation of "performance" over the 5 firms: mean of the firms, best firm, template only. AMBIGUOUS: "we measure the performance of firms" (p. 666); "Performance" on the axes. Then averaged over 1,000 runs. SILENT on which firm.
- **C-O3** When "stuck" is detected and whether the detection period counts. The text says imitation occurs "in the following period" (p. 666). Alternatives: the period with no improving neighbour is the detection period; or imitate in the same period once the local search fails. AMBIGUOUS.
- **C-O4** Synchronous versus sequential firm updating, in particular whether the template is the best firm at the start of the period or after earlier firms have moved. SILENT (searched the whole text; the phrase "highest performing firm" is the only statement, p. 666).
- **C-O5** Ties for best performer and whether the best firm can be its own template (imitating itself is a no-op). Alternatives: exclude self; use second-best; skip imitation; tie broken randomly or by index. SILENT.
- **C-O6** Sampling the β practices. Without replacement among N indices is implied by "randomly select β practices", but nothing says so. Identical bits produce no change, so the effective change is ≤β. AMBIGUOUS. Evidence that the pool is all N practices rather than only differing ones: the firm-similarity variant states the difference explicitly ("imitates β of the practices that are different between itself and the highest performing firm", p. 670).
- **C-O7** Landscape construction. The K interaction partners are "randomly chosen" (p. 665). Alternatives: drawn once per landscape and shared across firms (for S=N they are, trivially); with or without replacement; excluding self; adjacent rather than random. Exact sampling SILENT. C&S differ from Levinthal and G&L, which use adjacent partners.
- **C-O8** Global min/max normalisation requires exhaustive enumeration of 2^12=4096 points. Implied; not stated as a procedure. For S<N, which landscape scales each firm's performance when picking "best": SILENT (irrelevant for S=12).
- **C-O9** Stuck tie-rule: strict improvement required. Continuous payoffs make ties negligible, but the phrase "get stuck" and "repetitive cycling behavior" (p. 666) show states can cycle. SILENT on the rule.
- **C-O10** Common random numbers across β (paired landscapes and starting points). SILENT. A design using the same 1,000 landscapes for every β is not stated.
- **C-O11** "All reported results are significant at the 5% level" (p. 667). The test and the unit of testing are unspecified. SILENT.
- **C-O12** Fig. 3: how to handle firms that never make a second imitation within the run; run length for that figure. SILENT.
- **C-O13** Fig. 4 "number of configurations of practices … that firms experience over their 1,000-period life span" (p. 669): distinct versus total visits; initial location included or not. AMBIGUOUS.
- **C-O14** Whether the four T values come from one run (recorded at four times) or separate runs. "we measure the performance of firms at four different time periods" (p. 666) implies one run; not certain.
- **C-O15** RNG and seeding. SILENT.

**Text versus figure disagreements** (values read from images, approximate):

- The text says performance at T=1,000 is "essentially identical" to T=100 (p. 666). In Fig. 2 at small β the curves differ visibly: at β=2, T=1,000 ≈0.94 while T=100 ≈0.89. Fig. 1 shows a similar gap (β=2: ≈0.996 versus ≈0.985). The curves converge only at larger β.
- Fig. 1 text (p. 667) says at T=4 breadth "does not have a large impact" unless β is near the top; the figure shows a shallow dip to ≈0.885 at β=5 below the β=0 value of ≈0.897, before rising to ≈0.908. Consistent in spirit, but the dip is not discussed.

---

# 3. Gavetti & Levinthal 2000 (Administrative Science Quarterly 45: 113–137)

The text extraction of this scan is noisy; quotes were checked against the page images where marked.

## Shared model (G1 and G2)

**Specified:**

- **G-S1** Landscape. "The contribution of a given attribute … is influenced by K other attributes." "The K variables with which a given element x_i interacts is specified as being the K adjacent elements" (p. 120). "A random number drawn from the uniform distribution from zero to one is assigned to each of the possible … combination." "F(…) is simply the sum of these individual contributions divided by N." The vector is circular (fn. p. 120).
- **G-S2** Cognitive representation. "actors are assumed to have a representation that consists of N1 dimensions, where N1 < N." "each point in the cognitive representation is assigned a fitness value equal to the average fitness value of the set of points in the actual fitness landscape that are consistent with this point." (p. 121). Choice: "Organizations are assumed to choose a policy that their cognitive representation suggests maximizes their payoff." (p. 122) Defaults: "the use of existing practices as defaults for the N–N1 elements not specified by the cognitive representation." (p. 123)
- **G-S3** Experiential search. "only one element of the N dimensional array is varied at a time. The particular policy variable that is experimented with is chosen at random. If the new array of policy choices increases performances, it becomes the basis for subsequent efforts at local search. Alternatively, if the organization's performance declines, then the organization returns to its prior starting point … The organization is assumed to remember which of the local experiments were unsuccessful. As a result, the organization either identifies a new superior alternative or, after N trials, stops engaging in experiential search and persists in what is a local peak." (p. 123)
- **G-S4** Population design. "the results are based on the average behavior of organizations over 100 independent runs … For each of these runs, a distinct landscape is specified." "the total number of organizations in the population is set at 90, with 45 organizations in each subgroup. The 45 organizations within one subgroup are assigned a location at random … seeded with a randomly assigned set of N1 dimensions … the other set of 45 organizations … are clones of the initial set of 45 in their initial position … share the same initial cognitive representation." (p. 124; the text extraction printed "46", the page image says 45.)
- **G-S5** Parameters: N=10, K=3, N1=3 in the Fig. 6 and Fig. 7 captions.
- **G-S6** Selection (G2). "the probability of mortality is 1 − F/F_Max, where F is the focal organism's fitness level, and F_Max is the fitness value of the maximally fit organism in the population … Organizations that exit are replaced by replicating a randomly chosen organization from the population of surviving organizations in that period." (pp. 126–127)

## G1: joint cognitive plus experiential search versus experiential-only over time

**Claim as read.** Joint search starts higher (jump at period 1 from ≈0.50 to ≈0.545) and stays above experiential-only for roughly 30 periods; both converge to ≈0.70–0.705 by period 50. Fig. 6, p. 125 (image checked). Text pp. 124–125 ("Most of the performance enhancement … comes from the subsequent slow but steady improvement associated with the experiential search effort"). Fn. 6: "The performance reached in period 1 is the result of cognitive search." (p. 124)

**Specified:** "Organizations immediately identify the peak with respect to their cognitive representation … organizations then explore the remaining N–N1 policy variables experientially." (p. 124). The experiential-only group is included "to isolate the effect of joint cognitive and experiential search" (p. 124). Statistics footnote on Fig. 6: SD/mean ratios 0.099 and 0.129 (p. 125).

## G2: survival comparison of the two groups

**Claim as read.** Under mortality 1−F/F_max, with a 50/50 starting mix, the proportion of cognitive organizations rises over 50 periods: ≈0.74 (K=3, N1=3), ≈0.84 (K=6, N1=3, after an initial lag below the K=3 curve), ≈0.99 (K=6, N1=6). Fig. 8, p. 128 (image checked). Text p. 127: "organizations engaged in cognitive search tend to dominate the population".

## Open or ambiguous for G1 and G2

- **G-O1** Trials per period in experiential search. Alternatives: one trial per period; all remaining untried neighbours per period. AMBIGUOUS. "after N trials, stops" (p. 123). The Fig. 6 time scale (≈50 periods to reach a plateau at N=10) suggests one trial per period, but this is not stated.
- **G-O2** Memory of failed trials. Reset after each successful move, or kept. SILENT. "remember which of the local experiments were unsuccessful" (p. 123). After a move the neighbourhood changes, so a reset is plausible but unstated.
- **G-O3** Choice of which dimension to try next. Random without replacement among untried dimensions versus random with replacement. AMBIGUOUS: "chosen at random" and "after N trials".
- **G-O4** Whether experiential search in the joint group is constrained to the N–N1 free dimensions or spans all N. The Fig. 6 text says "the remaining N–N1"; Fig. 7 compares constrained and unconstrained groups. For the Fig. 8 population this is AMBIGUOUS.
- **G-O5** What happens in period 1 for each group: the joint group does cognitive choice (fn. 6), and whether the experiential-only group also takes a trial in period 1. The x=0 value (≈0.50) is the random start. SILENT.
- **G-O6** Selection ordering within a period (G2). Alternatives: mortality draw before or after that period's search; when F_max is computed; whether newborns search in their birth period. SILENT (searched pp. 126–127).
- **G-O7** What a replicate copies (G2): position only, position plus search type, plus the N1 dimension set, plus memory of failed trials. SILENT. The cognitive share can change only if the type is inherited, so type inheritance is implied; the rest is open.
- **G-O8** F_max: over the whole 90-organization population (both types) or within type. AMBIGUOUS: "the population".
- **G-O9** Whether selection is applied from period 1 and whether the period-1 cognitive jump precedes the first mortality draw. SILENT.
- **G-O10** Mortality draw: independent Bernoulli per organization versus deterministic. Probability is given; the draw is not described. AMBIGUOUS ("probability of mortality").
- **G-O11** Performance aggregation in Fig. 6: mean fitness over the 45 organizations, then over 100 runs. Implied by the footnotes; not stated. SILENT.
- **G-O12** Random subset of N1 dimensions: per organization versus shared by a group. The text says each is "seeded with a randomly assigned set of N1 dimensions" and clones share it. Across organizations within a subgroup: AMBIGUOUS.
- **G-O13** Ties when maximising on the cognitive landscape (2^3=8 points of averaged values). Negligible. SILENT.
- **G-O14** Period accounting of "after N trials stops": whether the stopping decision itself takes a period. SILENT.
- **G-O15** RNG/seeding: "seeded independently" (p. 124) but no scheme. SILENT.

**Text versus figure disagreements:**

- Fig. 8 caption says "(N = 10, K = 3, N1 = 3)" but the legend carries three parameter sets (K=3/N1=3, K=6/N1=3, K=6/N1=6).
- The Fig. 8 caption calls the quantity "Survival rates" while the axis reads "Proportion of Cognitive Organizations". The text (p. 127) says "changing mix". I took the axis as the measure.
- The text (p. 127) says superiority is "enhanced" at higher K. In Fig. 8 the K=6, N1=3 curve sits below the K=3, N1=3 curve until ≈ period 22, then above it (read from the image).
- OCR gives "46" for the second subgroup; the page image says 45.

---

# 4. March 1991 (Organization Science 2(1): 71–87; JSTOR copy)

## Shared model (M1 and M2)

**Specified** (p. 74 unless noted):

- **M-S1** "Reality is described as having m dimensions, each of which has a value of 1 or −1. The (independent) probability that any one dimension will have a value of 1 is 0.5."
- **M-S2** "beliefs about reality are held by each of n individuals in an organization and by an organizational code of received truth. For each of the m dimensions of reality, each belief has a value of 1, 0, or −1."
- **M-S3** Socialization. "if the code is 0 on a particular dimension, individual belief is not affected. In each period in which the code differs on any particular dimension from the belief of an individual, individual belief changes to that of the code with probability, p1. … Changes on the several dimensions are assumed to be independent of each other."
- **M-S4** Code learning. "the organizational code adapts to the beliefs of those individuals whose beliefs correspond with reality on more dimensions than does the code. The probability that the beliefs of the code will be adjusted to conform to the dominant belief within the superior group on any particular dimension depends on the level of agreement among individuals in the superior group and on p2." Footnote 1: "if the code is the same as the majority view among those individuals whose overall knowledge score is superior to that of the code, the code remains unchanged. If the code differs from the majority view on a particular dimension at the start of a time period, the probability that it will be unchanged at the end of period is (1 − p2)^k, where k (k > 0) is the number of individuals (within the superior group) who differ from the code on this dimension minus the number who do not."
- **M-S5** Initial conditions. "a reality m-tuple …; an organizational code m-tuple (m dimensions, each of which is initially 0); and n individual m-tuples (m dimensions, with values equal to 1, 0, or −1, with equal probabilities)." (pp. 74–75)
- **M-S6** "the number of dimensions of reality (m) is set at 30, the number of individuals (n) is set at 50, and the number of repeated simulations is 80." (p. 75)
- **M-S7** Knowledge. "the proportion of reality that is correctly represented in the organizational code … This is the knowledge level of the code … the proportion of reality that is correctly represented in individual beliefs (on average) … the average knowledge level of the individuals" (p. 75). Equilibrium: "An equilibrium is reached at which all individuals and the code share the same (not necessarily accurate) belief with respect to each dimension." (p. 75)
- **M-S8** The Fig. 1 legend has three curves (p2 = 0.1, 0.5, 0.9); x-axis "SOCIALIZATION RATE (p1)" 0.1–0.9. Caption: "M = 30; N = 50; 80 Iterations." (p. 76)

## M1: effect of p2 on equilibrium code knowledge, and its dependence on p1

**Claim as read.** At low p1, faster code learning (higher p2) gives higher equilibrium knowledge. At high p1 the ordering reverses: slower code learning gives higher equilibrium knowledge. The highest values occur with fast code learning and slow socialization. Text p. 75: "When socialization is slow, more rapid learning by the code leads to greater knowledge at equilibrium; but when socialization is rapid, greater equilibrium knowledge is achieved through slower learning by the code." Fig. 1, p. 76 (image checked: p2=0.9 near ≈0.99 at the left, falling to ≈0.755 at p1=0.9; p2=0.1 is lowest at low p1 ≈0.86–0.80, and the top curve at p1≥0.8, ≈0.79; curves cross around p1≈0.6–0.8; all curves are non-monotone and noisy).

## M2: heterogeneous versus homogeneous learning speed

**Claim as read.** With two groups (p1=0.9 and p1=0.1, p2=0.5), at each equal average p1, the heterogeneous population has higher equilibrium knowledge than a homogeneous one. Fig. 2, p. 77 (image checked: heterogeneous ≈0.94 at average 0.2, falling to ≈0.83 at 0.8; homogeneous ≈0.91 falling to ≈0.77). Specified (p. 76): "Suppose the population of individuals in an organization is divided into two groups, one consisting of individuals who learn rapidly from the code (p1 = 0.9) and the other consisting of individuals who learn slowly (p1 = 0.1)." Caption: "M = 30; N = 50; p2 = 0.5; 80 Iterations."

## Open or ambiguous for M1 and M2

- **M-O1** Update scheduling. "At the same time" (p. 74, feature 4). Within a period, does the code update use the individuals' beliefs from the start of the period (footnote 1 says "at the start of a time period" for the code's difference) or after socialization? Are socialization draws based on the start-of-period code? AMBIGUOUS.
- **M-O2** "overall knowledge score". Alternatives: count of dimensions where belief equals reality; correct minus incorrect; a 0 belief scored as incorrect or neutral. AMBIGUOUS: "beliefs correspond with reality on more dimensions than does the code" (p. 74, the count reading). "superior" strictness is SILENT.
- **M-O3** The majority and the direction of code update. Three belief values exist {1,0,−1}: majority versus plurality; are 0s counted as votes; what if the majority view is 0 (can the code return to 0?); what if the superior group is empty. AMBIGUOUS in footnote 1, which also requires k>0 for the changing branch but defines k as "differ from the code … minus the number who do not".
- **M-O4** Equilibrium detection and stopping rule. Fixed horizon versus run until no change is possible. SILENT. "An equilibrium is reached" (p. 75) with no operational test or maximum T.
- **M-O5** Which knowledge is plotted in Fig. 1 ("AVERAGE EQUILIBRIUM KNOWLEDGE"): code or individual average. AMBIGUOUS. At equilibrium they coincide (all hold the same belief) only if the process truly reached equilibrium.
- **M-O6** Whether each of the 80 repetitions redraws reality, the code (always 0) and the individuals, or holds some fixed. AMBIGUOUS: "repeated simulations using the same initial conditions and parameters are used to estimate the distribution of outcomes" (p. 75), while initial conditions are described as random draws.
- **M-O7** The p1 grid and p2 set in Fig. 1. p2 ∈ {0.1, 0.5, 0.9} from the legend; the p1 grid is inferred as 0.1–0.9 from tick marks, but the plotted vertex positions are UNCONFIRMED (the curves appear to start near p1≈0.1–0.2). The low-p1 behaviour of the p2=0.1 curve is UNCONFIRMED.
- **M-O8** Heterogeneous design: the fraction of fast learners f on a grid, rounding of f·50, and pairing to the homogeneous curve at "average p1". Fig. 2's x-axis runs 0.2–0.8 while Fig. 3 uses fractions 0–1. Whether fast/slow labels are fixed per individual (implied by "divided into two groups"). AMBIGUOUS/SILENT; the grid is UNCONFIRMED.
- **M-O9** Homogeneous curve in Fig. 2: same p2=0.5, n=50, m=30; implied. The mean of the individual rates is taken as the homogeneous p1. AMBIGUOUS.
- **M-O10** Aggregation across the 80 runs: mean of equilibrium knowledge; runs that never reach equilibrium. SILENT.
- **M-O11** RNG independence: changes on different dimensions and individuals are independent (specified in words, M-S3/M-S4). The random-number scheme itself SILENT.

**Text versus figure disagreements:**

- "Higher rates of learning lead, on average, to achieving equilibrium earlier" (p. 75) is not testable from Fig. 1 (no time data).
- The text describes a simple ordering; Fig. 1 curves are non-monotone and cross several times. The p2=0.1 curve shows a local minimum near p1≈0.4–0.5 and a local peak near p1≈0.7.
- "By far the highest equilibrium knowledge occurs when the code learns rapidly from individuals whose socialization to the code is slow." Consistent with Fig. 1 at the low-p1 end.

---

# 5. Lazer & Friedman 2007 (Administrative Science Quarterly 52: 667–694)

## Shared model (F1 and F2)

**Specified:**

- **F-S1** Problem. "we assumed N = 20, and K = 5" and "population of 100 actors who interact in discrete time steps. The initial solutions of the actors are randomly generated" (p. 678). Appendix A (p. 692): "vi(b) = vi(bi, b1i,…,bKi) … The set of (bi1,…,biK) is selected randomly for each bit bi but is constant across the space"; score = (1/N) Σ v_i; values are U(0,1) "predetermined draws".
- **F-S2** Score normalisation. "we normalize the score against the global maximum for that space with the ratio rNK." Then "We used a simple exponential function as a monotonic transformation, rNK^8" (p. 693; Fig. A.2 note: "r^8").
- **F-S3** Behaviour. "each actor evaluates whether anyone to whom he or she is connected has a superior solution. If so, he or she copies the most successful individual to whom he or she is connected. If no one is more successful, then the agent myopically searches … agents examine the impact of randomly changing one digit of their status quo solution, and if that potential change offers an improvement, they change their solution." (p. 675). Base model: "actors look at others they communicate with every round" (p. 675); copying is perfect: "assumed that emulation, when it occurred, was complete and perfectly accurate." (p. 684)
- **F-S4** Networks. Linear: "a set of nodes in which each node, except for two, communicates with two other nodes" (p. 676); totally connected: "every node communicates with every other node"; "communication is two way" (p. 676).
- **F-S5** Design. "For each simulation, the population was run to the point that it converged on a single solution. … the simulation was run on the same 1000 NK spaces, and we report the average performance across the set of simulations, measured by the average performance of actors as a ratio of the global optimum" (p. 678); "we used the same random seed of 1000 starting points of solutions on the same NK spaces." (p. 678)
- **F-S6** Small world (F2). "By rewiring a defined lattice in which actors are arrayed in a circle, and each actor talks to his or her immediate two neighbors on either side … the number of links is held constant" (p. 677). "the density of the graph is held constant (p = .04)" (p. 681). "if a network link selected to be rewired would create an isolated component, that link is passed over, and another is selected." (p. 681). Times: "t = 10, 15, 25, and 55" (p. 683).

## F1: fully connected versus linear network over time

**Claim as read.** The totally connected network rises fast and plateaus at ≈0.565; the linear network rises more slowly and overtakes it at t≈17–18, reaching ≈0.87 by t=100. Fig. 4, p. 679 (image checked). Text p. 678–680: "the totally connected network finds a good solution quickly and outperforms the linear network in the short run, but in the long run, the linear network performs significantly better." Diversity trace: Fig. 5, p. 679.

## F2: performance versus connectedness at intermediate horizons (small-world)

**Claim as read.** Score versus number of rewirings (0–50) at t=10, 15, 25, 55. t=10 is increasing (more shortcuts better; ≈0.46→0.57). t=55 is decreasing (≈0.80→0.70). t=15 and t=25 show a weak inverted U. The t=25 peak is near ≈5 rewirings (≈0.765, against ≈0.74 at 0 and ≈0.71 at 50). The t=15 curve rises from ≈0.59 to ≈0.68 and is flat beyond ≈20. Fig. 9, p. 683 (image checked); text p. 683: "In the time scale in between … the relationship between connectedness and performance is an inverse U … The longer the time scale, the less connected the optimal network." Path length versus score: Fig. 7, p. 681.

## Open or ambiguous for F1 and F2

- **F-O1** Synchronous versus asynchronous updating in the base model. AMBIGUOUS: "asynchronous" is said only of the velocity variant (p. 683). The Fig. 5 text ("only one or two unique strategies after the first round because 99 actors converge on the strategy of the best-performing actor", p. 679) implies synchronous updating, but it is not stated.
- **F-O2** Tie rules among alters with equal best scores (copy whom), and whether equal counts as superior. Partial evidence: "the actors explore (because their performance is identical)" (p. 679). The choice among tied best alters is SILENT.
- **F-O3** Whether "more successful" compares raw scores, r or r^8 (monotone, so no difference in ordering). Not an issue.
- **F-O4** Local search draws: random bit chosen uniformly with replacement each round (implied by "randomly changing one digit"), with no memory of tried bits; strict improvement. Essentially specified; memory SILENT.
- **F-O5** Performance reported as r or r^8. AMBIGUOUS, and the text and figures disagree in reading. The text says performance is "a ratio of the global optimum" (p. 678), while Appendix A applies r^8. Fig. 4 starts at ≈0.04 at t=0, far below the ratio r ≈0.6–0.7 of a random point, consistent with r^8.
- **F-O6** Time indexing: Fig. 4 begins at t=0 and the first plotted jump (fully connected) occurs by t≈1; whether "After 10 rounds" means the state after 10 rounds of decisions. AMBIGUOUS.
- **F-O7** Runs that converge before the plot horizon. "run to the point that it converged on a single solution" (p. 678), yet figures extend to t=100 (Fig. 4) and t=400 (Fig. 11). Whether converged runs are carried forward at their final score in the average, and what "converged" means (all 100 identical versus no further change possible). AMBIGUOUS. Fig. 5's "bouncing" says that, after convergence, actors still explore.
- **F-O8** Rewiring procedure. Alternatives: rewire exactly k edges chosen uniformly; per-edge rewiring probability; which endpoint is moved; new endpoint uniform among non-neighbours; duplicate and self-loop handling; how an "isolated component" is detected. The text says "varying the probability of rewiring" (p. 681) yet plots and describes "the number of rewirings/shortcuts". AMBIGUOUS/SILENT.
- **F-O9** Shortcuts added versus rewired. The text says links are held constant (rewiring); Appendix B's table labels "Small world (10 added)" and p. 681 says results "also hold for Newman and Watts' … model", which only adds links. AMBIGUOUS.
- **F-O10** Whether one random network per space, one per rewiring level, or a fixed network across the 1,000 spaces is used (the seed note says results for small-world/random/velocity are "non-deterministic", p. 694). AMBIGUOUS/SILENT.
- **F-O11** Lattice geometry beyond "immediate two neighbors on either side": N=100 ring, degree 4, consistent with density 0.04. Effectively specified.
- **F-O12** Assignment of actors to positions in the linear network. Irrelevant as initial solutions are i.i.d.; noted only.
- **F-O13** The duplicate or self choice when the K partners of a bit are drawn ("selected randomly for each bit"): with replacement, excluding itself. SILENT.
- **F-O14** Common random numbers: the same 1,000 starting points are shared across networks (specified). The search RNG draws are not paired. SILENT.
- **F-O15** Population and run-length hyperparameters for Fig. 9 beyond t: none needed.

**Text versus figure disagreements** (values read from images):

- The text (p. 680) says that by t=16 the linear network "still" has "approximately 13 solutions left, and the score is roughly equivalent to the average long-term performance of the totally connected network". In the images Fig. 5 shows ≈20 unique solutions at t=16, and in Fig. 4 linear is ≈0.50–0.52 against the fully connected plateau ≈0.565.
- The abstract and p. 683 describe an inverted U at intermediate horizons. In Fig. 9 the t=15 curve is essentially rising-then-flat, and the t=25 inverted U is small (≈0.025 rise).
- Text "varying the probability of rewiring" (p. 681) versus x-axis "Number of Rewirings".
- Text p. 678 "ratio of the global optimum" versus Appendix r^8 (F-O5).
- Appendix B "Small world (10 added)" versus rewiring with constant link number (F-O9).

---

# Final table of open choices

| paper | claim | choice | alternatives | silent-or-ambiguous | quote / where searched |
|---|---|---|---|---|---|
| Levinthal | L1 | L-O1 scan order for "first superior" neighbour | random order; fixed order; permutation with memory | SILENT | pp. 937–938; read whole text |
| Levinthal | L1,L3 | L-O2 moves per period | one step; climb to peak in a period | AMBIGUOUS | "search process continues until … local optimum" p. 940 |
| Levinthal | L1,L3 | L-O3 tie rule for "superior" | strict; weak | SILENT (negligible) | whole text |
| Levinthal | L1 | L-O4 count definition and time indexing | distinct strings after search vs before | SILENT | Fig. 1 p. 940 |
| Levinthal | L1 | L-O5 run length for Fig. 1 | 48; 50 | SILENT | Fig. 1 axis only |
| Levinthal | L1,L3 | L-O6 shared vs independent landscapes across K | common random numbers vs independent | SILENT | p. 940 "for each parameter setting" |
| Levinthal | L1,L3 | L-O7 RNG | any | SILENT | fn. 12 names Turbo Pascal only |
| Levinthal | L1,L3 | L-O8 adjacent vs random K partners | adjacent (specified) vs random | AMBIGUOUS | fn. 4: "similar behavior" |
| Levinthal | L3 | L-O9 long jumps active in Fig. 6 | on; off | AMBIGUOUS | §4.1 p. 945 |
| Levinthal | L3 | L-O10 total run length | 50 | SILENT as text | "half-way … period 25" p. 944 |
| Levinthal | L3 | L-O11 change before vs after period-25 survival draw | before; after | AMBIGUOUS/SILENT | p. 944 |
| Levinthal | L3 | L-O12 survival function | F/F_max; threshold; rank cut | AMBIGUOUS | p. 938; G&L 2000 p. 127 gives 1−F/F_max |
| Levinthal | L3 | L-O13 set and time defining F_max | current pop pre/post search; incl. newborns | AMBIGUOUS | p. 944 |
| Levinthal | L3 | L-O14 Bernoulli vs deterministic survival | Bernoulli; cull | AMBIGUOUS | p. 945 |
| Levinthal | L3 | L-O15 how element 1 is respecified | redraw all 2^(K+1) entries; perturb | AMBIGUOUS | p. 944 |
| Levinthal | L3 | L-O16 incumbent denominator/identity | 100 alive at 24; copies are new | SILENT | p. 944 |
| Levinthal | L3 | L-O17 newborn timing | first face survival next period | SILENT (inferred) | p. 939 order |
| Levinthal | L3 | L-O18 birth-probability wording | p. 939 vs p. 940 | AMBIGUOUS | pp. 939–940 |
| Levinthal | L3 | L-O19 pre-change burn-in same model | as stated vs altered | SILENT | p. 944 |
| C&S | C1,C2 | C-O1 time indexing of T | end of T-th period; start | AMBIGUOUS | p. 666 vs "at most one imitative attempt" |
| C&S | C1,C2 | C-O2 aggregation across 5 firms | mean; best; template | AMBIGUOUS/SILENT | p. 666 "performance of firms" |
| C&S | C1,C2 | C-O3 stuck detection and period accounting | detect then imitate next period; same period | AMBIGUOUS | p. 666 "in the following period" |
| C&S | C1,C2 | C-O4 sync vs sequential updating, template snapshot | sync; sequential | SILENT | whole text |
| C&S | C1,C2 | C-O5 ties for best; self as template | exclude self; skip; random tie-break | SILENT | p. 666 |
| C&S | C1,C2 | C-O6 β sampling | without replacement, all N; differing-only | AMBIGUOUS | p. 666, cf. p. 670 |
| C&S | C1,C2 | C-O7 K-partner sampling | random per landscape; with/without replacement; excl. self | SILENT on details | p. 665 "randomly chosen" |
| C&S | C1,C2 | C-O8 scaling by enumerated min/max | 4096-point enumeration | SILENT on method | p. 665 |
| C&S | C1,C2 | C-O9 stuck tie-rule | strict; weak | SILENT | p. 666 |
| C&S | C1,C2 | C-O10 common random numbers across β | paired; independent | SILENT | p. 667 |
| C&S | C1,C2 | C-O11 significance test | any | SILENT | "significant at the 5% level" p. 667 |
| C&S | C2 | C-O12 Fig. 3 censoring | drop; include | SILENT | p. 668 note |
| C&S | C1 | C-O13 visited-locations definition | distinct; total; incl. start | AMBIGUOUS | p. 669 |
| C&S | C1,C2 | C-O14 one run vs separate runs for the four T | single run; separate | AMBIGUOUS | p. 666 |
| C&S | C1,C2 | C-O15 RNG and seeds | any | SILENT | whole text |
| G&L | G1 | G-O1 trials per period | one; all untried | AMBIGUOUS | p. 123; Fig. 6 time scale |
| G&L | G1,G2 | G-O2 memory of failures | reset on success; retained | SILENT | p. 123 |
| G&L | G1,G2 | G-O3 dimension choice | w/o replacement; with | AMBIGUOUS | p. 123 |
| G&L | G1,G2 | G-O4 free dims in joint group | N–N1 only; all N | AMBIGUOUS (Fig. 8) | p. 124, Fig. 7 |
| G&L | G1 | G-O5 period-1 behaviour by group | trial in period 1 or not | SILENT | fn. 6 p. 124 |
| G&L | G2 | G-O6 ordering of mortality and search | mortality first; search first | SILENT | pp. 126–127 |
| G&L | G2 | G-O7 what a replicate inherits | position; type; N1 set; memory | SILENT | p. 127 |
| G&L | G2 | G-O8 F_max scope | whole population; within type | AMBIGUOUS | p. 127 |
| G&L | G2 | G-O9 selection start and first draw | from period 1; later | SILENT | p. 127 |
| G&L | G2 | G-O10 mortality draw | Bernoulli; deterministic | AMBIGUOUS | p. 126 |
| G&L | G1,G2 | G-O11 performance aggregation | mean of 45, mean of 100 runs | SILENT | fn. Fig. 6 |
| G&L | G1,G2 | G-O12 N1 dims per organization | per organization; per group | AMBIGUOUS | p. 124 |
| G&L | G1,G2 | G-O13 ties on cognitive landscape | any | SILENT (negligible) | p. 121 |
| G&L | G1,G2 | G-O14 stop decision cost | costs period or not | SILENT | p. 123 |
| G&L | G1,G2 | G-O15 seeding scheme | any | SILENT | p. 124 |
| March | M1 | M-O1 within-period scheduling | sync with start-of-period snapshot; sequential | AMBIGUOUS | "At the same time" p. 74, fn. 1 |
| March | M1,M2 | M-O2 "overall knowledge score" | count correct; correct minus incorrect | AMBIGUOUS | p. 74 |
| March | M1,M2 | M-O3 majority/plurality, 0 votes, direction of update, empty group | several | AMBIGUOUS | fn. 1 p. 74 |
| March | M1,M2 | M-O4 equilibrium detection and stopping | fixed horizon; absorbing state | SILENT | p. 75 |
| March | M1 | M-O5 which knowledge is plotted | code; individual average | AMBIGUOUS | Fig. 1 axis |
| March | M1,M2 | M-O6 redraw of reality/individuals per repetition | redraw; fix | AMBIGUOUS | p. 75 |
| March | M1 | M-O7 p1 grid and p2 set | 0.1 steps; plotted vertices | UNCONFIRMED | Fig. 1 legend/image |
| March | M2 | M-O8 fast fraction grid, rounding, pairing to average p1 | several | AMBIGUOUS/UNCONFIRMED | Figs. 2–3 |
| March | M2 | M-O9 homogeneous comparator definition | average p1 at same p2 | AMBIGUOUS | p. 77 |
| March | M1,M2 | M-O10 aggregation across 80 runs | mean; handling non-equilibrium | SILENT | p. 75 |
| March | M1,M2 | M-O11 RNG scheme | any | SILENT | whole text |
| L&F | F1,F2 | F-O1 sync vs async updating | sync; async | AMBIGUOUS | "asynchronous" only for velocity p. 683; Fig. 5 text p. 679 |
| L&F | F1,F2 | F-O2 tie among equal best alters | random; lowest index | SILENT | p. 675, p. 679 |
| L&F | F1,F2 | F-O4 local-search memory | none; memory | SILENT (memory) | p. 675 |
| L&F | F1,F2 | F-O5 reported score r vs r^8 | r; r^8 | AMBIGUOUS | p. 678 vs p. 693, Fig. 4 start ≈0.04 |
| L&F | F1,F2 | F-O6 time indexing | state after t rounds; at round t | AMBIGUOUS | Fig. 4 |
| L&F | F1,F2 | F-O7 converged runs beyond convergence | carry final; drop | AMBIGUOUS | p. 678, Fig. 5 |
| L&F | F2 | F-O8 rewiring procedure | fixed-k; per-edge probability; endpoint choice | AMBIGUOUS/SILENT | p. 681 |
| L&F | F2 | F-O9 added vs rewired shortcuts | rewire; add (Newman–Watts) | AMBIGUOUS | p. 681; App. B "10 added" |
| L&F | F2 | F-O10 network realisation per NK space | fresh; fixed | AMBIGUOUS/SILENT | p. 694 |
| L&F | F1,F2 | F-O13 K partner duplicates/self | w/ replacement; excl. self | SILENT | App. A p. 692 |
| L&F | F1,F2 | F-O14 paired RNG across networks | paired; independent | SILENT | p. 678 |

---

# Counts (this list and the final table)

Specified items are the quoted model elements; open items are the O-numbered choices, including ambiguous ones. (F-O3, F-O11, F-O12 and F-O15 are noted in the body but carry no independent modelling choice, so they are omitted from the table.)

| paper | specified (S) | open (O) |
|---|---|---|
| Levinthal 1997 | 18 | 19 |
| Csaszar & Siggelkow 2010 | 8 | 15 |
| Gavetti & Levinthal 2000 | 6 | 15 |
| March 1991 | 8 | 11 |
| Lazer & Friedman 2007 | 6 | 15 (11 in the table) |

Unconfirmed items: March M-O7 and M-O8 (plotted grids). All approximate figure values are read from page images, not computed.
