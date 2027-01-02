# Stage 1 comparison: two blind readers against our choice table

Readers A and B (`reader-A.md`, `reader-B.md`) read the five papers blind (text and page images only; a search of both files finds no mention of our docs, code or engine names). I compared them with the declared-choice table of `model-robustness.md` section 4.3. Model output, not human review: quotes are machine-independent only where I spot-checked them (below).

## Agreement with our table

22 text-derived choices in our table (excluded: the 16/32-bit contribution resolution and the `zero_score` level, which are engine-side, not text-derived; S = N vs S < N, a scope choice).

| Outcome | Count | Items |
|---|---|---|
| Flagged open or ambiguous by both readers | 17 | survival formula; examination order; template timing; tie rules (C&S, L&F); practices copied; representation subset; joint tick 1; constrained; clones; knowledge measure; zero beliefs; event order (March); equilibrium definition; L&F synchrony; L&F score measure; L&F tie; |
| Flagged by one reader, partial by the other | 3 | local-vs-jump order (B only); k when code is zero (B full, A partial); member update one/two-step (A partial only) |
| Both readers say SPECIFIED, we treated as open | 2 | Levinthal interaction set (circular adjacent, footnote 4; the paper says random "results in similar behavior" but shows no data); Levinthal genetic load and birth rule (stated, "the probability of a random birth or of birth via replication is assumed to equal the genetic load") |

Coverage by at least one reader: 20 of 22 (91%). Coverage by both, counting partials only when both mention the issue: 17 to 19 of 22 (77% to 86%). Above the 75% gate in design 4.10. The 2 disagreements are in the conservative direction (we listed as open what the paper fixes); under our inclusion rule they move to the stress arm, not the core space. A formal kappa is not defined: the readers built their own item lists rather than rating a fixed list, so I report coverage instead.

## Additions to the core space (union rule; found by both readers unless noted)
- Levinthal: moves per period and neighbour scan; long jumps on or off in Fig 6 (A); timing of the change relative to the period-25 survival draw; which landscape F_max uses at the change; Bernoulli versus deterministic survival; how element 1 is respecified (full redraw or perturbation; our `world.landscape_change` is a full redraw); definition of surviving incumbents.
- C&S: what "performance of firms" aggregates; stuck detection and period accounting; scaling of contributions and best-performer choice on different landscapes; whether the copied subset draws from all N or only the differing practices.
- G&L: experiential trials per period and whether failed-trial memory resets; order of mortality and search; what a replicate inherits; uniform versus fitness-weighted replicate choice (B); F_max scope.
- March: which knowledge is plotted (code or individuals); the homogeneous comparator for M2; group sizes at non-integer fractions; redraw of reality per repetition.
- Lazer and Friedman: rewiring mechanics (rewired versus added shortcuts, per-edge probability versus fixed count); time indexing; handling of runs that converge before the horizon; network realisation per NK space.

## Claim wordings that must change (both readers, from the paper's own figures or text)
- C1: the long-run peak in Fig 2 is at a small-to-intermediate breadth (about 2 of 12), so "broader imitation is better" is not what the figure shows; the claim becomes "some imitation beats none, and the optimum is at intermediate breadth".
- C1 horizon: the text says T = 100 and T = 1,000 are "essentially identical" but Fig 2 shows a gap at small breadth.
- G2: Gavetti and Levinthal Fig 8 is the proportion of cognitive organizations, not survival time; caption and legend disagree on parameters.
- F2: the inverted U at t = 15 is weak in the paper's own Fig 9 (rise then flat); the claim may be unsupported even in the source.
- F1: text says about 13 solutions at t = 16, Fig 5 shows about 20.
- Levinthal: the genetic-load sentence on p. 939 conflicts with the operational statement on p. 940.

## My own spot-check of reader quotes
Confirmed present in the extracted text: "similar behavior as the model analyzed here" (Levinthal fn 4); "probability of a random birth or of birth via replication is assumed to equal the genetic load of the population"; "essentially identical" (C&S; split across a line break in the extraction); "Survival rates of cognitive and experiential organizations" (G&L Fig 8 title). Not checked: the other quotes, page numbers, and every figure reading, which both readers took by eye.

## Limits
Both readers are the same model family, so shared blind spots are likely. The 75% gate passes on our 22 items, but it says nothing about choices neither reader thought to list. An external human reader for at least one paper would address that. Curve values are eye readings.
