# Spec extract: March (1991) mutual-learning model, with Chanda & Miller (2019) and Rodan (2005)

Extracted 2027-01-02 by reading every line of four text files in `literature/text/` (pdftotext output) and checking figures, equations, footnotes and tables against rendered PDF pages (`pdftoppm`). `[image-checked]` marks a number or formula I confirmed on a page image. Figure levels read off plots are eyeball readings from axis ticks, good to about +/-0.01; they are marked `(read, +/-0.01)`.

Quote convention: `QUOTE[file]: passage` is a passage copied from `literature/text/<file>.txt` and verified with `python3 docs/dossiers/check_quotes.py docs/dossiers/specs/march-group.md`. The JSTOR text lost many inter-word spaces (for example "individualbelief"); those quotes keep the missing spaces so they match the file. Where the JSTOR copy is garbled I quote the EBSCO copy and vice versa.

File names used: `march-1991-exploration-exploitation-jstor` (JSTOR copy, JSTOR cover page, A4), `march-1991-exploration-exploitation-ebsco` (EBSCO copy, no cover page), `chanda-miller-2019-replicating-march-exploration-exploitation` (C&M), `rodan-2005-exploration-exploitation-revisited` (Rodan).

---------------------------------------------------------------------
## 0. The two March copies: differences

Result: **no difference in wording, equations, parameter values, captions or figures between the two copies.** Every difference I found is OCR noise (lost spaces in JSTOR; character garbling in EBSCO) or page furniture.

How I checked: (a) read both texts completely; (b) compared the numeric tokens of the body text with a script (all mismatches were axis-tick OCR, footnote markers, "1991" vs "91" in the copyright line, "198.5" for 1985 in EBSCO); (c) compared the word sequences (196 mismatches, all split/merged words or OCR letter errors, e.g. "eoneem" for "concern", "tx de" for "code", "sueh" for "such", "repKjrted" for "reported"); (d) rendered Figures 1 and 5 from the EBSCO PDF and Figures 1-5 from the JSTOR PDF: the curves are the same drawings. [image-checked]

Non-substantive differences worth knowing when quoting:
- JSTOR has a JSTOR cover page and accessed-date metadata; EBSCO does not. Page numbers 71-87 are the same in both.
- EBSCO OCR renders subscripts badly: "p , " for p1, "p j" for p2 or p3, "^" for superscript. Captions in EBSCO text ("p , = 0.5") therefore cannot be trusted for the subscript; the page images show p2 = 0.5 in Figures 2, 3, 4 and p1 = 0.5, p2 = 0.5, p4 = 0.02 in Figure 5 (identical to JSTOR).
- JSTOR OCR garbles the turbulence definition ("aYnygiven dimension of re.alitv s,hifts. (frnm 1 to - 1 or - 1 to 1) in nagiven time- nperiodlwith nrobabilitv p4.-"); EBSCO has it clean.
- The p. 74 footnote (superior group) is clean in JSTOR apart from lost spaces; in EBSCO it reads "(1 - P2)*" and "tx)de" for "(1 - p2)^k" and "code". I confirmed the footnote on the JSTOR page image. [image-checked]

Same-wording pairs for the rule sentences (one line from each copy):
- QUOTE[march-1991-exploration-exploitation-jstor]: individualbelief changes to that of the code with probability,p1. Thus, p1 is a
- QUOTE[march-1991-exploration-exploitation-ebsco]: parameter reflecting the effectiveness of socialization, i.e., learning from the code.
- QUOTE[march-1991-exploration-exploitation-jstor]: parameterreflectingthe effectivenessof socialization,i.e., learning from the code.
- QUOTE[march-1991-exploration-exploitation-ebsco]: the level of agreement among individuals in the superior group and on p j . ' Thus, p2

---------------------------------------------------------------------
## 1. March (1991): the mutual-learning model exactly as written

All of this is in Section 2 "Mutual Learning in the Development of Knowledge" (pp. 74-80) plus footnote 1 (p. 74). Page numbers are March's.

### 1.1 Reality, beliefs, code, dimensions and individuals

