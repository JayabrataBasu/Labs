# Levinthal (1997) Figure 8: number of local peaks in NK landscapes, N = 10

Research question served: is the firm engine's landscape (`python/evolab/engines/firm/world.py`, integer contributions 0 to 2^16−1, fitness = their sum) the NK landscape Levinthal used, as far as its peak structure goes? Exploratory check, no inference; nothing in the engine was changed.

## Method
`scripts/levinthal_fig8.py` (stdlib only) builds `Landscape(10, K, "successive", seed)` for seeds 1 to 1000 (the seed keys the Philox streams; different K with the same seed share no draws because table sizes differ) and evaluates all 2^10 forms. A form is a peak if no one-attribute change has strictly higher fitness (the rule of `Engine.is_local_optimum`: ties count as peaks); the script also counts strict peaks. Levinthal: circular successive interaction, U(0,1) contributions, 100 landscapes per K.

```
python3 scripts/levinthal_fig8.py --landscapes 1000 --procs 2                        # K = 0..8, successive
python3 scripts/levinthal_fig8.py --landscapes 1000 --kmin 9 --kmax 9 --procs 1      # K = 9 = N-1 (not in the paper)
python3 scripts/levinthal_fig8.py --landscapes 1000 --neighbours random --procs 2    # labelled alternative
```

## Results (1000 landscapes, seeds 1 to 1000)
| K | mean peaks | SD | SE of mean | mean strict peaks | landscapes where weak ≠ strict |
|---|---|---|---|---|---|
| 0 | 1.00 | 0.00 | 0.00 | 1.00 | 0 |
| 1 | 3.67 | 2.30 | 0.07 | 3.67 | 0 |
| 2 | 8.82 | 3.59 | 0.11 | 8.81 | 3 |
| 3 | 15.90 | 4.05 | 0.13 | 15.90 | 2 |
| 4 | 25.00 | 4.27 | 0.14 | 25.00 | 2 |
| 5 | 35.09 | 4.55 | 0.14 | 35.09 | 0 |
| 6 | 46.87 | 4.75 | 0.15 | 46.86 | 4 |
| 7 | 60.15 | 4.79 | 0.15 | 60.15 | 0 |
| 8 | 75.98 | 5.52 | 0.17 | 75.98 | 4 |
| 9 (not in the paper) | 93.17 | 6.17 | 0.19 | 93.17 | 2 |

Labelled alternative, `random` interaction partners (Levinthal footnote 4 and Kauffman say similar behaviour), K = 0..8: 1.00, 3.41, 7.58, 13.70, 21.81, 31.91, 44.06, 58.46, 74.50 (SD 0.00, 2.12, 3.00, 3.55, 4.00, 4.37, 4.86, 4.95, 5.66).

## Comparison
- **Published reading** (`docs/dossiers/specs/levinthal-arend-group.md`, line 235, eyeball, approximate): about 1 peak at K = 0 and about 75 at K = 8; the ±1 SD band follows the mean tightly. Engine: 1.00 and 75.98 ±0.17. Agree within the reading error I can claim (the figure is not available to me numerically; the paper gives no intermediate values, so K = 1 to 7 are unchecked against the paper).
- **Exact answers.** K = 0: exactly one peak in every one of the 1000 landscapes (SD 0). K = N−1 = 9: expected peaks 2^N/(N+1) = 1024/11 = 93.09 for tie-free fitness (tested for N = 7 in `python/tests/test_firm_engine.py`, `test_expected_local_optima_for_a_fully_random_landscape_is_2_pow_n_over_n_plus_1`); engine 93.17 ±0.19 at N = 10. Ties (integer fitness) make 2 of 1000 K = 9 landscapes count differently under weak and strict; the weak count is biased slightly upward by ties, consistent with 93.17 > 93.09 but within 0.4 SE.
- Ties are negligible at all K: the weak and strict means differ by at most 0.01.
- The SD (5.5 at K = 8) is small relative to the mean, as Levinthal says of his band.

Not established: K = 1 to 7 against the paper (no published numbers, only the plotted curve); the shape of the paper's SD band beyond "follows the mean". Note: with K = 1 the mean 3.67 and SD 2.30 are a property of the successive interaction structure at N = 10 and are not exactly known from theory here.

## Regression test
`python/tests/test_levinthal_fig8.py` pins exact peak counts for seeds 1 to 5 at (N, K) = (8,0), (8,2), (8,4), (8,7), (10,3), (10,8); checks K = 0 has one peak for 29 seeds, agreement with an independent enumeration, strict ≤ weak, monotone growth of the mean with K over 6 landscapes, and a 65 to 85 band at K = 8. The pinned values are this implementation's outputs, not published numbers (a change in landscape generation changes them on purpose).
