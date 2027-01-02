# Dossier: aspiration-level adaptation and problemistic search (behavioral theory of the firm)

Status: DRAFT by a search agent. Not approved. Every claim below is either tagged [verified: <url or citation, what was read>] or [unverified: why]. Never state a citation, equation or result you did not read in a source; write "unverified" instead.

Reading coverage, stated up front. READ as text: (S) Sinha, Bromiley & Joseph, "Aspiration Adaptation: A Test and Comparison of the Cyert and March Model" (working-paper PDF at eller.arizona.edu; I saw no journal/year on the text, so treat as an unreviewed secondary source); (G) the Cambridge sample PDF of Greve 2003 (front matter, contents, Ch.1 introduction only; NOT Ch.3 "Model"); (A) an unpublished-looking PDF "Aspiration levels and exploration-exploitation: an adaptive learning approach" (eller.arizona.edu; authors not visible to me; abstract and intro read). NOT read (fetch blocked, paywalled or no text): Cyert & March 1963, Levinthal & March 1981, Lant 1992, Audia & Greve 2006, Audia & Greve 2021, Posen et al. 2018, Posen & Levinthal 2012, Greve 2003 Ch.3/5. Anything about those is [unverified] and comes only from citing papers or search-result snippets.

## 1. Question served
- RQ: when does performance-triggered search (search rises when performance is below an adaptive target) produce organizational change, stability or mis-calibrated persistence, and how do the aspiration-update rule and the search response jointly shape adaptation? Audience: organizational theory / strategy (BTOF, Carnegie school) and the simulation-methods community.
- Fit to the lab: it is a *decision-rule* mechanism on entities, with a feedback variable (own performance, peer performance). It needs a performance measure, a peer set and a search operator; it does not by itself generate groups, bonds or encapsulation. Whether it serves "organization without predetermined forms" depends on what the search operator acts on (strategy choice vs. partner choice vs. structure). That is a design decision, not a property of the theory. [analysis]

## 2. Formulation

### 2.1 Aspiration update rules (as reported in S; primary texts not read)
- Cyert & March (1963, p.123) form, as quoted in S: `A_t = a1*A_{t-1} + a2*P_{t-1} + a3*C_{t-1}`, with a1+a2+a3 = 1 (A aspiration, P own performance, C performance of comparable firms). [verified: S, eq. (1) and text; Cyert & March itself unread]
- Greve (2003a) weighted-average form, as reported in S: historical aspiration `HA_t = a2*HA_{t-1} + (1-a2)*P_{t-1}` (eq. 2, exponential smoothing); overall `A_t = a1*IndustryPerf_{t-1} + (1-a1)*HA_{t-1}`-type combination (S eq. 4 writes it as a1*Industry + (1-a1)(1-a2)*sum over lags of a2^k * P_{t-1-k}; the exponents were garbled in the PDF text extraction, so the exact index is [unverified]; my reading of eq. 2 implies the geometric-lag form). a1,a2 >= 0 (S says "non-negative and sum to one", which is inconsistent with a1 and a2 being two independent smoothing weights; I cannot resolve this from S; flag). Greve estimated weights by grid search and S reports the best fit as a1 = 0.8 (industry/social weight), a2 = 0.2. [verified: S text; Greve book chapter unread, so value and notation are second-hand]
- S's own grid (increments of 0.1 from 0 to 1) in its simulated-firm data chose 0.9 / 0.1. [verified: S] This is a fit to one dataset, not a published "range"; no theory-given range exists in what I read.
- Separate model (Greve 1998, 2003b; Harris & Bromiley 2007), as reported in S: self-aspiration = exponentially weighted moving average of prior performance (Greve) or simply last-year performance (Harris & Bromiley); social aspiration = prior-year industry mean; each enters with its own coefficients above/below. [verified: S; originals unread]
- Switching model (Bromiley 1991), as reported in S: `A_t = Industry_{t-1}` if `P_{t-1} < Industry_{t-1}`, else `A_t = alpha*P_{t-1}` with alpha = 1.05 (S says modest changes in alpha do not change results). [verified: S eq. (5); original unread]
- Levinthal & March (1981) aspiration rule: [unverified: paper not accessible; only bibliographic record confirmed via search]. Do not assume it is one of the above.
- Common implementation choice flagged in S: the social reference is typically the *one-period-lagged industry mean*; "comparable firms" selection is a free modelling decision. [verified: S]