- QUOTE[march-1991-exploration-exploitation-ebsco]: (independent) probability that any one dimension will have a value of 1 is 0.5.
- QUOTE[march-1991-exploration-exploitation-ebsco]: dimensions of reality, each belief has a value of 1, 0, or - 1 , This value may change
- QUOTE[march-1991-exploration-exploitation-jstor]: the m dimensionsof reality,each belief has a value of 1, 0, or -1. This value may change
- QUOTE[march-1991-exploration-exploitation-ebsco]: each of which has a value of 1 or - 1 , with independent equal probability); an
- QUOTE[march-1991-exploration-exploitation-ebsco]: organizational code m-tuple (m dimensions, each of which is initially 0); and n
- QUOTE[march-1991-exploration-exploitation-ebsco]: individual m-tuples (m dimensions, with values equal 1, 0, or - 1 , with equal
- QUOTE[march-1991-exploration-exploitation-jstor]: reported here, the numberof dimensionsof reality (m) is set at 30, the numberof
- QUOTE[march-1991-exploration-exploitation-jstor]: individuals(n) is set at 50, and the number of repeated simulations is 80. The

Reading: reality is a vector in {-1,+1}^m, each entry +1 with probability 0.5 independently; the code is a vector in {-1,0,+1}^m, all zeros at the start; each of n individuals is a vector in {-1,0,+1}^m whose entries are drawn with "equal probabilities" (so 1/3 each, since there are three values; March does not write "1/3"). m = 30, n = 50 and 80 repetitions in all reported results.
- QUOTE[march-1991-exploration-exploitation-jstor]: quantitativelevels of the results and the magnitude of the stochastic fluctuations
- QUOTE[march-1991-exploration-exploitation-jstor]: reporteddepend on these specifications,but the qualitativeresults are insensitiveto
- QUOTE[march-1991-exploration-exploitation-jstor]: values of m and n.

Meaning of "80": the captions say "80 Iterations" and the text says "the number of repeated simulations is 80". C&M's wording settles that this is 80 independent runs averaged (see 2.2). Whether reality and initial beliefs are re-drawn for each of the 80 runs is not stated by March (see Section 4); C&M's description says they are assigned "at the outset of a model run".

### 1.2 Which parameter is which (as March defines them)

**p1 = socialization = learning by individuals from the code. p2 = learning by the code from the superior group. p3 = turnover. p4 = turbulence.** March says this explicitly:
- QUOTE[march-1991-exploration-exploitation-jstor]: individualbelief changes to that of the code with probability,p1. Thus, p1 is a
- QUOTE[march-1991-exploration-exploitation-jstor]: parameterreflectingthe effectivenessof socialization,i.e., learning from the code.
- QUOTE[march-1991-exploration-exploitation-jstor]: severaldimensionsare assumedto be independentof each other.
- QUOTE[march-1991-exploration-exploitation-ebsco]: is a parameter reflecting the effectiveness of learning by the code. Changes on the
- QUOTE[march-1991-exploration-exploitation-jstor]: organizationalcode m-tuple (m dimensions, each of which is initially 0); and n
- QUOTE[march-1991-exploration-exploitation-jstor]: organization and being replaced by a new individual

(The p2 sentence in JSTOR is "Thus, P2 is a parameter reflectingthe effectivenessof learning by the code.", with a capital P from OCR. The p3 and p4 definitions are in 1.6 and 1.7.) The other sources agree: Rodan calls l "the organizational learning parameter (p2 in March's original model)" and the socialization parameter "(p1 in March's 1991 model)"; C&M: "learning by members from the organizational code, at a rate given by p1" and "the code's learning from the organizational members with superior knowledge at the rate p2". Quotes are in Sections 2 and 3.

### 1.3 Socialization rule (individual learns from code)

- QUOTE[march-1991-exploration-exploitation-ebsco]: 0 on a particular dimension, individual belief is not affected. In each period in which
- QUOTE[march-1991-exploration-exploitation-jstor]: the code differs on any particular dimension from the belief of an individual,
- QUOTE[march-1991-exploration-exploitation-jstor]: individualbelief changes to that of the code with probability,p1. Thus, p1 is a
- QUOTE[march-1991-exploration-exploitation-ebsco]: Changes on the several dimensions are assumed to be independent of each other.

Rule as written (the "conceptual model", in C&M's terms): for each individual i and dimension j, independently and every period: if the code value c_j = 0, b_ij is unchanged; if c_j != 0 and c_j != b_ij, then with probability p1, b_ij := c_j. This is a **one-step** change: a belief of -1 facing a code of +1 changes to +1. (C&M report that March's program does something different: 2.3 below.) The text does not say what happens when b_ij = 0 and c_j != 0: "differs ... from the belief" covers it, so b_ij := c_j with probability p1.

### 1.4 Code learning: superior group, agreement, footnote 1

Main text:
- QUOTE[march-1991-exploration-exploitation-ebsco]: individuals whose beliefs correspond with reality on more dimensions than does the
- QUOTE[march-1991-exploration-exploitation-ebsco]: code. The probability that the beliefs of the code will be adjusted to conform to the
- QUOTE[march-1991-exploration-exploitation-ebsco]: dominant belief within the superior group on any particular dimension depends on
- QUOTE[march-1991-exploration-exploitation-ebsco]: the level of agreement among individuals in the superior group and on p j . ' Thus, p2

Footnote 1 (the only formula for code learning; on the JSTOR page image: "(1 - p2)^k, where k (k > 0) ..."; [image-checked]):
- QUOTE[march-1991-exploration-exploitation-jstor]: tMore precisely,if the code is the same as the majorityview among those individualswhose overall
- QUOTE[march-1991-exploration-exploitation-jstor]: knowledgescore is superiorto that of the code, the code remainsunchanged.If the code differsfrom the
- QUOTE[march-1991-exploration-exploitation-jstor]: majorityview on a particulardimension at the start of a time period, the probabilitythat it will be
- QUOTE[march-1991-exploration-exploitation-jstor]: unchangedat the end of period is (1 - P2)k, where k (k > 0) is the numberof individuals(within the
- QUOTE[march-1991-exploration-exploitation-jstor]: superior group) who differ from the code on this dimension minus the number who do not. This
- QUOTE[march-1991-exploration-exploitation-jstor]: formulationmakesthe effectiverate of code learningdependenton k, which probablydependson n. In
- QUOTE[march-1991-exploration-exploitation-jstor]: the presentsimulations,n is not varied.

What this fixes, and what it does not:
- **Superior group (text):** individuals whose beliefs correspond with reality "on more dimensions than does the code" (strictly more). Footnote 1 says instead "overall knowledge score is superior to that of the code". The two phrasings are not the same measure if the score is signed (see 2.1, 2.4).
- **Dominant belief / majority:** per dimension, the majority view among the superior group.
- **Update probability:** if the code differs from the majority view on dimension j, the code changes to the majority view with probability 1 - (1 - p2)^k, k = (number in the superior group differing from the code on j) minus (number not differing). If the code equals the majority view it is unchanged.
- **Ties, zeros, k <= 0:** not specified. With k defined as "differ minus do not differ" and required to be >0, an exact tie or a minority-against-code case gives k <= 0 and the text gives no probability; "unchanged" is the natural reading but March does not write it. How a superior member whose belief is 0 is counted (a vote for 0? an abstention? "differs from the code" when the code is nonzero?) is not said. C&M report that March's program randomizes such zeros (2.3).
- The word "majority" is not defined (plurality among {-1,0,+1}? majority of nonzero votes?). Not specified.

### 1.5 Knowledge measure as March defines it in the text

- QUOTE[march-1991-exploration-exploitation-ebsco]: be assessed in two ways. First, the proportion of reality that is correctly represented
- QUOTE[march-1991-exploration-exploitation-ebsco]: in the organizational code can be calculated for any period. This is the knowledge
- QUOTE[march-1991-exploration-exploitation-ebsco]: level of the code for that period. Second, the proportion of reality that is correctly
- QUOTE[march-1991-exploration-exploitation-ebsco]: represented in individual beliefs (on average) can be calculated for any period. This is
- QUOTE[march-1991-exploration-exploitation-ebsco]: the average knowledge level of the individuals for that period.

So in the text: code knowledge = fraction of the m dimensions on which the code equals reality; average individual knowledge = mean of the same fraction over individuals. C&M show the program plotted something else (net correct beliefs; 2.3). Internal evidence in March pointing to the net measure: Figure 5's no-turnover curve "declines to 0", and the text says belief accuracy "reaches chance (i.e., where a random change in reality is as likely to increase accuracy of beliefs as it is to decrease it)". With a count-of-correct measure chance would be about 0.5 (C&M's Figure 1(e) hovers near 0.5), so these statements match the net measure, not the text's definition. This last inference is mine; C&M state the conclusion directly.
- QUOTE[march-1991-exploration-exploitation-ebsco]: conditions of exogenous turbulence. As the beliefs of individuals and the code
- QUOTE[march-1991-exploration-exploitation-ebsco]: chance (i.e., where a random change in reality is as likely to increase accuracy of
- QUOTE[march-1991-exploration-exploitation-ebsco]: a moderate level, and then declines to 0, from which it subsequently wanders

### 1.6 Turnover (p3)

- QUOTE[march-1991-exploration-exploitation-ebsco]: introduce personnel turnover. Suppose that each time period each individual has a
- QUOTE[march-1991-exploration-exploitation-jstor]: probability, p3, of leaving the organization and being replaced by a new individual
- QUOTE[march-1991-exploration-exploitation-jstor]: with a set of naive beliefs described by an m-tuple, having values equal to 1, 0, or -1,
- QUOTE[march-1991-exploration-exploitation-jstor]: with equal probabilities.

Each period each individual independently leaves with probability p3; the replacement has a fresh belief vector drawn uniformly from {-1,0,+1}^m. Time of the replacement within the period is not stated.

### 1.7 Turbulence (p4)

- QUOTE[march-1991-exploration-exploitation-ebsco]: of turbulence in the environment. Suppose that the value of any given dimension of
- QUOTE[march-1991-exploration-exploitation-ebsco]: reality shifts (from 1 to - 1 or - 1 to 1) in a given time period with probability p^.

(p^ is EBSCO OCR for p4; the JSTOR text and the Figure 5 caption give p4 = 0.02.) Each period each reality dimension flips sign independently with probability p4.

### 1.8 Order of events, stopping, ties

- The text lists the four features of the model and then describes the two updates as concurrent: QUOTE[march-1991-exploration-exploitation-ebsco]: (4) At the same time, the organizational code adapts to the beliefs of those
- QUOTE[march-1991-exploration-exploitation-ebsco]: Over time, the organizational code affects the beliefs of individuals, even while it is being affected by those beliefs. The beliefs of individuals
- March never states whether the code learns before or after members, nor when turnover and turbulence occur. C&M say this is ambiguous and report that March's program uses previous-period states (Section 2.4).
- Stopping criterion: March reports "equilibrium" knowledge and describes the equilibrium as a state where everyone agrees, but gives no stopping rule, number of periods, or convergence test for Figures 1 and 2: QUOTE[march-1991-exploration-exploitation-ebsco]: (not necessarily accurate) belief with respect to each dimension. The equilibrium is
- QUOTE[march-1991-exploration-exploitation-ebsco]: stable.
- Only the period-20 (Figures 3, 4) and time-path (Figure 5, periods 1-100 on the axis) horizons are given by the figure captions/axes. C&M state they used "through period 250 in panels a and b, through period 20 in panels c and d, and through period 100 in panel e", describing it as "Consistent with March's precedents" (Section 2.2). The 250 is not in March's text (searched both copies for 250: absent).

### 1.9 Parameters and runs, figure by figure

All figures: m = 30, n = 50, 80 iterations (captions; image-checked on the JSTOR pages). [image-checked]

| Fig | p. | What is varied | Fixed | Readout |
|---|---|---|---|---|
| 1 | 76 | p1 = 0.1,0.2,...,0.9 (x axis); three curves p2 = 0.1, 0.5, 0.9 | p3 = p4 = 0 (closed system, per text); p1 same for all individuals | "Average equilibrium knowledge", y axis 0.70-1.00 |
| 2 | 77 | "Average socialization rate (p1)" 0.2-0.8 for a population mixing p1 = 0.1 and p1 = 0.9, vs. homogeneous p1 | p2 = 0.5 | "Average equilibrium knowledge", y 0.70-1.00 |
| 3 | 78 | fraction of population with p1 = 0.9 (0, 0.1, ..., 0.9, 1) | p1 = 0.1 or 0.9, p2 = 0.5 | "Average period-20 knowledge", y 0.40-0.85; curves: code, fast learners, slow learners, average individual |
| 4 | 79 | turnover p3 = 0, 0.1, ..., 0.9, 1; curves p1 = 0.1 and p1 = 0.9 | p2 = 0.5 | "Average period-20 code knowledge", y 0.50-0.90 |
| 5 | 80 | time period 1-100 (axis ticks 5, 15, ..., 95); p3 = 0 vs p3 = 0.1 | p1 = 0.5, p2 = 0.5, p4 = 0.02 | "Average code knowledge", y 0-0.70 |
| 6 | 82 | (competition model, not the mutual-learning model) | 5000 simulations per point | out of scope here |

Caption quotes:
- QUOTE[march-1991-exploration-exploitation-jstor]: FIGURE 1. Effect of Learning Rates (PI, P2) on Equilibrium Knowledge.
- QUOTE[march-1991-exploration-exploitation-jstor]: M = 30; N = 50; 80 Iterations.
- QUOTE[march-1991-exploration-exploitation-jstor]: FIGURE 2. Effect of Heterogeneous Socialization Rates (Pi = 0.1, 0.9) on Equilibrium Knowledge.
- QUOTE[march-1991-exploration-exploitation-jstor]: M = 30; N = 50; P2 = 0.5; 80 Iterations.
- QUOTE[march-1991-exploration-exploitation-jstor]: FIGURE 3. Effect of Heterogeneous Socialization Rates (p1 = 0.1, 0.9) on Period-20 Knowledge.
- QUOTE[march-1991-exploration-exploitation-jstor]: M = 30; N = 50; p1 = 0.1, 0-9; P2 = 0.5; 80 Iterations.
- QUOTE[march-1991-exploration-exploitation-jstor]: FIGURE 4. Effect of Turnover ( p3) and Socialization Rate (pl) on Period-20 Code Knowledge.
- QUOTE[march-1991-exploration-exploitation-jstor]: FIGURE 5. Effect of Turbulence (p4) on Code Knowledge over Time with and Without Turnover (p3).
- QUOTE[march-1991-exploration-exploitation-jstor]: M = 30; N = 50; p1 = 0.5; P2 = 0.5; p4 = 0.02; 80 Iterations.
- The Figure 4 caption in the file prints "P2 = 0.5": QUOTE[march-1991-exploration-exploitation-jstor]: M = 30; N = 50; P2 = 0.5; 80 Iterations.  (Same caption wording as Figure 2, which is why that line matches twice.)

Text statements that fix parameters:
- QUOTE[march-1991-exploration-exploitation-jstor]: rapidly from the code (p1 = 0.9) and the other consisting of individuals who learn
- QUOTE[march-1991-exploration-exploitation-jstor]: slowly (p1 = 0.1).
- QUOTE[march-1991-exploration-exploitation-jstor]: learners (p1 = 0.9) rather than slow learners (p1 = 0.1).
- QUOTE[march-1991-exploration-exploitation-jstor]: results for two different values of the socialization rate (p1).
- QUOTE[march-1991-exploration-exploitation-jstor]: code knowledge over time under conditions of turbulence (p4 = 0.02). Two cases of
- QUOTE[march-1991-exploration-exploitation-jstor]: learning are plotted, one without turnover (p3 = 0), the other with moderate turnover
- QUOTE[march-1991-exploration-exploitation-jstor]: (p3 = 0.1).

### 1.10 Reported results and figure levels

Text claims (selected, with the exact words):
- QUOTE[march-1991-exploration-exploitation-jstor]: p1) leads to greater knowledgeat equilibriumthan does faster socialization,particularlywhen the code learns rapidly(high P2).
- QUOTE[march-1991-exploration-exploitation-jstor]: When socializationis slow, more rapid learningby the code leads to greater knowledge at equilibrium;but when socialization is rapid, greater equilibriumknowledgeis achieved through slower learningby the code.
- QUOTE[march-1991-exploration-exploitation-jstor]: By far the highest equilibriumknowledge occurs when the code learns rapidlyfrom individualswhose socializationto the code is slow.
- QUOTE[march-1991-exploration-exploitation-jstor]: for any average rate of
- QUOTE[march-1991-exploration-exploitation-jstor]: learning from the code, it is better from the point of view of equilibrium knowledge to
- QUOTE[march-1991-exploration-exploitation-jstor]: the heterogeneous population consistently produces higher equilibrium
- QUOTE[march-1991-exploration-exploitation-jstor]: Prior to reaching equilibrium, individuals with a high value for p1 gain from being in an organization in which
- QUOTE[march-1991-exploration-exploitation-jstor]: there are individuals having a low value for p1, but the converse is not true.
- QUOTE[march-1991-exploration-exploitation-jstor]: period-20 code knowledge declines with increasing turnover. The combination of slow
- QUOTE[march-1991-exploration-exploitation-jstor]: learning and rapid turnover leads to inadequate exploitation. However, if p, is
- QUOTE[march-1991-exploration-exploitation-jstor]: relatively high, moderate amounts of turnover improve the organizational code.
- QUOTE[march-1991-exploration-exploitation-jstor]: a moderate level, and then declines to 0, from which it subsequently wanders
- QUOTE[march-1991-exploration-exploitation-jstor]: knowledge is sustained in the face of environmental change. The positive effects of
- QUOTE[march-1991-exploration-exploitation-jstor]: present case, recruitment is not affected by the code. Replacing departing individuals

