# Spec extract: Levinthal (1997) and Arend (2022)

Sources (both read in full, every line of the extracted text, including footnotes, figure captions and reference lists):
- `levinthal-1997-adaptation-rugged-landscapes` = Levinthal, D. A., "Adaptation on Rugged Landscapes", Management Science 43(7), July 1997, pp. 934-950 (PDF page n = journal page n+932; PDF p.1 is the JSTOR cover).
- `arend-2022-nk-modelling-commentary` = Arend, R. J., "Balancing the perceptions of NK modelling with critical insights", Journal of Innovation and Entrepreneurship 11:23 (2022), a Commentary.

Conventions: every factual line is followed by a `QUOTE[...]` line copied from the text file. `[image-checked]` = the number/formula was confirmed on a 150-dpi render of the PDF page (Levinthal pages 936-948 were all viewed; the OCR text of pp. 934-935 and the reference list was not needed for any number). `[fig-read]` = value read by eye from a plotted figure, approximate, not printed in the text. `NOT GIVEN` = the paper does not state it; I do not fill it in. Words in my own voice are marked "Note:".

---------------------------------------------------------------------------
# PART A. Levinthal (1997): complete model specification
---------------------------------------------------------------------------

## A0. Purpose and framing (context only)
- The model explores the interplay of organisation-level adaptation and population-level selection, with interacting attributes producing a rugged landscape.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: A simple model is developed to explore the interrelationship between processes of
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: The desire here is to specify a simple model that
- Adaptation is defined as change of form, not necessarily beneficial (footnote 1).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: adaption need not have a positive relationship to the
- It builds on Kauffman's NK model; an "organization" is the entity.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: builds on the work of Stuart Kauffman
- Model is single-niche; interprets organisations as N attributes.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: examines the patterns of diversity that emerge within a

## A1. Landscape (p.936-937, 939)
- Entity: N attributes, each binary; 2^N possible forms. Attribute values may be generalised to finitely many values (footnote 3, says qualitative properties robust; not run). [image-checked: 2^N]
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: attributes where each attribute can take on two possible
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: The model can be extended to an arbitrary finite number of possible
- K = number of OTHER attributes influencing each attribute's contribution. K=0: independent contributions. K=N-1: each contribution depends on all others.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: assumed to be influenced by K other attributes. Therefore,
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: contribution of any one attribute depends on the value
- The NK framework "provides no restrictions on the particular functional form" of the interaction; the random-table implementation is this paper's own choice.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: but provides no restrictions on the
- Worked example N=10, K=3, string (1,0,0,1,1,1,0,1,0,0) [image-checked].
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: Consider how organizational fitness is calculated for
- Interaction partners of attribute i = the K SUCCESSIVE elements (the next K positions).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: the K successive elements in the string.* Thus, the value
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: of 1 in the first element of the string depends on the
- Contribution draws: one random number per table entry, drawn from U(0,1); a distinct draw for every distinct (own value, K partner values) combination.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: distribution ranging from 0 to 1, is assigned to constitute
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: the fitness contribution of a 1 in the first element of the
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: than a 0, or any change in the third, or fourth elements.
- So each attribute has a table with 2^(K+1) entries [image-checked: exponent is K+1; OCR printed "25!"]; the assignment repeats for each of the N attributes.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: or 0) and the value of the K other attributes with which
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: attributes of the organization. The overall fitness for a
- Fitness = simple AVERAGE of the N contributions (no weights, no rescaling, no other transform).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: particular organization is simply the average for the N
- Circular (wrap-around) indexing, footnote 4. Example: contribution of the ninth element depends on tenth, first, second.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: The string is treated as circular for the purposes of determining
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: and second elements in the string. An alternative formulation of the
- Footnote 4 says the alternative (K randomly chosen partners) "results in similar behavior" (citing Kauffman 1989, p.561); this paper's runs use the successive-neighbour version.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: chosen other elements of the string. This alternative formulation
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: sults in similar behavior as the model analyzed here (Kauffman
- The whole table of 2^N fitness values is computed once at initialisation and FIXED for the run (until the changing-landscape experiment).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: fitness landscape is initialized by specifying the fitness
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: The fitness landscape, once specified, is fixed.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: form remains stable.
- Bounds on fitness change for one flip: at most 1/N at K=0; at most (K+1)/N in general [image-checked].
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: organizations can differ in their fitness level by at most
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: general, the maximal difference in fitness value between
- Landscape facts asserted (not proved) in the text: K=0 has a single peak; K>0 has multiple peaks; number of peaks "tends to increase with K".
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: tributes, then fitness can always be enhanced by shifting
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: In general, the number of peaks in the fitness space
- Value of N in all simulations = 10 [image-checked]. Tie handling in contribution values: NOT GIVEN (draws are continuous U(0,1); no tie rule is stated).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: tion, the value of N is set at 10. This procedure is carried

## A2. Local search rule (p.937-938)
- Neighbourhood = all forms that differ in exactly one attribute, so N neighbours.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: ganization by only one attribute. Therefore, if there are
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: organization has N different organizational forms in its
- Organisations can identify neighbours that are superior to their current fitness and adopt the differing attribute (perfect evaluation, costless adoption).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: Organizations are assumed to be able to identify
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: single attribute that differs between the two forms so as
- Rule is FIRST superior form discovered, explicitly not steepest ascent.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: organization is not assumed to choose the steepest gradient in its
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: its neighborhood that has the highest value), but merely
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: the first superior form that it discovers.
- "Superior" = strictly higher than current fitness ("superior to their current level"); behaviour on equal fitness is not stated.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: alternative forms in their immediate neighborhood whose
- Section 5.1 restates: the organisation "can search its immediate environment until it has found a superior alternative form or has exhausted the possible forms in its immediate vicinity" and adopts costlessly.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: search is assumed to be highly effective. The
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: found a superior alternative form or has exhausted the
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: possible forms in its immediate vicinity. Furthermore,
- NOT GIVEN: the ORDER in which the N neighbours are examined (fixed index order? random order?). NOT GIVEN: whether an organisation takes one local step per period or climbs to a local optimum within one period. Note: the text says local search "continues until organizations reach a local optimum" and Figure 1 shows the number of forms falling over roughly 0-12 periods, which is consistent with one step per period, but the paper never states steps per period. NOT GIVEN: equal-fitness (neutral) moves.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: cess continues until organizations reach a local
- Footnote 9: from random initial forms there need not be an uphill path to the global peak, so local search need not find the maximum.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: that leads to the global peak in the landscape. Thus, local search need

