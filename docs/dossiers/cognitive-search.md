# Dossier: cognitive (representation-guided) search vs experiential search on rugged landscapes

Status: DRAFT by a search agent. Not approved. Every claim below is either tagged [verified: <url or citation, what was read>] or [unverified: why]. Never state a citation, equation or result you did not read in a source; write "unverified" instead.

Reading notes. GL2000 = Gavetti & Levinthal, ASQ 45(1):113-137 (2000). The Wharton PDF is a scanned image; I OCR'd it (tesseract, 150 dpi), so subscripts/exponents are garbled and figure curves are unreadable. Prose, table-free parameters and the figure captions (N, K, N1) were read; exact curve heights were NOT. GLR2005 = Gavetti, Levinthal & Rivkin, SMJ 26(8):691-712 (2005), read from its text layer (faculty.wharton.upenn.edu/wp-content/uploads/2018/02/Strategy-Making-in-Novel.pdf). CL2016 = Csaszar & Levinthal, SMJ 37(10):2031-2049 (2016): only the abstract was readable (full PDF at deepblue.lib.umich.edu returned HTTP 403).

## 1. Question served
RQ candidate: when does a *simplified, possibly wrong* shared map of the problem (a representation) improve the discovery of good configurations relative to blind local experimentation, and when does adhering to it hurt? Audience: strategy / organization-design researchers (search, cognition, structural inertia). Serves the lab's "organization without predetermined forms" goal only weakly: representation here is a single-agent (or imitated) cognitive device, not a collective organizational form. Its use is as a *search-mechanism axis* (ex-ante guidance vs hill-climbing) and as a selection-pressure test bed. It would be a control/contrast mechanism, not the core organizational one.

## 2. Formulation

### 2.1 Existence of the cited works
- GL2000 exists: ASQ 45(1), March 2000, pp. 113-137 [verified: OCR of the Wharton PDF, header "Administrative Science Quarterly; Mar 2000; 45, 1; pg. 113"; page numbers 114-134 visible; I did not read the end-page number 137].
- GLR2005 exists, SMJ 26(8):691-712, Aug 2005, DOI 10.1002/smj.475 [verified: pdf page headers "Strat. Mgmt. J., 26: 691-712 (2005)"; IDEAS/RePEc listing found by search].
- CL2016 exists: SMJ 37(10):2031-2049, DOI 10.1002/smj.2440 [verified: RePEc/econpapers and Deep Blue listings in search results; abstract only]. Farjoun (2008, SMJ 29(9):1001-1016) is a commentary arguing analogical reasoning is not necessarily superior under an alternative conceptualization [verified: search-result snippet of the IDEAS/RePEc record; I did not read the commentary].