Note the text's qualifier on Figure 1: "Slower socialization ... leads to greater knowledge at equilibrium" is a general statement; the plotted p2 = 0.1 curve is not monotone and rises again for p1 >= 0.4 (below).

Figure levels, read from the page images at 250 dpi (read, +/-0.01). [image-checked] Vertices appear at each p1 tick. The same p1 = 0.1 level of about 0.95 for p2 = 0.5 and about 0.98 for p2 = 0.9 is the "Figure 1 level about 0.95" in the existing dossier.

Figure 1, average equilibrium knowledge, y axis 0.70-1.00:

| p1 | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 |
|---|---|---|---|---|---|---|---|---|---|
| p2 = 0.9 (solid) | .977 | .950 | .912 | .888 | .854 | .803 | .770 | .744 | .750 |
| p2 = 0.5 (dashed) | .955 | .920 | .874 | .835 | .795 | .778 | .780 | .752 | .745 |
| p2 = 0.1 (solid) | .857 | .813 | .803 | .787 | .800 | .816 | .805 | .802 | .793 |

Features: all three curves have non-monotone segments (p2 = 0.9 ticks up at p1 = 0.9; p2 = 0.5 ticks up at p1 = 0.7; p2 = 0.1 falls to 0.787 at p1 = 0.4, then rises to 0.816 at 0.6). The p2 = 0.1 curve is the highest curve for p1 >= about 0.6 and crosses the p2 = 0.5 curve near p1 = 0.5; the p2 = 0.5 and p2 = 0.9 curves are within about 0.01 of each other from p1 = 0.7 to 0.9 and swap order (p2 = 0.5 is higher at 0.7 and 0.8, p2 = 0.9 at 0.9 by these readings). Highest value anywhere: about 0.98 (p1 = 0.1, p2 = 0.9). Lowest about 0.74.

Figure 2 (p2 = 0.5), average equilibrium knowledge, y axis 0.70-1.00, x = average p1 0.2-0.8:

| avg p1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 |
|---|---|---|---|---|---|---|---|
| heterogeneous | .934 | .925 | .920 | .898 | .888 | .857 | .815 |
| homogeneous | .918 | .875 | .835 | .796 | .778 | .781 | .753 |

