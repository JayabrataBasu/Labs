# Review: mutual-learning-code.md

Reviewer: independent agent, 2027-01-01. Scratch work in the session scratchpad. Legend: confirmed / not found / contradicted / could not access (CNA).

File oddity: mtime 06:09:59 is about 3 min after every other dossier (06:03-06:07). Read fresh, 25,850 bytes, structure matches TEMPLATE.md (all 9 sections plus a "Reading limits" note). Nothing in it looks truncated or corrupted. One stray artefact: "pp.~1141-1175 of preprint text" (Sec. 3) is not a page range. The Rodan preprint has 40 pages, so these look like line numbers from a text extraction.

## Citations
| Citation | Dossier tag | Finding |
|---|---|---|
| March 1991, Org. Science 2(1):71-87 | cited | confirmed (Workiewicz README) |
| Jo 2024, arXiv:2401.03640 | verified | confirmed; sole author Hang-Hyun Jo. Published as Phys. Rev. E 110, 014303 (2024); the dossier omits this. |
| Rodan 2005, Scand. J. Manag. 21(4):407-428 | verified (preprint says Vol 22) | confirmed. The preprint header does say "2005, Vol 22: 407-28"; RePEc and EconPapers say vol 21(4). The dossier reports this correctly. |
| Chanda, Ray & McKelvey 2018, M@n@gement 21(3):1050-1079 | verified | confirmed. Author order differs between sources (ISB lists Ray first). |
| Chanda & Miller 2019, Strategic Organization 17(4):425-449 | unverified | confirmed to exist via a CV listing, title "Replicating Agent-based Models: Revisiting March's Exploration-Exploitation Study". The "three additional features" quote was not found by me. The dossier tags it unverified, which is right. |
| Kavanagh 2011 (cora.ucc.ie) | verified | CNA. The URL returns an HTML app shell to curl. It is an EGOS 2011 paper, "The lost experiment in exploration and exploitation". |
| Kavanagh Emerald chapter (UCD repository) | verified | confirmed, but it is a different document: "Making, Breaking and Following Rules: The Irvine Case", Res. Sociol. Org. vol 37, pp 27-54, © 2013. The abstract says "worked to constitute rather than model". The dossier calls both "Kavanagh 2011", which blurs two works and gives no title or year for the chapter. |
| Lazer & Friedman 2007, ASQ 52(4):667-694 | verified (existence) | confirmed |
| Fang, Lee & Schilling 2010, Org. Sci. 21(3):625-642 | verified (existence) | confirmed. The title is "Balancing Exploration and Exploitation Through Structural Design: The Isolation of Subgroups and Organizational Learning". |
| Miller, Zhao & Calantone 2006, AMJ 49(4):709-722 | verified (existence) | confirmed: vol 49, p. 709 start. The end page 722 was not independently confirmed. |
| Mason & Watts 2012; Shore, Bernstein & Lazer 2015 | unverified | confirmed. Shore et al. is Org. Sci. 26(5):1432-1446. The Mason & Watts PNAS paper exists. |
| Bray & Prietula 2007; Kane & Alavi 2007 | unverified | Kane & Alavi 2007 is named in Chanda et al. 2018. Bray & Prietula not checked. |
| Christensen 2015 note | unverified | cited in the Workiewicz README and Python code ("note by Michael Christensen (2015)"). The note itself was not found. The dossier's "unverified" is right. |