### 2.2 Search response
- Core qualitative rule: search/change is initiated when performance is below the aspiration level; attainment discrepancy (P - A) is the activation signal. [verified: S intro, G Ch.1 ("initiating search and change activities when performance falls below the aspiration level")]
- Functional form of the search-intensity response (linear, threshold, probability, splined): [unverified in primary]. S says the weighted-average empirical models are "splined to allow for a kink when attainment discrepancy changes signs". [verified: S] Greve describes empirical work with separate slopes above and below, not a normative functional form. [unverified beyond Ch.1 statement]
- Asymmetry (Greve): improved performance above aspiration lowers the rate of change considerably, but the same-size deterioration produces a "barely perceptible increase" in the rate of change; organizations "react conservatively to negative performance feedback". [verified: G Ch.1, direct statement by Greve as a summary of his results]
- Contrary/complicating findings: Audia & Greve (2006) report that whether low performance increases or *decreases* risk taking depends on resources (slack buffers; resource-poor firms retrench), i.e. the sign of the below-aspiration response is moderated. [unverified: read only from a search-result abstract summary, not the paper]
- Levinthal & March (1981) and Posen & Levinthal (2012) as simulation precedents: existence and venue confirmed via search snippets only (JEBO 2(4):307-333; Management Science 58(3):587-601; the latter is described as a multi-armed-bandit model, not NK). [unverified: contents unread]

