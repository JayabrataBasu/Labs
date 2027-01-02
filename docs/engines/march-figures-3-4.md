# March (1991) Figures 3 and 4: replication check of the march engine

Research question served: does the existing march engine (`docs/engines/march.md`, declared choices unchanged) reproduce the period-20 results of March's Figures 3 (heterogeneous socialization) and 4 (turnover)? Exploratory (not registered, no inference); it checks the implementation, not any claim about organizations.

## Protocol
- Engine commit 88a1f40 (no production code edited). Config `configs/march-replication.toml`: net knowledge, random zero votes, two-step updating, m = 30, n = 50, p2 = 0.5, p4 = 0, closed except Figure 4. **`zero_score` swept over both declared values** (`randomized` is the shipped choice, selected earlier by matching March's Figure 1; `stored` is the other). Period 20 = tick 20 (`--ticks 20`, record at tick 20).
- Figure 3: slow p1 = 0.1, fast p1 = 0.9, `world.fast_count` 0, 5, ..., 50 of n = 50 (fractions 0, 0.1, ..., 1.0; no rounding needed). Figure 4: `world.p1_slow_ppm` = 900000 or 100000 with `fast_count` = 0, `world.p3_ppm` 0 to 1000000 in steps of 100000.
- **200 runs per cell, seeds 1 to 200** (the same seeds in every cell, so cells share initial reality and beliefs: common random numbers, which correlates the cells' errors). March used 80 runs.
- Measures (analysis floats only): code = `code_net/30`; fast/slow individuals = `fast_net/(fast_count*30)`, `slow_net/(slow_count*30)`; average individual = `members_net/1500`. "Net" is the measure the all-features program uses; the labelled alternative rows further down use the text model with proportion correct.
- Paper values are eyeball readings from the page images (`docs/dossiers/specs/march-group.md`, Fig. 3 line 209 and Fig. 4 line 222, reading error about 0.01 to 0.02). Only the plotted points listed there exist; Figure 3 has readings at 7 of 11 fractions. Engine values are mean ±standard error over 200 runs. **Verdict rule (fixed before looking):** `ok` if |engine − paper| ≤ 0.02 + 2·SE, else `DIFF`. The 0.02 is a generous allowance for reading error plus March's own 80-run noise (standard error about 0.01, inferred from our own SE scaled to 80 runs).

Commands (results were written under a scratch directory, outside the repository; the tables are reproduced below):
```
PYTHONPATH=python python3 -m evolab run experiments/march-fig3-explore.toml --out <dir> --jobs 4 --exploratory
PYTHONPATH=python python3 -m evolab run experiments/march-fig4-p1-09-explore.toml --out <dir> --jobs 4 --exploratory
PYTHONPATH=python python3 -m evolab run experiments/march-fig4-p1-01-explore.toml --out <dir> --jobs 4 --exploratory
python3 scripts/march_fig34_tables.py fig3 <dir>/march-fig3-explore/summary.csv
python3 scripts/march_fig34_tables.py fig4 <dir>/march-fig4-p1-09-explore/summary.csv 0.9      # and ...-01-... 0.1
```
Labelled alternative (text model, `configs/march-text.toml`: proportion correct, abstaining zeros, one-step): `experiments/march-fig3-text-explore.toml`, `march-fig4-p1-09-text-explore.toml`, `march-fig4-p1-01-text-explore.toml`, tables with the extra last argument `correct`. Runs: 4400 (Fig. 3), 4400 + 4400 (Fig. 4 per p1, both `zero_score`) and 2200 each for the text model.

## Result in one paragraph
With the shipped choice (`zero_score = randomized`) the engine reproduces the shape and level of March's Figure 3 code and fast-learner curves (all 13 readings ok), of Figure 4 for p1 = 0.1 (11 of 11 ok), and Figure 4 for p1 = 0.9 in 8 of 11 cells. It does not reproduce Figure 3's slow-learner and average-individual curves at low p1 exposure (5 of 13 readings DIFF, engine higher by 0.03 to 0.04), and Figure 4 p1 = 0.9 at p3 = 0.6, 0.7, 0.8 (engine higher by 0.033 to 0.038, borderline). With `zero_score = stored` every Figure 3 and 4 cell is far off (by 0.06 to 0.13, engine lower), so the Figure 1 selection carries over: `randomized` is the only declared choice of the two that is compatible with these figures. That is agreement of a choice that was itself fitted to Figure 1; Figures 3 and 4 are therefore a partly out-of-sample check, not fully independent evidence about March's program.

## Figure 3 (p2 = 0.5, slow p1 = 0.1, fast p1 = 0.9, period 20)

#### zero_score = randomized

| fraction fast | runs | code (engine ±SE) | paper | verdict | fast indiv. | paper | verdict | slow indiv. | paper | verdict | avg indiv. | paper | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 200 | 0.787 ±0.006 | 0.768 | ok | n/a |  |  | 0.515 ±0.004 | 0.478 | DIFF | 0.515 ±0.004 | 0.478 | DIFF |
| 0.1 | 200 | 0.792 ±0.006 | 0.769 | ok | 0.775 ±0.006 | 0.754 | ok | 0.536 ±0.005 | 0.511 | ok | 0.559 ±0.005 | 0.538 | ok |
| 0.2 | 200 | 0.785 ±0.006 | 0.781 | ok | 0.772 ±0.006 | 0.758 | ok | 0.542 ±0.005 | 0.510 | DIFF | 0.588 ±0.005 | 0.560 | ok |
| 0.3 | 200 | 0.789 ±0.006 |  |  | 0.775 ±0.006 |  |  | 0.548 ±0.005 |  |  | 0.616 ±0.005 |  |  |
| 0.4 | 200 | 0.787 ±0.006 |  |  | 0.775 ±0.006 |  |  | 0.551 ±0.005 |  |  | 0.641 ±0.005 |  |  |
| 0.5 | 200 | 0.785 ±0.006 | 0.780 | ok | 0.774 ±0.006 | 0.770 | ok | 0.555 ±0.005 | 0.532 | ok | 0.664 ±0.005 | 0.652 | ok |
| 0.6 | 200 | 0.780 ±0.006 | 0.749 | ok | 0.772 ±0.006 | 0.741 | ok | 0.556 ±0.005 | 0.517 | DIFF | 0.686 ±0.006 | 0.652 | DIFF |
| 0.7 | 200 | 0.771 ±0.006 |  |  | 0.763 ±0.006 |  |  | 0.554 ±0.005 |  |  | 0.700 ±0.006 |  |  |
| 0.8 | 200 | 0.762 ±0.007 |  |  | 0.757 ±0.007 |  |  | 0.556 ±0.006 |  |  | 0.717 ±0.006 |  |  |
| 0.9 | 200 | 0.750 ±0.007 | 0.743 | ok | 0.748 ±0.007 | 0.727 | ok | 0.547 ±0.007 | 0.525 | ok | 0.728 ±0.007 | 0.703 | ok |
| 1.0 | 200 | 0.735 ±0.007 | 0.729 | ok | 0.735 ±0.007 | 0.729 | ok | n/a |  |  | 0.735 ±0.007 | 0.729 | ok |

#### zero_score = stored

| fraction fast | runs | code (engine ±SE) | paper | verdict | fast indiv. | paper | verdict | slow indiv. | paper | verdict | avg indiv. | paper | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 200 | 0.633 ±0.006 | 0.768 | DIFF | n/a |  |  | 0.416 ±0.005 | 0.478 | DIFF | 0.416 ±0.005 | 0.478 | DIFF |
| 0.1 | 200 | 0.648 ±0.007 | 0.769 | DIFF | 0.642 ±0.007 | 0.754 | DIFF | 0.445 ±0.006 | 0.511 | DIFF | 0.465 ±0.006 | 0.538 | DIFF |
| 0.2 | 200 | 0.655 ±0.007 | 0.781 | DIFF | 0.645 ±0.007 | 0.758 | DIFF | 0.456 ±0.006 | 0.510 | DIFF | 0.494 ±0.006 | 0.560 | DIFF |
| 0.3 | 200 | 0.661 ±0.007 |  |  | 0.653 ±0.007 |  |  | 0.466 ±0.006 |  |  | 0.522 ±0.006 |  |  |
| 0.4 | 200 | 0.663 ±0.007 |  |  | 0.656 ±0.007 |  |  | 0.470 ±0.006 |  |  | 0.545 ±0.007 |  |  |
| 0.5 | 200 | 0.660 ±0.007 | 0.780 | DIFF | 0.655 ±0.007 | 0.770 | DIFF | 0.472 ±0.006 | 0.532 | DIFF | 0.564 ±0.007 | 0.652 | DIFF |
| 0.6 | 200 | 0.658 ±0.008 | 0.749 | DIFF | 0.653 ±0.008 | 0.741 | DIFF | 0.474 ±0.006 | 0.517 | DIFF | 0.581 ±0.007 | 0.652 | DIFF |
| 0.7 | 200 | 0.653 ±0.008 |  |  | 0.649 ±0.008 |  |  | 0.476 ±0.006 |  |  | 0.597 ±0.007 |  |  |
| 0.8 | 200 | 0.653 ±0.008 |  |  | 0.648 ±0.008 |  |  | 0.478 ±0.007 |  |  | 0.614 ±0.008 |  |  |
| 0.9 | 200 | 0.646 ±0.008 | 0.743 | DIFF | 0.644 ±0.008 | 0.727 | DIFF | 0.473 ±0.007 | 0.525 | DIFF | 0.627 ±0.008 | 0.703 | DIFF |
| 1.0 | 200 | 0.636 ±0.009 | 0.729 | DIFF | 0.636 ±0.009 | 0.729 | DIFF | n/a |  |  | 0.636 ±0.009 | 0.729 | DIFF |

Reading: the engine's code curve is flat near 0.78 to 0.79 up to fraction 0.6 and then falls to 0.735 at fraction 1.0, as March's does (0.78 → 0.73). March's fast-learner curve also matches within the tolerance everywhere. The disagreements are in the slow learners (engine 0.515 to 0.556 vs March 0.478 to 0.532; engine higher at all six readings, DIFF at fractions 0, 0.2 and 0.6) and in the average individual at fractions 0 and 0.6 (engine 0.515 and 0.686 vs 0.478 and 0.652). At fraction 0 the all-slow population is 0.037 above March's slow/average reading (0.515 vs 0.478, 9 SE), a real difference beyond reading error of about 0.01 to 0.02. At fraction 0.6 March's plotted average individual equals its 0.5 value (0.652, 0.652), which is not monotone with its neighbours (0.532 to 0.703 elsewhere); the engine's curve is monotone (0.664 → 0.686 → 0.728), so that reading may be a reading or plotting artefact, but I cannot check the original figure from here.

## Figure 4 (p2 = 0.5, period-20 code knowledge against turnover p3)

p1 = 0.9:

#### zero_score = randomized

| p3 | runs | code (engine ±SE) | paper | diff | verdict |
|---|---|---|---|---|---|
| 0.0 | 200 | 0.735 ±0.007 | 0.715 | +0.020 | ok |
| 0.1 | 200 | 0.827 ±0.006 | 0.813 | +0.014 | ok |
| 0.2 | 200 | 0.849 ±0.006 | 0.851 | -0.002 | ok |
| 0.3 | 200 | 0.860 ±0.006 | 0.851 | +0.009 | ok |
| 0.4 | 200 | 0.864 ±0.006 | 0.853 | +0.011 | ok |
| 0.5 | 200 | 0.850 ±0.006 | 0.840 | +0.010 | ok |
| 0.6 | 200 | 0.842 ±0.006 | 0.809 | +0.033 | DIFF |
| 0.7 | 200 | 0.805 ±0.006 | 0.767 | +0.038 | DIFF |
| 0.8 | 200 | 0.777 ±0.006 | 0.744 | +0.033 | DIFF |
| 0.9 | 200 | 0.705 ±0.006 | 0.678 | +0.027 | ok |
| 1.0 | 200 | 0.609 ±0.006 | 0.594 | +0.015 | ok |

#### zero_score = stored

| p3 | runs | code (engine ±SE) | paper | diff | verdict |
|---|---|---|---|---|---|
| 0.0 | 200 | 0.636 ±0.009 | 0.715 | -0.079 | DIFF |
| 0.1 | 200 | 0.712 ±0.008 | 0.813 | -0.101 | DIFF |
| 0.2 | 200 | 0.722 ±0.008 | 0.851 | -0.129 | DIFF |
| 0.3 | 200 | 0.725 ±0.008 | 0.851 | -0.126 | DIFF |
| 0.4 | 200 | 0.726 ±0.008 | 0.853 | -0.127 | DIFF |
| 0.5 | 200 | 0.707 ±0.008 | 0.840 | -0.133 | DIFF |
| 0.6 | 200 | 0.704 ±0.007 | 0.809 | -0.105 | DIFF |
| 0.7 | 200 | 0.680 ±0.007 | 0.767 | -0.087 | DIFF |
| 0.8 | 200 | 0.646 ±0.007 | 0.744 | -0.098 | DIFF |
| 0.9 | 200 | 0.599 ±0.007 | 0.678 | -0.079 | DIFF |
| 1.0 | 200 | 0.534 ±0.006 | 0.594 | -0.060 | DIFF |

p1 = 0.1:

#### zero_score = randomized

| p3 | runs | code (engine ±SE) | paper | diff | verdict |
|---|---|---|---|---|---|
| 0.0 | 200 | 0.787 ±0.006 | 0.763 | +0.024 | ok |
| 0.1 | 200 | 0.739 ±0.006 | 0.733 | +0.006 | ok |
| 0.2 | 200 | 0.701 ±0.006 | 0.675 | +0.026 | ok |
| 0.3 | 200 | 0.668 ±0.006 | 0.645 | +0.023 | ok |
| 0.4 | 200 | 0.647 ±0.005 | 0.642 | +0.005 | ok |
| 0.5 | 200 | 0.638 ±0.006 | 0.615 | +0.023 | ok |
| 0.6 | 200 | 0.635 ±0.006 | 0.610 | +0.025 | ok |
| 0.7 | 200 | 0.622 ±0.006 | 0.616 | +0.006 | ok |
| 0.8 | 200 | 0.619 ±0.006 | 0.619 | -0.000 | ok |
| 0.9 | 200 | 0.612 ±0.006 | 0.613 | -0.001 | ok |
| 1.0 | 200 | 0.609 ±0.006 | 0.609 | -0.000 | ok |

#### zero_score = stored

| p3 | runs | code (engine ±SE) | paper | diff | verdict |
|---|---|---|---|---|---|
| 0.0 | 200 | 0.633 ±0.006 | 0.763 | -0.130 | DIFF |
| 0.1 | 200 | 0.603 ±0.007 | 0.733 | -0.130 | DIFF |
| 0.2 | 200 | 0.577 ±0.006 | 0.675 | -0.098 | DIFF |
| 0.3 | 200 | 0.546 ±0.006 | 0.645 | -0.099 | DIFF |
| 0.4 | 200 | 0.545 ±0.006 | 0.642 | -0.097 | DIFF |
| 0.5 | 200 | 0.536 ±0.006 | 0.615 | -0.079 | DIFF |
| 0.6 | 200 | 0.533 ±0.006 | 0.610 | -0.077 | DIFF |
| 0.7 | 200 | 0.538 ±0.006 | 0.616 | -0.078 | DIFF |
| 0.8 | 200 | 0.539 ±0.006 | 0.619 | -0.080 | DIFF |
| 0.9 | 200 | 0.535 ±0.006 | 0.613 | -0.078 | DIFF |
| 1.0 | 200 | 0.534 ±0.006 | 0.609 | -0.075 | DIFF |

Reading: both qualitative results of Figure 4 appear: with p1 = 0.9 knowledge rises with moderate turnover from 0.735 (p3 = 0) to a maximum 0.864 at p3 = 0.4 (March: 0.715 to 0.853 at 0.4) and then falls; with p1 = 0.1 turnover only hurts, 0.787 down to 0.609. In 18 of 22 randomized cells the engine is above March's reading (mean difference +0.015); the three p1 = 0.9 DIFF cells (p3 = 0.6 to 0.8) lie on the descending branch where March's curve falls faster than the engine's (+0.033, +0.038, +0.033; only 0.001 to 0.006 past the tolerance). A consistency check that needs no reading: at p3 = 1 every member is replaced each period and the code can only learn from fresh random beliefs, so the result cannot depend on p1. The engine gives 0.609 for both p1 (as required); March's plotted values are 0.594 and 0.609, i.e. they differ by 0.015, which gives an empirical sense of the noise in the 80-run figure (or a reading error) of that size.

## Labelled alternative: the text model (no program features; `march-*-text-explore.toml`, `code_correct/30`, 200 runs)

Not a tuned choice: the declared "none" configuration of `docs/engines/march.md`, run for comparison. It is the model of March's text as C&M reimplemented it.

Figure 3:

#### zero_score = stored

| fraction fast | runs | code (engine ±SE) | paper | verdict | fast indiv. | paper | verdict | slow indiv. | paper | verdict | avg indiv. | paper | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 200 | 0.761 ±0.005 | 0.768 | ok | n/a |  |  | 0.664 ±0.004 | 0.478 | DIFF | 0.664 ±0.004 | 0.478 | DIFF |
| 0.1 | 200 | 0.750 ±0.005 | 0.769 | ok | 0.746 ±0.005 | 0.754 | ok | 0.659 ±0.004 | 0.511 | DIFF | 0.667 ±0.004 | 0.538 | DIFF |
| 0.2 | 200 | 0.750 ±0.005 | 0.781 | DIFF | 0.746 ±0.005 | 0.758 | ok | 0.660 ±0.004 | 0.510 | DIFF | 0.677 ±0.004 | 0.560 | DIFF |
| 0.3 | 200 | 0.747 ±0.005 |  |  | 0.743 ±0.005 |  |  | 0.658 ±0.004 |  |  | 0.684 ±0.005 |  |  |
| 0.4 | 200 | 0.745 ±0.005 |  |  | 0.742 ±0.005 |  |  | 0.659 ±0.005 |  |  | 0.693 ±0.005 |  |  |
| 0.5 | 200 | 0.743 ±0.005 | 0.780 | DIFF | 0.740 ±0.005 | 0.770 | ok | 0.658 ±0.005 | 0.532 | DIFF | 0.699 ±0.005 | 0.652 | DIFF |
| 0.6 | 200 | 0.739 ±0.005 | 0.749 | ok | 0.735 ±0.005 | 0.741 | ok | 0.655 ±0.005 | 0.517 | DIFF | 0.703 ±0.005 | 0.652 | DIFF |
| 0.7 | 200 | 0.725 ±0.005 |  |  | 0.722 ±0.005 |  |  | 0.650 ±0.005 |  |  | 0.700 ±0.005 |  |  |
| 0.8 | 200 | 0.718 ±0.006 |  |  | 0.716 ±0.006 |  |  | 0.647 ±0.005 |  |  | 0.702 ±0.005 |  |  |
| 0.9 | 200 | 0.704 ±0.006 | 0.743 | DIFF | 0.703 ±0.006 | 0.727 | ok | 0.639 ±0.006 | 0.525 | DIFF | 0.697 ±0.006 | 0.703 | ok |
| 1.0 | 200 | 0.683 ±0.007 | 0.729 | DIFF | 0.683 ±0.007 | 0.729 | DIFF | n/a |  |  | 0.683 ±0.007 | 0.729 | DIFF |

Figure 4, p1 = 0.9:

#### zero_score = stored

| p3 | runs | code (engine ±SE) | paper | diff | verdict |
|---|---|---|---|---|---|
| 0.0 | 200 | 0.683 ±0.007 | 0.715 | -0.032 | ok |
| 0.1 | 200 | 0.762 ±0.005 | 0.813 | -0.051 | DIFF |
| 0.2 | 200 | 0.790 ±0.005 | 0.851 | -0.061 | DIFF |
| 0.3 | 200 | 0.805 ±0.005 | 0.851 | -0.045 | DIFF |
| 0.4 | 200 | 0.805 ±0.005 | 0.853 | -0.048 | DIFF |
| 0.5 | 200 | 0.811 ±0.005 | 0.840 | -0.029 | ok |
| 0.6 | 200 | 0.807 ±0.005 | 0.809 | -0.002 | ok |
| 0.7 | 200 | 0.803 ±0.005 | 0.767 | +0.036 | DIFF |
| 0.8 | 200 | 0.791 ±0.005 | 0.744 | +0.047 | DIFF |
| 0.9 | 200 | 0.769 ±0.005 | 0.678 | +0.091 | DIFF |
| 1.0 | 200 | 0.690 ±0.004 | 0.594 | +0.096 | DIFF |

Figure 4, p1 = 0.1:

#### zero_score = stored

| p3 | runs | code (engine ±SE) | paper | diff | verdict |
|---|---|---|---|---|---|
| 0.0 | 200 | 0.761 ±0.005 | 0.763 | -0.002 | ok |
| 0.1 | 200 | 0.748 ±0.004 | 0.733 | +0.015 | ok |
| 0.2 | 200 | 0.733 ±0.004 | 0.675 | +0.058 | DIFF |
| 0.3 | 200 | 0.721 ±0.004 | 0.645 | +0.076 | DIFF |
| 0.4 | 200 | 0.702 ±0.004 | 0.642 | +0.060 | DIFF |
| 0.5 | 200 | 0.695 ±0.004 | 0.615 | +0.080 | DIFF |
| 0.6 | 200 | 0.691 ±0.004 | 0.610 | +0.081 | DIFF |
| 0.7 | 200 | 0.689 ±0.004 | 0.616 | +0.073 | DIFF |
| 0.8 | 200 | 0.689 ±0.004 | 0.619 | +0.070 | DIFF |
| 0.9 | 200 | 0.685 ±0.004 | 0.613 | +0.072 | DIFF |
| 1.0 | 200 | 0.690 ±0.004 | 0.609 | +0.081 | DIFF |

The text model is not better than the all-features model on any curve except one cell (Figure 3 code at fraction 0: 0.761 vs 0.768) and is DIFF at 4 of 7 Figure 3 code readings (fractions 0.2, 0.5, 0.9, 1.0; engine lower by 0.03 to 0.05): the slow-learner and average-individual curves are 0.07 to 0.19 above March's (0.66 vs 0.48 at fraction 0), Figure 4 p1 = 0.9 is too flat and too low at p3 ≈ 0.1 to 0.4 (0.76 to 0.81 vs 0.81 to 0.85) and too high at p3 = 0.9 and 1.0 (0.77, 0.69 vs 0.68, 0.59), and Figure 4 p1 = 0.1 is 0.06 to 0.08 too high for p3 ≥ 0.2. Note that the p3 = 1 value is different from the net-measure engine (0.69 vs 0.61) because the two measures are different quantities; March's 0.594 to 0.609 agrees with the net measure.

## Which cells agree and which do not (randomized, shipped choice)
- Agree: Figure 3 code curve (7/7 readings, though fraction 0.6 is within 0.001 of the tolerance: 0.780 vs 0.749), fast learners (6/6), Figure 3 slow learners 3/6, average individual 5/7; Figure 4 p1 = 0.1 (11/11), p1 = 0.9 (8/11).
- Do not agree (DIFF): Figure 3 slow learners at fractions 0, 0.2, 0.6; average individual at fractions 0 and 0.6; Figure 4 p1 = 0.9 at p3 = 0.6, 0.7, 0.8.
- `zero_score = stored`: all 22 compared Figure 4 cells and every compared Figure 3 point DIFF, engine lower by 0.06 to 0.13.
- Not established: that the three engine-higher-than-March regions are caused by a specific implementation difference (candidates: the 80-run noise of the original, whether March averages over slow learners exactly as here, the two-step tie handling, the `randomized` choice itself). I did not test any of these; nothing was tuned.
