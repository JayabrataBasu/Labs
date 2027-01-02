# Spec extract: cognitive search (Gavetti & Levinthal 2000; Csaszar & Levinthal 2016)

Status: extraction for the lab, not approved. Method and conventions:

- Text files: `literature/text/gavetti-levinthal-2000-looking-forward-looking-backward.txt` (GL2000) and `literature/text/csaszar-levinthal-2016-mental-representation.txt` (CL2016). Both read in full, every line, including footnotes, captions, references, appendix and Table A1.
- GL2000 PDF is a 26-page image scan (every page is a 200 ppi JPEG; checked with `pdfimages -list`), so its text is OCR. PDF page p = journal page p+112 (PDF page 1 = journal p.113). Every GL2000 figure page and the pages carrying the formulas/exponents were rendered with `pdftoppm -r 150` and viewed. CL2016 PDF has a real text layer; PDF page p = journal page p+2030; figures 2, 3, 4, 5, 7 were rendered and viewed.
- `QUOTE[...]` lines are copied character for character from the text files (OCR errors included) and verified by `python3 docs/dossiers/check_quotes.py`. Where the OCR is garbled I do not quote the garbled passage; I state the value and tag it `[image-checked]` (I looked at the page image).
- Values read off a plotted curve are my reading by eye, marked `[read from plot, about +-0.01]`; they are not printed numbers. Numbers that are printed in the paper (caption ratios, parameter values) are tagged `[image-checked]`.
- Anything inferred rather than stated is tagged `INFERENCE` and is also listed under NOT SPECIFIED.

---------------------------------------------------------------------------
# PART A. Gavetti & Levinthal (2000), ASQ 45(1):113-137, "Looking Forward and Looking Backward: Cognitive and Experiential Search"
---------------------------------------------------------------------------

Identity and provenance.

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: 113/Administrative Science Quarterly, 45 (2000): 113-137
QUOTE[csaszar-levinthal-2016-mental-representation]: Gavetti G, Levinthal DA. 2000. Looking forward and
QUOTE[csaszar-levinthal-2016-mental-representation]: looking backward: cognitive and experiential search.

## A1. MODEL SPECIFICATION

### A1.1 Landscape (p.118-120) [image-checked]
- N binary attributes, 2^N policies; F = (sum of N contributions)/N.

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: policy is characterized as consisting of N attributes where
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: each attribute can take on two possible values
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: individual contributions divided by N

- Contribution of attribute i depends on its own value and the K "adjacent" elements x_{i+1}..x_{i+K} (page image, p.120, shows the subscripts), so each attribute has 2^(K+1) table entries. The vector is circular (footnote 4: for N=10, K=3 the ninth element depends on the tenth, first, second). The alternative of K randomly chosen other elements is asserted to give "a similar fitness landscape" (Kauffman 1989), not tested.

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: fied as being the K adjacent elements
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: The vector is treated as circular for the
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: the fitness contribution of the nmth ele
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: interaction effects are witfi K randomly
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: alternative formulatton results in a similar

- Each table entry is an independent U[0,1] draw; no functional form restriction.

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: A random number drawn from the uniform distribution from
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: assigned for the case in which there is a 1 as the second ele

- Worked example in the paper: N=10, K=3, policy (1,0,0,1,1,1,0,1,0,0).
- Binary only (footnote 3: generalisation to more values asserted robust, not run).

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: trary finite number ot possible values of

### A1.2 Representation and cognitive search (p.120-123) [image-checked]
- Representation = N1 of the N decision dimensions (N1 < N). Each point of the N1-dimensional space is assigned the average fitness of the 2^(N-N1) actual points consistent with it (exponent confirmed on the page image, p.121 and p.123; the OCR text garbles it at lines 524, 599, 603, 609).

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: actors are assumed to have a representation that consists of
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: equal to the average fitness value of the set of points in the
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: landscape, it is not a particularly good predictor of any given

- Unbiased for the payoff but crude; authors note a factor-analysis representation would be better and that they deliberately use a modest one.

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: sophisticated structure, such as a factor analysis of the actual

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: a reduction in the apparent K vaiue, or perceived degree of

- Which N1 dimensions: each organization is seeded with a randomly assigned set of N1 dimensions. The dimensions are a subset of the N decision bits, not necessarily contiguous (nothing says contiguous; nothing says how the random subset is drawn beyond "randomly assigned").

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: are seeded with a randomly assigned set of NI dimensions

- Cognitive search algorithm: a full optimisation over the representation. The actor is assumed able to find the best action in the simplified space; no search process, no evaluation count, no error is modelled.

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: given a representation of their environment, actors are able
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: Organizations are assumed to choose a policy that their cog
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: Having identified

- Mapping to behaviour is one-to-many: 2^(N-N1) actual policy arrays per cognitive point; indeterminacy "may be resolved" by existing practices as defaults for the N-N1 unspecified bits; then experiment within those 2^(N-N1).

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: ping. More precisely, there are
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: resolved by the use of existing practices as defaults for the
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: With these defaults as a starting point, the organization may

### A1.3 Experiential search (p.123) [image-checked]
- One element of the N-vector varied at a time, chosen at random; keep if performance increases; otherwise revert to the previous point; failed experiments are remembered; after N trials without a new superior alternative the organization stops at a local peak.

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: Experiential search is characterized as a process of local
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: variable that is experimented with is chosen at random. If the
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: new array of policy choices increases performances, it
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: to remember which of the local experiments were unsuc
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: ential search and persists in what is a local peak.

- Local peak definition: no incremental movement improves performance.

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: scape is the number of local peaks within the landscape. A
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: point within the landscape is a local peak if any incremental

### A1.4 Joint search, order of events, constrained vs unconstrained (p.123-126)
- In the joint condition the cognitive choice of the N1 bits is made in period 1 (footnote 6), and then organizations "explore the remaining N-N1 policy variables experientially". Fig 7 contrasts a subpopulation "restricted to sustain this choice of N1 policies" with one that searches all N variables. By the Fig 6 text the joint arm is the constrained variant (INFERENCE from the sentence below, the paper does not label Fig 6 "constrained").

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: reached in period \ is the result of cogni
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: tions then explore the remaining N-N1 policy variables experi
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: is restricted to sustain this choice of N1 policies, while the
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: other subpopulation engages in experiential search over the
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: ulation is included that engages exclusively in experientiai

- Pure cognitive search is not run as a separate arm: it is the period-1 state of the joint arm (footnote 6).

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: In the absence of subsequent
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: experiential search, this same perfor

### A1.5 Design of runs, populations, clones (p.124)
- Results are averages over 100 independent runs; each run has its own landscape with the same N and K but independent seeding. One landscape hosts a whole population of strategies.
- Two contrasted search modes: 90 organizations, 45 per subgroup; the first 45 get random locations and (if cognitive) random N1 sets; the other 45 are clones in position and, where applicable, in N1 set, differing only in search mechanism. Three contrasted modes: 30 per subgroup. [image-checked] The OCR text says "set of 46" at line 682; the page image (p.124) says 45. OCR error.

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: the resuits are based on the average
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: behavior of organizations over 100 independent runs of the
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: scape is specified. Each of these landscapes has the same
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: number of organizations in the population is set at 90, with
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: in one subgroup are assigned a location at random within the
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: zations within the population differ in their search mechanism
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: zations in each subpopulation is set at 30 organizations.
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: the other 45