### 2.2 GL2000 model (primary)
- Landscape: Kauffman NK. N binary attributes x_i; contribution f(x_i | K adjacent elements), vector treated circular (example N=10,K=3: 9th element depends on 10th, 1st, 2nd); each of the 2^(K+1) input combinations per attribute gets an independent U[0,1] draw; F(x) = (1/N) * sum_i f_i. An alternative of K *randomly chosen* partners is said to give a similar landscape [verified: OCR pp.118-120 and footnote 4, quoted text].
- Representation: the actor "has a representation that consists of N1 dimensions, N1 < N". Each point in the N1-dim space is assigned the *average fitness of the points in the actual landscape consistent with it* (2^(N-N1) points; OCR reads "2NN" / "2MN'", exponent inferred as N-N1 from the text "there are 2^(N-N1) ... points"). Described as unbiased but a poor predictor of any given point [verified: OCR p.121]. So the representation is a **projection onto a subset of the decision dimensions, with conditional-mean payoff**, not observable characteristics.
- Which dimensions: each organization is "seeded with a randomly assigned set of N1 dimensions" [verified: OCR p.124]. Selection of which N1 is random per firm in the base model; it is later changed by shifting.
- Map to actual policies: one-to-many. The actor picks the argmax of the cognitive landscape (assumed to do so exactly); the other N-N1 bits are filled from existing practices ("defaults") or initial random location; then experiential search over the remaining bits [verified: OCR pp.117-118, 123]. Exactly how defaults are set for the simulated firms in the joint case is not spelled out beyond "randomly assigned location" [unverified: my inference that the N-N1 bits keep the firm's initial random location].
- Experiential search: flip one randomly chosen element of the N-vector; if performance rises, keep, else revert; failed experiments are remembered; after N trials without improvement it stops at a local peak [verified: OCR p.123]. Whether a "one element" trial in the joint case may touch the N1 cognitive bits is *described as a contrast*: Fig 7 compares "constrained" (held at the N1 choice) vs "unconstrained" search [verified: OCR p.126]. Which variant Fig 6 uses is not explicit; the text "explore the remaining N-N1 policy variables experientially" suggests constrained [unverified: inference].
- Selection: mortality probability 1 - F/F_max, with F_max the best fitness *in the current population* (not the landscape max); exiting organizations are replaced by copying a uniformly random survivor [verified: OCR pp.126-127; cited to Wilson & Bossert 1971]. Population 90 = 45 + 45 (two strategies), or 3 x 30; the second group are clones of the first in start location and (if applicable) representation; 100 independent landscapes per result; horizon 50 periods in figures [verified: OCR pp.124, captions].
- Shifting representation (Fig 9-11): random shift = fixed per-period probability, replace one of the N1 dims by one of the N-N1 others; "semi-intelligent" shift = if fitness < 75% of the population max (i.e., 25% below), imitate the representation of one of the leading organizations (top third by fitness); robustness note: top 10 instead of top 30 and thresholds 50% or 85% had "negligible" impact [verified: OCR pp.129-130 + footnote 9]. The random-shift probability value is not stated in the text I read [unverified].
- Dynamic landscape (Fig 11): every 5 periods respecify "a new random draw for the fitness contribution of eight of the ten policy choices" [verified: OCR p.132].

### 2.3 GLR2005 model (primary, a *different* representation construct)
- Hierarchy: P high-level policies, each with D detailed binary choices (D odd); policy bit = majority of its D detailed bits; landscape over P*D bits [verified: p.699].
- Family of 2^X landscapes indexed by X binary *observable industry characteristics*; one is the target, 2^X-1 are potential sources. Contribution of detailed choice i depends on: itself, each other choice in its own policy with prob Kw, each other policy (policy-level bit) with prob Kb, and each observable characteristic j with prob XPROB_j; each distinct combination of influencing factors gets a U[0,1] draw; performance = mean of the P*D contributions [verified: pp.699-702 and Appendix p.712].
- Representation = an *ordered list of observable characteristics* the firm considers important (e.g. "3 2 1"); matching to a source is lexicographic: find accessible source matching target on all listed characteristics, else drop the least important and retry [verified: p.701-702].
- Library: for each source, for each of the 2^P policy configs, survey a fraction DEPTH of consistent detailed configs, record mean performance, keep the best policy config. Analogizer has a random fraction BREADTH of sources; it transfers the source's best policy config to the target, fills detailed bits at random consistent with it, then local search. Orthodox = never leaves the transferred policies; heterodox = free [verified: pp.700-702, Table 1-2].
- Local searcher: random start, considers the P*D single-bit changes, takes "one of the opportunities" if any, else halts [verified: p.701]. Which one (best/random) is not stated [unverified].

### 2.4 CL2016
[verified: abstract only] Formal model of dual search over representations and over policy choices on an NK strategy landscape; a balance of the two search modes improves expected performance and reduces variance; higher representation accuracy can worsen performance under some conditions. Formulation, parameters and the conditions are [unverified: full text not read].

## 3. Concept test (CLAUDE.md rule 2)
- Mathematical: GL2000 representation = a coarse-graining of F onto an N1-subset S: F_S(x_S) = mean over x_{-S} of F(x). Cognitive search = argmax F_S (exact, off-line). GLR2005 representation = a lexicographic similarity metric on tags used to select a stored solution; solution = policy-level (majority-rule quotient) configuration.
- Computational: GL2000 at N=10 is enumerable exactly (1024 points), so F_S, peaks, basins can be computed without sampling. GLR2005 needs a 2^X family with shared influence matrix.
- Theoretical correspondent: Simon bounded rationality / off-line vs on-line evaluation (Lippman & McCall), mental models; analogy (GLR). [verified: GL2000 OCR pp.114-122]
- Observable: fitness trajectory; basin reached; survival share under selection; performance variance (GL reports sd/mean ratios, e.g. 0.099 vs 0.129 at Fig 6).
- Prediction: (a) seeding by F_S argmax lands in better basins than random starts; (b) advantage grows with K and with selection pressure; (c) holding the frame (constraining) beats unconstrained wandering under joint search; (d) changing frame helps in pure-cognitive search and in changing landscapes, hurts in stable landscapes with experiential learning. [verified: GL2000 conclusion, OCR pp.133-134]
- Falsification: replace the grounded F_S by a shuffled map (Sec 6); if advantage persists, grounding is not the source. Also note a confound: cognitive search is granted a *free, exact, exhaustive* off-line evaluation of 2^N1 points, while experiential search is granted one trial per period and a period-count clock; the comparison conflates "representation" with "extra evaluations per period". This is a stated modeling choice [verified: OCR pp.115-117, cognition "off-line"], but a reader could mistake it for an information advantage from the representation itself. Must be decomposed by giving the experiential arm an equal evaluation budget (my proposal, not in the paper).

## 4. Known answers usable as tests
1. K=0: landscape single-peaked, and all simplifications have one peak [verified: GL2000 OCR p.122, Fig 5 text]. Derived by me (not in paper): with K=0, F is additive, so F_S's argmax agrees with the global optimum on S exactly; joint search then reaches the global optimum.
2. N1=N: representation is exact; cognitive peak = global optimum (trivial identity; derived).
3. Peak counts (Fig 5: N=10, average over 100 landscapes, N1 in {3,5,7,9}): real-landscape peaks proliferate with K while cognitive landscapes are "rather insensitive" [verified: qualitative text, OCR pp.121-122]. Curve values not read. In this lab exact peak counts for N=10 are computable by enumeration; expect a monotone rise with K for the real landscape (qualitative only).
4. Joint beats pure experiential early, converges later without selection; with selection, joint search dominates the population (Fig 6, 8; N=10,K=3,N1=3; Fig 8 also K=6 with N1=3 and 6) [verified: text]. No numbers read; do not test against values.
5. Constrained beats unconstrained experiential search after cognitive seeding (Fig 7; sd/mean 0.097 vs 0.181) [verified: caption].
6. With experiential learning present, fixed representation beats shifting ones (Fig 10; sd/mean 0.083, 0.128, 0.120); in the dynamic landscape only "intelligent" shifts compensate, and fitness converges after the shift (Fig 11) [verified: text + caption].
7. GLR2005 Table 3 (long-run advantage over local searcher, Kb=1, Kw=0, DEPTH=1, orthodox, 10,000 firms on 1,000 families, P=D=3, X=4, XPROB=(.5,.5,.5,0)): rep "1 2 3": 0.069, 0.086, 0.111, 0.132, 0.146 for BREADTH 0.10,0.25,0.50,0.75,1.00; rep "4": 0.054, 0.053, 0.056, 0.057, 0.059. Table 4 (DEPTH 0.01..1.00, BREADTH=1): rep "1 2 3": 0.119, 0.141, 0.146, 0.146, 0.146. Table 5 (P=5,D=3 vs P=3,D=5; Kb=1,Kw=0): rep 1 2 3: 0.162 vs 0.109 [verified: pdftotext of tables, pp.704-706]. These are distribution-level targets with sd of mean ~0.001-0.002.
8. GLR2005: with Kb=Kw=0 and heterodox firms both analogizer and local searcher attain the global peak and the long-run differential is exactly zero (only a transient advantage) [verified: p.706-707 and fn 9]. Analogy is strongest at high Kb/low Kw, weak at Kw=1 or Kb=0,Kw=1 [verified: p.707, Fig 4 text].
9. GLR2005: a firm with the irrelevant characteristic "4" still beats the local searcher (false analogy works by chance overlap) [verified: p.703-704]. Good test that a "random representation" null is NOT a zero-effect null here.
10. Hand-computable: N=3, K=0 or N=2,K=1 with integer contributions: enumerate F, F_S, peaks, and verify the cognitive argmax by hand (derive; no source).

## 5. Pitfalls
Critiques and interpretation
- Advantage is partly definitional: cognition evaluates 2^N1 alternatives off-line for free and is assumed to pick the optimum within the representation; experiential search gets one trial per period (Sec 3). Fair comparison requires budget matching [derived].
- The representation is unbiased conditional-mean by construction, i.e. it contains oracle information about F averaged over the landscape. GL2000 admits it is "a particularly crude" but "grounded" map and that a factor-analytic representation could be better [verified: OCR p.121]. A non-grounded (wrong) map is not studied in GL2000; GLR2005 covers wrong dimensions, not wrong values.
- GL2000 results are stated on N=10, K in {3,6}, N1 in {3,6} (captions); generality to larger N is asserted not shown [verified: captions; unverified: any larger-N check].
- Farjoun (2008) commentary argues analogy not necessarily superior under alternative conceptualizations [verified: snippet only; content unverified].
- CL2016 implies "more accurate representation can hurt"; so monotone-in-accuracy reading of GL2000 is not safe [verified: abstract].
- Different meanings of "representation" in GL2000 (subset of decision bits) vs GLR2005 (tags and source matching) vs CL2016 (unverified). Do not merge them.

Ambiguities that a deterministic implementation must pin down (each is unspecified in the text I read)
- Tie-breaking for the argmax of F_S; for which improving neighbour is taken; for lexicographic source matches when several sources tie; when no accessible source matches even one characteristic.
- Whether the "remembered failures" memory is reset after a success (standard reading: reset; text says only "remember which of the local experiments were unsuccessful").
- Whether a replacement organization copies position only or also representation and experiential memory.
- Order of events in a period (search, then mortality, then replacement) and whether F_max is computed before or after search.
- Whether selection acts on F or a rescaled F; F/F_max can be 0 if F_max=0 (degenerate).

Numeric hazards (integer-only deterministic implementation)
- U[0,1] contributions: use integers in [0,M); F = sum of contributions (no division by N). Compare sums, never means. F_S comparisons are valid on sums because each S-point averages the same number 2^(N-N1) of points; keep sums not means to avoid fractions.
- Integer contributions create exact ties that the continuous model has with probability zero; tie-breaking rules then become a modelling choice that can alter basin counts. Use large M (e.g. 2^32 or more) or a documented tie-break rule; test sensitivity.
- Mortality probability 1 - F/F_max: implement as draw r in [0,F_max) and die iff r >= F (exact integer), avoiding floating division. F_max=0 must be handled explicitly.
- Overflow: sums of up to 2^(N-N1) values of size M times N terms; use 64-bit or Python ints with a documented bound; enumeration at N=10 is cheap, N>=30 is not enumerable (F_S unavailable exactly; needs a sampled variant, which changes the mechanism).
- RNG stream isolation: landscape generation, initial positions, shift decisions, experiment choices and replacement draws need separate streams so that clone populations ("45 clones") stay identical at the start; cloning start locations/representations is part of the published design and is a variance-reduction trick, not a detail.
- Landscape lookup: indexing 2^(K+1) tables per attribute with circular neighbours; an off-by-one in the wrap is a known class of error.
- Statistics: the paper averages over 100 landscapes; sd/mean ratios are per-figure quantities, not seeds-level confidence intervals. Report distributions over landscapes and over populations separately.
- GLR2005: influence-matrix sampling with Bernoulli(Kw), Bernoulli(Kb), Bernoulli(XPROB_j) must be done with integer thresholds; the policy-bit majority for even D is undefined (paper requires odd D).

## 6. Null and ablation fit
- No representation (pure experiential): the published baseline; meaningful. [verified]
- Representation only, no experiential search (pure cognitive): embedded in the joint run at period 1 (GL2000 fn 6) [verified]; meaningful.
- Random representation: GL2000 already assigns *random* N1 subsets; because F_S is grounded, any random subset is informative in correlated landscapes. So a random-subset "null" is not a zero-effect null; it is the default arm. Meaningful only as a contrast to an *informed* subset (choose S maximizing variance explained) [verified: random assignment; GLR2005 "4" result]. GLR2005 analogue: rep "4" vs "1 2 3".
- Shuffled map: permute F_S values across the 2^N1 cells (preserves the value distribution, destroys grounding). Meaningful and simple; it is my proposal (not in the papers) and tests whether *grounding* rather than a starting-location perturbation drives the gain. Caveat: its start still is an argmax of a random table, so it is equivalent to a random restart on the N1 bits; compare also against "random start" (= local searcher) to show they coincide.
- Budget-matched experiential arm (extra random off-line samples, or first 2^N1 steps of hill climbing): needed to separate information from evaluation budget. Meaningful; my proposal.
- Selection off (mortality probability 0): the published contrast Fig 6 vs 8; meaningful.
- Constrain vs unconstrain, heterodox vs orthodox, K=0: published ablations.
- No null exists for "cognition" in a mechanism-free sense; each null answers a different sub-claim.

## 7. Translation chain
Biological/behavioural: human mental models and analogical transfer (cited psychology: Halford et al. 1994 limit of working memory to three-way interactions [verified: OCR p.117]) -> abstract: a lossy projection of the payoff function used to pick a start region, followed by local hill-climbing -> organizational construct: strategic frame / template (lean production example), top-down policy guidance, structural inertia when frames are changed -> prediction: advantage of frames grows with interdependence and selection; changing frames is costly when tacit/experiential knowledge exists. Breaks: (i) a single agent with a perfect argmax over its frame is not a group decision; (ii) no communication, no cost to evaluating off-line, no disagreement between members; (iii) the ground-truth payoff function is a random table, so "analogy" between industries exists only through the construction of the influence matrix (GLR); (iv) real strategy changes have costs of reorganization modelled only implicitly as loss of experiential tuning.

## 8. Prior art and novelty
Prior art: GL2000, GLR2005, CL2016 (abstract only), Farjoun 2008 commentary; NK models by Levinthal (1997) and Rivkin & Siggelkow (cited in GLR2005 ref list, not read). No public code for the GL2000 model was searched for [unverified: no code search done]. Do not claim novelty: budget-matched and shuffled-map variants are plausibly known; literature search not done.

## 9. Verdict
BUILD WITH CAVEATS (as a contrast/search-mode plugin, not the core organizational mechanism).
- Smallest first version: GL2000 exactly: N=10, K in {0,3,6}, N1 in {3,6,10}, integer contributions, exact F_S by enumeration, single-bit hill-climber, selection with integer mortality, clones, 100 landscapes; plus the arms: no-representation, shuffled map, budget-matched baseline, selection on/off, constrained/unconstrained. Tests: items 1-2, 10 of Sec 4; compare qualitative signs of items 4-6 only, not numbers.
- GLR2005 is a second, separate module; its Table 3-5 numbers are usable as distributional targets only after the influence-matrix sampling and tie rules are pinned down.
- Conditions: pin every ambiguity in Sec 5 in the config; record tie-break rules; never cite figure curve values.

## 10. Corrections from the second-pass review (see cognitive-search.review.md)
- Every "[verified: OCR]" claim about Gavetti & Levinthal 2000 is unreproducible: the cited Wharton URL is the 2005 paper (Gavetti, Levinthal & Rivkin). Do not use the OCR numbers (e.g. 0.099/0.129) as targets. Treat all GL2000 details as unverified.
- GLR2005 Tables 3-5 have different sample sizes (10,000 firms/1,000 families; 20,000/2,000; 3,000/300); the dossier implies one setup. GLR2005 is the better-supported first target.

## 11. Corrections after reading the papers (2027-01-02; see specs/ and the second-pass review)
- The Gavetti & Levinthal 2000 details are reproducible from the EBSCO copy and the page images (specs/cognitive-group.md): exponent 2^(N-N1), mortality 1-F/Fmax, 45+45 clones, shift threshold 25% below the maximum, 8 of 10 contributions redrawn every 5 periods in the dynamic landscape. Csaszar & Levinthal 2016 is a different design (T-step local search in a representation; N and M not stated). The cognitive advantage in GL2000 is partly a free evaluation budget and is transient without selection.
