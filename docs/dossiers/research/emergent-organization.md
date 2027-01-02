# Emergent organization in the strategy/NK setting: candidate first research question

Written 2027-01-02 by a research subagent. Proposal only: no code, no decision record, nothing committed. Every claim about literature carries a status (section 1). Every claim about the lab is from `docs/STATE.md`, `docs/engines/firm.md`, `docs/experiments/RQ2-REPORT.md`, or `literature/text/`.

## 0. Bottom line

- The closest prior work is Marengo & Dosi (2005) and Wall (2018). Both already make the organizational decomposition an outcome of adaptation on NK-like problems. "Decomposition can evolve and tends to track problem structure" is therefore **not new**. A question that only says this is a replication.
- What the literature I could reach does not appear to contain: (i) a **permutation-null alignment measure** between the evolved partition and a **hidden, label-permuted** interaction pattern; (ii) a **factorial over the level at which structure is filtered** (no filter, drift, between-firm selection, within-firm retention, both); (iii) **structural mutation by local operators** (move / merge / split) rather than a drawn or learned block count. My search was limited to abstracts and two full texts, so "appears absent" is not "absent" (rule 9).
- Recommended first question (RQ-A, section 3): **at which level of filtering does interdependence-aligned decomposition arise, given only blind structural variation and a finite search budget?** Novelty: partial; moderate at best if it stops after one step. It is a multi-step programme (section 6): the first step is a cheap gate that may end the question.
- Honest scope: this is *adaptation of organizational form by selection*. It does not produce higher-level individuality, which the mission names. RQ-B (selfish units forming coalitions) is closer to the mission and is the step-3 option, but has many arbitrary rule choices.

## 1. Literature

Status key. **VERIFIED**: I retrieved and read the page or text named (abstract or body). **SNIPPET**: only a search-result summary, no page read; treat as UNVERIFIED for any quotation or detail. **UNVERIFIED**: not retrieved; named from memory only, not to be cited until read. Where a fetch gave a paraphrase, I did not quote.

### 1.1 Decomposition, modularity and search on NK-type problems

