"""March (1991) mutual-learning engine (DR-031): an organizational code and n members learn from each other about m dimensions of reality.

Everything in state is an integer. Rules the paper leaves open are DECLARED CHOICES; the full list, each with its alternative, is in
`docs/engines/march.md`. In short (engine_version 1):

 1. Synchronous update: code and members both learn from the state at the START of the period (previous-period images), as Chanda & Miller
    (2019) report March's program does. Turnover and turbulence run after learning (`env_timing = "end"`) or before it (`"start"`).
 2. Knowledge score of a belief vector: `net` = matches minus mismatches among nonzero beliefs (what March's program computed, per Chanda &
    Miller), or `count` = matches only (what March's text says). The same score is used to choose the superior group and is reported.
 3. Superior group = members whose score is STRICTLY greater than the code's score (the code is never randomized). `zero_score = "stored"`:
    the score of a member's stored beliefs. `"randomized"`: the score of the same randomized vector that casts its votes (the random +-1
    that replace its zeros enter the score). Chanda & Miller do not say which March's program does; only "randomized" reproduces March's
    Figure 1 level (docs/engines/march.md). "randomized" needs `zero_votes = "random"`.
 4. Vote: per dimension, the superior members' votes are summed. `zero_votes = "abstain"`: a zero belief does not vote. `"random"`: a zero
    belief votes +1 or -1 by a fresh fair draw each period and dimension (temporary, stored beliefs unchanged). The majority is the sign of the
    sum (plurality among nonzero votes). A tied sum, or an empty group, leaves the code unchanged. If the code already equals the majority it
    is unchanged.
 5. k of footnote 1 = (votes for the majority) - (votes against it) = |sum| when the code is nonzero (identical to "differ from the code
    minus do not differ"). When the code is zero on that dimension, `k_when_code_zero = "margin"` keeps |sum|; `"voters"` takes the literal
    reading "differ from the code" = every nonzero vote, k = number of votes. The code moves to the majority with probability 1 - (1 - p2)^k,
    evaluated exactly (big-integer comparison against a 32-bit uniform word).
 6. Members: for each dimension with nonzero code, with probability p1 of that member: `one_step` sets the belief to the code's; `two_step`
    (Chanda & Miller discrepancy 3) moves 0 -> code, opposed -> 0, equal -> unchanged; each step has probability p1.
 7. Turnover: each member leaves with probability p3 and is replaced by one with iid uniform beliefs on {-1, 0, 1}; the slot keeps its p1.
    Turbulence: each reality dimension flips sign with probability p4. Reality and initial beliefs are redrawn for each seed (run).
 8. No stopping rule: a run lasts exactly `--ticks` periods; "equilibrium" is the state at the last tick (C&M use 250). The series records
    the state AFTER each tick; tick 0 is the initial state (code all zero) and corresponds to March's "period 1" in Figure 5.
 9. Heterogeneous socialization: `fast_count` members (the first ones) have `p1_fast_ppm`, the rest `p1_slow_ppm`; the user chooses the count.

RNG key layout (Philox4x32-10, `evolab.engines.philox.draw(seed, stream, tick, subject, index)`); a dimension j uses word `j & 3` of
the draw with index `j >> 2`:
    stream 0, tick 0: subject 0 = reality (word parity: high bit set -> +1); subject 1 + i = initial beliefs of member i (below(word, 3) - 1)
    stream 1: socialization, tick t, subject i (member), dim j        stream 2: code learning, tick t, subject 0, dim j
    stream 3: random zero vote, tick t, subject i, dim j               stream 4: leaves?, tick t, subject i, dim 0 (word 0)
    stream 5: replacement beliefs, tick t, subject i, dim j            stream 6: turbulence, tick t, subject 0, dim j
A probability in parts per million q is applied as `word * 1_000_000 < q << 32`.
"""
ENGINE_ID = "march"
ENGINE_VERSION = 1