## Claims
| Claim | Dossier tag | Finding |
|---|---|---|
| p1 = socialization, p2 = code learning, p3 = turnover, p4 = turbulence | verified | confirmed. Jo: "p(i), q, u, v in our simplified model correspond to p1, p2, p3, p4 in the original". Rodan: "p2 in March's original model" for code learning and "pl in March's 1991 model" for socialization. I cannot see the brief, so I could not check the "brief is reversed" note. The sources agree with the dossier's ordering. |
| Workiewicz README: recreation from the paper alone is "not possible" | verified | confirmed, verbatim |
| Python source quotes March p.74 (socialization) and pp.78-79 (turnover, turbulence) | verified | confirmed in march.py |
| Footnote 1: unchanged with probability (1-p2)^k, k = those who differ minus those who do not | verified | confirmed via the Chanda et al. text: "(1 - p2)^k with k (> 0) being the number of agents in the elite group who differ from the code in this dimension minus the number who do not (March, 1991: 74)". |
| Rodan restates it as 1-(1-l)^\|k_j\| | verified | confirmed (OCR of the preprint, p[c_j -> v_j] = 1-(1-l)^\|k_j\|, k_j = sum of b_ij) |
| Zeros abstain in the R recreation | verified | confirmed. R comment: "individuals with beliefs = 0 do not vote (abstain)". Chanda et al. also say "Zero values ... of elites are ignored", and Rodan's sum rule abstains zeros too. |
| Python: strict majority, ties give no change | verified as a claim by the recreation | confirmed in the source comment |
| Python rounds (1-p2) to 2 decimals | verified | confirmed: `round((1-p2), 2)**int(k)` |
| Python: 80 iterations "originally set to 80 in the paper" | unverified | confirmed as a comment. Rodan uses 80 runs per setting, which supports reading it as replications. |
| Python step order: turnover, turbulence, act, socialize, code learns | verified | confirmed |
| Python: zero beliefs become coin-flip actions; performance = sum(action*reality); code score = sum(code*reality); footnote 1 "in fact incorrect" | verified | confirmed verbatim in comments |
| Gradual socialization (opposed belief goes to 0 first) | verified as a quote | confirmed in the source, with the Christensen attribution |
| Python termination uses a potential-superior test with max possible score over zeros | verified | confirmed |
| R recreation: shape reproduced, "0.95" level not | verified | confirmed in the README |
| R counterexample R=[-1,1,-1,1], C=[0,1,1,1], I=[1,1,1,1] | verified, hand-checked | confirmed in the README. My hand check agrees: individuals and code each have 2 correct dimensions, so no one is strictly superior, and the code is 0 on dim 1, so individuals never move. |
| Rodan: n=50, m=30 or 50, 200 periods, 80 runs | verified | confirmed (OCR): "200 periods", "averaged over 80 runs", "n=30 and 50 and m=30 and 50", "50 people" |
| Rodan: signed knowledge in [-1,1] | verified | confirmed ("bounded at +1 and -1") |
| Rodan: turbulence is a reset to +/-1 with p=0.5 | verified | confirmed: "reset to +1 or -1 with probability of 0.5" |
| Rodan: turnover fractional remainder via an extra Bernoulli | verified | confirmed |
| Rodan thanks March for sharing code; base results replicated | verified | confirmed |
| Rodan Proposition 4: turnover inverted-U | verified | confirmed. Proposition 4 states it, and Fig. 2 text reports a peak at low turnover. |
| Chanda et al.: 0.1/0.9 "following March" | verified | confirmed |
| Chanda et al. table: Lazer & Friedman use an NK model; Fang et al. "no org. code to mediate learning" | verified | confirmed verbatim |
| Jo: closed-system rho(inf) = q/(p+q-pq), independent of N | verified, algebra checked | confirmed. Eq. 14 read, and my exact-fraction check gives 1-β/(1-α) = q/(p+q-pq) at two (p,q) points. |
| Jo: one agent, turnover only, rho(inf) = (p+(1/2-p)u)/(p+(1-p)u) | verified, iterated | confirmed. I built the chain from Jo's Eq. 26 transition probabilities and iterated it in exact fractions. It matched at (.5,.5,.1), (.7,.6,.3) and (.4,.9,.05), and Eq. 27 matches the text. |
| Jo Eq. 28, rho(2) quadratic in u | verified, not re-derived | confirmed. I propagated two steps from (c=0, σ=1) in exact fractions. rho(2) = 1299/2500 at (.7,.6,.3) and 713/1250 at (.4,.6,.2), identical to Eq. 28. |
| Jo Fig. 3b: (.7,.6) rises then falls; (.4,.6) decreasing | verified | confirmed from Eq. 28. (.7,.6) goes 0.51, peak 0.5204 at u=0.4, then 0.5. (.4,.6) goes 0.6 down to 0.5. |
| Jo Eq. 35, optimal u*(v) | verified, not re-checked | not re-derived. The text extraction is garbled, so the printed form is unreadable. The dossier itself flags it. |
| Jo: "synchronously, order does not matter except socialization and turnover" | verified | confirmed verbatim |
| Jo stage order (socialize, replace, code learns, turbulence) | verified | confirmed |
| Kavanagh: m=30, n=50; knowledge = share of correct dimensions | verified | CNA (the cora file is not retrievable) |
| Kavanagh: equilibrium knowledge falls with p1 | verified | CNA. Jo confirms the direction for the simplified model (decreasing in p, increasing in q). |
| Heterogeneous populations p1 = 0.9 and 0.1 (Jo Sec III.B) | verified | confirmed (Jo text: "p1=0.9 and p2=0.1", N1 = 2..38) |
| Miller-Zhao-Calantone add interpersonal learning | verified | confirmed by search abstract |
| Kavanagh critique "constitute rather than model" | verified | confirmed in the chapter abstract |
| Chanda et al.: moderate CHC drives the result | verified | confirmed. The dossier's "the common reading of an inverted-U ... is mistaken for this model" goes beyond the search abstract ("more exploration is not always preferable"), so it is an overclaim unless the body says so. |
| NetLogo model, MATLAB translation, RPubs replication | unverified / abstract | not checked; the dossier's tags are appropriate |

## Corrections needed
1. Split "Kavanagh 2011" into two works: the EGOS 2011 paper, and the Emerald chapter (RSO vol. 37, 2013, pp. 27-54, titled "Making, Breaking and Following Rules: The Irvine Case"). Cite each with the correct tag. The cora quote tagged "verified" could not be re-opened by me.
2. Remove or explain "pp.~1141-1175 of preprint text". The preprint is 40 pages.
3. Tone down the Chanda et al. inverted-U sentence, or cite the passage, since it rests only on the abstract.
4. Add the Jo journal reference (Phys. Rev. E 110, 014303). Note that Eq. 35 is not re-derived.
5. The "80 iterations" comment reads better as replications, citing Rodan's 80 runs.
6. The "p1/p2 reversed vs brief" remark can't be checked from the repo. The source ordering is confirmed.

No fabricated citation found.
