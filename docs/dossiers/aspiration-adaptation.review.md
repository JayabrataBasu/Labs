# Review: aspiration-adaptation.md

Reviewer: independent agent. Date: 2027-01-01. Method: re-downloaded and text-extracted (S) Sinha, Bromiley & Joseph working paper, (A) the aspiration/exploration-exploitation paper, (G) the Cambridge sample PDF of Greve 2003; bibliographic records via web search; arithmetic in Python. Not accessible to me: Cyert & March 1963, Levinthal & March 1981 (text), Lant 1992, Audia & Greve 2006 (text), Posen et al. 2018 (text), Greve Ch.3/5, Zeijen et al. (text), Washburn & Bromiley 2012 and Verver et al. 2019 (no record found).

## Citations
| Citation | Finding |
|---|---|
| Sinha, Bromiley & Joseph, "Aspiration Adaptation: A Test and Comparison of the Cyert and March Model" (eller.arizona.edu PDF) | confirmed as a document and authors; working paper, no journal |
| Greve 2003, Cambridge UP, *Organizational Learning from Performance Feedback* | confirmed (2003; sample chapter read) |
| Levinthal & March 1981, JEBO 2(4):307-333 | confirmed (RePEc; DOI 10.1016/0167-2681(81)90012-3) |
| Posen & Levinthal 2012, Mgmt Sci 58(3):587-601 | confirmed ("Chasing a Moving Target"; multi-armed-bandit model) |
| Audia & Greve 2006 (dossier gives no volume) | exists: Mgmt Sci 52(1):83-94, "Less Likely to Fail ..." |
| Posen, Keil, Kim & Meissner 2018, AMA 12(1):208-251 | confirmed ("Renewing Research on Problemistic Search"; author order per AMiner) |
| Zeijen et al. 2025, Strategy Science | confirmed: Zeijen, Romagnoli, Marengo, Strategy Science 10(3):263-279, DOI 10.1287/stsc.2023.0072 |
| "a 2023 INFORMS paper" (dossier Sec 8) | not found as a separate item. The Zeijen DOI carries "2023" (stsc.2023.0072), so this may be the same paper counted twice. Unresolved. |
| Mezias, Chen & Murphy 2002 | confirmed (Mgmt Sci 48(10):1285-1300) |
| Washburn & Bromiley 2012; Verver et al. 2019; Harris & Bromiley 2007; Bromiley 1991; Greve 1998/2003b | only known as cited in S; I could not find independent records for Washburn & Bromiley 2012 or Verver 2019. Not fabricated by the dossier (S cites them) but unconfirmed. |
| "Keil, Posen & Workiewicz computational follow-up" | could not access |

## Claims
| Claim | Dossier tag | Finding |
|---|---|---|
| Cyert & March (1963, p.123): A_t = a1 A_{t-1} + a2 P_{t-1} + a3 C_{t-1}, sum =1 | verified (S eq. 1) | confirmed in S ("According to Cyert and March (1963: 123) ...; a1+a2+a3 = 1"). Original unread. |
| Greve HA_t = a2 HA_{t-1} + (1-a2) P_{t-1} (eq 2); eq 3 geometric form; eq 4 overall | verified | confirmed. Eq 2 readable; eq 3 = (1-a2) sum a2^k P; eq 4 = a1 Industry + (1-a1)(1-a2) sum a2^k P. The dossier's "exponents garbled" is true of the extraction, but the form follows from repeated substitution of eq 2. |
| S says a1,a2 "non-negative and sum to one" (inconsistent with eq 4) | flagged | confirmed that S says this and that it is inconsistent as written: eq 4 needs only a1,a2 in [0,1]. Note both reported optima (0.8/0.2, 0.9/0.1) do sum to 1, so S may have restricted the grid to a2=1-a1. Still unresolved; good flag. |
| Greve grid search a1=0.8, a2=0.2 | verified (S) | confirmed ("arriving at a1 = 0.8 and a2 = 0.2"; high a1 = industry dominates) |
| S's own grid, 0.1 steps, chose 0.9/0.1 | verified | confirmed |
| Separate model (Greve 2003b; Harris & Bromiley 2007): self = EWMA or last year, social = prior-year industry | verified | confirmed in S, with a caveat: S's own implementation sets self-aspiration = past performance x own growth rate and social = past performance x market growth. |
| Switching model (Bromiley 1991): A = Industry if P < Industry, else 1.05 P | verified (S eq 5) | confirmed; S text says ">=" in eq 5, its Table 1 says ">". Harmless, but the tie case differs between the two. |
| Social reference = one-period-lagged industry mean | verified | confirmed |
| Search begins when performance below aspiration | verified, S, G | confirmed (G: "The mechanism of initiating search and change activities when the organizational performance falls below the aspiration level") |
| Weighted-average models "splined" at the sign change | verified | confirmed |
| Greve asymmetry: improvement drops change rate considerably; same-size deterioration gives "barely perceptible increase"; "react conservatively to negative performance feedback" | verified | confirmed in G Ch.1 verbatim. It is Greve's forward-looking summary of his results, not a result read in detail. |
| Audia & Greve 2006: sign of below-aspiration response depends on resources | unverified (snippet) | consistent with search abstract: below-aspiration performance reduces risk taking in small firms. Correctly tagged unverified. |
| Simon (1955) aspirations encode outcomes into success/failure | verified (A) | confirmed (A: "aspirations perform an encoding function") |
| S: lagged-aspiration coefficient -0.213, p=0.000; decision makers lowered aspirations | verified | confirmed (Table 2 and text). Also in S: C&M coefficients sum to 0.78, which S reads as rejecting "sum to one"; the dossier does not mention it but this is the central result. |
| AIC: separate 6307.1 < weighted 6324.2 < C&M 6329.2 << switching 6896.1 | verified | confirmed verbatim |
| S concludes sum-to-one not supported; grid-searched weights should be compared with unconstrained | verified | confirmed |
| Separate model social 0.841, self -0.056 (n.s.), n=1,457, 336 groups, student business simulation | verified | confirmed (self p=0.289 in text, 0.286 in table; immaterial). Data are MBA student teams. |
| Mezias 2002: prior aspiration dominates; Washburn & Bromiley: contingent; social comparison "equally mixed" (Posen 2018; Verver 2019) | verified as reported in S | confirmed as S reports them |
| Proxies for A dominate empirical work | verified | confirmed (S: "studies lack direct measures of aspirations and instead use various proxy measures") |
| A's abstract: high aspiration -> more exploitation, narrower exploration, worse in unstable environments; "recent reviews" challenge the belief | verified | confirmed verbatim. The dossier's identification of "recent reviews" with Posen et al. 2018 is an inference; A cites "Posen ... 2018; Schilke 2012". |
| S dummy = 1 if performance > aspirations, so equality counts as "below" | verified | confirmed in Table 2 ("dummy, performance> aspirations =1"), so equality is coded 0. Inference about equality follows. |
| Greve book contents: R&D, product innovation, facility investment; sec 3.4 goal variables | verified | confirmed (contents list) |
| Posen & Levinthal 2012 is a bandit model | unverified | confirmed (abstract) |
| Levinthal & March 1981 rule, Lant 1992, C&M 1963 details | unverified | not checked (honestly tagged) |

