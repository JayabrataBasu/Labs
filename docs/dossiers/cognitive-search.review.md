# Review: cognitive-search.md

Reviewer: independent agent, 2027-01-01. Sources opened: GLR2005 PDF (faculty.wharton.upenn.edu, pdftotext text layer), IDEAS/RePEc records for GL/GLR/CL2016/Farjoun, search abstracts. GL2000 full text: no accessible copy found (SAGE restricted; no free PDF surfaced; the dossier does not give the URL of the scanned PDF it OCR'd, so its claims cannot be reproduced). CL2016 full text: deepblue returns 403/HTML to me too. Arithmetic: Python (`-I`, exact enumeration/`Fraction`).

| # | Claim | Tag | Finding |
|---|---|---|---|
| 1 | GL2000, ASQ 45(1):113-137 (2000) | verified (start page only) | confirmed by search (ASQ 45:113-137, 2000). Title in dossier not stated; published title "Looking Forward and Looking Backward: Cognitive and Experiential Search" |
| 2 | GLR2005, SMJ 26(8):691-712, DOI 10.1002/smj.475 | verified | confirmed (page headers in PDF "26: 691-712 (2005)") |
| 3 | CL2016, SMJ 37(10):2031-2049, DOI 10.1002/smj.2440; abstract claims (dual search, balance helps mean and variance, accuracy can hurt) | verified (abstract) | confirmed (IDEAS abstract) |
| 4 | Farjoun 2008, SMJ 29(9):1001-1016; analogical reasoning "not necessarily superior" | verified (snippet) | confirmed (DOI 10.1002/smj.690); GLR reply is SMJ 29(9):1017-1021 |
| 5 | GL2000: representation = N1<N dimensions, conditional-mean payoff over 2^(N-N1) points, random subset per firm | verified (OCR) | could not access; abstract is consistent ("low-dimensional representation", "crude" but guiding) |
| 6 | GL2000 mechanics: NK circular K adjacent, experiential rule, mortality 1-F/Fmax, pop 90 = 45+45, 100 landscapes, shift rules (75%, top third), dynamic landscape every 5 periods (8 of 10) | verified (OCR) | could not access |
| 7 | GL2000 figure-caption numbers (sd/mean 0.099 vs 0.129; 0.097 vs 0.181; 0.083/0.128/0.120) | verified (caption) | could not access |
| 8 | GL2000 Halford et al. 1994, Wilson & Bossert 1971 cites | verified (OCR) | could not access |
| 9 | GLR2005 hierarchy: P policies × D odd detailed bits, majority rule | verified p.699 | confirmed ("We require D to be an odd number", majority rule) |
| 10 | GLR2005 XPROB, influence matrix (Kw, Kb, XPROB), U[0,1] draws, 2^X family | verified | confirmed (pp.699-702, XPROB=(0.5,0.5,0.5,0.0) on p.702) |
| 11 | Representation = ordered characteristic list; lexicographic match, drop least important | verified | confirmed (p.702 example "3 2 1") |
| 12 | Library: DEPTH/BREADTH, orthodox vs heterodox; local searcher takes "one of the opportunities" | verified | confirmed ("pursues one of the opportunities"; which one unstated, as dossier says) |
| 13 | Table 3 values (rep "1 2 3": 0.069, 0.086, 0.111, 0.132, 0.146; rep "4": 0.054, 0.053, 0.056, 0.057, 0.059) | verified | confirmed exactly. Setup "10,000 firms on 1,000 families" is Table 3 only |
| 14 | Table 4 (rep "1 2 3": 0.119, 0.141, 0.146, 0.146, 0.146) | verified | confirmed; but its setup is 20,000 firms on 2,000 families (dossier implies Table 3's setup applies to all) |
| 15 | Table 5 (P=5,D=3 vs P=3,D=5: 0.162 vs 0.109) | verified | confirmed (0.162/0.109, differential 0.053 ✓ arithmetic); setup is 3,000 firms on 300 families |
| 16 | Kb=Kw=0 & heterodox ⇒ differential exactly zero, transient advantage only (fn 9) | verified | confirmed ("the differential would be precisely zero"; fn 9 transient advantage) |
| 17 | Analogy strongest high Kb/low Kw, weakest Kb=0,Kw=1 | verified | confirmed |
| 18 | False analogy ("4") still beats local searcher | verified | confirmed (Table 3 rep "4" > 0) |
| 19 | Derived: K=0 ⇒ F additive, argmax F_S = global optimum restricted to S | derived | confirmed by exhaustive enumeration (N=6, two subsets, integer contributions; cell counts all 2^(N-N1)) |
| 20 | Derived: integer mortality "draw r∈[0,Fmax), die iff r ≥ F" gives P(die)=1-F/Fmax | derived | confirmed with Fractions for Fmax=7, F=0..7 |
| 21 | Derived: circular example N=10,K=3: 9th element depends on 10th, 1st, 2nd | verified (OCR) | index arithmetic confirmed ([9,0,1] zero-based); text itself not re-read |
| 22 | Derived: comparing sums not means is valid because each S-cell averages the same 2^(N-N1) points | derived | confirmed |
| 23 | GLR2005 described as using wrong dimensions, "not wrong values" (pitfalls) | interpretation | plausible from the model (representation = characteristic list); not a quoted claim |
| 24 | "No code search done" | unverified | accurate as stated; not checked by me |

## Corrections needed
1. **Reproducibility of the GL2000 evidence**: the dossier never names the URL/file of the scanned GL2000 PDF it OCR'd; its Reading notes imply the Wharton PDF, but the Wharton URL it gives is GLR2005 (a different paper). Add the exact source. Until then, every GL2000 "[verified: OCR pp.…]" tag (rows 5-8) is unreproducible by a second reader and should be labelled "OCR of an unnamed copy; figure curves and sd/mean values unchecked".
2. The GL2000 sd/mean ratios (0.099/0.129 etc.) come from garbled OCR; either re-read from an image or mark as unverified. Do not use as targets.
3. Tables 3-5 use different sample sizes (10,000/1,000; 20,000/2,000; 3,000/300). Give the per-table setup, since standard errors differ (0.001-0.002).
4. Title of GL2000 is not given; add it and issue/month.
5. The "Farjoun ... verified: snippet only" tag is honest; the content is now confirmed at abstract/reply level, and the reply (1017-1021) should be cited with it.
6. Section 3 "budget-matching" confound and Section 6 shuffled-map nulls are the dossier's own proposals and are labelled so; no prior-art search was done (CLAUDE.md rule 9), which the dossier admits; build should not claim novelty.

Overall: all four journal citations exist with correct authors/year/volume/pages; GLR2005 claims and tables are faithful; GL2000-specific claims could not be independently checked.
