# Review: nk-landscape-search.md

Reviewer: independent agent. Date of check: 2027-01-01. Method: re-fetched arXiv 1302.3541 and 1402.2959 (PDFs, text extracted with pdftotext); bibliographic records via web search (IDEAS/RePEc/EconPapers/INFORMS); abstracts via IDEAS; arithmetic re-done in Python. Levinthal, Rivkin, Rivkin & Siggelkow full texts were not accessible (paywall); only abstracts were checked. Arend 2022 full text was not accessible (Springer redirect loop); the abstract was read on IDEAS.

## Citations
| Citation | Finding |
|---|---|
| Buzas & Dinitz, "An analysis of NK and generalized NK landscapes", arXiv 1302.3541 (cs.NE, 14 Feb 2013) | confirmed (title, authors, id). Dossier gives no title or journal; one would be useful. |
| Ochoa, Verel, Daolio, Tomassini, arXiv 1402.2959 | Confirmed as a document. The fetched text is a book chapter (section 3.1 "The NK model") with "chapter" wording. I did not confirm the author list from the abstract page (the abstract-page fetch was rejected), so authors: could not confirm from a page. The dossier should give title and venue. |
| Levinthal 1997, Mgmt Sci 43(7):934-950 | confirmed ("Adaptation on Rugged Landscapes", DOI 10.1287/mnsc.43.7.934) |
| Rivkin 2000, Mgmt Sci 46(6):824-844 | confirmed ("Imitation of Complex Strategies") |
| Rivkin & Siggelkow 2003, Mgmt Sci 49(3):290-311 | confirmed ("Balancing Search and Stability: Interdependencies Among Elements of Organizational Design") |
| Arend 2022, J Innov Entrep 11 | confirmed (vol 11(1), DOI 10.1186/s13731-022-00212-9) |