## Derived tests (re-done)
| Statement | Finding |
|---|---|
| 4.1: HA_t - P = a^t (HA_0 - P) for constant P | confirmed with Python `Fraction` (t=1..5, a=1/5, HA_0=100, P=7) |
| 4.2: A in convex hull of inputs | correct for non-negative weights summing to 1; fails for S's own estimated coefficients (negative -0.213, sum 0.78), so it is a property of the model form, not the data |
| 4.3: fixed point A=P | correct |
| 4.4: switching rule gives A=1.05P > P when P>0 | correct; at P=0 A=P (gap 0), at P<0 A<P. Dossier notes positive P only. |
| Fixed-point rounding: "floor rounding can leave A stuck up to ~D/(D-a) LSB above or below P depending on direction" | CONTRADICTED in part. With integer HA, P: HA' - P = floor(a(HA-P)/D). Floor is stuck only BELOW P (e=-1 maps to -1 for any a>0); from above it converges to exactly P. Stuck depth m satisfies m < D/(D-a) (checked for D=2^16, a=D/2, 3D/4, 65000: stuck at -1, -3, -122 vs bounds 2, 4, 122.3). A is never stuck above P under floor. With half-up rounding, the stuck error is symmetric (+/- up to ~61 for a=65000). |
| Floor "bias up to 1 LSB per tick, cumulative" | contradicted: bias per tick is bounded and the deviation reaches a fixed point; it does not accumulate without limit for constant P (it can accumulate while P varies). |
| Floor/truncation differs for negatives (Python floors, C truncates) | correct |
| Weights must sum exactly to D; widening for products | correct |

## Corrections needed
1. Fix the rounding claim: floor leaves A stuck only below P (by at most ~D/(D-a) LSB); it does not drift cumulatively; exact fractions and half-even/half-up tests should target this fixed-point error. Also note that a biased-low A means less search (dossier's direction is right).
2. Sec 8 "2023 INFORMS paper": likely the same Zeijen et al. paper; give full citation (Strategy Science 10(3):263-279) or delete.
3. Sec 2.1 should say S's "separate" implementation multiplies by growth rates; the dossier presents it as Greve/Harris-Bromiley's form.
4. Add S's headline result (C&M coefficients sum to 0.78, lagged aspirations negative) next to the convex-hull test, since it shows real data violate the model's own constraints.
5. The Posen 2018 link to A's "recent reviews" is inference; mark it so.
6. Washburn & Bromiley 2012 and Verver et al. 2019 should be flagged "known only from S".
7. Clarify S's eq 5 (">=" in text vs ">" in table) when writing the tie rule for the switching model.

## Tally
Citations: 6 confirmed, 1 not found ("2023 INFORMS paper"), 4 known only through S or inaccessible.
Claims (18 rows + 7 derived): 17 confirmed, 2 contradicted (rounding claims), 1 not found (as separate item: 2023 INFORMS), inaccessible items correctly tagged unverified (Levinthal & March rule, Lant, C&M originals, Audia & Greve text).