## 3. Concept test (CLAUDE.md rule 2)
- Mathematical meaning: A is a state variable following a linear (possibly piecewise-linear) low-pass filter of performance histories; search rate s = f(A - P) with f monotone, possibly kinked at zero. The pair (A, P) defines a discrete dynamical system; with A feeding back on P through search outcomes the system is closed. [analysis]
- Computational meaning: each entity carries A (and per-dimension A if multiple goals); each tick updates A from observed P and a peer statistic, then draws a search action with intensity depending on the gap. Requires peers and a definition of "performance".
- Theoretical correspondent: Simon satisficing; Cyert & March "problemistic search" and "slack search" [unverified: original unread; secondary statements only]. Aspiration as "encoding" of continuous outcomes into success/failure (Simon 1955, as cited in A). [verified: A intro]
- Observable: time series of A, P, search events per entity; rank of entities' search rates vs. gap; survival of low performers.
- Prediction: (i) search rate higher for P<A than P>A; (ii) response asymmetric (steeper drop above than rise below per Greve); (iii) A tracks P with lag, so sustained improvement raises the bar ("treadmill"), sustained decline lowers it (S's data show decision makers *lowered* aspirations over time, with a significant negative lagged-aspiration coefficient in the Cyert-March fit, -0.213, p=0.000). [verified: S Table 2 and text]
- Falsification: with shuffled feedback (see 6) the gap-search coupling disappears; if search rate is equally sensitive above and below A, Greve's asymmetry is not reproduced; if fixed A and adaptive A give indistinguishable outcomes across seeds and environments, the adaptation part carries no weight in that world.

## 4. Known answers usable as tests
Only checks I can derive from equations I read; none is a published benchmark of a full simulation.
1. Constant performance: from `HA_t = a*HA_{t-1} + (1-a)*P` with constant P, `HA_t - P = a^t (HA_0 - P)` exactly. Test: after t ticks HA equals P + a^t(HA_0-P); with integer fixed-point, compare against rational reference computed with exact fractions. [derived from S eq. 2; verified as algebra]
2. Weights: a1+a2+a3=1 and all A in [min P, max P] convex-hull (Cyert-March form): A must stay within the convex hull of its inputs. Property test. [derived from S eq. 1]
3. Fixed point: if every entity earns the same constant P and starts at A0=P, A stays P forever in the weighted forms (and in Cyert-March).
4. Switching rule: a firm at or above industry mean has A = 1.05*P > P, so it is always *below* aspiration the next period when P is unchanged (dissatisfaction by construction). Test that implementation reproduces this. [derived from S eq. 5]. Note this rule with positive P only; sign-behaviour when P<=0 is undefined (multiplying a negative P by 1.05 lowers the bar). [analysis]
5. Qualitative empirical targets (not quantitative tests): asymmetric response (G Ch.1); social reference dominates self reference in several datasets, e.g. S's separate-model coefficient 0.841 (social) vs -0.056 (self, n.s.), 1,457 obs, 336 groups, from a *student business-simulation* setting. [verified: S]
6. The search-side dynamics have no closed-form benchmark in anything I read. Small cases (two entities, 1-D landscape, three ticks) must be computed by hand by the implementer.

## 5. Pitfalls
Literature level:
- Disagreement about which aspiration rule is right: the comparison in S finds the separate model best on AIC/BIC (6307.1), weighted next (6324.2), Cyert-March close behind (6329.2), switching much worse (6896.1) in one simulation-game sample. [verified: S] S concludes that the "weights sum to one" assumption of Cyert-March is not supported and that Greve-style grid-searched weights should be compared with unconstrained ones. [verified: S] Other datasets disagree: Mezias et al. (2002) find prior aspiration dominates; Washburn & Bromiley (2012) find contingent influences; social-comparison results are "equally mixed" (Posen et al. 2018; Verver et al. 2019). [verified as reported in S; originals unread]
- Measurement: most empirical studies cannot observe A; they use proxies, so "aspiration models" are partly observationally equivalent or mis-specified proxies. [verified: S]
- A claim that high aspirations increase exploration is contested: "recent reviews of empirical work have challenged the widely held belief that high aspiration levels lead to more exploration" and the bandit experiment in A finds high aspiration -> more exploitation, narrower exploration, and worse performance in unstable environments. [verified: A abstract; the experiment's own validity not audited; review citation is Posen et al. 2018, unread]
- The gap-search theory is informal; "search" is not specified as an operator in the sources I read, so simulation results depend on operator choice. [analysis]
- Reported "parameter ranges" come from estimation on particular data (0.8/0.2 Greve; 0.9/0.1 S; 1.05 Bromiley), not from theory. Treat as defaults to sweep, not as constants. [verified as reported]

Numeric / integer-only hazards (mine; each needs an explicit decision record):
- Fixed-point weights: represent a in [0,1] as integer numerator over a power-of-two or fixed denominator D (e.g. 2^16). `HA' = (a*HA + (D-a)*P) / D` needs a rounding rule (floor, half-up, half-even). Floor causes systematic downward drift of A (bias of up to 1 LSB per tick, cumulative); since search triggers on P<A, a biased-low A makes the entity *less* dissatisfied, a biased-high A more. Choose and document; test that a constant P drives A to P exactly (floor rounding can leave A stuck up to ~D/(D-a) LSB above or below P depending on direction; verify with test 4.1 in exact fractions).
- Weights must sum to exactly D: enforce `a3 = D - a1 - a2` rather than three independent roundings.
- Overflow: product a*HA requires widening (value range x D); choose 64-bit intermediate or bounded performance range.
- Negative performance: integer division of negatives truncates toward zero in C-like languages but floors in Python; the sign of the rounding error flips. State it.
- Switching rule with alpha = 1.05 needs alpha as 21/20 or a fixed-point integer; negative or zero P invalidates the semantics (above).
- Ties: the gap P == A is a measure-zero event in floats but common in integers. Decide whether "at aspiration" triggers search (S's dummy uses "performance > aspirations"; so equality counts as "below"). [verified: S says dummy = 1 if performance > aspirations]
- Update ordering: A uses P_{t-1} and peer stats from t-1 in all published forms; a simultaneous vs. sequential update across entities changes the peer mean seen by later entities. Use a snapshot. Include self in the peer mean? Unspecified in what I read. [unverified]
- Peer group: industry mean over all entities vs. neighbours vs. own group; with few entities the mean is noisy and self-inclusive.
- RNG: search-trigger draws must come from a per-entity stream derived from entity id, not draw order, or reordering changes results. Threshold-vs-probabilistic trigger: a probabilistic trigger p = g(gap) needs integer probability (compare a uniform integer to a scaled integer), and g must saturate in [0,1].
- Multiple goals (profit, growth, ...) need a rule for attention allocation; Greve's book treats that (Ch.3 contents list), unread here.

## 6. Null and ablation fit
- Fixed aspiration (A constant): removes adaptation, keeps the search trigger. Meaningful. Tests whether adaptation matters.
- Aspiration = current performance (A_t = P_t, gap always zero): removes the gap signal. Meaningful as "no problemistic trigger".
- Search rate constant regardless of gap (matched marginal search rate): removes feedback coupling while keeping search frequency. Meaningful and the most important null for the "problemistic" claim.
- Shuffled feedback (entity receives another entity's P/A, or own P permuted across time): preserves marginal distributions of the gap, destroys contingency. Meaningful; permute within seed using a dedicated stream.
- Symmetric response (same slope above and below): ablates the Greve asymmetry. Meaningful.
- Weight sweeps (self-only, social-only, each rule from 2.1): not nulls but model-comparison arms; S suggests rule choice alone can change conclusions.
- Slack-search/resource moderator removed: only meaningful if resources exist in the world. [unverified: Audia & Greve unread]
- No meaningful null for "aspirations are socially constructed" as a claim; the mechanism can only show the rule's consequences.

## 7. Translation chain
- Behavioural mechanism: satisficing managers compare outcomes with targets shaped by own history and peers; dissatisfaction triggers search. [verified as framing: S, G, A]
- Abstract mechanism: per-agent adaptive threshold (low-pass filter of own and peer payoff) gating an exploration operator.
- Organizational construct: organizational change/innovation/risk taking in response to performance feedback. Tested on firms in Greve's work (book summary: R&D, product innovation, facility investment, strategic change per G contents). [verified: G contents; results unread]
- Empirical prediction: change rate falls with success more than it rises with failure.
- Where it breaks: the human cognitive parts (salience, attention allocation, managerial choice of referent, conflict among coalitions) are abstracted into coefficients. A simulated entity does not "decide" which reference to attend to unless the switching rule or attention weight is explicitly implemented. Also, applying a rule defined for a firm's top management to agents in a world that lacks firms presupposes the organization-level agent, which is in tension with "no predetermined organizational forms" if the aspiring entity is the firm. Applying it to individual agents inside groups is a different claim (individual-level aspiration and group-level outcome) and the literature I read does not license it. [analysis]

## 8. Prior art and novelty
- Aspiration models as simulation components exist: Levinthal & March (1981), Posen & Levinthal (2012; bandit), and NK-landscape work combining aspiration-driven search (search snippets point to Zeijen et al. 2025, Strategic Management Science, with upper aspiration and lower survival reference points, and a 2023 INFORMS paper). [unverified: contents unread beyond result snippets; Zeijen PDF and INFORMS fetch returned 403]
- Reviews: Posen, Keil, Kim & Meissner (2018), Academy of Management Annals 12(1):208-251, which argues for more cognition and a process view; whether it reviews simulations: [unverified: not read]. Keil, Posen & Workiewicz computational follow-up mentioned in a snippet: [unverified].
- Code/tools: none found or checked. Do not claim novelty. Any novelty would be only about embedding the rule in a world without predefined firms, and that would need a separate prior-art search.

## 9. Verdict
NEEDS PRIMARY-SOURCE READ before the search-response side is specified; the aspiration-update side can be BUILT WITH CAVEATS now.
- Build now (caveated): aspiration update as a swappable rule with at least (a) fixed, (b) weighted average of own-history EMA and peer mean, (c) Cyert-March three-term, all in exact integer arithmetic with an explicit rounding mode; plus the constant-performance exact-fraction test (4.1) and the convex-hull and fixed-point property tests. Smallest first version: one scalar goal, search = Bernoulli trigger with p a piecewise-linear function of the gap with separate slopes above/below, and the four nulls in section 6 (fixed A, constant search rate, shuffled feedback, symmetric slope).
- Before specifying the search response, read Greve 2003 Ch.3 and Ch.5.2, Levinthal & March 1981 and Posen et al. 2018 (obtain through library access; web fetch failed).

Three biggest uncertainties
1. The search-intensity functional form and the below-aspiration sign are unverified: I read only Greve's Ch.1 summary, and Audia & Greve suggest the sign depends on slack/resources. A simulation using a fixed "more search when below" rule may embed a contested assumption.
2. The aspiration-update formulas are second-hand (S, a working paper using student-simulation data) with garbled exponents and an unresolved "weights sum to one" ambiguity for Greve's two parameters; published parameter "ranges" are data-fitted values (0.8/0.2, 0.9/0.1, 1.05), not theory.
3. Applicability: all evidence is at firm level on performance feedback; whether a rule of this kind makes sense for entities in a world with no predefined organizational forms, and what "performance" and "peers" mean there, is not addressed by any source I read.

## 10. Corrections from the second-pass review (see aspiration-adaptation.review.md)
- Fixed-point rounding claim is WRONG as written. For integer values HA'-P = floor(a(HA-P)/D): with floor rounding A can be stuck only BELOW P, by less than D/(D-a) units, and reaches a fixed point; it does not accumulate. Half-up rounding gives a symmetric stuck error. Choose and declare the rounding rule; test it.
- Sinha et al. say the weights "sum to one" (contradicting their eq. 4); unresolved. Their headline finding that the Cyert-March coefficients sum to 0.78 is omitted above; the convex-hull test fails on their own estimates. Their "separate" model multiplies by growth rates.
- "2023 INFORMS paper" is probably Zeijen et al., Strategy Science 10(3):263-279, counted twice.

## 11. Corrections after reading the papers (2027-01-02; see specs/ and the second-pass review)
- Levinthal & March 1981 uses G_t = b1*P_(t-1) + (1-b1)*G_(t-1) (b1 = 0.1), not the Cyert-March three-term rule, and its search is not gap-triggered (binary success/failure, propensities updated by 0/1 reinforcement). Greve ch. 3 and 5: weights sum to one by construction; the search response is a linear spline with a kink at P = L (P = L counts as below aspiration), no coefficients given. Audia & Greve 2006: 11 firms, 178 firm-years; small firms cut expansion below aspiration. Full detail: specs/aspiration-group.md.