## Claims
| Claim | Dossier tag | Finding |
|---|---|---|
| Phi(s) = (1/N) sum_i phi_i(s_i, s_i1..s_iK) | verified, Ochoa sec 3.1 | confirmed: "The value of Φ is the average of the contributions φi of all the loci" |
| K=0 additive, single maximum | verified | confirmed: "makes Φ a simple additive function with a single maximum" |
| K=N-1 completely random | verified | confirmed: "the landscape becomes completely random" |
| Random vs adjacent neighbourhood definitions | verified | confirmed (periodic boundaries, closest in total order) |
| Ochoa: no significant difference in mean local optima / autocorrelation length, refs [48,21] | verified (that source says so) | confirmed, quote: "No significant differences between the two models were found in terms of global properties ... such as mean number of local optima or autocorrelation length [48,21]" |
| Buzas & Dinitz: adjacent gives significantly lower rank, larger expected local optima, N=50, K=3,4,5, Fig 3 | verified | confirmed as stated in the text ("landscapes computed using adjacent loci ... significantly lower rank and larger expected number of local optima than randomly chosen landscapes"). CAVEATS below (overclaim in the "conflict" framing). |
| Buzas: each f_i lookup over 2^(K+1) inputs, independent weights, E[p_j]=mu, Var=sigma^2 | verified | confirmed: each weight has mean mu/N, variance sigma^2/N, "otherwise arbitrary probability distribution"; p_j is a sum of N weights. Normality is assumed only in Prop. 6. |
| Classic NK = K_i ≡ K and each locus in exactly K+1 interaction sets (Sec II.B) | verified | confirmed (Sec II.B) |
| "K increases local optima" from Buzas abstract citing their ref [3] | verified, "abstract" | contradicted as to location: not in the abstract. It is in the Introduction and Sec IV ("it has been established empirically that the number of local optima increase with K [3]"). Content right, pointer wrong. |
| Kauffman i.i.d. U(0,1) convention | unverified | not checked (honestly tagged) |
| K=N-1: P(config is the optimum) = 1/(N+1); expected local optima 2^N/(N+1) | verified | confirmed. Ochoa's text says "the optimum" (not "local optimum"); the exponent is lost in extraction ("2N /(N + 1)") exactly as the dossier says. Derivation re-checked: exchangeability over the N+1 closed neighbourhood gives 1/(N+1) for i.i.d. continuous values. Simulation N=6, 3000 landscapes, M=2^30: mean 9.156 vs 2^6/7 = 9.143. |
| With ties, "no strictly better neighbour" count is larger than 2^N/(N+1) | derived | confirmed. By exchangeability the indicator sum over N+1 sites is >= 1, so P >= 1/(N+1). Simulation N=6, M=2: mean 32.5 vs 9.14. |
| General K: E[#optima] = 2^N Pr(z>0), MVN orthant, "normality approximation" | verified | confirmed and slightly mis-stated: Prop. 6 is exact when weights are independent normal; it is an approximation (CLT, large N and K) only for non-normal weights. So for i.i.d. U(0,1) contributions it is approximate. |
| K=0 hill-climb: steps = #loci currently at the worse of two values; max fitness = mean of per-locus max; all local optima have the exact max | derived | confirmed by simulation (random-improving-neighbour climber, M in {2,3,1000}, 6000 runs, no failures) |
| Levinthal abstract: rugged landscape; founding form persistent; reorientation associated with survival for tightly coupled, not loosely coupled | verified (abstract-level) | confirmed (abstract summary via IDEAS) |
| Rivkin 2000 abstract: separates number of elements and interactions; NP-completeness; "hill-climbing heuristics get snared on low local peaks" | verified (summary) | Separation and NP-completeness confirmed. The "snared on low local peaks" phrase: not found in what I read (abstract says imitators must rely on search heuristics or learning, and complexity weakens both). Treat as dossier paraphrase, not abstract content. |
| Rivkin & Siggelkow 2003: agent-based simulation; vertical hierarchy, incentive system, departmental decomposition; interaction pattern and information-processing limits | verified (summary) | confirmed (abstract). The dossier also says interaction "patterns" are manipulated: consistent with abstract, details unread. |
| Arend 2022: critiques; "unnecessary at best and misleading at worst"; two applications | verified (summary) | confirmed from abstract ("may be unnecessary at best, and misleading at worst", when essentials are not captured). Itemized limitations not read by me either. |
| Prior-art search for NK software not done | unverified | honest; not checked |

## Corrections needed
1. Sec 2 "conflicting evidence" is overstated. Buzas & Dinitz's "random" comparators are Latin-square designs (each locus in exactly K+1 sets; maximal-rank designs also included), not Ochoa's uniform random neighbour sampling. Their outcome is an analytic expected-optima value under independent NORMAL weights, not counted optima on sampled landscapes. The two papers do not test the same contrast; record this, and keep the practical advice (choose neighbourhood type explicitly).
2. Sec 3 "abstract" citation for K raising local optima: point to Intro / Sec IV, not the abstract.
3. Sec 4 item 3: say the orthant formula is exact for normal weights and a CLT approximation otherwise; it depends on the weight distribution, so it is only a rough test for i.i.d. U(0,1) tables.
4. Sec 4 item 2: Ochoa says "optimum", the local-optimum reading is the dossier's own (the derivation is correct).
5. Rivkin 2000 abstract paraphrase ("snared on low local peaks") should be marked unverified or removed.
6. Add titles and venues for the two arXiv papers; note Ochoa et al. is a book-chapter text.
7. Integer-hazard arithmetic (64 x 2^32 = 2^38 fits in u64) is correct; no change.

## Tally (claims rows above; citations separate)
Citations: 5 confirmed, 1 partly (Ochoa authors not re-confirmed).
Claims: 14 confirmed, 2 with corrections (Buzas adjacent-vs-random framing, orthant approximation wording), 1 contradicted (abstract pointer), 1 not found (Rivkin "low peaks"), 0 inaccessible that were tagged verified.