The homogeneous curve reproduces Figure 1's p2 = 0.5 curve (same values within reading error), as it should.

Figure 3 (p2 = 0.5), average period-20 knowledge, y axis 0.40-0.85, x = fraction with p1 = 0.9:

| fraction fast | 0 | 0.1 | 0.2 | 0.5 | 0.6 | 0.9 | 1.0 |
|---|---|---|---|---|---|---|---|
| code | .768 | .769 | .781 | .780 | .749 | .743 | .729 |
| fast learners | n/a | .754 | .758 | .770 | .741 | .727 | .729 |
| slow learners | .478 | .511 | .510 | .532 | .517 | .525 | n/a |
| average individual | .478 | .538 | .560 | .652 | .652 | .703 | .729 |

(The "fast" line starts at fraction 0.1 and the "slow" line ends at 0.9, as no such individuals exist at the extremes. The all-slow population (fraction 0) has period-20 code knowledge about 0.77 and average individual knowledge about 0.48, far below the 0.955 equilibrium of Figure 1 for p1 = 0.1, p2 = 0.5: period 20 is not equilibrium for slow learners.)

Figure 4 (p2 = 0.5), average period-20 code knowledge, y axis 0.50-0.90:

| p3 | 0 | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| p1 = 0.9 | .715 | .813 | .851 | .851 | .853 | .840 | .809 | .767 | .744 | .678 | .594 |
| p1 = 0.1 | .763 | .733 | .675 | .645 | .642 | .615 | .610 | .616 | .619 | .613 | .609 |

Figure 5 (p1 = p2 = 0.5, p4 = 0.02), average code knowledge, y axis 0-0.70, periods 1-100: both curves start at 0 in period 1 and rise almost vertically to about 0.5 by period 3-4, peak at about 0.60 around periods 7-8. With turnover (p3 = 0.1): stays about 0.60 to period ~20, drifts to about 0.52-0.58 for periods 40-100 (noisy, final about 0.53). Without turnover (p3 = 0): falls to about 0.30 near period 30, 0.15 near period 48, 0.05 near period 67, and about 0-0.03 by periods 90-100. The curves are noisy (80 runs).

---------------------------------------------------------------------
## 2. Chanda & Miller (2019), "Replicating agent-based models: Revisiting March's exploration-exploitation study"

Strategic Organization 17(4): 425-449. They replicated March's model in MATLAB from the text alone (I*), obtained March's original BASIC code, translated it (I'), found three places where text and code differ, and built a program with each switchable.

### 2.1 What they replicated and how

- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: We set out to recreate March’s (1991) results by programming his model in MATLAB, taking the
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: conceptual model described in his original publication as our sole guide. Our first attempt produced a reasonable degree of qualitative match with Figures 1 to 4 of March’s article. However, we
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: found a significant mismatch for one curve reported in his Figure 5.
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: Professor March kindly provided his original code,
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: written in Basic programming language. We ran the programs in a QuickBasic environment and
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: observed output almost identical to the figures in the original article.
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: Eventually, we identified three places where the conceptual model described in the text of March’s (1991) article differs from the code implementation underlying the published figures.
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: 10,000 versus 80) leads to graphs that are smoother, relative to those found in the original article.

(The last quote starts mid-sentence: "Averaging over a larger number of runs (10,000 versus 80) leads to graphs that are smoother".) The "three places" quote above is a single line in the text file; the quote checker tolerates it.

Their reading of March's parameters (same as March, stated in their words):
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: learning by members from the organizational code, at a rate given by p1 (0 ⩽ p1 ⩽ 1). Members learn
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: only from nonzero values (1 or −1) in the code. The second mechanism is the code’s learning from
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: the organizational members with superior knowledge at the rate p2 (0 < p2 < 1).2
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: In any period the probability of any
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: member leaving the organization is p3 (0 ⩽ p3 ⩽ 1).
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: March (1991) allowed any given dimension of reality to shift between 1 and −1 with probability p4 (0 ⩽ p4 ⩽ 1)

### 2.2 Their runs and parameter settings

- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: panel e. Each of our figures presents averages over 10,000 runs.
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: Panel a plots the equilibrium level of knowledge attained when organizational members learn at the same rate.
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: Consistent with March’s precedents, the time horizon is
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: through period 250 in panels a and b, through period 20 in panels c and d, and through period 100 in
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: 3. The parameter settings specific to each panel were: (a) p3 = 0, p4 = 0; (b) p2 = 0.5, p3 = 0, p4 = 0; (c) p2 = 0.5,
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: p3 = 0, p4 = 0; (d) p2 = 0.5, p4 = 0; (e) p1 = 0.5, p2 = 0.5, p4 = 0.02. These parameter values hold for all
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: presented figures (1 through 5). For all panels, m = 30 and n = 50.

So equilibrium = state at period 250 in their runs (fixed horizon, not a convergence test). Panel settings confirm Fig. 1: p3 = p4 = 0; Fig. 5: p1 = p2 = 0.5, p4 = 0.02 (and p3 = 0 or 0.1, which footnote 3 leaves out).

### 2.3 The three discrepancies between March's text and March's program

Their classification: two are scenario 2 (substitution), one is scenario 3 (omission from the text):
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: Replacing single-step updating of beliefs with a two-step learning process is an example of the
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: scenario 2—a substitution between the conceptual and implemented models. Another
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: instance of scenario 2 pertains to computing average knowledge as the net correct beliefs instead of the
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: proportion of correct beliefs. The other inconsistency between the published text of March’s (1991)
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: article and the details of his implemented model evident in his program code exemplifies scenario
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: 3—omission from the conceptual model. Randomizing zero beliefs in code learning is a feature found
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: exclusively in the implemented model; it has no counterpart in the article’s model description.

**Discrepancy 1: knowledge is "net correct beliefs" in the program.**
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: March’s program effectively ended up subtracting the number of incorrect
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: nonzero beliefs from the number of matches. In March’s code, program statements computed
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: organizational or member knowledge as the product of two vectors: (1) either code beliefs or
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: individual beliefs and (2) the external reality. This product reflects the extent to which the two
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: arrays coincide, with mismatched nonzero values scored negatively. In computing this product,
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: incorrect nonzero beliefs cancel out an equivalent number of correct beliefs.
- Their text-version: QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: our program used a counter to quantify matches between a belief string and the exogenous reality, and it ignored mismatches.
- Consequence they report: QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: most dramatic deviation from March’s published output is in Figure 1(e). The curve for no
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: turnover (p3 = 0) does not fall to near zero (as reported by March); instead, it hovers just above
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: 50%.
- Formula in effect (from their description): knowledge = (1/m) * sum_j b_j * e_j (signed, in [-1,1], a 0 belief scores 0, a wrong nonzero belief scores -1). This is the formula Rodan states (Section 3 below). The form (1/m)*sum is my reading of "product of two vectors"; C&M do not print a formula for March's program.
- It does not say whether the superior-group comparison in March's program also uses this net score. The phrase "computed organizational or member knowledge as the product of two vectors" suggests yes, but that is my inference, not a statement in the paper.
- Effect on Figure 1(a): QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: Moreover, a comparison between Figures 1(a) and 2(a) shows that negative marking for
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: incorrect beliefs is the primary cause of the upward slope of the curve associated with slow
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: learning by the code (p2 = 0.10).
- Their sentence in 2.5 "In Figure 1(e), this line attains a value of approximately 0.7 ... near 0.4" is checked on their figures below.