| Work | Status and source actually retrieved | What it establishes (as far as read) |
|---|---|---|
| Rivkin & Siggelkow (2003), "Balancing Search and Stability: Interdependencies Among Elements of Organizational Design", *Management Science* | VERIFIED, local `literature/text/rivkin-siggelkow-2003-balancing-search-stability.txt` (title as in our file name; journal from memory, UNVERIFIED) | Hierarchy, incentives and decomposition into departments studied jointly, with **fixed** decomposition. Value of an active hierarchy depends on interaction pattern. |
| Rivkin & Siggelkow, "Organizational Sticking Points on NK Landscapes" (Wiley, 2002; journal name not printed in the retrieved text) | VERIFIED, PDF from https://faculty.wharton.upenn.edu/wp-content/uploads/2012/05/OrgStickComplex.pdf, read with pdftotext | Delegation + interdependence + local incentives make a firm stop at a point that is not a peak of its own landscape. States: "Our simulations to date have taken the organizational structure of each firm as fixed" and names letting structure evolve, and firm scope, as future work. |
| Ethiraj & Levinthal (2004), "Modularity and Innovation in Complex Systems", *Management Science* 50(2):159-173 | VERIFIED (bibliographic + abstract paraphrase), https://ideas.repec.org/a/inm/ormnsc/v50y2004i2p159-173.html | Too-fine modularization causes cycling and stalled gains; too-integrated causes limited search. The asymmetry is the **benchmark for our step-0 gate**. Partition is imposed. |
| Siggelkow & Levinthal (2003), "Temporarily Divide to Conquer", *Organization Science* 14(6):650-669 | VERIFIED (abstract page paraphrase), https://ideas.repec.org/a/inm/ororsc/v14y2003i6p650-669.html | Decentralize then reintegrate beats either fixed form under pervasive interaction. The change of structure is **scheduled**, not emergent. |
| Baumann & Siggelkow (2013), "Dealing with Complexity: Integrated vs. Chunky Search Processes", *Organization Science* 24(1):116-132 | VERIFIED, https://ideas.repec.org/a/inm/ororsc/v24y2013i1p116-132.html | Widening the search domain in chunks helps when influential elements come first. Chunking is designed. |
| Marengo, Dosi, Legrenzi & Pasquali (2000), "The Structure of Problem-Solving Knowledge and the Structure of Organizations", *Industrial and Corporate Change* 9(4):757-788 | SNIPPET, https://www.iris.santannapisa.it/handle/11382/302867 (author order differs across records) | Decomposition patterns versus search efficiency. Detail not read. |
| Marengo & Dosi (2005), "Division of Labor, Organizational Coordination and Market Mechanisms in Collective Problem-Solving", *J. Economic Behavior & Organization* 58(2):303-326 | VERIFIED bibliographic (https://ideas.repec.org/a/eee/jeborg/v58y2005i2p303-326.html); VERIFIED text of the LEM working paper 2003/04 (https://www.lem.sssup.it/WPLem/files/2003-04.pdf, read sections 5 to 8) | **Closest prior art.** Decomposition = set of blocks that fixes which configurations are tried; a block change is kept if the whole configuration is not worse. Finer blocks are faster (halving per unit of block size) but lock in. Section 7: a population of 100 organizations, each with a random decomposition, worst 10 replaced every 10 iterations (5 random, 5 copying the best decomposition), on a **rank-ordered** problem (not NK tables). Diversity of forms persists; with a volatile problem, coarser decompositions invade; "finer-than-optimal decompositions tend to emerge". Conclusion: optimal structures emerge from decentralized interaction only under "special and rather implausible conditions". Their decomposition is a search template, not a decision-rights partition of agents; the text notes a decomposition need not be a partition. No structural mutation operators, no alignment measure. |
| Frenken, Marengo & Valente (1999), "Interdependencies, nearly-decomposability and adaptation" | SNIPPET, https://research.tue.nl/en/publications/interdependencies-nearly-decomposability-and-adaptation/ | Approximate maps of the interdependence structure search faster with near-optimal results. |
| Ethiraj, Levinthal & Roy (2008), "The Dual Role of Modularity: Innovation and Imitation", *Management Science* 54(5):939-955 | SNIPPET, https://econpapers.repec.org/RePEc:inm:ormnsc:v:54:y:2008:i:5:p:939-955 | Modularity helps innovation but exposes leaders to imitation. |
| Rivkin & Siggelkow (2007), "Patterned Interactions in Complex Systems: Implications for Exploration", *Management Science* 53(7):1068-1085 | SNIPPET, https://ideas.repec.org/a/inm/ormnsc/v53y2007i7p1068-1085.html | Interaction **pattern** changes the number of local optima by more than an order of magnitude at fixed interaction count. Supplies non-random patterns for our world. |
| Kauffman & Macready (1995), patches | UNVERIFIED: a search did not return the paper; only secondary mentions. Do not cite. | |
| Baldwin & Clark (2000), *Design Rules*; Simon (1962) | UNVERIFIED (cited inside Marengo & Dosi, which I read; the works themselves not retrieved) | |

### 1.2 Computational organization theory and emergent structure in organizations

| Work | Status and source | Finding as far as read |
|---|---|---|
| Wall (2018), "Emergence of Task Formation in Organizations: Balancing Units' Competence and Capacity", *JASSS* 21(2):6 | VERIFIED, https://www.jasss.org/21/2/6.html (read) | **Second closest.** NK with N = 12, decomposable groups G and cross-group interaction; the number of units M in {2,3,4,6} is **learned** by a reinforcement rule every T* periods from performance against an aspiration level. For decomposable problems the modal M matches G or the highest conflict-free count; cross-group interaction pushes toward fewer, broader units. Limits the author states: **no coordination costs**, blocks are equal-sized, one learning rule, limited sensitivity. Only the **count** is learned, units are contiguous blocks, so "alignment" reduces to matching a number. |
| Wall, "Adaptation of the boundary system in growing firms", *Economic Research-Ekonomska Istrazivanja* 33(1):2881-2903 (online 2019) | SNIPPET, https://ideas.repec.org/a/taf/reroxx/v33y2020i1p2881-2903.html | Boundary systems adapted by learning, on NK. |
| Wall, coordination in growing organizations, *Complexity* 2019 (DOI 10.1155/2019/4398620); self-adaptive setups, IJIMAI 2017 | SNIPPET only, via search results | Structure changed by performance-based reinforcement. Not read. |
| Emergent task allocation and incentives: an agent-based model, *CEJOR* 2024 (https://link.springer.com/article/10.1007/s10100-024-00921-4) | SNIPPET | Agents progressively understand interdependencies and reallocate; emergent patterns "more likely higher modularity". Authors and details not read: **must read before any novelty claim**. |
| Carley & Svoboda (1996), "Modeling Organizational Adaptation as a Simulated Annealing Process", *Sociological Methods & Research* 25(1):138-168 (ORGAHEAD) | SNIPPET, https://ideas.repec.org/a/sae/somere/v25y1996i1p138-168.html | Restructuring by simulated annealing on a dual-level model; design/performance relation may be chaotic. Different task representation (not NK). |
| Raveendran, Puranam & Warglien (2022), "Division of Labor Through Self-Selection", *Organization Science* 33(2):810-830 | SNIPPET, https://econpapers.repec.org/RePEc:inm:ororsc:v:33:y:2022:i:2:p:810-830 | Division of labor as skill-task matching; self-selection beats managerial allocation for highly specialized workers. Division of labor, not decomposition of interdependent decisions. |
| Marengo & Pasquali (2012), "How to Get What You Want When You Do Not Know What You Want", *Organization Science* 23(5):1298-1310 | SNIPPET, https://econpapers.repec.org/RePEc:inm:ororsc:v:23:y:2012:i:5:p:1298-1310 | Decision-rights allocation as a control device; partitioning helps control and learning. Structure designed by a principal. |

### 1.3 Evolution of modularity in biology

| Work | Status and source | Finding |
|---|---|---|
| Clune, Mouret & Lipson (2013), "The Evolutionary Origins of Modularity", *Proc. R. Soc. B* 280:20122863 | VERIFIED (abstract page), https://arxiv.org/abs/1207.2743 | Selecting for performance **and** low connection cost yields more modular, more evolvable networks than performance alone. |
| Mengistu, Huizinga, Mouret & Clune (2016), "The Evolutionary Origins of Hierarchy", *PLoS Comput. Biol.* | SNIPPET, https://journals.plos.org/ploscompbiol/article%3Fid=10.1371/journal.pcbi.1004829 | Without connection cost no hierarchy evolves even for hierarchical tasks. |
| Espinosa-Soto & Wagner (2010), "Specialization Can Drive the Evolution of Modularity", *PLoS Comput. Biol.* 6(3):e1000719 | SNIPPET, https://pmc.ncbi.nlm.nih.gov/articles/PMC2847948 (page itself blocked; details from search summary) | Selection for specialized gene activity raises modularity as a side effect, without environmental change. |
| Wagner, Pavlicev & Cheverud (2007), "The Road to Modularity", *Nat. Rev. Genet.* 8(12):921-931 | SNIPPET, https://www.doi.org/10.1038/NRG2267 | Review: open question whether modules arise by selection or by biased mutation. |

**Disagreement to name.** In biology there are at least three rival causes of modularity: selection for evolvability in changing environments, a connection cost (Clune), and selection for specialization (Espinosa-Soto & Wagner), plus mutational bias (Wagner et al.). Marengo & Dosi's conclusion (decentralized evolution of *optimal* structure is implausible; finer-than-optimal decompositions win) and Wall's (structure tracks decomposability) point in partly different directions. Neither has been tested against a drift null with a permutation-null alignment measure, as far as I found.

### 1.4 Endogenous firm boundaries and coalition formation

I found nothing that combines merge/split of firms or coalitions with NK interdependence in a retrievable abstract. A 2013 AAMAS paper on leaderless coalition emergence and an arXiv paper on team formation on an NK task (N = 12) were returned only as search summaries (SNIPPET; not read, not named here beyond this line). Hedonic-games and coalition-formation theory from game theory was **not searched** and is UNVERIFIED territory; it is the relevant prior art for RQ-B and must be read before RQ-B.

## 2. "Emergent organization", defined (rule 1)

**Scope statement.** Weak emergence only: a population-level regularity that neither the variation operators nor the fitness function encode. It is not "emergence of collective individuality" (no unit here acquires its own heredity or payoff). It is also not shown by surprise.

**Lower-level mechanism (M).** A firm is N binary decisions on its own NK landscape (existing engine) plus a **partition** P of the N decisions into blocks (units holding decision rights over their block). Each tick each block tests one candidate configuration of its own decisions and the firm keeps it if firm fitness is strictly better (Marengo & Dosi's rule, with the engine's strict-improvement convention). P changes only by **blind structural operators**: move a decision to another block or a new block, merge two blocks, split a block, each with a fixed rate and uniform choice. No operator reads the interaction pattern. Filtering of P is the manipulated factor (section 4).

**Macroscopic phenomenon (Φ).** The distribution of evolved partitions across independent runs is **non-uniform in a specific direction**: blocks cut fewer interdependence links than chance partitions of the same block sizes, and that property persists across generations.

**Measures (a family, not a composite).** Let w_ij be the realized interdependence of decisions i and j: the mean absolute change in i's contribution when j flips (plus the symmetric term), computed from the contribution tables, so it is measured from the world and never from the firm.
1. **Cut share** CS(P) = sum of w_ij over pairs in different blocks / sum of all w_ij.
2. **Alignment** A(P) = (E_null[CS] - CS(P)) / E_null[CS], where E_null is over random partitions with the **same block-size multiset** (permutation null, 10,000 draws or exact for small N). A = 0 is chance. This removes the granularity confound.
3. **ARI** against the planted partition where the world has one (modular worlds only).
4. **Granularity**: number of blocks, largest block, size Gini. Reported so that "right size, wrong members" is visible.
5. **Persistence**: ARI between a lineage's partition at generation g and g+10; fraction of lineages never passing through the monolith or the all-singleton partition.
6. **Performance**: mean and final scaled fitness (existing 0..1,000,000 scaling).
7. **Reorganization** (step 3): generations until A returns within 0.05 of its pre-shock mean after the interaction pattern is rewired.
8. **Search load**: sum over blocks of 2^|b| (the expected number of tests to cover a block). Descriptive, explains the granularity trade-off.

Specialization and cooperation are **not measured**: units are not heterogeneous agents. I do not claim them.

**Nulls.**
- N1 *frozen random partitions* (structure never changes).
- N2 *drift*: structural operators on, selection blind to fitness (random survival). The stationary distribution of the operators alone is the **maximum-entropy reference**.
- N3 *no structure to find*: random-NK world with the same K, and a fully decomposable world (K = 0). Alignment must stay at chance in the first.
- N4 *label permutation*: decision labels randomly permuted per world so contiguity gives no clue (Wall's blocks are contiguous, so her design cannot separate "found the structure" from "matched the count").

## 3. Candidate questions

**RQ-A (recommended). Which level of filtering produces interdependence-aligned decomposition from blind structural variation?**
Arms: none (N1), drift (N2), between-firm selection with heritable structure, within-firm retention (firm keeps a structural change if a window of performance improves), both. Worlds: planted modular pattern with label permutation, random NK (no pattern), K = 0.
- Closest prior art: Marengo & Dosi 2005 s.7 (between-firm selection of decompositions, persistent diversity, finer-than-optimal), Wall 2018 (within-firm learning of block count), Clune 2013 (cost as the driver; the biological analogue).
- Difference: local structural operators over arbitrary partitions; hidden, permuted pattern; permutation-null alignment; drift null; factorial over filter level.
- Novelty: **partial**. The headline ("structure evolves and tracks decomposability") is probably already established in spirit. The filter-level factorial with a proper null is the only new content, and I cannot rule out that the 2024 CEJOR paper or Wall's other papers already contain part of it. Rate: moderate-low as a stand-alone paper, moderate as step 1-2 of a programme.

**RQ-B. Do units that join or leave coalitions for their own payoff form partitions aligned with interdependence, and do they stall at sticking points?**
Each decision (or small unit) belongs to a coalition that jointly optimizes the **sum of its members' contributions**; a unit moves when its own contribution sum rises (a hedonic-game rule). This is bottom-up and matches the mission better, and it connects to Rivkin & Siggelkow's sticking points.
- Closest prior art: Rivkin & Siggelkow sticking points (structure fixed, stated future work, VERIFIED); Wall 2018 (firm-level reinforcement, not self-interested units); hedonic coalition formation (UNVERIFIED, not searched).
- Risks: alignment would follow almost by construction from a "join if my payoff rises" rule, so the construct check must show an arm where self-interest and firm interest diverge (INCENT-like). The rule space (move order, stability concept, ties) is large and every choice is declared, not sourced.
- Novelty: **unknown until hedonic-game literature is read**; plausibly open in the NK-organizations setting, plausibly "already done" in game theory.

**RQ-C. Does endogenous structure track a change in interdependence, and what does persistence cost?**
Rewire the interaction pattern at a fixed time; measure alignment recovery and performance loss for each filter level.
- Closest prior art: Marengo & Dosi s.7 (VERIFIED: volatile problems favour coarser decompositions), Levinthal 1997 landscape change (already in the engine).
- Novelty: **probably partly done**; it should be a step inside RQ-A, not its own question.

## 4. Full design for RQ-A

### 4.1 Mechanism chain (rule 3: each arrow is an analogy)

| Biological mechanism | Abstract mechanism | Organizational construct | Empirical prediction |
|---|---|---|---|
| Connection cost shapes network wiring; modules are a by-product (Clune 2013: VERIFIED abstract) | Blind variation of a partition of decision rights; filtering by performance; a finite per-tick search budget that makes large blocks slow | Departmentalization along near-decomposable interdependence (Simon; Baldwin & Clark: both UNVERIFIED) | In tasks whose interdependence is modular, formal units align with clusters of interdependent decisions, **only where a filter exists**; where interdependence is diffuse, units do not align. Testable in firms only through coded task interdependence (not claimed by the model). |

Important difference from Clune: their cost is on wiring. Here the only cost is the time/search budget; an explicit per-block overhead is a **later** factor (section 4.4) because adding it at the start would muddy which mechanism did the work.

### 4.2 Minimal new mechanism, and whether it is the smallest valid core

New, none of it existing (`docs/STATE.md`: endogenous organization is not built):
1. **World**: interaction pattern generator (planted modular with cross-group links K_ex, label permutation, fresh contribution tables per generation, **pattern fixed across generations**). The existing `neighbours` option covers random and successive only.
2. **Partition state and block-trial rule**: a block draws one uniformly random alternative of its own block, accepts on strictly higher firm fitness, blocks visited in a keyed random order, one trial per block per tick. It must not read the interaction pattern (the `~/firma` lesson, PROPOSAL s.2, "hypotheses true by construction").
3. **Structural operators** (move, merge, split) with keyed RNG streams.
4. **Generation loop** for between-firm selection: every firm restarts from a random form each generation on the generation's tables; fitness = mean scaled performance over T ticks; structure is inherited with mutation, the form is **not** (so selection acts on search strategy, not on a lucky inherited form). Within-firm retention is a second rule.
5. **Analysis**: the eight measures of section 2, with permutation nulls.

It is the smallest valid core **for the full question**, not the smallest step. The smallest step is (1)+(2)+(5) with frozen partitions: step 0 below.

Declared choices that the sources leave open and that I expect to matter (they need a sensitivity study like `firm-sensitivity.md` before any registered run): trial distribution inside a block (uniform over 2^b - 1 versus single flips), sequential versus simultaneous acceptance, episode length T, selection strength, structural mutation rate and operator mix, population size, whether the contribution tables are shared across firms in a generation.

### 4.3 Pre-stated predictions and falsifiers

Each names the arm contrast and what would count against it. Effect thresholds are smallest effects of interest, stated before any run; they are proposals for owner approval.

| # | Prediction | Falsifier |
|---|---|---|
| G0 (gate) | Frozen partitions, planted modular world: aligned > random-same-sizes > monolith at small T, with aligned ≥ monolith at large T. Performance gap aligned minus random ≥ 0.02 scaled. | Gap < 0.02: alignment does not pay under this search rule; RQ-A is empty in this form and stops. |
| G1 (gate) | Random-NK world: aligned-by-weights partitions do **not** beat random ones (gap < 0.01). | A gap means the measure or rule reads structure it should not. |
| G2 (operator null) | Drift arm: the empirical partition distribution matches the exact stationary distribution of the operators computed by enumerating all partitions for N = 6 (203) and N = 8 (4,140); total variation distance < 0.02 over 1,000 seeds. A = 0 ± 0.02. | Disagreement means an operator bug; fix before any arm contrast. |
| P1 | Between-firm selection, modular world: final A exceeds the drift arm by ≥ 0.15, and ARI to the planted partition exceeds the N2 value by ≥ 0.15. | Difference < 0.15: selection at this strength/size does not align partitions. |
| P2 | Same selection, random-NK world: A within 0.05 of drift. | A higher than drift means alignment is produced by something other than pattern (e.g. size effects). |
| P3 | Within-firm retention alone aligns **less** than between-firm selection (my prediction, because credit assignment for a structural change is confounded by the current form). | Within-firm ≥ between-firm: the prediction fails; report it. |
| P4 | With no search budget limit (blocks may try every variant each tick), the monolith wins and A does not rise. Granularity pressure is what produces decomposition at all. | Decomposition evolves without the budget limit: the trade-off I attribute to the budget is wrong. |
| P5 | Persistence: aligned partitions persist (ARI(g, g+10) > 0.7) under selection and not under drift. | Persistence equal to drift. |

### 4.4 Ablations and sweeps
- Structural mutation rate x selection strength (2x2 at least; full grid in the sensitivity step).
- Cross-group interaction K_ex from 0 to ~N/2: dose-response of A (Wall found structure shifts toward fewer units as K_ex rises; a reversal of that direction would be informative).
- Explicit per-block overhead c (0 versus >0): the direct analogue of Clune's connection cost. Expected: c > 0 favours fewer, larger blocks.
- Population size (drift versus selection) and episode length T.
- Landscape shock (RQ-C): rewire a fraction of the pattern at generation 100.

### 4.5 Confounds and rival explanations
1. **Granularity, not alignment**: controlled by the same-size permutation null and the ARI.
2. **Selection on the form**: the form is not inherited, and the tables are fresh per generation with the pattern fixed, so only the pattern can be learned.
3. **Overfitting to one landscape instance**: fresh tables each generation; report across-generation variance.
4. **Drift and founder effects** in small populations: N2 arm and population-size sweep.
5. **Search-rule artefact**: the speed/lock-in trade-off belongs to Marengo & Dosi's trial rule; a different acceptance rule (simultaneous, noisy) may move the optimum. Sensitivity study required.
6. **Measure artefact**: w_ij is estimated from the tables; with random tables every pair has nonzero w, so "modular" worlds must have exact zeros for absent links (true by the contribution function's dependence set). A second alignment measure using only the dependence sets (0/1) is reported as a robustness check.
7. **Metric by construction**: alignment appears in neither the operators nor the fitness; the check is that G1/P2 come out at chance.

### 4.6 Sample sizes
The replicate is an independent population (seed), not a firm. Proposal: 1,000 seeds per arm for registered arms (a permutation-null alignment difference of 0.15 with between-run sd about 0.2 needs about 30 per arm for 80% power, so 1,000 gives room for dose-response and Holm across ~10 contrasts and for effects of 0.03); 200 seeds for exploratory sweeps; populations of 50 firms, 100 generations, T = 50. **Unmeasured**: cost. The existing firm engine is Python with integer arithmetic; 1,000 seeds x 50 firms x 100 generations x 50 ticks x ~4 block trials is about 10^9 fitness evaluations per arm, which I estimate as hours to days in pure Python. The cost must be measured at step 0 before committing to seeds.

### 4.7 What the model cannot establish
- That real organizations form units this way; the operators and the generation loop are designed, not observed.
- Anything about incentives or conflict (fitness is firm-wide in RQ-A; that is RQ-B).
- Causes beyond the declared filter levels (e.g. learning by imitation of others' structures is absent).
- Emergence of collective individuality, specialization or cooperation: not measured.
- Generality beyond N ≈ 12 to 16: exact enumeration limits N, and partitions of larger N are sampled.
- That "aligned" is optimal: it is defined against w_ij, not against a performance ceiling.

### 4.8 Vetting gates (firma lesson, applied)
| Gate | Status now |
|---|---|
| Is there a null that can show "no effect"? | Yes: N1, N2, N3, N4, and the same-size permutation null. |
| Does the mechanism have a testable known answer? | Yes: stationary distribution of the structural operators for N = 6 and 8 by enumeration; K = 0 (all singletons should be best, Marengo & Dosi "search time linear in N"); the Ethiraj & Levinthal asymmetry for the frozen arms. Each is an independent test before any contrast. |
| Can the outcome come out false? | Yes (random-NK, drift). Can it come out true? Positive control: initialize a population at the planted partition and check that selection keeps it while drift erases it. |
| True by construction? | Not if the block-trial rule and the operators are audited not to read the pattern. The remaining risk is the w_ij measure; robustness check with 0/1 dependence sets. |
| Prior art | Not cleared. Read before any novelty claim: Marengo & Dosi 2005 in the published version, Wall 2018 in full and her 2017/2019 papers, the 2024 CEJOR paper, Carley & Svoboda, Marengo et al. 2000, Frenken et al. 1999, Raveendran et al. 2022, and the hedonic-games literature. |

## 5. Why not the other two first
- RQ-B is the better match to the mission but every rule (move order, stability notion, payoff sharing) is a declared choice with no source, and alignment can follow from the rule. It needs RQ-A's measures and nulls to be trustworthy first.
- RQ-C is a step inside RQ-A.
- The existing bond battery (RQ2-REPORT.md) found no effect of bonds outside controls; this question does not depend on it, but note the same lesson: the cell-world partnerships were rare and the contrasts were between near-identical populations. Here the filter arms differ by construction in whether structure can change, so the contrasts are not of that kind, but granularity must be reported so a collapse to the monolith is visible.

## 6. Steps (a publishable claim needs more than step 1)

| Step | Content | Can stop the programme? |
|---|---|---|
| 0 | Planted modular world, frozen partitions, block-trial rule, the metrics and their nulls, operator enumeration test, speed measurement. Exploratory, ~200 seeds. | **Yes**: if G0 or G1 fail the question is empty. It is also a partial check on Ethiraj & Levinthal and Marengo & Dosi directions. |
| 1 | Structural operators + between-firm selection; P1, P2, P5 registered. | Yes, if P1 fails at every tried strength. |
| 2 | Filter-level factorial (within-firm retention, both), per-block overhead, sensitivity study of the declared choices. | Determines whether the new content exists. |
| 3 | Rewiring shock (RQ-C) and, only then, RQ-B. | |

A publishable contribution plausibly needs steps 0-2; step 1 alone is a replication with a better null.

## 7. Decision needed from the owner
1. Approve RQ-A as the first question and step 0 as the only thing to build now.
2. Approve the proposed smallest effects (0.15 for alignment, 0.02 for performance) or set others.
3. Decide whether an explicit coordination overhead belongs in step 2 or is out of scope.