## A3. Long-jump rule (p.938)
- A long-jump = all N attributes re-specified anew at random (this is also called a reorientation). Baseline "simplest" representation of distant search (footnote 5).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: tion are specified anew at random.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: to indicate such a change.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: This is clearly the simplest, baseline representation of distant search.
- EVERY PERIOD each organisation draws ONE random form from the 2^N forms, compares fitness with current, adopts it if superior. So the frequency of long-jump attempts does not depend on performance; the success probability does.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: draws at random a
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: The organization then compares the fitness value of this
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: adopts the new form if it is superior to its current one.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: the frequency of innovative activity does not depend on
- The random draw is uniform over forms (each attribute 0/1 at random); footnote 5 lists non-baseline modifications not run (distance-dependent sampling, saliency, recombination).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: the current form and of saliency (the number of organizations
- Model is "relatively favorable to organizational change": only desirable changes executed and no direct cost of change (until noise section).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: First, only desirable changes are
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: tributed to organizational change. In a final section of
- NOT GIVEN: the probability of doing local search vs long-jump (both are done "each period" per the text); NOT GIVEN: relative order of the long-jump and local search within a period (the summary only says survivors "engage in both local and distant (i.e., long-jump) search efforts"); NOT GIVEN: whether the long-jump comparison uses the form after local search or before it.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: those organizations that survive engage in both local

## A4. Population-level rules (p.938-940)
### Survival / death
- "The rate of survival for a particular organization is determined by its fitness level relative to the most fit organization in the population" (cites Wilson and Bossert 1971). THE EXACT SURVIVAL-PROBABILITY FORMULA IS NOT GIVEN. The text does not say survival probability = f/f_max, nor any other functional form, nor whether it is a threshold, nor whether the comparison is to the max in the whole population or among survivors. Any concrete formula is an implementer's choice, not Levinthal's.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: for a particular organization is determined by its fitness
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: level relative to the most fit organization in the
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: Recall that the probability of an organization
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: fitness value and the maximum fitness value in the
- Consequence stated: selection intensity rises somewhat with K, because the expected maximum fitness rises with K (footnote 8: average local-peak value declines slightly with K, number of peaks rises dramatically, net maximum rises).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: There are two effects at work here. The average value of the local
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: peaks declines slightly with K, but the number of local peaks increases
### Constant population, single niche
- Total number of organisations constant; no population dynamics, no niche competition; one niche.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: lation is assumed to remain constant over time. As a
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: number of organizations is kept constant from one
- Population size = 100 organisations [image-checked].
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: described here, that number is set at 100. The
### Birth
- Each replacement organisation is born either (a) with all attributes random, or (b) as a copy of an existing form.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: cation of a new organization whose attributes are
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: an existing organizational form.
- P(random birth) = genetic load of the population; P(replication) = 1 - genetic load. The load is computed on "the surviving set of organizations".
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: of a random birth or of birth via replication
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: is assumed to equal the genetic load of the population.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: organizational form equals 1 minus the genetic load of
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: the surviving set of organizations and the probability
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: that a given new organization is specified at random
### Genetic load
- Genetic load = 1 - (mean fitness / maximum fitness) of the population. Ranges 0-1. (Text description of the extremes is loose: it says 0 means all share the same fitness.)
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: defined as one
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: minus the ratio of the average fitness value in the
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: ulation to the maximum fitness value (Wilson and
- Replication: the parent is chosen with probability proportional to fitness (fitness / sum of fitness of survivors).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: fitness in the population, with more fit forms being
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: the total fitness value of surviving organizations in the
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: ganization being replicated is simply its fitness value
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: equal to its fitness value divided by the total fitness
- Replication copies the parent's FORM (string). No mutation or error in copying is mentioned. NOT GIVEN: whether the newborn can search in the period of its birth (order of events says births come last). NOT GIVEN: what happens if all organisations die (load undefined), or if the max is zero.
- Founders use replication when fitness is high (Aldrich and Fiol) - justification, footnote 6 notes this depends on single niche and no crowding.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: This attraction to existing, successful forms depends importantly on

## A5. Order of events per period and initialisation (p.939-940)
- Initialisation: fitness table for the 2^N forms drawn (U(0,1) per table entry); initial population of 100 with each attribute 1 or 0 with equal probability (independent), fitness looked up in the table.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: choosing each of the N attributes (either a one or zero)
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: at random, where there is an equal probability
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: the fitness landscape (i.e., a table of fitness values for
- Each period, in this order: (1) determine which organisations of the prior period survive; (2) survivors do local and long-jump search, and adopt superior forms; (3) new organisations replace those that did not survive (total kept constant).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: steps is repeated for the number of time periods of the
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: zations that existed in the prior period survive. Second,
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: organizations that discover a superior form adopt that new
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: new organizations are specified to replace those
- Note on ambiguity: whether search in step 2 is sequential over organisations with immediate updating or simultaneous is NOT GIVEN; since the fitness landscape is fixed and organisations do not interact in search, the distinction only matters for population statistics such as genetic load, which is computed "of the surviving set" at birth time (after search).
- Number of periods simulated: NOT STATED as a single number. Figures 1, 3 and 4 have a time axis to 48 and Figures 6, 7, 9 to 50 [image-checked]; Figure 6 etc. start at 24/25. Note: a 50-period run is the reading consistent with the axes; the text never says "50 periods".
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: half-way through the simulation (i.e., period 25), the

## A6. Replication counts and reporting (p.940, 946)
- 100 different landscapes AND population histories per parameter setting; each run has its own landscape and its own initial population of 100; results are averages over these 100 runs unless stated (footnote 7: same procedure in later analyses). Figures 2 and 5 are single-landscape runs (single arbitrary landscape), not averages.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: For each set of parameter values examined in the
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: otherwise indicated, reflect the average behavior of a
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: This same procedure is used in the subsequent analyses as well
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: simulation of a single arbitrary landscape, provides
- No seeds, RNG, software or statistical tests reported. Only software mention: Turbo Pascal (footnote 12).
- K values actually run in the main text: K = 0, 1, 5 (Figs 1, 3 (K=1,5 only), 4, 6, 7 (K=1,5 only), 9); K = 1 only for Figs 2, 5; K = 0..8 for landscape peak counts (Fig 8). Other parameters: N=10, population 100.

## A7. Results reported, with conditions
### Fig 1 / sec 3.1: local adaptation only (no long-jumps, no selection), N=10, 100 runs, population 100 random
- Initial distinct forms averaged 95.44 (K=0), 95.57 (K=1), 95.61 (K=5) [image-checked]. Number of forms then falls quickly; K=0 falls to one form (all organisations reach the unique optimum); K=1 asymptotes higher, K=5 higher still.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: erage of 95.44, 95.57, and 95.61 distinct organizational
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: ure 1 indicates, a process of local adaptation results in
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: asymptotes at a higher number of distinct
- [fig-read] Figure 1 plateau for K=5 about 40 forms; K=1 and K=0 near the axis (approximate; no numbers in the text). Time axis 0-48.
- Interpretation stated: "trapped" at suboptimal peaks due to limited local search; "greater vision attenuates the effect of a given level of K", but unless vision covers the whole landscape the qualitative result holds.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: of the landscape has an impact on organizational form to the extent that there are peaks and valleys
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: not scan the entire landscape, the qualitative properties
### Fig 2 / basins of attraction (single landscape, K=1)
- Higher local optima tend to have broader basins; single arbitrary landscape, so frequencies track fitness without selection. Bars at fitness .60, .67, .70, .74 with counts roughly 7, 5, 50, 38 [fig-read]; fitness labels [image-checked].
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: the height of the local optimum to which the basin leads.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: with greater fitness values tend to attract more
- Claim "higher optima have broader basins" is supported only by ONE landscape (Fig 2), stated as a tendency.
- Unique mapping at K=0: all organisations converge on one form; at K>0 history matters.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: Local search in a multipeak
### Fig 3 / sec 3.2: radiation of forms
- Start: all organisations in one arbitrary form; local adaptation plus long-jumps. In the first few periods roughly half of organisations find an attractive long-jump and adopt a distinct form (explosive radiation), then local adaptation reduces forms rapidly. Curves K=1 and K=5 only. [fig-read] peak about 33 forms around period 2; K=1 falls to near 1-2 forms, K=5 declines slowly to around 15 by period 48.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: first few periods of the simulation, roughly half of the
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: jump and adopt a distinct organizational form. After
- With a rugged landscape "a single dominant form will not emerge from a process of adaptation"; convergence to a small set of forms at local peaks.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: a single dominant form will
### Fig 4 / sec 3.3: selection only (no adaptation)
- Only births and deaths. Selection drives the population toward a single most-fit form; the number of distinct forms is insensitive to K, and reduction is considerably slower than under adaptation. [fig-read] about 10 forms still present at period 48 (so "single form" is the direction, not reached in 48 periods).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: a selection process drives the population towards a
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: tinct organizational forms in the population is
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: izational forms is reduced is considerably slower under
- Caveat: selection intensity rises somewhat with K (see A4).
### Fig 5 / sec 3.4: joint adaptation and selection (single simulation, K=1)
- By period 10 diversity is sharply reduced (four forms, fitness .64, .69, .73, .66 [image-checked legend]); afterwards selection shifts frequencies; the form that dominates need not be the fittest form in the landscape, only the best "discovered" by adaptation; adaptation slows selection.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: by period 10 this
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: need not be the most fit form in the population but
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: variation in organizational fitness levels in the
- Footnote 9: with long-jumps the maximum is found only asymptotically; not guaranteed in finite history.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: However, this is an asymptotic property and the discovery of the
### Figs 6-7 / sec 4: changing landscape
- Design: halfway through (period 25) the landscape is respecified. In the Figure 6 analysis ONLY the fitness contribution of the FIRST element of the N-vector is respecified (new random table for that element, by the text's wording), so the immediate maximum fitness effect is 1/N = .1, and the expected immediate impact is independent of K. [image-checked: 1/N, .1, period 25]
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: fitness landscape was respecified. In the analysis underlying Figure 6, only the fitness contribution of the
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: first element of the N-vector array that characterizes an
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: 1/N, or .1 in the case of the specification used in the
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: zational forms is independent of the value of K, the
- Fig 6 metric: proportion of organisations existing at period 24 (incumbents) still surviving in a given period; plotted periods 24-50. [fig-read] K=0 stays at 100%; K=1 about 78% at period 50; K=5 about 52% at period 50 (approx.). Text: survival after the change is "quite sensitive" to K although the immediate impact is independent of K.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: that exist at the 24th time period that continue to survive
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: the likelihood of an organization surviving such a change is quite
- By period 24 all organisations are on a local peak (footnote 10); negative age dependence of mortality in the stable environment is claimed (not shown).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: By period 24 in the analysis
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: the model generates the usual pattern of
- Mechanism claimed: with low K a single attribute can change without disturbing other contributions, so local adaptation works; high K makes local adaptation ineffective, survival depends on successful long-jump (reorientation).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: With a low K value, an organization can change a
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: survival subsequent to a change in
- Fig 7 (caption: "Change in Fitness Contribution of Five Dimensions"; [image-checked]) plots, for period-24 incumbents, the ratio (frequency of one or more long-jumps among survivors) / (among non-survivors), by period 25-49, K=1 and K=5 only. [fig-read] K=1 ratio about 1.0-1.2 throughout (close to 1 = no association); K=5 rises from about 1.4 to about 1.9. Text: at low K little distinction; at high K considerable discrepancy. HOW five dimensions are respecified (which attributes, how many tables) is NOT GIVEN beyond the caption.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: Figure 7 indicates the frequency of one or more
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: With a low K value, there is little distinction between the
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: high K value there is considerable discrepancy in the
- Footnote 11: nonsurvivors cannot jump after failing; proportions may change as others fail later (a conditioning caveat on the survivor/non-survivor ratio).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: obviously a long-jump may not occur after the point of failure.
- Magnitude of the "dramatic" change experiments: the intro says both "modest" and "relatively dramatic" changes are examined, but only the one-dimension (Fig 6, 9) and five-dimension (Fig 7) cases are shown; a fully redrawn landscape is NOT shown or reported.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: Both modest,
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: or incremental, and relatively dramatic changes in the
- Periphery/core: suggested that this could be captured by assigning different K to different attributes; not modelled.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: This contrast can
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: be captured by postulating different values of K among

## A8. Robustness section (p.946-948)
### Representativeness, and maximum K for N=10
- Results are averages over 100 runs; Figure 8 shows mean and +/- 1 SD of the number of local peaks across 100 landscapes per K from 0 to 8; the SD band follows the mean tightly, so any landscape is "fairly representative". [fig-read] mean peaks about 1 at K=0 rising to about 75 at K=8 (approximate).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: plus and minus one-standard deviation follows quite
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: any given landscape is likely to be fairly representative
- Maximum K run with N=10 was K=8 (NOT K=9=N-1) because of computer-memory limits of the Turbo Pascal installation (footnote 12) [image-checked: "K = 8"]. So K=N-1 was never simulated in this paper.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: Turbo Pascal, the computer memory constraints are such that the
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: that could be run with N = 10is K = 8.
### Noisy search (5.1)
- Generalisation: evaluation of an alternative form is noisy, error increasing with distance from the current form; noise = error term added to true fitness ("perceived fitness"). Local search still more precise than distant search but all search is noisy; so search can be costly (adopting an inferior form).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: that an assessment of the fitness value of a possible form
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: Perceived fitness
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: the property that search may be costly in that the
- Error distribution: uniform on [-E, E] with E = Delta * epsilon, Delta = number of attributes by which the proposed form differs from the current form; epsilon = intrinsic noise level; epsilon = 0 is the original model. [image-checked: E = Δε]
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: equals the actual fitness plus an error term. The error
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: term is distributed uniformly from
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: The prior model is then
- Values used: epsilon = 0.025 ("relatively noisy") and epsilon = 0.01 ("low noise"). [image-checked]
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: resent a setting of relatively noisy (i.e., costly search)
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: and a value of 0.01 was used to represent a setting of
- Calibration: random form has expected fitness 0.5; SD of fitness values 0.09 (computed over 100 arbitrary landscapes, "relatively insensitive" to K); a random long-jump differs on about N/2 = 5 attributes; footnote 14: expected |noise| = (E/2) with E = 0.025*5, so (0.025/2)*5 = 0.0625, "a bit over 2/3" of 0.09. [image-checked: 0.09, 0.0625, 2/3] Arithmetic check: 0.0625/0.09 = 0.694 (consistent).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: value of 0.5. Calculating the distribution of fitness
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: ues in a landscape reveals that the standard deviation
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: The standard deviation
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: is relatively insensitive to the value of K.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: This yields a value of 0.0625
- NOT GIVEN in the noise section: whether the CURRENT form's fitness is also observed with noise when compared against a proposed form (text: the error is on "a possible form"); whether local moves (Delta=1) use E = epsilon; whether noise is independently redrawn per evaluation; whether survival (selection) uses true fitness (implied, not stated).
- Results with noise: number of forms increases with noise but still declines sharply; at epsilon = 0.025 local-adaptation (change) rates "average some eighty percent of the population at latter stages", versus almost none without noise; a "cloud" of organisations near peaks, off-peak forms differ by only one or two attributes. Higher K reduces dispersion around peaks (less correlated landscape, fewer mistaken moves).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: The number of different organizational forms does
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: rates of local adaptation average some eighty percent of the
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: organizations dispersed in the near neighborhood of
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: cal peaks. Therefore, while the number of non-identical
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: higher levels of K also reduce
- Fig 9 (noise = 0.025, one dimension changed, K=0,1,5, periods 24-50): 100% survival at K=0 (noise-free, Fig 6) is "clearly not robust" to noise; with significant noise the survival rates for K=0 and K=1 are INDISTINGUISHABLE; K=5 still clearly lower. [fig-read] K=0 and K=1 curves overlap, both about 70% at period 50; K=5 about 50%.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: robust to the introduction of noise in the search process.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: In settings of significant noise, the survival rates with K
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: = 0 and K = 1 are indistinguishable. However, as K
- Condition on the "K=0 and K=1 indistinguishable" claim: it is stated ONLY for survival after a one-dimension landscape change under significant noise (epsilon 0.025); it is NOT a general claim about K=0 vs K=1. In the noise-free case (Fig 6) K=0 and K=1 differ (100% vs about 78% [fig-read]) and Fig 1/2 treat K=0 (one peak) and K=1 (several peaks) differently.
- Noise and K: under very high noise higher K can ENHANCE survival by inducing inertia (fewer mistaken moves off peaks); stated to be a baseline property, not adaptability to shifting landscapes.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: Under settings of
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: rates by mitigating this tendency for organizations to
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: a more rugged landscape tends to induce inertia, which, given
- Reorientation-survival association persists with noise (no figure; footnote 15 "figures ... not included for all of these analyses"): low coupling little association, tight coupling strong positive association. Even inferior long-jumps can help longer term in correlated landscapes.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: In order to economize on space, figures of simulation results are not
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: vival rates. This property still holds despite the fact that
- Pure selection need not be re-examined under noise since noise affects only search. The noise results for epsilon=0.01 are not separately reported.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: effect of pure selection need not be examined since this

## A9. Stated conclusions (p.948-949) - claims, not independent evidence
- Imprinting persists despite adaptation; local search in a rugged landscape is sufficient to generate persistent founding effects (no inertia needed).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: Local search in a
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: rugged landscape is sufficient to generate a persistent
- Tightly coupled organisations cannot explore without forgoing exploitation benefits; loosely coupled ones can do both.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: Tightly coupled organizations can not engage in exploration
- The proposition that moderate coupling aids adaptability is attributed to the systems literature (Ashby, Glassman, Weick); the model is an illustration, not a test.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: suggests that adaptability is enhanced if

## A10. NOT SPECIFIED in Levinthal 1997 (implementer must declare)
1. Exact survival probability function (only "fitness relative to the most fit organization").
2. Order in which the N neighbours are examined; tie/equal-fitness rule; steps of local search per period.
3. Relative order/pairing of local search and long-jump within a period; whether a long-jump is tried after a local move in the same period.
4. Total number of periods (axes suggest ~48-50); burn-in; when (if ever) quantities are measured.
5. How the respecification of the landscape at period 25 is drawn (new U(0,1) table for element 1; for Fig 7, which five elements).
6. Noise details listed in A8; noise for epsilon=0.01 results not shown.
7. RNG, seeds, data; simultaneous vs sequential updating; newborn search timing; behaviour if population extinct.
8. Statistical treatment: only means over 100 runs (Fig 8 SD only); no confidence intervals; Figs 2, 5 are single runs.
9. How distinct "forms" are counted for Fig 1 (by string identity, implied by "95.44 distinct forms" at start).
10. Fitness of a form not in the population is from the fixed table; for K at or above the tested range (K=9) no result.

## A11. Stated limitations / caveats (Levinthal's own)
- Model does not address population dynamics, niche competition (constant N, single niche).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: features into the model structure. The current analysis
- Search relatively favourable: only desirable changes executed, no cost of change (before noise extension); March's "efforts to survive speed failure" not reflected.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: This characterization of the search process is relatively favorable to the possibility of organizational
- Baseline long-jump is crude (footnote 5); robustness testing is "much more open ended" and only some features were examined.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: This latter sort
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: of inquiry into robustness is clearly much more open
- The fitness landscape is exogenous and fixed; rugged vs correlated assumption needed for local search to be useful.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: However, as long as the fitness space of alternative

---------------------------------------------------------------------------
# PART B. Arend (2022): limitations, critiques, advice
---------------------------------------------------------------------------

## B0. What the paper is and is not
- A Commentary offering counterpoint; it lists limitations; it is not an empirical test and it does not run simulations. It says it gives "the first explicit list of the limitations and dangers of NK landscape models".
QUOTE[arend-2022-nk-modelling-commentary]: We offer the first explicit list of the limitations and
QUOTE[arend-2022-nk-modelling-commentary]: The method we use to provide our counterpoint is critical and constructive analysis
- Note: the "first list" claim is the author's; Arend does not document a literature search for it (CLAUDE.md rule 9 applies to our own novelty claims, not this one).
- Headline conclusion: stand-alone NK "lacks evidentiary substance" but is an effective supplement.
QUOTE[arend-2022-nk-modelling-commentary]: method, the NK model lacks evidentiary substance, but it remains an effective supplement
- Arend's description of the "standard NK": N genes, binary, fitness from a function "(usually additive)" of each gene with its K neighbouring genes; smoothest K=0, most rugged K=N-1; agents move up; lowest-fitness agents are replaced by random-string agents; population goes to local or global optima. This is a description, not a specification (no exact rules).
QUOTE[arend-2022-nk-modelling-commentary]: string of N genes. For simplicity, the usual coding is binary for
QUOTE[arend-2022-nk-modelling-commentary]: the smoothest
QUOTE[arend-2022-nk-modelling-commentary]: it is standard to replace the agents having the lowest fitness with new agents, each of which is provided a new string of randomly
- The NK landscape is a technical set of binary choices with a static, universal optimal design exogenously pre-determined by the coder; K is NOT the internal interdependencies a manager faces; the "3D landscape" is a visual metaphor for an N-dimensional hypercube.
QUOTE[arend-2022-nk-modelling-commentary]: encies inside the firm with which a manager or entrepreneur must deal. Instead, the
QUOTE[arend-2022-nk-modelling-commentary]: difficult-to-visualize N-dimensional hyper-cube that projects payoffs outwards.

## B1. Limitations of the standard NK model (Table 1), itemised
Arend says the table gives "two dozen concerns" (25 rows in the table as printed); "the existence of such exceptions actually reinforces the point". Each item: assumption (left column), Arend's note, exceptions he cites.
QUOTE[arend-2022-nk-modelling-commentary]: In Table 1, we provide two dozen concerns about the basic NK modelling method.
QUOTE[arend-2022-nk-modelling-commentary]: the existence of such exceptions actually reinforces the point

L1. Local-neighbourhood-only vision: "Managers can only see better positions within a specific, local neighborhood"; plausible for genes more than business; search-cost functions do not change this.
QUOTE[arend-2022-nk-modelling-commentary]: Managers can only see better positions within a
QUOTE[arend-2022-nk-modelling-commentary]: Makes more sense for genetic improvements than for
L2. Fixed behavioural rules not modified by feedback (a very specific model of bounded rationality); agents less intelligent than humans; exceptions: mental-model search (Csaszar & Levinthal 2016; Gavetti & Levinthal 2000); the conditional part may respond to feedback but the rule itself does not change. Note Arend also records "empirical support for modelling local search as limited to the local neighborhood (e.g., Conlisk, 1996)".
QUOTE[arend-2022-nk-modelling-commentary]: Fixed behavioral rules (oftentimes conditional) that
QUOTE[arend-2022-nk-modelling-commentary]: There is empirical support for modelling local search as
QUOTE[arend-2022-nk-modelling-commentary]: but the rule itself does not change
L3. Immediate exploitation: no constraints, frictions or delays to alter a product or process.
QUOTE[arend-2022-nk-modelling-commentary]: Managers can immediately act to exploit an identified
QUOTE[arend-2022-nk-modelling-commentary]: It is unrealistic to model, for a simulation, that no
L4. No steepest gradient, no path memory, no learning; organisations have memories and path dependencies; alternative performance-feedback responses unconsidered; exceptions involve explicit memory (Jain & Kogut 2014).
QUOTE[arend-2022-nk-modelling-commentary]: Managers cannot follow the steepest gradient for
QUOTE[arend-2022-nk-modelling-commentary]: Organizations and managers have memories (and path
QUOTE[arend-2022-nk-modelling-commentary]: Few exceptions to this restriction, some involve explicit
L5. Big jumps are a random uniform draw or costless perfect imitation; real firms cannot do random full transformations without frictions or costs.
QUOTE[arend-2022-nk-modelling-commentary]: When big jumps are allowed, it is modelled as a
QUOTE[arend-2022-nk-modelling-commentary]: Real firms cannot do random full transformations, let
L6. No direct costs to altering the "DNA"; all changes cost the same and succeed equally; change can be a source of advantage (dynamic-capabilities view) but is ignored.
QUOTE[arend-2022-nk-modelling-commentary]: No direct costs to altering the DNA of the
QUOTE[arend-2022-nk-modelling-commentary]: Change is costly in the real world, and dependent on
L7. Constant number of entities; all deaths replaced by births; implicit limits on growth, franchising, buyouts (exception Adner et al. 2014).
QUOTE[arend-2022-nk-modelling-commentary]: The total number of entities on the landscape remains
QUOTE[arend-2022-nk-modelling-commentary]: Yes, this is easier to code, but the context here does not
L8. New firms (births) have random DNA or imitate current successful DNA; unrealistic because such births would not attract investment.
QUOTE[arend-2022-nk-modelling-commentary]: New firms (births) have random DNA or imitate
QUOTE[arend-2022-nk-modelling-commentary]: Such births would not get
L9. Simultaneous-move game with all information (opponents, payoffs, random-draw functions) known with certainty; any firm at the same location can do what all others can; little room for managerial discretion; knowledge of payoffs often inaccurate; exception Rivkin & Siggelkow 2003 (heterogeneity in number of alternatives seen).
QUOTE[arend-2022-nk-modelling-commentary]: It is a simultaneous move game, where all other
QUOTE[arend-2022-nk-modelling-commentary]: This type of information set and this type of
QUOTE[arend-2022-nk-modelling-commentary]: Often, knowledge of payoffs is inaccurate (Puranam
L10. Travel is only pure path dependence (continuous) or luck (discontinuous); little room for strategy; stable heterogeneity from path dependence may be unrealistic for informed decision-makers; exception Csaszar & Levinthal 2016 (attention heterogeneity).
QUOTE[arend-2022-nk-modelling-commentary]: Travel across the landscape is only based on either
QUOTE[arend-2022-nk-modelling-commentary]: Where is the room for managerial strategy rather than
QUOTE[arend-2022-nk-modelling-commentary]: Heterogeneity in policies emerges as stable due to path
L11. Landscape and initial population drawn uniformly at random (also the K-type interactions): no symmetry imposed for the K interactions among the same elements; no population dynamics from related landscapes; easier to code and may maximise initial entropy (Jaynes 2003) but questionable in business where structures exist. Exceptions: Posen & Martignoni (initial population imitates good performers); Albert & Siggelkow 2022 and Rivkin & Siggelkow 2003 control initial populations.
QUOTE[arend-2022-nk-modelling-commentary]: The initialization of the landscape and the initial
QUOTE[arend-2022-nk-modelling-commentary]: Why is there no symmetry imposed for the K-type
QUOTE[arend-2022-nk-modelling-commentary]: Yes, it is easier to code and may maximize initial entropy
L12. Landscape usually fixed; no co-evolution of environment with players (NKC adds some); shocks during a run used for robustness; static environments too abstract. Exceptions: NKC; shocks.
QUOTE[arend-2022-nk-modelling-commentary]: The landscape usually remains fixed throughout the
QUOTE[arend-2022-nk-modelling-commentary]: Where is the co-evolution of the environment with the
L13. Payoff structures and the search space are exogenous; some endogeneity of payoffs and space is more realistic; exceptions: Rivkin & Siggelkow 2003 (turbulence), Gavetti et al. 2017, Li & Csaszar 2019 (limited landscape shaping).
QUOTE[arend-2022-nk-modelling-commentary]: Payoff structures are exogenous (Gavetti et al., 2017)
QUOTE[arend-2022-nk-modelling-commentary]: Some endogeneity of payoffs and the space is more
L14. Survival rule imposed with immediacy (lowest performers eliminated with certainty or high probability); excludes long-play firms (Amazon example); exception Csaszar & Siggelkow 2010 (no elimination).
QUOTE[arend-2022-nk-modelling-commentary]: The survival rule is imposed with immediacy,
QUOTE[arend-2022-nk-modelling-commentary]: Where would Amazon and other long-play-strategy
L15. Firms do both local and distant search (ambidexterity); why not specialists, since each needs different skills?
QUOTE[arend-2022-nk-modelling-commentary]: Firms can engage in both local and distant search
QUOTE[arend-2022-nk-modelling-commentary]: Why is it proper to assume this kind of ambidexterity?
L16. Fixed timeline of steps (identify deaths, survivor searches, replace deaths, act, compute outcomes, repeat); steps lack interdependence (except NKC), homogenising search and action; reflects the method's ecological roots (Hannan & Freeman 1977). Note: this is the same order as Levinthal's (A5).
QUOTE[arend-2022-nk-modelling-commentary]: The most common steps repeated in the simulated
QUOTE[arend-2022-nk-modelling-commentary]: The steps lack interdependence (unless done in a NKC
QUOTE[arend-2022-nk-modelling-commentary]: Such steps highlight the ecological roots of a method
L17. Binary on-off genes instead of qualitatively different choices; misses interior optima and trade-offs; N-dimensional binary optimisation is a strong abstraction (external validity lacking, Wall 2016); very few exceptions to the two-level model (Rahmandad 2019).
QUOTE[arend-2022-nk-modelling-commentary]: Models the on–off switches (0–1) in the DNA instead
QUOTE[arend-2022-nk-modelling-commentary]: Easy-to-code, but misses the point of interior optima
L18. Changing one gene affects payoffs only through the K-function, not other genes directly; unrealistic for product/process design where effects are seen in the product, not only in revenue.
QUOTE[arend-2022-nk-modelling-commentary]: Changing one of the N-genes does not affect another
QUOTE[arend-2022-nk-modelling-commentary]: This does not seem realistic for product or process
L19. The K function is not universal: a different sub-function per subset of genes, not symmetric across gene pairs; arbitrary; restricted to the closest genes "without any check on why that closeness appears".
QUOTE[arend-2022-nk-modelling-commentary]: The K-based function is not in a universal form, but
QUOTE[arend-2022-nk-modelling-commentary]: This seems like an arbitrary choice of functional form
QUOTE[arend-2022-nk-modelling-commentary]: closest other genes without any check on why that
L20. Multiple global maxima are possible (neutrality; Jain & Kogut 2014) but often unrealistic in business (standards wars).
QUOTE[arend-2022-nk-modelling-commentary]: It is possible to have more than one global maximum
L21. One dependent variable (landscape height as payoff); other DVs (speed, market share, brand, CSR, carbon) matter; real organisations face multiple conflicting measures; exception Adner et al. 2014.
QUOTE[arend-2022-nk-modelling-commentary]: Restricted to one dependent variable (DV)—i.e., the
QUOTE[arend-2022-nk-modelling-commentary]: Real organizations face a concurrency of multiple and
L22. The 3-D landscape picture (really an N+1-dimensional game) is intuitive but "likely to be misleading (and dangerously confidence-building)".
QUOTE[arend-2022-nk-modelling-commentary]: Involves the trick of a 3D landscape representation of
QUOTE[arend-2022-nk-modelling-commentary]: is likely to be misleading (and dangerously
L23. Non-structured models can be rigged to produce desired results (Wall 2016); NK models are black boxes to readers; specifications idiosyncratic to researchers; modifications raise rigging worries; behavioural rules introduced ad hoc, without empirical validation, sometimes only on stylised facts.
QUOTE[arend-2022-nk-modelling-commentary]: It is possible—with non-structured models—to rig
QUOTE[arend-2022-nk-modelling-commentary]: hoc basis, without empirical validation, and sometime
L24. Analysis of the model's large output via extensive numerical derivation (filtering, smoothing, regression) has "low traceability of variance, such that reported data does not represent all outcomes"; difficult to isolate complementarities of managerial interest.
QUOTE[arend-2022-nk-modelling-commentary]: is done through extensive numerical derivation (e.g.
QUOTE[arend-2022-nk-modelling-commentary]: Low traceability of variance, such that reported data
L25. Firms (agents) do not compete for resources with each other, though real firms do, horizontally and vertically.
QUOTE[arend-2022-nk-modelling-commentary]: Firms (as simulated agents) are not competing for
QUOTE[arend-2022-nk-modelling-commentary]: In reality, firms do compete for resources—horizontally

## B2. Further limitations stated in the prose (not rows of Table 1)
P1. NK was not created for managerial phenomena; it was written for groups of similar entities with the same capabilities, one genetic string length, competing independently on an inert stationary landscape, with survival relative (often absolutely) on one instantaneous measure.
QUOTE[arend-2022-nk-modelling-commentary]: The NK model was not written to capture human-designed
QUOTE[arend-2022-nk-modelling-commentary]: groups of similar individual entities with the same potential capabilities and constrained
P2. Every formal method sacrifices realism; the sacrifice is warranted only when the product is useful; data can be "less-than-reliable" when poor coding omits important aspects of the phenomenon.
QUOTE[arend-2022-nk-modelling-commentary]: The sacrifice of realism is only warranted
P3. Parameters are almost never synchronised to the real world because "organizational genes" do not exist (footnote 2); a specific run cannot be verified as applicable to a given decision.
QUOTE[arend-2022-nk-modelling-commentary]: parameter values to be synchronized to those in the real world
QUOTE[arend-2022-nk-modelling-commentary]: is generally
P4. The output is visualised as the average effect of varying one factor at a time; averages do not correspond to any single firm, so extrapolating to a firm gives "little to no guarantee of improved performance".
QUOTE[arend-2022-nk-modelling-commentary]: The average pattern does not correspond
P5. Reviewer pool is shallow; misuse tolerated; training lacking; legitimacy of the method used to justify applications; published corrections hard.
QUOTE[arend-2022-nk-modelling-commentary]: Unlike many other tools
QUOTE[arend-2022-nk-modelling-commentary]: Due to that shallow reviewer pool, the possibility for greater
P6. Citing foundational NK papers (e.g., Levinthal 1997) shortens descriptions but "can cut down on much needed debate over the necessary modifications" (footnote 4); NK's valid bounds are "quite tight", mostly making points about evolution-based patterns from variations in internal coupling or local versus global search.
QUOTE[arend-2022-nk-modelling-commentary]: That said, sometimes this shortening is inappropriate because it can
QUOTE[arend-2022-nk-modelling-commentary]: bounds are quite tight, and mostly limited to making specific points about evolution-based patterns
P7. One irony (footnote 3): the local experimentation hard-coded in NK agents is a better approach for real managers than analysing the model's output.
QUOTE[arend-2022-nk-modelling-commentary]: actually describes a better approach for real managers to take in most exploratory
P8. If the coded assumptions predetermine the outcome, there is no need to run the simulation (footnote 7).
QUOTE[arend-2022-nk-modelling-commentary]: If the coded assumptions of the simulation predetermine the outcome then there is no need to run it
P9. Danger of over-extension ("hammer and nails") and of crowding out models written for managerial problems.
QUOTE[arend-2022-nk-modelling-commentary]: too many things as nails.
QUOTE[arend-2022-nk-modelling-commentary]: will be crowded out by

## B3. Critique of two applications (Table 2 and text)
- Welter & Kim 2018 (theory testing, effectuation): NK model does not capture the theory (five parts of effectuation) nor the contexts (known/risky/uncertain landscapes); "any apparent support for it is spurious"; risk is not captured by a static landscape; the one clear result is that a more flexible decision rule outperforms a less flexible one in a changing landscape.
QUOTE[arend-2022-nk-modelling-commentary]: Main Issue: Their NK model does not capture the
QUOTE[arend-2022-nk-modelling-commentary]: As such, the theory is not actually tested. Thus, any apparent
QUOTE[arend-2022-nk-modelling-commentary]: The simulation did indicate one thing clearly—i.e., that
- Lenox et al. 2007 (theory building, NK feeding a Cournot game): NKC not used and choice not justified; simulation not required because NK evolution pattern and Cournot reaction functions were known; the patterns (continued but declining efficiency improvement, output rising at a decreasing rate, falling prices, entry then shakeout) were ex ante predictable; the attribution of patterns to K is not necessarily true since patterns depend on landscape complexity (K, but also N when K>1, the number of allowed levels and the forms of K-functions); visual averages scrubbed most firm-level variance; earlier literature not reviewed.
QUOTE[arend-2022-nk-modelling-commentary]: The patterns generated by their two-step process
QUOTE[arend-2022-nk-modelling-commentary]: the patterns are connected to the complexity of
QUOTE[arend-2022-nk-modelling-commentary]: landscape, not to K itself. This is an issue, because the
QUOTE[arend-2022-nk-modelling-commentary]: but also by N (when
QUOTE[arend-2022-nk-modelling-commentary]: scrubbed away
- Lenox-model simplifications listed by Arend: N constant; search mostly local and costless; gene-by-gene costless changes; firms participate only when profitable; competition solely cost-based; no entry or exit costs; instant costless scale changes; perfectly accurate searches.
QUOTE[arend-2022-nk-modelling-commentary]: Consider some of their NK model simplifications: N
QUOTE[arend-2022-nk-modelling-commentary]: is constant (but in the real world the list of product
- Note: Arend's point that landscape complexity depends on N, K, the number of allowed levels and the K-functions is a direct warning that "K" alone is not a sufficient descriptor of ruggedness (relevant to our metrics rule).

## B4. Advice for future NK work
- NK is a complement, not a substitute, for traditional methods (stated repeatedly; footnote 1 says its value is in testing boundaries, discovering discontinuities and nonlinearities in existing theories, and testing robustness of proposed measures).
QUOTE[arend-2022-nk-modelling-commentary]: that this method
QUOTE[arend-2022-nk-modelling-commentary]: remains a better complement to traditional methods than a substitute.
QUOTE[arend-2022-nk-modelling-commentary]: it has value in testing boundaries, discovering discontinuities (and
- Arend's updated guidelines: use NK (i) when the focus is the difference between local and global search; (ii) when the focus is on population-level (not individual-level) outcomes evolving only from indirect interactions among routinised firms/actors; (iii) when the focus is the differences in patterns of forced evolution toward greater fitness from varying specified factors. Fioretti's (2013, p.233) broader three: structure of interactions between actors; bottom-up organisational behaviour; out-of-equilibrium dynamics.
QUOTE[arend-2022-nk-modelling-commentary]: We are more restrictive in
QUOTE[arend-2022-nk-modelling-commentary]: (i) when the focus is on the difference between local and global searches
QUOTE[arend-2022-nk-modelling-commentary]: evolve only from indirect interactions
QUOTE[arend-2022-nk-modelling-commentary]: when the focus is on the differences in patterns
- Onus: researchers must prove the method is necessary and suitable; what the model did not capture "needed to be made more explicit, and any support from the model made more conditional"; "update and improve its minimal model specifications" (no specific specification is given).
QUOTE[arend-2022-nk-modelling-commentary]: (i.e., where the onus is on the researchers to prove the method
QUOTE[arend-2022-nk-modelling-commentary]: needed to be made more explicit, and any support from the model made more conditional.
QUOTE[arend-2022-nk-modelling-commentary]: help those advocating that method to update and improve its minimal model
- When modelling competition, start with the most suitable form (NKC, or agents evolving and competing on the same landscape); recognised improvement: landscape shaping by firms (Gavetti et al. 2017).
QUOTE[arend-2022-nk-modelling-commentary]: it would have been more legitimate to start with the application of the most
QUOTE[arend-2022-nk-modelling-commentary]: able model (i.e., an NKC variant), or at least one where the agents evolve and compete
- Modifications are judged as "exceptions" that should be systematically adopted in updated base models.
QUOTE[arend-2022-nk-modelling-commentary]: if they are not systematically adopted in each future version

## B5. What Arend says about specifying / validating an NK implementation
- Theory testing: the coding must "faithfully capture the original theorizing" (Fioretti 2013); test first whether the theory's own full logic is internally consistent when fully coded (footnote 5, "it would have been prudent"); the coding must also accurately depict the landscape shifts and context it claims.
QUOTE[arend-2022-nk-modelling-commentary]: requires, at a minimum, that its coding faithfully
QUOTE[arend-2022-nk-modelling-commentary]: It would have been prudent to first test whether the
QUOTE[arend-2022-nk-modelling-commentary]: coding accurately depicts the various competitive landscape shifts.
- Validation guidelines (Fioretti 2013, pp.235-6): (i) for theory testing, model faithful to the original theory; (ii) for imitation of observations, model authenticated at both individual and aggregate levels of behaviour.
QUOTE[arend-2022-nk-modelling-commentary]: (ii) for the imitation of observations—that the model be
QUOTE[arend-2022-nk-modelling-commentary]: cated at both the individual and aggregate levels of behavior.
QUOTE[arend-2022-nk-modelling-commentary]: (i) for theory-testing—that the model be faithful to the
- Agents that evolve on one landscape with low rationality but compete on another with high rationality are "problematic for validation".
QUOTE[arend-2022-nk-modelling-commentary]: Having evolution occur on one landscape that involved
- Calibrating to real observations helps: simulations generate "sort-of-real data, especially when the simulation is calibrated to a set of real observations" and coded on accepted theory.
QUOTE[arend-2022-nk-modelling-commentary]: Such computational simulations generate sort-of-real data, especially
QUOTE[arend-2022-nk-modelling-commentary]: when the simulation is calibrated to a set of real observations for specific conditions and
- Arend gives NO technical implementation checklist (no guidance on RNG, tie rules, landscape generation, replication, sensitivity analysis, number of runs, or convergence criteria). What it implies for specification: state explicitly what is and is not modelled, and justify any simplification; it asks for more transparency because NK models are "black boxes" (L23).
- Note: Arend cites Ganco & Hoetker (2009) as the methodology paper on NK modelling; that paper is NOT among the papers I was given and was not read.

---------------------------------------------------------------------------
# PART C. Comparison with docs/dossiers/nk-landscape-search.md and .review.md
---------------------------------------------------------------------------
CONFIRMS
C1. Dossier Sec.2: Phi = average of N contributions; K=0 additive single maximum. Levinthal confirms (fitness = average; K=0 single peak).
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: particular organization is simply the average for the N
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: If K equals zero, then there is a single peak in the fitness space.
C2. Dossier Sec.2: contribution tables over 2^(K+1) inputs; Kauffman/management convention i.i.d. U(0,1) (tagged unverified, review "not checked"). NOW CONFIRMED for Levinthal: U(0,1), 2^(K+1) entries [image-checked]. (Quotes in A1.)
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: distribution ranging from 0 to 1, is assigned to constitute
C3. Dossier Sec.2/9: "Interaction structure must be chosen explicitly". Levinthal uses adjacent/successive neighbours with circular wrap and only says the random-partner version behaves "similarly" (citing Kauffman 1989, not tested here). So the published management baseline is the ADJACENT (circular) structure; this supports making the neighbourhood a declared parameter.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: the K successive elements in the string.* Thus, the value
C4. Dossier Sec.5 (tie, order, strict improvement "None of these choices is fixed by the sources") and Sec.9 uncertainty 1: CONFIRMED that Levinthal leaves tie rule, neighbour order and steps-per-period unspecified (A10 items 1-3); first-improvement (not best-improvement) IS specified.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: the first superior form that it discovers.
C5. Dossier Sec.3: one-bit hill climbing plus long jumps; Sec.2: "Whether it uses one-bit moves, long jumps ... I could not confirm". Now confirmed: one-bit neighbourhood, first-superior rule, long jump = uniform random redraw of all N attributes, accepted only if strictly superior (noise-free case), one attempt per period. (Quotes in A2-A3.)
C6. Dossier Sec.2 (Levinthal abstract-level): reorientation associated with survival for tightly coupled but not loosely coupled organisations; founding form persistent. CONFIRMED in body text (Fig 7; Conclusion). (Quotes in A7, A9.)
C7. Dossier Sec.4 item 1 (K=0: every climber reaches the maximum): consistent with Levinthal, Fig 1 K=0 ends at one form.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: to this optimum.
C8. Dossier Sec.5/Sec.6 "budget-matched random search null" and "search stream separate from landscape": not addressed by either paper (neither gives seeds or streams); dossier's own derived guidance stands.
C9. Dossier Sec.5 Arend: "argues descriptions of NK overly rosy; lists limitations; NK may be unnecessary at best and misleading at worst; critiques one theory-testing and one theory-building application." CONFIRMED by the full text (B0, B3). The abstract wording:
QUOTE[arend-2022-nk-modelling-commentary]: the NK approach may be unnecessary at best, and misleading
QUOTE[arend-2022-nk-modelling-commentary]: at worst. We discuss the implications of these analyses and update past suggestions for
C10. Dossier Sec.7 "where the analogy breaks": (1) no causal story for why policies interact, (2) binary/equal weights arbitrary, (3) instantaneous noiseless complete evaluation, (4) fixed environment, (5) "long jump" has no operational organisational measure. Arend's Table 1 confirms (1) (L19 arbitrary function form, "without any check on why that closeness appears"), (2) (L17 binary), (3) (L3, L9), (4) (L12), and the random-draw long jump (L5). Levinthal's noise section itself relaxes (3). (Item 5 is not addressed by Arend directly.)
C11. Dossier Sec.9 recommended verdict "BUILD WITH CAVEATS": consistent with Arend (complement not substitute; onus on researcher).

CONTRADICTS / NEEDS CORRECTION
D1. Dossier Sec.4 item 2 says K=N-1 is a check (count 2^N/(N+1)). NOT contradicted, but note Levinthal never simulated K=N-1: highest K was 8 for N=10 (A8). Hence no published Levinthal number exists for the K=N-1 edge; that test can only be checked against theory, not against this paper.
D2. Dossier Sec.3 prediction "long jumps raise terminal fitness at higher K at a cost in path instability" is NOT a Levinthal result. Levinthal reports distinct-form counts, survival of incumbents and a long-jump/survival ratio, never "terminal fitness" or "path instability". Mark the dossier statement as the dossier's own [derived]; it is not supported by these papers. Evidence on terminal fitness vs K in the paper is limited to footnote 8 (expected maximum rises with K; mean of local peaks falls slightly) and Fig 2 (fitness of four peaks on one landscape).
D3. Dossier Sec.3 falsification: "terminal fitness of hill-climbing declines with K". Levinthal does NOT report mean terminal fitness of local search by K; only footnote 8 on the peak heights (average local peak value "declines slightly with K"). So the direction is stated there, as a weak average-local-peak effect, not shown by data.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: peaks declines slightly with K, but the number of local peaks
D4. Dossier Sec.2 treats "Levinthal" as possibly involving "acceptance thresholds": Levinthal has NO acceptance threshold; acceptance is strictly-superior only, except in the noise extension where inferior forms can be adopted through error (not a threshold).

CANNOT SETTLE (not addressed by either paper)
S1. Random vs adjacent neighbour effect on local optima counts (dossier Sec.2 Ochoa vs Buzas conflict; review correction 1). Levinthal's footnote 4 only asserts similarity by citation (Kauffman 1989) and Levinthal's own runs use adjacent circular; Arend does not address it. The disagreement remains unresolved by these papers.
S2. Tie rules, RNG streams, integer-hash landscapes, 64-bit bounds (dossier Sec.5): not addressed by either.
S3. Number of local optima vs K: Levinthal's Fig 8 (N=10, K=0..8, 100 landscapes, adjacent circular, U(0,1)) gives an empirical curve increasing with K [fig-read only; no printed numbers], which can serve as a qualitative check but cannot settle the dossier's Buzas orthant formula (normal weights) for uniform weights. No numeric table is printed in the paper.
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: for a given value of K and the mean value perturbed by
S4. Review item "Rivkin 2000 'snared on low local peaks'": neither paper addresses Rivkin 2000; Levinthal uses a similar idea about being "trapped" at suboptimal peaks but that is Levinthal's, not Rivkin's. So the review's "drop it" stands for Rivkin; the idea itself appears in Levinthal:
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: This property of organizations being
QUOTE[levinthal-1997-adaptation-rugged-landscapes]: suboptimal local peak is clearly an
S5. Whether "population selects or imitates" coupling is wanted (dossier Sec.1): Levinthal's model does couple search with selection/birth; implementation details of that coupling are partly unspecified (A4, A10 item 1).
S6. Rivkin & Siggelkow 2003 content: only referenced in Arend (exception list) for heterogeneity in alternatives seen and controlled initial populations; the paper itself remains unread.
QUOTE[arend-2022-nk-modelling-commentary]: include heterogeneity in firms in terms of the number of
S7. Dossier Sec.8 "no search for existing NK software": not touched by either paper.

ADDITIONS the dossier lacks (from these papers)
- Levinthal's exact period structure (survive -> search -> birth), birth mixture by genetic load, fitness-proportional replication, noise extension (E = Delta*epsilon; epsilon 0.01/0.025), landscape shock (respecify first element's contribution at period 25), N=10, pop 100, 100 runs, max K=8.
- Arend: landscape complexity depends on N, K, levels and K-function forms, not K alone (B3); call for explicit statement of what is not modelled (B5).