- The horizon is not stated in the text. All figures have a period axis from 0 to 50 (Fig 11: 0 to 48) [image-checked]. Parameter values by figure (from captions, image-checked): Figs 6, 7, 9, 10, 11: N=10, K=3, N1=3. Fig 5: N=10, K=0..9, N1=3,5,7,9, 100 landscapes. Fig 8 caption says N=10, K=3, N1=3 but the legend shows three curves (K=3,N1=3; K=6,N1=3; K=6,N1=6).

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: Figure 6. Joint cognitive and experiential versus experiential search (N = 10, K =: 3, N I = 3).*
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: Figure 8. Survival rates of cognitive and experiential organizations (N = 10, K = 3, N1 = 3).
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: N = 10, K = 3, Nl = 3     N = 10, K * 6, NI = 3 -*— N = 10. K = 6, Nl = 6
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: Figure 5, which is based on the average number of local
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: peaks over a sample of 100 independent landscapes, indi

### A1.6 Selection / mortality / replacement (p.126-127)
- Mortality probability per organization = 1 - F/F_max, F_max = maximum fitness of an organization in the current population (not the landscape maximum). Exiting organizations are replaced by replicating a randomly chosen organization from the survivors "in that period". Cited to Wilson & Bossert 1971.

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: is 1 - F/F^g^, where F is the focal organism's fitness level,
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: (Wilson and Bossert, 1971
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: need not be the highest possible fitness value in th^e land
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: corresponds to the maximal fitness value
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: tions that exit are replaced by replicating a randomly chosen
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: organization from the population of surviving organizations in
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: that period.

- Fig 8 population is the 90 = 45 cognitive + 45 experiential population; the plotted quantity is the "Proportion of Cognitive Organizations", starting at 0.5 [image-checked].

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: the initial population is seeded with equal numbers of the

### A1.7 Shifting representations (p.127-130)
- Pure cognitive condition: the organization makes a policy choice on its N1 attributes; the other N-N1 variables "are left fixed"; a shift of representation puts a new set of variables under "conscious choice".

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: makes a policy choice based on its understanding of payoffs
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: N1 policy variables are left fixed. With a shift of representa

- Three arms (Fig 9): fixed representation (organizations may differ in their N1 sets); random shifts; semi-intelligent shifts. Random shift: fixed probability per period, independent of performance (value NOT stated anywhere); the new cognition replaces one of the N1 dimensions by one of the N-N1 other dimensions chosen at random.

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: ty of a shift in cognition is unconnected to the organization's
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: performance but is specified as a fixed probability each peri
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: of the N1 dimensions is simply replaced at random by one of

- Semi-intelligent: shift is a deterministic threshold rule on relative fitness, compared with the maximally fit organization in the overall population; the new representation is imitated from "one of the leading organizations". For Fig 9: leading = top third of the population; threshold = 25 percent below the maximally fit organization (i.e. shift if F < 0.75 F_max, INFERENCE of the arithmetic; footnote 9 speaks of "75 percent of the most maximally fit organizations"). Footnote 9 says top 10 instead of top 30, thresholds of 50 or 85 percent have negligible impact (numbers not shown). [image-checked footnote 9]

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: fitness level with the maximally fit organization in the overall
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: the organization's relative performance falls below a fixed
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: imitates the cognition of one of the leading organizations in
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: nizations whose fitness value lies in the top third of the popu
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: performance of the maximally fit organization.
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: ing organizations to be the top 10 organi
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: cognition from 75 percent of the most

- After a shift in the pure-cognitive condition, a new N1 set is evaluated and a distinct set of N1 bits "will be identified"; the other N-N1 bits keep the values from the prior cognition.

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: adopted, then a distinct set of N1 policy parameters will be
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: under the prior cognition. These policies are unlikely to be

- Fig 10 (joint cognition + experience): "the same manner as in figure 9"; the difference is that experiential search is also running.

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: so in the same manner as in the prior analysis of pure cogni
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: engaged in both cognitive-based search and experiential

### A1.8 Dynamic landscape (Fig 11, p.132)
- Every five periods the landscape is perturbed by a new random draw for the contributions of eight of the ten policy choices. Compares shifting vs fixed ("inert") representation; y-axis labelled "Relative fitness" (not defined in the text). [image-checked]

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: landscape. Every five periods, the landscape is perturbed by
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: respecifying a new random draw for the fitness contribution
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: of eight of the ten policy choices.

### A1.9 Conceptual contrasts stated by the authors (on-line vs off-line evaluation)
- Cognition evaluates "off-line" (no need to engage in the activity); experiential search is "on-line"; an experiential process may explore only one alternative at a time, cognition may consider a broad set; the authors treat the on/off-line distinction as dichotomous "for simplicity in modeling".

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: Cognition permits the assessment of alternatives "off-line" (Lipp
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: ward-looking cognitive-based choice processes also tend
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: alternative at a time may be explored, such that alternatives are
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: process may invoke a broad set of alternative actions. Finally,
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: treat it as being dichotomous. We model an off-line, or cogni
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: generally an attractive property. If low-outcome draws can be
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: costlessly discarded, then greater variance in the sample,

## A2. REPORTED RESULTS (each with conditions and page)

All conditions: N=10; averages over 100 landscapes; populations as in A1.5. Values marked [read from plot] are my eye readings of the page images.

R1 (Fig 5, p.122; N=10, 100 landscapes, K=0..9, N1 = 3,5,7,9) [image-checked]. With K=0 the real landscape has one peak and so do all simplifications. The real landscape's mean number of peaks grows roughly as [read from plot, about +-2]: K=1 ~4, K=2 ~8, K=3 ~16, K=5 ~35, K=7 ~61, K=9 ~93. Cognitive landscapes have fewer: at K=9 approximately N1=9 ~52, N1=7 ~17, N1=5 ~5.5, N1=3 ~2.5 (curve identities read from the legend at 300 dpi: thick solid N1=3, thin solid N1=5, dashed with squares N1=7, dash-dot N1=9) [read from plot]. So the N1=9 cognitive landscape at K=9 still has about 56% as many peaks as the real one; the paper's words "rather insensitive to increases in K" fit N1<=7 much better than N1=9. My arithmetic (not the paper's): at K=9=N-1 the landscape is fully random and the expected number of local optima is 2^10/11 = 93.1, which matches the plotted ~93 end point.

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: scape contains a single peak
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: on the actual fitness landscape rapidly proliferates, in con
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: dimensionality (i.e., NI vaiues close to N), are rather insensi

R2 (Fig 6, p.125; N=10, K=3, N1=3; 45+45 with clones) [image-checked].
- Period 0: both arms ~0.50. Joint arm jumps to ~0.545 at period 1 (the cognitive peak), experiential arm ~0.50 at period 1 and then climbs [read from plot]. Illustrative readings: period 10 joint ~0.61, experiential ~0.585; period 20 joint ~0.68, experiential ~0.635; both reach ~0.70-0.705 by period 44-50 (joint arm near 0.705 from about period 30). So: cognition gives an early lead of roughly 0.02-0.04 that closes by period ~45; asymptote (by the end of the plotted horizon) not different.
- Printed in the caption: mean ratio of SD to mean = 0.099 (joint) vs 0.129 (experiential) [image-checked]. What the SD is taken over (organizations, runs, periods) is not stated.
- Text: "Most of the performance enhancement ... comes from the subsequent slow but steady improvement" of experiential search; the initial cognitive period has a "persistent effect"; cognitive peaks tend to lie in superior basins of attraction; as N1 rises toward N the role of experiential search shrinks (stated, not plotted).

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: deviation to mean equals 0.099; for experiential search it equals 0.129.
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: matically enhances the initial adaptive behavior. Organizations
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: Most of the performance enhancement that arises with joint
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: cognitive and experiential search comes from the subsequent
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: an organization toward a local peak in the payoff landscape.
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: tation is crude, cognitive peaks nonetheless tend to lie in
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: tation (NI) increases towards N, the role of
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: experiential search, however, the initial period of cognitive search has a

R3 (Fig 7, p.126; N=10, K=3, N1=3) [image-checked].
- Both arms start from the cognitive N1 choice (~0.54 at period 1). Constrained arm rises to ~0.71 by about period 28 and stays flat. Unconstrained arm is below throughout: ~0.645 at period 20 (constrained ~0.69), ~0.695 at period 50 and still rising [read from plot]. So within the plotted horizon the gap closes to about 0.015 but has not closed.
- Printed ratios: 0.097 (constrained) vs 0.181 (unconstrained) [image-checked].
- Authors' reading: unconstrained organizations "wander much more broadly", some end in an inferior basin.

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: cognitive template wander much more broadly over
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: the landscape than is desirable, some of them sufficiently far
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: cognition and unconstrained
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: experientiai search, it equals 0.181.

R4 (Fig 8, p.128; selection; 45 cognitive + 45 experiential; y = proportion of cognitive organizations, starts 0.5) [image-checked].
- N=10,K=3,N1=3: ~0.645 at period 20, ~0.74 at period 48. N=10,K=6,N1=3: ~0.60 at period 20, ~0.84 at period 48 (dipped slightly below 0.5 around period 2-4). N=10,K=6,N1=6: ~0.90 at period 20, ~0.99 at period 44-48 [read from plot, about +-0.02].
- Text: with selection, cognitive organizations "tend to dominate"; the advantage "is enhanced for landscapes with a higher K" even though a higher K degrades representation fidelity. The paper does not state the K=6 runs' other settings beyond the legend.
- The text never states the K=6 and N1=6 curves as separate experiments; they appear only in the legend.

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: ential search becomes similar in the absence of any selection
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: organizations engaged in cognitive search tend to dominate
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: search over purely experiential search indicated in figures 6 and 8, generated with a land
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: scape with a K value of 3, is enhanced for landscapes with a
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: Increases in K increase the ruggedness of the actu

R5 (Fig 9, p.129; pure cognitive, no experiential search; N=10,K=3,N1=3; 3 x 30) [image-checked].
- Fixed cognition: jumps to ~0.54 at period 1 and is flat (~0.543 to ~0.541) for all 50 periods. Random shifts: climbs from ~0.54 to ~0.587 at period 50, still creeping up. Semi-intelligent: ~0.615-0.62 from about period 10 onward [read from plot].
- Printed ratios: 0.153 (fixed), 0.134 (random), 0.117 (semi-intelligent) [image-checked].
- Mechanism offered: without experiential learning, a fixed cognition has no basis to move; shifting yields "sequential allocation of attention to different facets of the true landscape". Caveat from the paper itself: this works because "the fitness landscape is correlated"; with an uncorrelated landscape there is "no carryover".

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: Fixed            Random change in            , Semi intelligent change in
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: For fixed cognition, the average ratio of standard deviation to mean equals 0.153; for
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: tive frameworks effectively results in a sequential allocation
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: scape, there is no carryover in the intelligence of choices

R6 (Fig 10, p.131; joint cognition + experiential search; shifting vs fixed; N=10,K=3,N1=3) [image-checked].
- Fixed representation: ~0.545 at period 1, rising to ~0.71 by about period 30. Random and semi-intelligent shifting: both ~0.60-0.61 from about period 10 on and flat (semi-intelligent slightly above random for periods 3-8, ~0.59 vs ~0.575) [read from plot]. So fixed beats shifting by about 0.10 at the end.
- Printed ratios: 0.083 (fixed), 0.128 (random), 0.120 (semi-intelligent) [image-checked].
- Text: fixed "now has substantially superior performance"; sequential attention "leads to the organization foregoing considerable experiential wisdom that more than offsets such gains".

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: For fixed representation, the average ratio of standard deviation to mean
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: fitness value is 0.083; for random change in representation, it is 0.128; for
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: representation now has substantially superior performance.
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: leads to the organization foregoing considerable experiential

R7 (Fig 11, p.132; dynamic landscape) [image-checked].
- The plotted quantity is "Relative fitness" (random-change/inert and intelligent-change/inert series; the text never defines the ratio, so INFERENCE: shifting-arm fitness divided by fixed-arm fitness). Values range about 0.98-1.04; the intelligent series spikes to ~1.03-1.04 right after landscape changes and decays, the random series spikes to ~1.01 and mostly stays below 1 [read from plot]. The text: after a change only informed shifts are useful enough to compensate; later the two converge.

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: tal change, the relative performance of organizations that
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: informed shifts in representations are sufficiently useful to
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: compensate for the loss of experiential wisdom. Subsequent
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: organizations with fixed cognitive representations and those

R8 (Discussion, qualitative) - claims not backed by a separate figure: cognition seeding and constraining experiential learning, advantage accentuated on more rugged landscapes; shift of representation costly with high interdependence; reorganization loss consistent with Amburgey et al. (1993).

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: riential learning. This advantage is reflected in both asymptot
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: ic performance levels (figure 6) and. more strongly, survival


QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: increase in the risk of organizational mortality. This behavior

Note a tension between R2 and the Discussion: the Discussion says the advantage shows in "asymptotic performance levels (figure 6)", whereas on the Fig 6 image both curves reach the same ~0.705 by period ~45-50 (the text on p.126 itself says "pure experiential learning approaches the performance of the joint cognitive and experiential search process"). Only the transient and survival differ.

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: Although pure experiential
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: learning approaches the performance of the joint cognitive

## A3. NOT SPECIFIED (what a re-implementer would have to invent)

1. N1 subset draw: "randomly assigned" but uniform over all C(N,N1) subsets is not stated; whether the same subset is used by all members of an experiment arm (clone rule covers only the two-arm design).
2. Tie-breaking for the argmax on the cognitive landscape and for "increases performance" in experiential search: no rule stated (with continuous U[0,1] draws ties have probability zero, so none is needed in exact arithmetic, but any discretised implementation needs one).
3. How the N-N1 non-cognitive bits are set at the moment of the cognitive choice: the text says existing practices serve as defaults; in the simulation this presumably is the random initial location (INFERENCE; not stated).
4. Whether, in the experiential phase of the joint arm, trials are drawn over N-N1 bits only (constrained) and the stop criterion is then N-N1 failures rather than N ("after N trials"); not stated. Whether the failure memory is reset after a success is not stated; "remember which of the local experiments were unsuccessful" is ambiguous (per-position vs global).
5. Number of periods (figures end at 50; text never says "50"); order of events within a period (cognitive choice, trial, mortality, replacement, shift decisions); whether F_max is computed before or after the period's search; whether mortality applies in period 1.
6. Whether a replacement organization copies only position, or also representation, type (cognitive vs experiential), and experiential memory; whether the replacement for a dead organization can be a clone of a survivor of the other type (it must be, for Fig 8's proportion to move, but the text says only "replicating a randomly chosen organization").
7. Probability of a random representation shift per period (value never stated). Whether a shift triggers an immediate re-optimisation of the new N1 bits and whether that move is accepted unconditionally (text says a distinct set of N1 parameters "will be identified"). In the joint case whether experiential memory/halting is reset after a shift.
8. "Overall population" for the semi-intelligent rule in Fig 9/10: the three subpopulations (30 each) or only the same arm; "top third" and "top 30" in fn 9 are consistent with a population of 90 (all three arms) but this is INFERENCE.
9. Fig 11: which 8 of the 10 attributes are redrawn (random each time or fixed), whether the fixed and shifting arms see the same landscape path, definition of "relative fitness", whether the N1 set is re-chosen at environmental change. Periods shown 0-48.
10. What the reported "average ratio of standard deviation to mean" is computed over (organizations within a run, runs, or time) and whether it is the mean over periods of the per-period ratio.
11. How local peaks in Fig 5 are counted on cognitive landscapes (neighbourhood = one-bit flips in the N1 space is INFERENCE).
12. Random number generation, seeds, code: none given. No standard errors or confidence intervals for any curve.
13. Which seed-level correlation exists between the two arms' landscapes: both arms share one landscape per run (stated), and clones share start positions (stated).

## A4. AUTHORS' STATED LIMITATIONS

- The representations are "stylized and atheoretic", "a simple, mechanical mapping"; no inferential process or testing of the representation; only poor performance prompts search for new representations.
- No modelling of intraorganizational cognitive processes (conflict, persuasion).
- Fn 5: no deformation of the landscape by density of organizations; selection includes only diffuse competition through relative fitness.
- Fn 1: population-level learning and vicarious learning ignored at first (the shift analysis later uses imitation of representations).
- Qualitative claims on K-robustness and multi-valued attributes are asserted, not shown.

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: not model an explicit inferential process and the testing of
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: They are a simple, mechanical mapping from a high
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: A final limitation of the current analysts, and correspondingly
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: the deformation ol the landscape as a
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: For the moment, we are ignoring issues

---------------------------------------------------------------------------
# PART B. Csaszar & Levinthal (2016), SMJ 37(10):2031-2049, "Mental representation and the discovery of new strategies"
---------------------------------------------------------------------------

QUOTE[csaszar-levinthal-2016-mental-representation]: Strat. Mgmt. J., 37: 2031–2049 (2016)
QUOTE[csaszar-levinthal-2016-mental-representation]: MENTAL REPRESENTATION AND THE DISCOVERY

## B1. MODEL SPECIFICATION

### B1.1 Task environment (p.2037, Appendix p.2048-2049)
- A product is p in {0,1}^N (N binary policies). There are M performance dimensions, each an independent NK landscape with the same N and K. Profit is a weighted sum of the M dimension values. Weights decline geometrically by the parameter w, 0 < w <= 1 (worked example: M=3, w=0.5 gives 0.5, 0.25, 0.125). Dimension i has weight w^i, i = 1..M (INFERENCE from the example; the Appendix writes w_i without the formula). The ordering of relevance is not known to the actor (footnote 12). Profit is not normalised by M or by sum of weights in the equation; performance is later rescaled (see B1.5). The text calls profit a "weighted average" while the Appendix equation is a plain weighted sum (no division); I did not see a normalisation in either place.

QUOTE[csaszar-levinthal-2016-mental-representation]: A product p is described by N binary policy choices
QUOTE[csaszar-levinthal-2016-mental-representation]: Each of the M performance dimen
QUOTE[csaszar-levinthal-2016-mental-representation]: sions of product p is defined as an independent NK
QUOTE[csaszar-levinthal-2016-mental-representation]: NK landscapes (all of size N and complexity K).
QUOTE[csaszar-levinthal-2016-mental-representation]: The profits of the product p are defined as a
QUOTE[csaszar-levinthal-2016-mental-representation]: weighted average of its performance dimensions;
QUOTE[csaszar-levinthal-2016-mental-representation]: importance of the performance dimensions.12
QUOTE[csaszar-levinthal-2016-mental-representation]: dimension would have a weight
QUOTE[csaszar-levinthal-2016-mental-representation]: of 0.5, the second most important a weight of 0.25
QUOTE[csaszar-levinthal-2016-mental-representation]: index i, this ordering is not known to the actors and so does not
QUOTE[csaszar-levinthal-2016-mental-representation]: cies (1, 0, 1) map to fitnesses 0.9 and 0.4, where

- The contribution function c_i^j(p_j; K other elements of p) defines dimension i's NK table; which K other policies interact (adjacent vs random) and the contribution distribution are not stated (the text says only "Levinthal (1997)" and "K other elements").

QUOTE[csaszar-levinthal-2016-mental-representation]: for i in {1, … , M} .
QUOTE[csaszar-levinthal-2016-mental-representation]: that model with multiple performance dimensions

### B1.2 Representation (p.2037, Appendix)
- The representation is the binary vector d of size M with M' ones: the manager is aware of only M' of the M performance dimensions; perceived profit pi'(p,d) = sum over dimensions with d_i = 1 of w_i f_i(p), using the true weights (footnote 13: inaccurate weights were tried, "not reported", no qualitative change). Decisions are made on pi'; actual performance is pi. Representation accuracy = how many of the M' chosen dimensions are among the M' most important (Fig 4).

QUOTE[csaszar-levinthal-2016-mental-representation]: which we denote
QUOTE[csaszar-levinthal-2016-mental-representation]: aware of only M ′ of the M performance dimensions
QUOTE[csaszar-levinthal-2016-mental-representation]: incomplete version of the previous equation; that
QUOTE[csaszar-levinthal-2016-mental-representation]: is, her representation accounts for only M ′ out of
QUOTE[csaszar-levinthal-2016-mental-representation]: Here, d is a binary vector of size M, with 1s mark
QUOTE[csaszar-levinthal-2016-mental-representation]: inaccurate weights. Adding this extra source of inaccuracy to the


### B1.3 Search process (p.2037-2038, Appendix p.2049)
- Each time step one neighbour is evaluated. With probability e_p a single policy bit of p is flipped (how it is chosen is not stated); with probability e_d = 1 - e_p the representation changes: one dimension bit of d is switched on and another switched off (M' constant). The move is accepted if the perceived fitness pi' of the neighbour is greater than that of the current position (strict). Search radius and number of alternatives per step equal 1 (after Rivkin & Siggelkow 2003). The process runs for T periods. Only after the T periods is real performance pi(p) realised ("launch"); search never sees pi.
- Uniform random choice of the flipped bit(s) would be an INFERENCE; the text does not say how they are chosen.

QUOTE[csaszar-levinthal-2016-mental-representation]: ager explores a neighboring position. If exploring
QUOTE[csaszar-levinthal-2016-mental-representation]: policy choices, the manager will “flip” a single bit
QUOTE[csaszar-levinthal-2016-mental-representation]: of d and flip off some other bit of d while keep
QUOTE[csaszar-levinthal-2016-mental-representation]: If the perceived fitness of the position being
QUOTE[csaszar-levinthal-2016-mental-representation]: explored is greater than the perceived fitness of the
QUOTE[csaszar-levinthal-2016-mental-representation]: described by a search radius and number of alterna
QUOTE[csaszar-levinthal-2016-mental-representation]: tives considered equal to 1.
QUOTE[csaszar-levinthal-2016-mental-representation]: changes one policy with probability ep or flips a
QUOTE[csaszar-levinthal-2016-mental-representation]: continues for T periods or time steps, where we
QUOTE[csaszar-levinthal-2016-mental-representation]: real performance (i.e., 𝜋(p) be known. Thus, a man
QUOTE[csaszar-levinthal-2016-mental-representation]: We model search
QUOTE[csaszar-levinthal-2016-mental-representation]: effort as a limited resource, so more search among

- Cognition's evaluation budget: the evaluation of every candidate is off-line and costs one time step (the budget is T steps, each step one neighbour). There is no free exhaustive argmax; this is a budgeted local search on pi'. Search effort between policies and dimensions is a "limited resource".

QUOTE[csaszar-levinthal-2016-mental-representation]: time available to search for policies.
QUOTE[csaszar-levinthal-2016-mental-representation]: require the manager’s time.
QUOTE[csaszar-levinthal-2016-mental-representation]: cognitive capacity, when exploring
QUOTE[csaszar-levinthal-2016-mental-representation]: dimensions, the manager will add one dimension

### B1.4 Parameters used (from figures and text)
- Manager: e_p in [0,1] (Fig 7 steps of 0.1; Figs 2 and 3 use values 0.5, 0.9, and a sweep; Fig 5 uses 0.8); M' from 1 to 9 on the Fig 5 axis, with M'=1, 4, 7 in Fig 7 and M'=4 in Figs 2-4; T: 10 ("short run"), 100 ("medium run"), up to 2000 (Fig 4); and the Fig 2 axis 0-100.
- Environment: w in {0.5, 0.8, 1} (Figs 5, 2-4, 7); K in {1, 3, 7} (Figs 3, 5), K=3 in Figs 2, 4, 7.
- N and M are NOT stated anywhere in the text or Table A1. INFERENCE (mine): M = 9. Evidence: the x-axis of Fig 5 runs to M'=9 and the text says "the least significant dimension in Figure 5(a) has a weight of 0.002 (= 0.5^9)" (0.5^9 = 0.00195); Fig 4's e_p=1 curve sits at ~45% correct, and 4/9 = 44.4% is the chance level for choosing 4 of 9 at random (page image p.2040). Not proven; no N can be inferred.
- Table A1 lists the parameters N, M, K, w, M', e_p, T; it gives no values.

QUOTE[csaszar-levinthal-2016-mental-representation]: Figure 5(a) has a weight of 0.002 (= 0.59 ), a value
QUOTE[csaszar-levinthal-2016-mental-representation]: Copyright © 2015 John Wiley & Sons, Ltd.
QUOTE[csaszar-levinthal-2016-mental-representation]: M Number of performance dimensions
QUOTE[csaszar-levinthal-2016-mental-representation]: N Number of policy choices
QUOTE[csaszar-levinthal-2016-mental-representation]: ep Search effort in policy space
QUOTE[csaszar-levinthal-2016-mental-representation]: Cognitive limit (i.e., dimensionality of the mental
QUOTE[csaszar-levinthal-2016-mental-representation]: and T = 100 in panels [a] and [b], respectively). The dots (•) mark
QUOTE[csaszar-levinthal-2016-mental-representation]: strategy ep (which is varied along each curve from 0 to 1
QUOTE[csaszar-levinthal-2016-mental-representation]: in a representative scenario (w = 0.8,

### B1.5 Replication and normalisation (p.2038, 2043)
- 50,000 simulations per scenario; the reported number is the average. Performance is "scaled so that the global minimum performance is 0 and the global maximum is 1" (how the global extrema are determined is not said). "All reported results are statistically significant at the one percent level" (no test named). Performance heterogeneity = SD of pi_{i,t} across 50,000 firms identical except landscape and random search choices (footnote 9).

QUOTE[csaszar-levinthal-2016-mental-representation]: we run
QUOTE[csaszar-levinthal-2016-mental-representation]: 50,000 simulations per scenario (i.e., per combi
QUOTE[csaszar-levinthal-2016-mental-representation]: imum performance is 0 and the global maximum
QUOTE[csaszar-levinthal-2016-mental-representation]: statistically significant at the one percent level.
QUOTE[csaszar-levinthal-2016-mental-representation]: 𝜋 i,t across i for a fixed t. Results are derived from analyzing
QUOTE[csaszar-levinthal-2016-mental-representation]: 50,000 simulated firms that are identical in every respect (i.e., of

### B1.6 Initial conditions
Not stated in the text. Fig 3 at e_p=0 and Fig 2/3 at T=0 show performance 0.50, Fig 4 at e_p=1 shows ~45% correct dimensions and the text says e_p=0 heterogeneity equals "heterogeneity in initial policies". INFERENCE: initial policies and initial representation are random (uniform). Not stated.

QUOTE[csaszar-levinthal-2016-mental-representation]: performance will have as much heterogeneity
QUOTE[csaszar-levinthal-2016-mental-representation]: as there is heterogeneity in initial policies). At
QUOTE[csaszar-levinthal-2016-mental-representation]: whereas the ep = 1 firms can at least experiment

## B2. REPORTED RESULTS

All results: single agent, off-line search on pi', real pi evaluated once at T; no experiential arm, no population, no selection, no mortality. Curve values are read from the page images [read from plot, about +-0.01].

B-R1 (Fig 2, p.2038; w=0.8, M'=4, K=3) [image-checked]. Performance starts at 0.50 at T=0. e_p=0.9 is higher at short T, e_p=0.5 overtakes at about T=30; at T=100: e_p=0.5 ~0.835, e_p=0.9 ~0.815. Text: "T < 30" favours policy emphasis; "T >= 30" favours the lower e_p. Explanation offered: searching the representation is "no worse than random search" as long as it "has some resemblance to reality".

QUOTE[csaszar-levinthal-2016-mental-representation]: In the short run (i.e.,
QUOTE[csaszar-levinthal-2016-mental-representation]: T < 30 periods), the search strategy that places more
QUOTE[csaszar-levinthal-2016-mental-representation]: (i.e., when T ≥ 30). The reason is that, if there is not
QUOTE[csaszar-levinthal-2016-mental-representation]: tal representation has some resemblance to reality,
QUOTE[csaszar-levinthal-2016-mental-representation]: than 50-50 chance of increasing performance. This

B-R2 (Fig 3, p.2039; w=0.8, M'=4) [image-checked]. (a) T=10: performance increases with e_p; at e_p=1 K=1 ~0.70, K=3 ~0.69, K=7 ~0.66; e_p=0 gives 0.50 (policies never change); the optimum e_p* is at or near 1 (K=7's optimum slightly below 1, ~0.95). (b) T=100: inverted U. Peaks: K=1 ~0.865 at e_p ~0.73, K=3 ~0.81 at ~0.7, K=7 ~0.745 at ~0.67; at e_p=1: ~0.79, ~0.75, ~0.69; at e_p=0: 0.50. Higher K lowers performance; e_p* moves left as K rises.

QUOTE[csaszar-levinthal-2016-mental-representation]: in the longer
QUOTE[csaszar-levinthal-2016-mental-representation]: an inverted U-shape with respect to ep . We have
QUOTE[csaszar-levinthal-2016-mental-representation]: for less search over policies (i.e., e∗p moves to the
QUOTE[csaszar-levinthal-2016-mental-representation]: jump” in a traditional NK landscape (Levinthal,

B-R3 (Fig 4, p.2040; w=0.8, M'=4, K=3; T up to 2000) [image-checked]. Percentage of the M' chosen dimensions that are among the M' truly most important: e_p=0.5 and e_p=0.9 converge to ~87-88% (e_p=0.9 slower), e_p=0 plateaus lower at ~82%, e_p=1 stays at ~45% (no change). Text: for T>1000 all but the two extreme strategies converge.

QUOTE[csaszar-levinthal-2016-mental-representation]: (T > 1000), the performance of all but the two
QUOTE[csaszar-levinthal-2016-mental-representation]: less effective at identifying a representation’s
QUOTE[csaszar-levinthal-2016-mental-representation]: representation is tested on just one unchanging set

B-R4 (Fig 5, p.2041; e_p=0.8, T=100) [image-checked]. (a) w=0.5: inverted U in M': K=1 peaks ~0.97 at M'=7 (0.815 at M'=1), K=3 peaks ~0.90 at M'=7 (0.78 at M'=1), K=7 peaks ~0.815 at M'=6 (0.72 at M'=1); at M'=9 these are ~0.96, ~0.89, ~0.80. (b) w=1: monotone rising; M'=1 ~0.64/0.62/0.60 (K=1/3/7) to M'=9 ~0.965/0.89/0.80. Footnote 8: with the other parameters fixed, w below 0.7 gives an inverted U, above 0.7 monotone.

QUOTE[csaszar-levinthal-2016-mental-representation]: panel (a) maximal performance happens at an inter
QUOTE[csaszar-levinthal-2016-mental-representation]: any value of w
QUOTE[csaszar-levinthal-2016-mental-representation]: below 0.7 produces an inverted U-shape (i.e., akin to panel [a]),
QUOTE[csaszar-levinthal-2016-mental-representation]: while any value above that threshold produces a monotonically
QUOTE[csaszar-levinthal-2016-mental-representation]: more dimensions into account is more accurate,
QUOTE[csaszar-levinthal-2016-mental-representation]: Accuracy is
QUOTE[csaszar-levinthal-2016-mental-representation]: less important than searchability if the strategic

B-R5 (Fig 7, p.2043; K=3, w=0.8, T=100; e_p 0 to 1 in steps of 0.1; M' = 1, 4, 7) [image-checked]. Performance vs heterogeneity (SD across firms), 11 points per curve. All curves start at e_p=0 at performance 0.50 and heterogeneity ~0.193 (shared point). Labelled e_p=1 end points (read from a 300 dpi crop, about +-0.005): M'=1 at (0.61, 0.195); M'=4 at (0.75, 0.167); M'=7 at (0.845, 0.131). The curves then run back to a best cluster at intermediate e_p: M'=1 near (0.69, 0.176), M'=4 near (0.84, 0.134), M'=7 near (0.88, 0.113). So along each curve heterogeneity falls then rises again as e_p goes 0 to 1 (U-shape, matching the text) and performance is highest at intermediate e_p, not at e_p=1. Points lie roughly along a line of slope -45 degrees. The text offers this as an explanation of the Bowman risk-return paradox.

QUOTE[csaszar-levinthal-2016-mental-representation]: performance heterogeneity exhibits a U-shape
QUOTE[csaszar-levinthal-2016-mental-representation]: along a –45∘ line. In practice, this means that
QUOTE[csaszar-levinthal-2016-mental-representation]: Bowman paradox may emerge

B-R6 (summary claims, Discussion p.2044-2045, no new simulation): balance helps only if there is enough time; less accurate representations can be preferable when w is low; balanced search lowers variance; search over representations acts like a long jump.

QUOTE[csaszar-levinthal-2016-mental-representation]: is worthwhile only if enough time remains to find
QUOTE[csaszar-levinthal-2016-mental-representation]: accurate mental representations are more difficult
QUOTE[csaszar-levinthal-2016-mental-representation]: to search. Hence, a representation’s optimal level

## B3. NOT SPECIFIED

1. N (number of policies) and M (number of performance dimensions): never given. M=9 is my inference (B1.4); N has no evidence.
2. Which K policies interact with each policy (adjacent, circular or random); the distribution of contributions (U[0,1] presumed by the reference to Levinthal 1997); how the 50,000 landscapes are seeded.
3. Initial policy vector and initial d: random is inferred from plotted baselines (performance 0.50, 45% accuracy), not stated. Whether the M dimension landscapes are independent per firm.
4. How the policy bit to flip and the dimension bits to switch on/off are selected (uniform at random is the natural reading; not stated). Whether the "switch on" dimension must be currently off and the "switch off" dimension currently on (implied by M' constant).
5. Tie rule (only "greater than" is stated); rule when perceived fitness is equal.
6. The perceived fitness of the current position after a dimension swap: the manager compares pi'(p,d') with pi'(p,d), which are sums over different dimension sets; the text does not address the scale incommensurability (sum over more/less relevant dimensions) or whether pi' is recomputed. If the contributions are non-negative (the contribution distribution is not stated), the comparison is between partial sums over different dimension subsets at the same p.
7. How "global minimum" and "global maximum" performance used for rescaling are determined (per landscape by enumeration, over all runs?); with N large enumeration is impossible so presumably sampled. N unknown.
8. Whether T counts evaluations or accepted moves (the appendix says "at each time step" one neighbour is explored, so T counts evaluations).
9. Reported dispersion: only heterogeneity SD in Fig 7; no standard errors elsewhere; "significant at the one percent level" without a named test.
10. The conditions of the unreported robustness variants (inaccurate weights, footnote 13; "models not reported here but available from the authors upon request").
11. No code or seeds.

## B4. AUTHORS' STATED LIMITATIONS / SCOPE

- "Because there are so many elements that can affect a model of mental representation and search, our aim will not be to produce an exhaustive list..."; the model is a "minimal set".
- The long-run (T >= 1000) equifinality has "little relevance in practice", so the analysis focuses on T=10 and T=100; results "not qualitatively sensitive to the exact values used for T" (footnote 7).
- Representations are restricted to a subset of the performance dimensions with correct weights; inaccurate weights are mentioned as not reported.
- Future work: circumstances that trigger managers to change representations; whether some managers are systematically better at picking representations; aggregation of individual opinions.
- Scope relative to GL2000: CL2016 says GL2000's structure precludes asking about intrinsically better or worse representations (see B5); it does not say what CL2016's own structure precludes.

QUOTE[csaszar-levinthal-2016-mental-representation]: Because there are so many elements that can
QUOTE[csaszar-levinthal-2016-mental-representation]: affect a model of mental representation and search,
QUOTE[csaszar-levinthal-2016-mental-representation]: our aim will not be to produce an exhaustive list of
QUOTE[csaszar-levinthal-2016-mental-representation]: The results are not qualitatively sensitive to the exact values
QUOTE[csaszar-levinthal-2016-mental-representation]: they have little rele
QUOTE[csaszar-levinthal-2016-mental-representation]: circumstances that trigger managers to change
QUOTE[csaszar-levinthal-2016-mental-representation]: representation in strategy can be furthered.

## B5. How CL2016 itself characterises GL2000 (relevant for the comparison)

QUOTE[csaszar-levinthal-2016-mental-representation]: Gavetti and Levinthal (2000) consider the role
QUOTE[csaszar-levinthal-2016-mental-representation]: of cognitive representations in guiding the search
QUOTE[csaszar-levinthal-2016-mental-representation]: intrinsically better or worse representations (the
QUOTE[csaszar-levinthal-2016-mental-representation]: representations they consider are aggregates of a
QUOTE[csaszar-levinthal-2016-mental-representation]: given NK landscape that do not exhibit system
QUOTE[csaszar-levinthal-2016-mental-representation]: which actors are aware of only a subset of the policies (N ′ < N)
QUOTE[csaszar-levinthal-2016-mental-representation]: and there is only one performance dimension. In contrast, we
QUOTE[csaszar-levinthal-2016-mental-representation]: only a subset (M ′ < M) are known to the actors.

---------------------------------------------------------------------------
# PART C. COMPARISON with docs/dossiers/cognitive-search.md, cognitive-search.review.md, nk-landscape-search.md
---------------------------------------------------------------------------

Labels: CONFIRMED, CONTRADICTED, PARTLY (confirmed with a correction), CANNOT SETTLE. All GL2000 entries are now reproducible from the named text file plus the page images.

## C1. The GL2000 details the review called unreproducible (review rows 5-8)

| # | Dossier / review claim | Verdict | Evidence |
|---|---|---|---|
| 5 | Representation = N1 of N dimensions, conditional mean over 2^(N-N1), random subset per firm | CONFIRMED | A1.2; exponent image-checked on p.121 and p.123 (OCR garbles it) |
| 6a | NK circular, K adjacent, experiential rule, pop 90 = 45+45, 100 landscapes | CONFIRMED | A1.1, A1.3, A1.5 |
| 6b | mortality 1 - F/Fmax, Fmax = population max, replacement by random survivor | CONFIRMED | A1.6 |
| 6c | shift rules 75% / top third; dynamic landscape every 5 periods, 8 of 10 | CONFIRMED | A1.7, A1.8; the dossier's "75% of max" is my arithmetic from "25 percent below"; footnote 9 itself says "75 percent" |
| 6d | "horizon 50 periods" (dossier Sec 2.2 claims it from captions) | PARTLY | no caption or sentence states 50; it is the x-axis range of the figures (Fig 11: 48) [image-checked] |
| 6e | "random-shift probability value not stated" | CONFIRMED (still unspecified) | A3.7 |
| 7 | caption ratios 0.099/0.129 (Fig 6), 0.097/0.181 (Fig 7), 0.083/0.128/0.120 (Fig 10) | CONFIRMED, image-checked | exact; additionally Fig 9: 0.153/0.134/0.117 (dossier did not list). Meaning of the SD still undefined (A3.10), so not a usable target without a definition |
| 8 | Halford et al. 1994, Wilson & Bossert 1971 cites | CONFIRMED | quotes below |

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: Halford et al. (1994) found that the most complex
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: of the maximally fit organism in
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: ture (Johnson-Laird, 1983; Halford et al., 1994) and work on

Review correction 1 (the dossier cited the Wharton URL, which is GLR2005, not GL2000). Not testable from these two papers (that is about provenance of the earlier OCR); what can be said: the GL2000 content the dossier reported is now checked against a named file and matches in every item above except the horizon and the OCR exponents.

## C2. Dossier claims about GL2000 that are CONFIRMED, CONTRADICTED, or CANNOT BE SETTLED

1. "Experiential search: flip one randomly chosen element, keep if better, remembered failures, stops after N trials." CONFIRMED (A1.3). Unsettled: reset of the memory after success; the stopping count for the constrained joint arm (N-N1?) (A3.4).
2. "Which variant Fig 6 uses is not explicit; text suggests constrained." CONFIRMED as a reading: the Fig 6 discussion says organizations "explore the remaining N-N1 policy variables" after the cognitive choice; Fig 7 separately contrasts constrained vs unconstrained. The paper never labels Fig 6 as constrained (A1.4).
3. "Defaults: N-N1 bits keep the firm's initial random location [unverified inference]." CANNOT SETTLE. The text says existing practices as defaults and that organizations start at random locations, but the link is not made explicit (A3.3).
4. "Landscape: each table entry U[0,1]; alternative K random partners gives a similar landscape." CONFIRMED (A1.1). Nothing tests that assertion.
5. "Exiting organizations replaced by copying a random survivor." CONFIRMED (A1.6); whether the copy keeps the representation and type is not stated.
6. "Dynamic landscape: eight of ten" CONFIRMED; which eight and the relative-fitness definition are not given (A3.9).
7. "Fig 6/8: joint beats pure experiential early, converges later without selection; with selection joint dominates" CONFIRMED and now quantified (R2, R4). Correction: the Discussion claims the advantage shows in "asymptotic performance levels (figure 6)" but the plotted curves converge (R8 note).
8. "Fig 7: constrained beats unconstrained" CONFIRMED (R3); the unconstrained arm has not converged at period 50, so whether the asymptotic gap is zero is CANNOT SETTLE.
9. "Fig 10: fixed beats shifting when experiential learning is present" CONFIRMED with size (~0.71 vs ~0.61). "Fig 11: only intelligent shifts compensate and fitness converges after the shift" CONFIRMED (R7).
10. "Fig 8 includes K=6 with N1=3 and 6" CONFIRMED by legend; the caption lists only K=3, N1=3 (internal inconsistency in the paper, image-checked).
11. "Known answer 1: K=0 single-peaked, simplifications too" CONFIRMED (R1 quote). My derived statement that argmax F_S equals the global optimum restricted to S at K=0 is not in the paper; CANNOT SETTLE from these papers.
12. "Known answer 3: peak counts rise with K while cognitive landscapes are insensitive (N=10, 100 landscapes, N1 in {3,5,7,9})" PARTLY: confirmed for N1=3,5,7 (about 2.5, 5.5, 17 peaks at K=9 versus ~93 real), but the N1=9 curve rises to ~52 at K=9 (clearly not insensitive); the paper's text claims insensitivity "even" for N1 close to N, which its own Fig 5 does not support at N1=9. Plotted values are in R1 (plot readings).
13. "GL2000 results are stated on N=10, K in {3,6}, N1 in {3,6}; generality to larger N asserted not shown" CONFIRMED: every result is N=10 (no larger N run in the paper).

## C3. The "cognition gets a free evaluation budget" point (dossier Sec 3 confound)

Dossier claim: in GL2000 cognitive search is "granted a free, exact, exhaustive off-line evaluation of 2^N1 points" while experiential search gets one trial per period; the comparison conflates representation with extra evaluations per period; a budget-matched arm is the proposed decomposition.

- CONFIRMED as a description of the design. The cognitive arm's whole optimisation happens in period 1 (fn 6 quote above) and is assumed exact within the representation (A1.2 quote "actors are able"); experiential search is "one element varied at a time". The authors state the contrast themselves as a virtue: cognition is broad, experience narrow.

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: taneously, but misspecified in that these alternatives are eval
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: enables actors to explore only a small set of alternatives at a
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: Cognitive search is broad in that it considers a wide array of alternatives simul

- PARTLY: "free" is an interpretation. The paper models no cost, time or error for the off-line evaluation (no such parameter exists), and it frames speed as the channel through which selection favours cognition ("making more critical the speed at which superior alternatives are identified"). The paper contains no evaluation count, no budget-matched experiential arm and no statement that the two arms have equal evaluations. So the dossier's concern is not answered by GL2000; it is also not contradicted.

QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: tion process. Selection pressures exacerbate the advantages
QUOTE[gavetti-levinthal-2000-looking-forward-looking-backward]: of cognition by making more critical the speed at which supe

- The dossier's statement "cognitive search ... gets a period-count clock" is right in effect: the cognitive phase consumes zero of the 50 periods (period-1 performance already reflects it). Image check: in Fig 6 the experiential arm is still ~0.50 at period 1 while the joint arm is ~0.545, and both then take one experiment per period [read from plot].
- CONTRASTED by CL2016: in CL2016 cognition is NOT free. Search in the representation is itself a one-neighbour-per-step local search costing T time steps, and the allocation between policy search and dimension search is a limited resource; performance rises with T (Fig 2). So "representation gives a free argmax" is a GL2000 design feature, not a general property of the cognitive-search literature. CL2016 also has no experiential arm at all, so it cannot adjudicate GL2000's comparison.
- Side point that the same comparison makes available: the GL2000 cognitive landscape F_S uses averaged fitness over 2^(N-N1) points, i.e. it embeds knowledge of the full landscape (oracle average); CL2016's pi' uses the exact values of a subset of dimensions at the evaluated point p (exact and local), so the two "representations" carry information of different kinds (A: average over unobserved decisions; B: exact on observed performance dimensions, none on the rest).

QUOTE[csaszar-levinthal-2016-mental-representation]: Hence, the man
QUOTE[csaszar-levinthal-2016-mental-representation]: ager faces a twofold problem: (1) finding the right

## C4. Dossier claims about CL2016 (it had only the abstract)

| Dossier claim | Verdict | Evidence |
|---|---|---|
| CL2016 exists, SMJ 37(10):2031-2049, DOI 10.1002/smj.2440 | CONFIRMED | header quote at the top of Part B and the text file's DOI line |
| "balance of the two search modes improves expected performance and reduces variance" | PARTLY | true only for T large enough (B-R1: T<30 favours policy search) and at specific settings (K=3, w=0.8, T=100 for Fig 7); "reduces variation" is read off Fig 7's -45 degree scatter at M' 1,4,7 |
| "higher accuracy can worsen performance under some conditions" | CONFIRMED with the condition | B-R4: w below 0.7 (e_p=0.8, T=100; footnote 8) gives an inverted U in M' |
| "different meanings of representation: do not merge" | CONFIRMED | B5 quotes: GL = subset of policies (N1<N), one performance dimension; CL = subset of performance dimensions (M'<M), all policies known |
| "CL2016 formulation unverified" | RESOLVED | Part B; N and M are never stated (B3.1) |
| Implied: "the monotone-in-accuracy reading of GL2000 is not safe" | CONFIRMED in CL's setting only | CL's accuracy trade-off (searchability vs accuracy) arises because each added dimension adds ruggedness to pi'; in GL2000 more N1 dimensions also raise peak counts (Fig 5) but the paper does not run an N1 sweep on realised fitness, so whether GL2000 itself would show the inverted U is CANNOT SETTLE |

## C5. Claims in nk-landscape-search.md that these papers touch

1. Contributions i.i.d. U(0,1) per table entry, "Kauffman's and management-literature convention" [dossier: unverified]. CONFIRMED for GL2000 (quote A1.1). CL2016 does not state the contribution distribution (B3.2).
2. Adjacent (circular) vs random interaction neighbourhood; dossier says literature sources disagree (Buzas & Dinitz vs Ochoa et al.) and "do not treat as interchangeable". GL2000 uses adjacent/circular and only asserts (citing Kauffman 1989) that random partners give a similar landscape; CL2016 states neither. CANNOT SETTLE; these papers add no test of equivalence. A re-implementer must choose and record.
3. "Levinthal 1997 ... long jumps; which paper defines which jump rule unconfirmed." GL2000 has no long jumps. CL2016 describes long jumps only secondhand ("random jumps (usually called long jumps; Levinthal, 1997:938)") and notes its search over dimensions acts "analogous ... to a long jump". CANNOT SETTLE Levinthal 1997's rule from these two papers.

QUOTE[csaszar-levinthal-2016-mental-representation]: performing random jumps (usually called “long
QUOTE[csaszar-levinthal-2016-mental-representation]: jumps”; Levinthal, 1997:938). According to this

4. Known answer 1 (K=0 single maximum): CONFIRMED (GL2000 quote R1). Known answer 2 (K=N-1: expected local optima 2^N/(N+1)): consistent with GL2000 Fig 5 at N=10, K=9: plotted ~93 vs 2^10/11 = 93.1 (my arithmetic, tie-free draws; GL uses U[0,1] so ties are measure zero). This is an independent consistency check of both the dossier formula and my reading of Fig 5, not a statement in GL2000.
5. Acceptance rule: GL2000 "increases performances" and CL2016 "greater than" both describe strict improvement; neither says what happens on ties. The nk dossier's insistence on an explicit tie rule stands (CANNOT SETTLE from either paper).
6. Local-peak definition: GL2000 peak if any incremental movement "degrades performance" (strict); neighbourhood is one flip in the NK vector (implied, not stated).
7. Search-policy ablation "budget-matched random search is a necessary null": neither paper has one (GL2000 no evaluation-count control; CL2016 no experiential or random-search arm).

## C6. Items these papers cannot settle (consolidated)
- Any budget-matched comparison between representation-guided and blind search; any non-grounded ("shuffled") representation; any N other than N=10 (GL2000) or any N at all (CL2016); seed-level variability; whether GL2000's advantage survives a tie-free integer implementation.
- The GL2000 semantics of "relative fitness" (Fig 11), the random-shift probability, the SD/mean definition, clone-copy rules at replacement.
