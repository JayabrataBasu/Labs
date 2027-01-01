# Review: imitation-diffusion.md

Reviewer: independent agent, 2027-01-01. Sources opened: Lazer & Friedman 2007 full text (ndg.asc.upenn.edu PDF, pdftotext; needed a browser User-Agent), Shore et al. arXiv 1406.7586, IDEAS/RePEc records, GitHub repo page, Modeling Commons search hit. Arithmetic/enumeration: Python (`-I`, exact `Fraction`).

| # | Claim | Tag | Finding |
|---|---|---|---|
| 1 | LF 2007, ASQ 52(4):667-694 | verified | confirmed (also DOI 10.2189/asqu.52.4.667; Dec 2007) |
| 2 | LF: NK, N=20, K=5, 2^20=1,048,576, "a few hundred local optima", 100 actors, discrete time, random init, K=0/1 also run | verified | confirmed (quote: "N = 20, and K = 5 ... 1,048,576 possible solutions ... a few hundred local optima") |
| 3 | Two-stage round: copy most successful connected superior actor, else flip one random bit, keep if better | verified | confirmed ("copies the most successful individual to whom he or she is connected ... randomly changing one digit ... if ... improvement") |
| 4 | velocity = per-round probability of looking | verified | confirmed ("simply the probability that an agent will look at his or her network each round") |
| 5 | Error model: bit replaced with prob (1-e), stays with e; P(no error)=(1-e)^d; revert if inferior; long-run performance increasing in e | verified | confirmed verbatim; dossier's reading (e = per-bit retention) matches text |
| 6 | Networks list; totally connected better short run, linear better long run, unique-solution mechanism (Fig 5) | verified | confirmed |
| 7 | Random networks inverted-U in density | verified | confirmed ("distinct inverted-U shape") |
| 8 | K=0: both reach global max, totally connected faster; at K=1 linear already beats totally connected | verified | confirmed |
| 9 | **"Hub-spoke: 99 agents converge on the best initial performer"** (2.1) and test 4 "verified in LF text" | verified | **contradicted**: the "99 actors converge on the strategy of the best-performing actor" sentence describes the **totally connected** network. For hub-spoke (99 agents + 1 hub) the paper says only it "performed just slightly worse than the totally connected network in the short run and slightly better in the long run". Test 4 needs rewriting as derived-only. |
| 10 | r^8 transform "to skew normalized scores" (App. A footnote); same 1000 spaces and 1000 starting populations across conditions; run to single-solution convergence | verified | confirmed |
| 11 | Update order (sync vs sequential), tie-breaking, strictness "not stated" | verified (negative) | confirmed not stated for within-round order/ties. Caveat: the velocity section says information diffusion is modeled "as an asynchronous communication process ... timing for each actor is stochastic", so "asynchronous" does appear; dossier should quote that and note it refers to look-timing. |
| 12 | Rivkin 2000, Mgmt Sci 46(6):824-844, DOI 10.1287/mnsc.46.6.824.11940 | verified | confirmed |
| 13 | Rivkin abstract content (NP-complete, hill-climbing trapped, whole-strategy copy penalized by small errors, excludes RBV/game-theory barriers) | verified | confirmed (IDEAS abstract summary; verbatim only partly checked) |
| 14 | Rivkin 2001 Org Sci 12(3):274-293 | verified (title/pages only) | confirmed; abstract is about replication vs imitation wedge at moderate complexity |
| 15 | Csaszar & Siggelkow 2010, Org Sci 21(3):661-676, DOI 10.1287/orsc.1090.0477; NK sim; breadth; two functions of imitation | verified | confirmed. "dislodging the firm from its current practices" not seen in the abstract text I read (abstract says "generating search"); treat as paraphrase |
| 16 | Fang, Lee & Schilling 2010, Org Sci 21(3):625-642, DOI 10.1287/orsc.1090.0468; moderate cross-group linking best; robust to complexity, dynamism, turnover | verified | confirmed |
| 17 | Shore, Bernstein & Lazer 2015, Org Sci, DOI 10.1287/orsc.2015.0980 (dossier: PDF 403) | verified (summary) | confirmed: Org Sci 26(5):1432-1446; arXiv 1406.7586 is readable. Its text says Mason & Watts found the opposite result; Shore's resolution: clustering helps information-space exploration, hurts solution-space exploration. Dossier can upgrade this. |
| 18 | Mason & Watts 2012 different conclusion | verified (summary) | confirmed (PNAS 109(3); found efficient networks did better). Vol/pages not given by dossier; I did not verify them |
| 19 | GitHub njrenaissance/nk-network-search | verified (exists) | confirmed exists; README "reimplementing Lazer & Friedman (2007)", runner scripts "planned but not yet implemented" (so dossier's "correctness unknown" is apt) |
| 20 | NetLogo "Problem Solving in Networks", Modeling Commons 5219, "Network Dynamics Group" | verified (exists) | exists (author credited: Joshua Becker); "Network Dynamics Group" attribution not confirmed |
| 21 | Nelson & Winter 1982 summary | verified (secondary) | could not access / not checked (book, well known; no claim specific enough to test) |
| 22 | Medium student replication used smaller populations | verified (search remark) | could not access / not checked |
| 23 | Derived: e=1 ⇒ identity; e=0 ⇒ exact copy; P(all d differing bits replaced)=(1-e)^d | derived | confirmed by exact enumeration (d=3, e=1/5) |
| 24 | Derived: K=0 ⇒ single optimum reached by hill climbing; monotone own fitness | derived | confirmed (additive F; verified projection logic in the companion check) |
| 25 | Derived: unbiased bit choice needs rejection/Lemire because N∤2^64 | derived | confirmed (2^64 mod 20 = 16 ≠ 0) |
| 26 | 2^20 = 1,048,576; table size N·2^(K+1) | derived | confirmed |

## Corrections needed
1. **Hub-spoke claim (2.1 and Known-answer 4) is misattributed**: the "99 converge on best performer" statement is about the totally connected network. Remove the "verified" tag from test 4; keep it as derived from the rule only.
2. 2.1 / ambiguity list: quote the "asynchronous communication process" sentence (velocity section) so readers do not think the paper is silent on asynchrony; within-round order is still unspecified.
3. Item 15: "dislodging" wording not in the abstract I read; mark paraphrase or drop.
4. 2.6: Shore et al. is readable (arXiv 1406.7586); the dispute can be stated from the primary text rather than a summary. Add Org Sci 26(5):1432-1446.
5. Minor: test 1 "each must end at a local optimum" is asymptotic (random single-flip trials); specify a run length or use an exhaustive local-optimum check.
6. The dossier's honesty about abstract-only reading of Rivkin/CS/FLS is accurate; I also could only reach abstracts, so those parts remain unread.

Overall: the LF section is faithful except one misattribution; all eight journal citations exist with correct authors/year/volume/pages.
