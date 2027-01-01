# RQ2 report: bond mechanisms (DR-027, DR-029, DR-030)

Six registered designs, frozen before any run (commit 8137707, analysis code at 971f621), seeds 9001 and up, two-sided randomization tests, Holm adjustment within each spec, 95% bootstrap intervals. Run 2027-01-02, 04:30 to 05:28, from a frozen snapshot of the binary and analysis code. Data: `data/rq2*-summary.csv` and `data/rq2*-inference.json`. Specs: `experiments/rq2*.toml`.

Model discipline: every statement below is about what these rules and this stochastic process produced. "Supported" means a non-zero effect larger than the registered smallest effect; it has no direction, so the sign is given each time.

## Summary

- The bond mechanism matters when it is the only route for a resource (G1, by construction).
- In the worlds where other supply routes exist (leak, recycling), bonds and bond sharing had no effect on population size (A1, A2, B3, B4, C1, C2), and did not change the size of a shock or the recovery from it beyond a few ticks (D1, D3, D4).
- Evolved bonds are rare at the end of a run (about 1% of entities bonded in `bonds.toml`, 0.2% with joint division), so most arm contrasts compare near-identical populations. The rarity is the end of a decline: in the intact arm the bonded share falls from 54% at tick 500 to 18% at 2,000, 6.8% at 3,000 and 0.9% at 6,000 (mean of 30 seeds, read from the saved series, after the battery, not registered). This is consistent with selection or drift removing the founders' bind gene where bonds do not pay, but it has not been tested as selection.
- Forked bonded pairs did worse than the same pairs without the bond at 400 ticks (E2, -25 entities).
- No hypothesis in this round supports "bonds produce synergy or resilience" outside the positive control and rule-imposed matching.

## Results

| Spec | Hypothesis | Estimate [95% interval] | Adjusted p | Verdict |
|---|---|---|---|---|
| rq2g | G1 sharing, entities | +4,580 [4,550, 4,600] | 1e-05 | supported, **by construction** (without sharing: 0 entities) |
| rq2a | A1 sharing, entities | -1.5 [-15.5, 12.4] | 1 | smaller than 250 |
| rq2a | A2 bonds, entities | +1.4 [-10.2, 12.8] | 1 | smaller than 250 |
| rq2a | A3 reciprocal, intact vs random | -0.102 [-0.113, -0.091] | 5e-05 | supported, **negative** |
| rq2a | A4 build distance, intact vs random | -0.203 [-0.212, -0.194] | 5e-05 | supported, **negative** |
| rq2a | A5 boundary share vs 0 | +0.148 [0.140, 0.156] | 5e-05 | supported, by construction |
| rq2b | B1 reciprocal vs random | +0.336 [0.296, 0.377] | 4e-05 | supported, largely by the matching rule |
| rq2b | B2 build distance vs random | +0.281 [0.264, 0.297] | 4e-05 | supported, largely by the matching rule |
| rq2b | B3 bonds, entities | +15.6 [1.9, 29.5] | 0.066 | smaller than 250 |
| rq2b | B4 sharing, entities | -6.9 [-21.2, 7.8] | 0.37 | smaller than 250 |
| rq2c | C1 joint vs A only, entities | +2.6 [-9.2, 14.4] | 0.69 | smaller than 250 |
| rq2c | C2 joint vs no bonds, entities | +6.7 [-7.0, 20.1] | 0.69 | smaller than 250 |
| rq2c | C3 bonded fraction | -0.0066 [-0.0078, -0.0054] | 4e-05 | real but below 0.05 |
| rq2c | C4 reciprocal | -0.012 [-0.019, -0.006] | 8e-04 | real but below 0.05 |
| rq2e | E1 bond effect, 100 ticks | -4.5 [-5.7, -3.4] | 4e-05 | inconclusive (interval straddles -5) |
| rq2e | E2 bond effect, 400 ticks | -25.3 [-36.5, -14.8] | 2e-04 | supported, **negative** |
| rq2e | E3 synergy excess, 400 ticks | +42.4 [8.5, 81.7] | 0.061 | inconclusive |
| rq2e | E4 bond effect, intact vs no sharing | -4.5 [-20.9, 12.2] | 0.61 | inconclusive |
| rq2d | D1 drop after cull, vs no bonds | +0.0057 [0.0023, 0.0092] | 0.0054 | real but below 0.05 |
| rq2d | D2 recovered | 0 | 1 | not evaluable: all 120 runs recovered, so it does not vary |
| rq2d | D3 recovery ticks, bounded | +3.2 [1.9, 4.5] | 5e-05 | real but below 50 |
| rq2d | D4 drop, sharing | -0.0008 [-0.0044, 0.0028] | 1 | smaller than 0.05 |
| rq2d | D5 cull vs calm (manipulation check) | +0.280 [0.276, 0.282] | 5e-05 | supported, by construction |