**Discrepancy 2: random classification of zero beliefs when the code learns (omitted from March's text).**
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: When the organizational code identifies knowledgeable members to learn from, the implemented program (I) randomly assigns 1 or −1 values to their zero beliefs. These randomly assigned beliefs, in turn, contribute to the recommendation from the most
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: knowledgeable members reflected in the organizational code.
- Their conceptual baseline ignores zeros in the vote: QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: we did not give any weight to the “neutral beliefs” (March, 1991: 75) because this process is not docu-
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: Substituting random
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: beliefs for members’ zero beliefs when determining the majority beliefs among superior-knowledge
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: individuals has no counterpart in the conceptual model description.
- The assignment is temporary, for voting only, not a change to the members' stored beliefs (from their contrast with Rodan): QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: which alters agents’ beliefs rather than merely substitut-
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: ing a nonzero belief temporarily when voting for the organizational code.
- Not stated by them: whether a fresh random draw is made each period and each dimension (presumably yes; they do not say), whether the superior group is selected before or after the randomization, and whether the random values enter the score.
- Their effect: QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: variability in the beliefs from which the code learns slows the convergence of the code and members’ beliefs to a uniform set of beliefs.
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: Slowing the learning process when the code learns rapidly (p2 = 0.5 or p2 = 0.9) enhances learning in the long run.

**Discrepancy 3: two-step updating of members' beliefs (text says one step).**
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: In March’s code—
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: in a situation where a member’s (nonzero) belief does not conform to the organizational code’s
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: (nonzero) belief—updating an organizational member’s belief is a two-step process occurring over
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: two distinct periods. During the first learning opportunity, the member’s belief gets updated from
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: −1 to 0 (when the value in the corresponding dimension in the organizational code is 1). On a subsequent learning opportunity, the member’s belief converts from 0 to 1. In general, only zero values
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: for members’ beliefs can get overwritten by nonzero values from the organizational code.
- A "learning opportunity" is a period in which the dimension is "selected for updating" (probability p1 per March's text): QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: it is selected for updating in a given period, that position of the member’s belief string will be updated
- Their recommended baseline is one-step, as March's text: QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: This quote implies that individuals’ beliefs can switch
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: between nonzero values within a single period, rather than requiring two-step updating of agents’
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: beliefs.
- Summary of the two-step rule I infer from their description: with probability p1, if c_j != 0: if b_ij = 0 then b_ij := c_j; if b_ij = -c_j then b_ij := 0; if b_ij = c_j nothing. They do not spell out the third case or whether the opposed-belief step to 0 happens with probability p1 or with certainty; "selected for updating" suggests probability p1 for each step. Flagged as inference.

### 2.4 Order of events (ambiguity they flag; their resolution)

- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: It is not clear whether the code learns first (after
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: which the members learn from the enhanced code), or the members learn first (after which the code
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: learns from the updated member beliefs), or some other arrangement applies.
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: we
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: settled for the option that March used: the organizational code learns from superior-knowledge
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: members identified from the prior period. Likewise, individuals learn from the previous period’s
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: image of the organizational code.
- Evidence they give (footnote 4): QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: 4. We noticed that, in Figure 5 of March (1991: 80), the value of code knowledge at time period 1 has a
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: value of zero. This led us to infer that the fruits of learning by the code get reflected in the next period,
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: that is, not in the current period.

I confirm on March's Figure 5 image that both curves start at 0 at period 1 and jump to about 0.5 within a few periods. [image-checked] Note this fixes only "synchronous update from previous-period states". Where turnover and turbulence fall in the sequence is stated by neither March nor C&M.

### 2.5 Their replication results and conclusions

Runs: 10,000 per point; horizons 250 / 20 / 100. Versions built: conceptual replication (Fig. 1), net correct beliefs only (Fig. 2), random classification of zeros only (Fig. 3), two-step updating only (Fig. 4), all three (Fig. 5).

Levels read from their figure images (read, +/-0.01). [image-checked]
- **Conceptual (their Fig. 1), p1 = 0.1 in panel (a):** p2 = 0.9 about .86, p2 = 0.5 about .835, p2 = 0.1 about .745; all three fall monotonically to about .67-.69 at p1 = 0.9. The maximum of the whole panel is about .86, not March's 0.95-0.98.
- **Net correct only (their Fig. 2a):** p1 = 0.1: about .85 (p2 = 0.9), .84 (p2 = 0.5), .77 (p2 = 0.1); at p1 = 0.9: about .655 (p2 = 0.9), .71 (p2 = 0.5), .81 (p2 = 0.1). The p2 = 0.1 curve rises with p1 for p1 >= 0.2.
- **All three (their Fig. 5a):** p1 = 0.1: about .97, .95, .86; compare March's Fig. 1 readings .977, .955, .857. The p2 = 0.1 curve is about .80-.81 for p1 >= 0.4, near March's .79-.82. So only the all-three variant reproduces March's level. Their Fig. 5(e): with turnover about .555 after a peak near .62, no turnover declines to about 0.01 by period 100.
- Conceptual Fig. 1(e): QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: In Figure 1(e), this line attains a value of approximately 0.7, whereas in Figure 2(e), which plots
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: net correct beliefs, the long-run value is near 0.4, which is simply the difference between the proportion of correct beliefs and incorrect beliefs (0.7 – 0.3).
- Their statement on the combined model: QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: We considered our efforts to account for disparities between March’s conceptual and implemented models successful when, from the combined MAT-
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: LAB program, we could reproduce March’s quantitative results nearly exactly.

Their Figure 1 versus March:
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: all results for slow code learning (p2 = 0.1) are lower than those for fast code learning (p2 = 0.5 and
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: p2 = 0.9), exactly as March theorized, but his reported results did not demonstrate.
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: Figure 1(b) retains March’s key result concerning the superiority of knowledge attained by heterogeneous learners over outcomes from homogeneous learners—albeit with slightly different
- The two-step effect: QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: diminishes—but does not overturn—an important result undergirding the continuum conception of

Conclusions:
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: All three features uncovered by our replication effort are in conflict with the logic in March’s
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: conceptual model. If these features are dropped, all key conclusions from the original article remain
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: valid. Thus, going forward, we propose that the results presented in our Figure 1 should be considered the baseline for future replication and extension work based on March’s model, and we offer
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: Most importantly, no prior replication conformed fully to March’s implemented model, so his
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: model remained unverified.
- Method claim: a two-step replication (conceptual first, then the code). Note their caveat: QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: we accept that the discrepancies uncov-
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: ered during a replication may be resolved in favor of the implemented model when warranted
- They recommend (their reasons): proportion of correct beliefs because nothing in March's conceptual model makes beliefs interdependent: QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: Nothing in his
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: conceptual model description indicates interdependence among beliefs such that erroneous beliefs could

### 2.6 Their review of ten follow-up studies (Table 1)

Table 1 in their paper classifies ten studies on zero beliefs in code learning, members' updating and knowledge measure. Rodan (2005): "Randomize (new construct, self-restrained experimentation)", two-step, net correct. Blaschke and Schoeneborn (2006): neutral, two-step (new construct "forgetting by an individual"), correct. Miller et al. (2006): neutral, one-step, net correct. Kane and Alavi (2007), Kim and Rhee (2009), Fang et al. (2010), Schilling and Fang (2014), Chanda and Ray (2015a), Chanda (2017), Chanda et al. (2018): neutral, one-step, correct. [table read in the text layer; the table is text, not an image]
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: Rodan (2005)a                      Randomize (new                     Two-step                      Net correct
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: Miller et al. (2006)               Neutral                            One-step                      Net correct
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: Kane and Alavi (2007)              Neutral                            One-step                      Correct
- C&M's inference about Rodan's updating rule cites "his Figure 3 (p. 421)". In the Rodan PDF, Figure 3 on p. 421 is the seniority figure; the paper's text does not describe two-step updating. I cannot confirm their deduction from Rodan. QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: From his Figure 3 (p. 421), we deduce that he implemented two-step updating of member beliefs in

### 2.7 Other facts stated in C&M about March's model

- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: There were six distinct programs in all, one corresponding to each of the six published figures.
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: The programs for the first five figures are interrelated, containing some overlaps in logic.
- Belief initialisation: QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: Each organizational member holds m beliefs of 1, 0, or −1, with initial beliefs assigned at random (i.e. with equal
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: probability). Truthful knowledge occurs when beliefs match reality. Beliefs of 1 or −1 may or may not
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: align with the values for the corresponding dimensions of the external reality; beliefs of 0,
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: indicating neutrality, never match the external reality.
- Reality is assigned at random at the start of each run: QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: each having a value of 1 or −1 assigned at random (i.e. with equal probability) at the outset
- QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: of a model run. There also is an organization composed of n individuals.

---------------------------------------------------------------------
## 3. Rodan (2005), "Exploration and exploitation revisited: Extending March's model of mutual learning"

Scand. J. Management 21(4): 407-428. An extension, not a replication: new mechanisms on top of March's code-and-elite structure. All equations below were checked on page images (PDF pp. 9-10 of Rodan = journal pp. 415-416). [image-checked]

### 3.1 Structure and acknowledged link to March's program

- QUOTE[rodan-2005-exploration-exploitation-revisited]: This stylized model of the organization has three main components, namely members, a
- QUOTE[rodan-2005-exploration-exploitation-revisited]: policy-making elite and a set of standard operating procedures or organizational code.
- QUOTE[rodan-2005-exploration-exploitation-revisited]: whereby the code is updated by drawing on the beliefs of the policy-making elite; and
- QUOTE[rodan-2005-exploration-exploitation-revisited]: I use the term ‘policy-making elite’ to refer to the institutional artifact March termed the ‘superior group’.
- QUOTE[rodan-2005-exploration-exploitation-revisited]: this and earlier versions of the paper, and for so generously sharing with me the code for
- QUOTE[rodan-2005-exploration-exploitation-revisited]: his original simulation.
- QUOTE[rodan-2005-exploration-exploitation-revisited]: For the base model, in which March’s 1991 results were replicated,

### 3.2 Knowledge, sizes, horizon (different from March)

- QUOTE[rodan-2005-exploration-exploitation-revisited]: This measure is bounded at +1 and
- QUOTE[rodan-2005-exploration-exploitation-revisited]: correspondence between all individuals’ belief structures and the environment. An average
- QUOTE[rodan-2005-exploration-exploitation-revisited]: knowledge level of zero would result if individuals’ beliefs were set randomly. The measure
- The formulas (image): IndKnow_i = (1/m) sum_j b_j^i * e_j; AvIndKnow = (1/(n*m)) sum_i sum_j b_j^i * e_j; OrgKnow = (1/m) sum_j c_j * e_j; bounded in [-1,+1]. Signed (net) knowledge, as in March's program per C&M. [image-checked]
- QUOTE[rodan-2005-exploration-exploitation-revisited]: A single simulation run was 200 periods in length. Results were averaged over 80 runs with
- QUOTE[rodan-2005-exploration-exploitation-revisited]: the same parameter settings.
- Sizes: the text says "All the reported simulation runs were conducted with m = 50 and 30." (page image: the same, with "m" not "n"): QUOTE[rodan-2005-exploration-exploitation-revisited]: seldom dropped below zero. All the reported simulation runs were conducted with m
- while section 3.1 says "Each one of the 50 people in the organization" and footnote 3 says "All experiments were repeated for n = 30 and 50 and for m = 30 and 50." These are not consistent as printed; I read it as n = 50 and m in {30, 50} for the reported runs, n in {30, 50} as a robustness repeat, but that is a reading. QUOTE[rodan-2005-exploration-exploitation-revisited]: or the base model, in which March’s 1991 results were replicated,
- QUOTE[rodan-2005-exploration-exploitation-revisited]: All experiments were repeated for n ¼ 30 and 50 and for m ¼ 30 and 50.

### 3.3 Cycle and rules

- Initial: QUOTE[rodan-2005-exploration-exploitation-revisited]: At the start of each run, every element of the environment vector is set randomly to +1
- QUOTE[rodan-2005-exploration-exploitation-revisited]: each element of their belief set having a value, of +1, 0 or
- Order within a period (from the text of 3.1): experiment (each belief b_ij, with a probability set by the experimentation parameter and regime, is set to a random +/-1); elite selection (individuals whose scores exceed an endogenous threshold); code update by majority of the elite; last, socialization of every member including elite. QUOTE[rodan-2005-exploration-exploitation-revisited]: The ﬁnal step in the cycle is to disseminate the code knowledge to the organization.
- Experiment: QUOTE[rodan-2005-exploration-exploitation-revisited]: or +1) for that belief at random. The
- Elite and threshold: QUOTE[rodan-2005-exploration-exploitation-revisited]: The size of the policy-making elite is not ﬁxed, but
- QUOTE[rodan-2005-exploration-exploitation-revisited]: threshold. In all but the last of the sets of trials, stringency was set to 0, i.e., the
- QUOTE[rodan-2005-exploration-exploitation-revisited]: organization’s score in a given period was used as the promotion threshold.
- Code update (image): p[c_j -> v_j] = 1 - (1 - l)^|k_j|, with k_j = sum_{i=1}^{n} b_j^i and v_j = +1 if k_j > 0, 0 if k_j = 0, -1 if k_j < 0. [image-checked] The printed sum runs over i = 1..n, i.e. all individuals, while the text says the majority is taken "among those in the policy-making elite"; the sum is presumably over elite members but the printed formula does not restrict it. Here k_j is the signed sum of beliefs (zeros contribute nothing, so zeros abstain), and the exponent is |k_j|, the net margin of +1 over -1 votes, not March's "differ minus do not differ" count relative to the code. The two are different quantities: March's k counts relative to the current code value; Rodan's |k_j| is the net margin of the winning value among all elite votes irrespective of the code value.
- QUOTE[rodan-2005-exploration-exploitation-revisited]: majority among those in the policy-making elite with probability that increases
- QUOTE[rodan-2005-exploration-exploitation-revisited]: and l (set exogenously) is the organizational learning parameter (p2 in March’s original
- Socialization: QUOTE[rodan-2005-exploration-exploitation-revisited]: probability given by the socialization parameter (p1 in March’s 1991 model).4
- QUOTE[rodan-2005-exploration-exploitation-revisited]: In all cases where not explicitly stated, the socialization and learning parameters were set at 0.5.
- Turbulence ("turmoil"): a reset, not a flip: QUOTE[rodan-2005-exploration-exploitation-revisited]: probability that in any given period an element in the environment is reset to +1 or
- (the text continues "−1 with probability of 0.5", so the effective sign-flip probability is turmoil/2.) QUOTE[rodan-2005-exploration-exploitation-revisited]: turmoil was set at 0.01; this generated a degree of environmental change of almost 1 by
- My own arithmetic: with reset probability 0.01 per element per period the expected overlap with the initial environment after 100 periods is (1-0.01)^100 = 0.37, i.e. change 1 - 0.37 = 0.63 under the paper's footnote-5 definition (overlap (1/m) sum e_j,0 * e_j,t); "almost 1" does not follow from the stated rule. I flag this as a possible inconsistency in Rodan, not as a finding about March.
- Turnover: QUOTE[rodan-2005-exploration-exploitation-revisited]: Turnover was simulated by replacing a proportion of the organization’s members,
- QUOTE[rodan-2005-exploration-exploitation-revisited]: selected at random. This proportion was an exogenously set model parameter. For
- QUOTE[rodan-2005-exploration-exploitation-revisited]: ﬁve people were
- QUOTE[rodan-2005-exploration-exploitation-revisited]: replaced each period and the sixth was replaced with 50% probability in any given period.
- Promotion: performance-based by default (score > code's score), seniority-based (tenure > average tenure) chosen with probability equal to the seniority parameter; stringency shifts the threshold relative to the code's score.
- QUOTE[rodan-2005-exploration-exploitation-revisited]: organizational members were promoted to the policy-making elite if their
- QUOTE[rodan-2005-exploration-exploitation-revisited]: scores exceeded that of the code.
- QUOTE[rodan-2005-exploration-exploitation-revisited]: A stringency of zero, the baseline case, meant that individuals with
- QUOTE[rodan-2005-exploration-exploitation-revisited]: scores greater than that of the code were designated as members of the policy-making elite.
- Stringency units: "+1 meant only individuals whose scores exceeded the code's score plus 1", yet Figure 5's axis runs from -15 to +15; with scores defined as (1/m) sum b*e in [-1,1], +1 would exclude everybody, so the scores used for promotion must be unnormalised sums (range +/- m) rather than IndKnow. Rodan does not say so. [image-checked for the axis; the inference is mine.]
- Experimentation regimes: QUOTE[rodan-2005-exploration-exploitation-revisited]: experimentation could take place only when the organizational code had no position on
- QUOTE[rodan-2005-exploration-exploitation-revisited]: Self-restraint was implemented in a similar way,
- QUOTE[rodan-2005-exploration-exploitation-revisited]: was permitted when an
- Track record: Figure 4's weight "given to past, relative to current, performance" runs 0 to 1. The formula for the weighted performance (for example exponential discounting, or a two-term average) is not given in the text. Not specified.

### 3.4 Rodan's results (his propositions and what the runs gave)

- Static environment, unfettered experimentation: inverted U, but dynamic: two peaks, "may simply be an artifact". QUOTE[rodan-2005-exploration-exploitation-revisited]: relationship with learning. This proved to be the case only in a static environment. In a
- QUOTE[rodan-2005-exploration-exploitation-revisited]: dynamic setting, the relationship is more complex, with two peaks. No theoretical
- QUOTE[rodan-2005-exploration-exploitation-revisited]: explanation for this could be found, and it may simply be an artifact of the model.
- QUOTE[rodan-2005-exploration-exploitation-revisited]: 0.0065; in other
- QUOTE[rodan-2005-exploration-exploitation-revisited]: average level of knowledge attained by the organization as a whole reached a peak at a
- QUOTE[rodan-2005-exploration-exploitation-revisited]: turnover rate of around 1%. At higher rates of turnover the level of knowledge attained
- QUOTE[rodan-2005-exploration-exploitation-revisited]: (0.7–0.82) in the static case. However, in every case some turnover is better than
- QUOTE[rodan-2005-exploration-exploitation-revisited]: none, and too much is always problematic.
- QUOTE[rodan-2005-exploration-exploitation-revisited]: optimal level of turnover above that achieved without turnover was on average 8% in
- QUOTE[rodan-2005-exploration-exploitation-revisited]: static environments and 42% in dynamic settings.
- QUOTE[rodan-2005-exploration-exploitation-revisited]: as March showed in 1991. However, as turnover is increased, the line order changes above
- QUOTE[rodan-2005-exploration-exploitation-revisited]: related to learning. The perils of socialization noted by March in 1991 arise when variety is
- QUOTE[rodan-2005-exploration-exploitation-revisited]: mechanism that can sustain learning. Self-restrained learning at low rates of socialization
- QUOTE[rodan-2005-exploration-exploitation-revisited]: only reaches knowledge levels of around 12%. Constrained experimentation with low
- QUOTE[rodan-2005-exploration-exploitation-revisited]: Learning occurs only when organizational policy is developed by people who have more
- QUOTE[rodan-2005-exploration-exploitation-revisited]: knowledge than that already embedded in the organization’s rules and procedures. In
- QUOTE[rodan-2005-exploration-exploitation-revisited]: environments, increasing the attention paid to long performance histories had only a mild
- QUOTE[rodan-2005-exploration-exploitation-revisited]: effect at ﬁrst, although when the same weight was given to past as to present performance,
- QUOTE[rodan-2005-exploration-exploitation-revisited]: no learning was achieved.

Figure levels (read, +/-0.02, [image-checked], Rodan Figs 1 and 2 only): Figure 1 (static): unfettered experimentation reaches about 0.95-1.0 near realized experimentation 0.001-0.01 and falls toward 0 at realized experimentation 1; with turmoil the curves peak near 0.4-0.6. Figure 2 (turnover, static, turmoil 0): the curves run about 0.70-0.95 at low turnover, peak about 0.93-0.95 near 1-5% turnover, and fall to 0 at 100%; with turmoil 0.01: near 0 at 0.01% turnover, peak about 0.3-0.5 at 1-10%.

Structural model (Table 1 on his p. 426): a simultaneous-equation (STATA reg3) estimate from many stochastically parameterised runs; the text says "In all cases except one, the independent variables were significant and their coefficients had the expected signs. The one instance ... was the organization learning parameter." On the page image the coefficient for Learning (p2) on Av. Org. Know. in the full model is -0.012*** (predicted sign +). [image-checked]
- QUOTE[rodan-2005-exploration-exploitation-revisited]: In all cases except one, the independent variables were signiﬁcant and their coefﬁcients
- QUOTE[rodan-2005-exploration-exploitation-revisited]: had the expected signs. The one instance in which a parameter did not behave exactly as
- QUOTE[rodan-2005-exploration-exploitation-revisited]: expected was the organization learning parameter.

What Rodan's paper does not give: his own stopping rule beyond "200 periods", how ties in the elite vote are handled (v_j = 0 when k_j = 0, so the code is set to 0 with probability 1 - (1-l)^0 = 0, i.e. unchanged: derived from the formula, the paper is silent), or the exact track-record formula.

---------------------------------------------------------------------
## 4. NOT SPECIFIED: what a re-implementer must still decide

Each item is missing from March's text. Where C&M or Rodan resolve it, the resolution is named; otherwise it is open.

1. **Knowledge measure used in the figures.** Text: proportion correct. Program (per C&M): net correct. Resolved by C&M (net), with the evidence in March's own Figure 5 discussion ("declines to 0"). Open: whether the same net score is used to decide "superior" in the program (C&M do not say; footnote 1 says "overall knowledge score"; the main text says "correspond with reality on more dimensions").
2. **Superior group definition.** Strictly "more dimensions than the code" (text) vs "overall knowledge score is superior" (footnote): strict inequality; measure open (item 1). Whether "superior" is evaluated before or after the zero-randomisation (C&M's discrepancy 2) is open.
3. **Treatment of zero beliefs in the vote and in k.** March's text silent; program randomizes (C&M, temporary for voting only; fresh draw each period assumed but not stated); C&M baseline abstains; Rodan's formula abstains.
4. **Ties and k <= 0.** No rule. Natural reading: unchanged. No tie rule for the majority among {+1, -1, 0} or for an all-zero superior group.
5. **Majority definition.** Plurality vs. majority of nonzero votes vs. majority of all superior members; open.
6. **k defined relative to the code** ("differ minus do not") while the vote is over absolute values: how "differ" treats a 0 belief and a 0 code is open. Footnote 1 says k > 0 only when the code differs from the majority.
7. **Update sequence.** C&M: code and members each update from previous-period states (synchronous); members use previous-period code, code uses previous-period superior group, footnote 4 evidence. Position of turnover and turbulence in the sequence: unspecified by all three papers.
8. **Two-step updating details** (C&M discrepancy 3): whether the move -1 -> 0 happens with probability p1 or with certainty; whether it applies to every differing nonzero belief; not fully specified in C&M.
9. **Initial conditions per run.** Whether reality and beliefs are redrawn each of the 80 runs: C&M: "assigned at random ... at the outset of a model run". March: "repeated simulations using the same initial conditions and parameters" (ambiguous between same distribution and same draw).
10. **Stopping rule / "equilibrium".** March: not specified for Figs 1-2. C&M used 250 periods; Rodan used 200 periods. The text's description of equilibrium (all agree) and Workiewicz's counterexample (state where nothing changes but not all agree) remain unsettled by these papers. Unspecified: the averaging statistic (mean over runs of the final knowledge); whether "equilibrium knowledge" means code or individuals (at the all-agree equilibrium the two coincide by March's description).
11. **Heterogeneous populations (Figs 2, 3).** How many individuals are fast for a given "fraction": n = 50, the x axis of Fig. 2 (average p1 0.2-0.8 in steps of 0.1 means fractions 0.125, 0.25, ..., 0.875 of a 0.1/0.9 mix, which are not multiples of 1/50 for 0.125 and 0.375) and how the fractional count is rounded: not specified. Which individuals are fast: irrelevant by symmetry.
12. **Turnover timing and tenure.** When in the period the replacement happens; the new individual's tenure starts at 0; whether a replaced individual's slot can be replaced again in the same period.
13. **Rounding of knowledge comparisons and random-number details.** None given (generator, seeds, order of dimension processing).
14. **Competition model (Fig. 6)** is a separate program per C&M and is out of scope.
15. **Rodan-specific gaps:** k_j sum range (all n vs elite); units of stringency; track-record formula; stopping; how m and n were actually set (m = 50 and 30 vs n = 30, 50).

---------------------------------------------------------------------
## 5. Comparison with docs/dossiers/mutual-learning-code.md and its review

Labels: CONFIRMS / CONTRADICTS / CANNOT SETTLE / NEW (not in dossier).

1. **p1 = socialization (individual learns from code); p2 = code learning.** CONFIRMS (dossier Sec. 2; review "confirmed"). March defines them this way; C&M and Rodan agree.
   - QUOTE[march-1991-exploration-exploitation-ebsco]: individual belief changes to that of the code with probability, p , . Thus, p^ is a
   - QUOTE[chanda-miller-2019-replicating-march-exploration-exploitation]: learning by members from the organizational code, at a rate given by p1 (0 ⩽ p1 ⩽ 1). Members learn
   - QUOTE[rodan-2005-exploration-exploitation-revisited]: probability given by the socialization parameter (p1 in March’s 1991 model).4
   The dossier's remark that "the task prompt had p1 as learning rate and p2 as socialization" is a statement about an earlier brief; against March's own text that reading would be wrong, and the repo's sources agree with the dossier.
2. **Superior group is strictly better than the code; group = majority vote over it; update probability 1-(1-p2)^k.** CONFIRMS the strict inequality ("more dimensions than does the code") and the footnote formula (dossier Sec. 2, quoting the footnote via secondary sources). The footnote's wording "overall knowledge score" is now seen first-hand: CONFIRMS that the wording is "knowledge score", which the dossier flagged as ambiguous (pitfall 3). CANNOT SETTLE whether the score in the program is net or count: C&M imply net for the reported knowledge; they do not say it is used for the superior-group test.
3. **Tie handling (dossier: Python recreation says ties leave the code unchanged).** CANNOT SETTLE. March, C&M and Rodan give no tie rule for March's model; the footnote's "k (k > 0)" makes "unchanged" the natural reading for k <= 0. For Rodan's own formula, k_j = 0 gives v_j = 0 and p = 0 (derived: unchanged).
4. **The three Chanda & Miller discrepancies (dossier: unread, "do not assume these are Chanda & Miller's three").** NOW READ. They are: (1) net correct beliefs instead of proportion correct; (2) random assignment of +/-1 to zero beliefs of superior members when the code learns; (3) two-step updating (nonzero -> 0 -> other nonzero). The dossier's pitfalls 2 (gradual socialization), 3 (Python recreation: zeros become coin flips; signed score sum(action*reality)) and the "Christensen note" claims coincide with C&M's three: CONFIRMS those three as real features of March's program (and not merely of the recreation). CANNOT SETTLE the recreation's further claim that footnote 1 "is in fact incorrect": C&M list no discrepancy about footnote 1's (1-p2)^k formula or k (silence, not confirmation), so whether the program uses the footnote formula exactly is open. The dossier's statement that "the three candidate definitions (match count, signed score, action-based noisy score) give different superior groups" is CONFIRMED in substance: C&M's Figures 1-5 show each feature alone changes results.
5. **Figure 1 level "about 0.95".** CONFIRMS with detail: in March's Figure 1 the p1 = 0.1 values are about .977 (p2 = 0.9), .955 (p2 = 0.5) and .857 (p2 = 0.1); the highest value anywhere is about 0.98. So "0.95" is right for p2 = 0.5 at p1 = 0.1 and low by about 0.03 for p2 = 0.9. [image-checked] C&M's conceptual replication peaks at about 0.86 (their Fig. 1a), which is why a recreation following the text (the R recreation, per the dossier) does not reach 0.95; only their all-three-features model gives about 0.97/0.95/0.86. CONFIRMS the dossier's pitfall 9 in cause.
6. **Step order (dossier pitfall 4).** PARTLY SETTLED: C&M state March's program uses previous-period states for both updates (synchronous). The dossier's Python step order (turnover, turbulence, act, socialize, code learns with pre-socialization scores) is compatible with synchronous reads but C&M do not state where turnover and turbulence go. Jo's "order does not matter except for socialization and turnover" is not addressed in these papers.
7. **Zeros in vote / k (dossier pitfall 5).** CONFIRMS that the text is silent and that the program randomizes (C&M); CONTRADICTS the assumption that "zeros abstain" (R recreation; Rodan's formula) is March's program: that is the conceptual baseline, not the program.
8. **"80 iterations" may mean replications (review correction 5).** CONFIRMS: March: "the number of repeated simulations is 80"; C&M: "10,000 versus 80"; Rodan: "averaged over 80 runs". Not "80 periods".
9. **Termination (dossier pitfall 6; Workiewicz counterexample).** CANNOT SETTLE. March asserts equilibrium where all share beliefs and gives no stopping rule; C&M use fixed horizons 250/20/100; Rodan 200 periods. None of the papers addresses the stuck-but-disagreeing state.
10. **Rodan details in the dossier.** CONFIRMS: n = 50, 200 periods, 80 runs, signed knowledge, turbulence = reset to +/-1 with probability 0.5 (so flip probability turmoil/2), fractional turnover via extra Bernoulli, thanks to March for the code, base results replicated. CORRECTS/ADDS: "m = 30 or 50" appears in the text as "m = 50 and 30", with a footnote mentioning n and m both; the printed sum for k_j runs over all n; stringency uses unnormalised units (my inference); Rodan's k_j is the net margin among elite votes, not March's "differ minus do not differ" relative to the code. The dossier's Rodan "replicates March" claim is Rodan's statement (footnote 3); his Table 1 shows the learning-parameter coefficient has the wrong sign.
11. **Dossier Sec. 2: each of n individuals initialised "uniformly (1/3 each)".** CONFIRMS as reading of "equal probabilities"; neither March nor C&M writes 1/3.
12. **Dossier Sec. 2: "Workiewicz R says the paper's Figure 1 reaches 0.95".** CONFIRMS about 0.95-0.98 (image).
13. **Dossier: "Rodan 2005 working paper ... Vol 22"; review: Vol 21(4).** CONFIRMS Vol 21 from the published PDF header ("Scand. J. Mgmt. 21 (2005) 407-428"), which is the version I read.
14. **NEW for the dossier:** (a) March's text reports "declines to 0" for Fig. 5, which only the net measure gives; (b) Fig. 1's p2 = 0.1 curve is not monotone in p1, contrary to the text's general statement; (c) Fig. 4 p1 = 0.9 curve peaks about 0.85 at p3 = 0.2-0.4 and the p1 = 0.1 curve decreases from 0.76 at p3 = 0 to about 0.61 at p3 = 1; (d) C&M's numbers at 10,000 runs reproduce March's levels only with all three features; (e) the superior-group test is evaluated on a measure that is different in text and footnote.

---------------------------------------------------------------------
## 6. OCR / image disagreements found

- March, Figure 3 caption: JSTOR text "p1 = 0.1, 0-9"; the image shows 0.9. [image-checked]
- March, Figure 1 axis labels: JSTOR text ".8050" is the labels ".85" and ".80" merged; the image shows 1.00, .95, .90, .85, .80, .75, .70. [image-checked]
- March, Figure 2 axis: text garbles to "1.0o ... .95" etc.; image axis 0.70-1.00, x 0.2-0.8. [image-checked]
- March, Figure 4 caption: EBSCO text reads "p , = 0.5" for p2; image: p2 = 0.5. [image-checked]
- March, Figure 5: EBSCO text "M = 'Mi"; image M = 30. [image-checked]
- March, footnote 1: EBSCO text "(1 - P2)*" and "(k > Q)"; JSTOR image shows "(1 - p2)^k" with k > 0. [image-checked]
- Rodan: the extracted text renders "-1" as "1" in several equations ("1 and +1"); the page image shows "-1 and +1" and "e_j in {-1,+1}", "b_j^i in {-1,0,+1}". The printed variable names in the text are garbled ("¼", "n" for "*"); image confirms IndKnow, AvIndKnow, OrgKnow formulas and the code-update formula. [image-checked]
- Rodan: Table 1 is empty in the text layer (image only). I read it on the page image. [image-checked]
- C&M: no OCR disagreements found in the passages used; their Table 1 has a clean text layer.