Arm means (entities at the last tick, 30 seeds): `bonds.toml` intact 5,133, no sharing 5,134, no bonds 5,131, random bonding 5,501. Lock world: 5,147, 5,154, 5,132, 5,523. Joint division: joint 5,134, A only 5,131, no bonds 5,127.

## Reading the results

1. **Partner choice (A3, A4).** The negative sign means evolved partners are less reciprocal and less specialized than randomly assigned ones. But the arms differ in bond abundance: random bonding bonds 79% of entities, the intact arm under 1%. A per-bond fraction in a 0.8% population has few bonds to average over, and the random arm's bonds are mostly between unrelated entities that happen to share a site. The contrast is valid as registered, but it says bonds evolve toward similar tags, not that complementary bonds are penalized.
2. **Lock world (B1, B2).** Complement matching forces complementary tags, so this confirms the rule, not that evolution discovered complementarity. B3 is the closest to a population effect (+15.6, adjusted p 0.066) and is below the registered threshold.
3. **Joint division (C).** Bonded fraction under joint division is 0.2%, against 0.85% with Option A alone. Joint division is handicapped by design (two free places, waits for the slower partner), so the null on entities is not evidence about selection on pairs.
4. **Pair synergy (E).** Bonded pairs lose to the same pair with the bond removed. `bond_effect` is the cleaner contrast because control pairs run without bond rules and differ from bonded ones. A cost (upkeep, exclusion from division) is the likely mechanism, but **it was not tested here**.
5. **Resilience (D).** Correction of an earlier verbal summary: all 120 runs recovered to 90% of their pre-cull size, in 28 to 42 ticks. The world refills quickly, leaving no room for a difference between arms (ceiling). Bonds were 3 ticks slower than no bonds (34.4 against 31.2), real but far below the registered 50.
6. **Post hoc, not registered.** The random-bonding arm ends with about 370 more entities than intact (5,501 against 5,133 in `bonds.toml`; 5,523 against 5,147 in the lock world). It was not a hypothesis, the arm is not matched on bond abundance or on mutation of tags, and the effect may simply come from frequent sharing. It would need its own registration before any reading.

## What this round cannot establish

- Whether bonds matter under other parameters (upkeep, break rate, leak share). One parameter set per world was registered.
- The cause of the negative E2 effect.
- Anything about real organizations. The result is that these rules, in these worlds, did not reward bonding.

## Open

- Selection on bonding itself: compare births per entity-tick of bonded and unbonded entities in the same window (a selection differential), and whether bonded share falls in the no-sharing and no-bonds-gene arms at the same rate. Needs a measure (not yet built) and a registration.
- A follow-up registration on bond abundance: compare intact with random bonding thinned to matching bonded fraction, and vary upkeep. Requires a new design and owner approval.
- Literature check for prior art on the management constructs (Thompson's interdependence types, near-decomposability) before any novelty claim (CLAUDE.md rule 9).
- The Windows and macOS pins for the new worlds depend on CI for the newest commits.
