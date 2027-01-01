# Review: learning-registers.md

Reviewer: independent agent, 2027-01-01. Structure matches TEMPLATE.md (all 9 sections, plus a "Tag note" that defines [derived]). Legend: confirmed / not found / contradicted / could not access (CNA).

## Citations
| Citation | Dossier tag | Finding |
|---|---|---|
| Hinton & Nowlan 1987, Complex Systems 1:495-502 | verified | confirmed. The PDF header reads "Originally published in 1987 in Complex Systems, 1, 495-502", in the course copy at pages.ucsd.edu. |
| Denrell, Fang & Levinthal 2004, Mgmt Sci 50(10):1366-1378, doi 10.1287/mnsc.1040.0271 | verified | confirmed (PDF header). The first name is Christina Fang. |
| Rescorla & Wagner 1972, in Black & Prokasy, Classical Conditioning II, pp. 64-99 | verified (Wikipedia) | could not confirm. A search returned "64-69" for one listing and nothing for 64-99. The chapter-level citation is right, but the page range needs a catalogue check. |
| Robbins & Monro 1951, Ann. Math. Statist. 22(3):400 | not read | confirmed: 22(3), 400-407 |
| arXiv 1702.08411 (Fontanari & Santos, "The revival of the Baldwin effect") | verified as existing | confirmed |
| arXiv 2409.15609 (Houghton commentary) | verified as existing | confirmed |
| Sutton & Barto 1998 | cited in DFL | confirmed: DFL says "drawn directly from Sutton and Barto (1998)" |
| Holland 1975, Maynard Smith 1987 Nature | cited second-hand | Holland is confirmed in the HN text. Maynard Smith was not checked; the dossier says "unverified". |

## Literature claims
| Claim | Dossier tag | Finding |
|---|---|---|
| HN: learning tries a random switch combination each trial and freezes on success | verified | confirmed (hn text lines 66 ff.) |
| HN: GA "a version of ... Holland (1975)" | verified | confirmed |
| HN: body omits population, trials, fitness formula | verified | confirmed. None of these appear in the text I extracted. |
| HN: expected good descendants below 1 without learning, above 1 with | verified | partly confirmed. The "below one" half is quoted; the "above one with learning" half was not read. |
| HN: "never solved ... without learning"; "only effective in spaces hard to search"; single spike "clearly an extreme case" | verified | confirmed (the quotes sit at lines 82-83, 146-148) |
| HN: Lamarckian argument | verified | confirmed (lines 23, 123) |
| HN: no learning-rate equation | verified | confirmed |
| HN parameters N=1000, 1000 trials, start freq 0.5 "?" / 0.25 / 0.25 | unverified | supported by 1702.08411 ("N = 1000, L = 20, G = 1000", "p1 = p0 = 0.25, p? = 0.5") |
| Fitness F = 1 + 19(1000-i)/1000 | unverified | consistent with 1702.08411's cost of learning γ_g = g(L-1)/G, with L-1 = 19. The exact printed formula was not found. Tag stays unverified. |
| Fixation probability about 1e-7 at G=1, 0.167 at G=1000 | unverified | confirmed in 1702.08411 ("P1 ≈ 10^-7", "P1 = 0.167") |
| Mean fitness about 11.6 after 50 generations | unverified | not found in either arXiv text or the HN text |
| 1702.08411: learning is easily selected; Baldwin effect proper needs the plastic allele eliminated; HN omitted mutation; a run aborted at generation 91 with a plastic allele fixed | unverified | confirmed in the paper text |
| 1702.08411: optimal G scales about 2^(0.4 L) | unverified | confirmed ("Gopt ≈ 2^0.4L") |
| 2409.15609: no real learning strategy; 0 allele gone by about generation 20; ? vs 1 about 0.45:0.55 | unverified | confirmed verbatim |
| DFL Eq. (1) Q ← (1-α)Q + α[R + γ Q(s',a')], from Sutton & Barto | verified (symbols reconstructed) | confirmed. The max operator is implicit in "best state-action pair". The dossier already flags this as partly reconstructed. |
| DFL: greedy choice, Q start 0, α = 0.2, 1,000 histories, 100 episodes | verified | confirmed |
| DFL footnote 4 | verified | confirmed. Footnote 4 says "The magnitude of either α or γ does not affect the results as long as positive" and that any positive update makes the action chosen again. The dossier's "first positive-reward action forever" is a fair gloss. |
| DFL: gamma=0 gives positive Q only at Hamming distance 1; gamma>0 builds a staircase | verified | confirmed (Fig. 1 discussion) |
| DFL abstract: turnover harms interdependent knowledge more | verified | confirmed |
| DFL: gamma = 0 "reduces to a standard model of RL, updating on immediate feedback" | verified | confirmed in substance |
| Stochastic approximation: sum a_n = ∞, sum a_n² < ∞ | verified (Wikipedia) | standard and correct. The dossier marks it secondary. |
| R-W: ΔV = α β (λ - V_tot) | verified (Wikipedia) | standard and correct |

## Formulas and derived tests (re-derived)
| Item | Tag | Finding |
|---|---|---|
| E[Q_t] = E[R] + (1-α)^t (Q0 - E[R]) | derived | confirmed (elementary) |
| alpha = 1 gives Q = r in one update | derived | confirmed |
| alpha=0 run is bit-identical to no-learning | derived | logically sound. It depends on the "registers section omitted when none" codec rule (see below). |
| 0.2 ≈ 13107/65536 at T=16, "error 1e-6 relative" | derived | **contradicted.** 0.2·65536 = 13107.2, so 13107/65536 = 0.19999695. The relative error is 1.5e-5, about 15 times the stated size. |
| Right shift on a negative i64 floors toward -inf, so the update is biased downward | derived | confirmed. `(-5*13107)>>16 = -1`. |
| Dead zone: if \|R-Q\|·a_num < 2^T the update is 0 | derived | **incomplete.** It holds only for R > Q. For R < Q, floor of a small negative number is -1, so Q keeps moving until it reaches R. Checked: upd(0,5)=0, upd(5,0)=4. The dead zone is one-sided, so Q stalls below the target and never above it. This interacts with the floor bias and should be stated. |
| Overflow bound \|R-Q\|·a_num < 2^(63-bits(a_num)) | derived | correct |

## Kernel statements (crates/lab-core/src)
| Statement | Finding |
|---|---|
| `State` has `genomes`, `ent_stock` aligned with `entities`; `validate()` checks lengths | confirmed (state.rs 98-100, 190-201) |
| `retain_entities` filters three parallel vectors by hand | confirmed: entities, genomes, ent_stock (state.rs 252-266). It also fixes up bonds and `parent`, which the dossier doesn't mention. |
| apply.rs removal pass retains genomes and ent_stock; `give_birth` pushes genome and stock | confirmed (apply.rs 500-535) |
| Delta variants: Transfer, Convert, Move, Relocate, Remove, Spawn, SpawnPair, Attach, Detach, Bond, Unbond | confirmed, all 11 |
| "Delta has no variant that writes non-resource entity data" | **overstated.** Spawn/SpawnPair carry genomes, and Attach/Detach/Bond/Unbond write containment and bond data. What is true is that no delta writes a per-entity scalar that persists. The conclusion (a new delta kind is needed) stands. |
| `touches_entity` is discussed under delta.rs | **misplaced.** The function is in apply.rs line 98, not delta.rs. The dossier says it exists, which is true. |
| apply.rs header rules 1-7; deltas applied per site in proposal order with clipping | confirmed |
| Rules are stateless proposers; a rule cannot see the granted amount | confirmed (rule.rs: "stateless ... never mutates"; proposals are made before apply) |
| `check_conservation`: only resource stocks and ledger enter the identity | confirmed (delta.rs 67-80) |
| Checked arithmetic and `LabError::Overflow` | confirmed |
| `leaked_amount` doc "expected leak is exact"; uses a draw | confirmed (delta.rs 55-63, via `lab_rng::below`) |
| RNG: `draw(tick, subject, index)`; `below` is float-free | confirmed (lab-rng lib.rs 50, 63). `below` panics on n=0, and the dossier doesn't mention this. |
| codec: versions 2 and 3 only, trailing bytes rejected; `BONDS_FORMAT_VERSION` written only when bonds exist | confirmed (codec.rs 8-19, 74-76, 131-134) |
| Genes encoded in exactly 8 bytes | confirmed: 4 bytes (kind, a, b, sense) + u16 level + u16 threshold |
| `Gene` has only sense/threshold gating | roughly right. The struct also has kind, level and threshold. |
| Resources are u64 | confirmed |
| DECISIONS.md line 20 = DR-012; PROPOSAL.md line 29 = item 16 | confirmed |
| DR-007 (N1-N5) "DECISIONS.md line 16" | **wrong line.** DR-007 is on line 15. |
| Maintenance as `Transfer` to `Sink`, "mirroring the gene maintenance cost of DR-006" | partly unsupported. `maintenance.fixed` exists (lab-rules/src/maintenance.rs) and does push `Transfer` to `Holder::Sink`, but it is a flat amount per entity, not proportional to gene count. The dossier says the mechanics were not read. "Mirroring" is not justified by what the code does. |
| Omitted work: `State::new` / `with_genomes` constructors must also take registers | not mentioned by the dossier. Add it. |
| Version-4 codec design | incomplete. It says "write the section only if any registers exist", but it does not say how version 4 combines with the bonds section (registers-only, bonds-only, both). That needs a rule. |

## Overclaims and tags
- "Verified" tags on Rescorla-Wagner, stochastic approximation and the HN parameters are secondary or snippet-based. The dossier marks most of these honestly. The R-W page range (64-99) was not found in any source I could reach.
- The dossier says it read 1702.08411 and 2409.15609 "via a summarising fetch tool". I read both PDFs directly, and the claims it lists hold.
- The verdict rests on "Eq. (1) is read in the original PDF". I read it, and it matches.

## Corrections needed
1. Fix the relative error for 13107/65536 to about 1.5e-5.
2. State that the dead zone is one-sided (positive error only) because of the floor shift, and combine that with the downward-bias note.
3. Correct the DR-007 line reference (15, not 16), and place `touches_entity` in apply.rs.
4. Rephrase "no variant writes non-resource entity data" to "no variant writes a persistent per-entity scalar".
5. Note that `maintenance.fixed` is flat per entity, so a register-proportional cost would be a new rule or parameter.
6. Add the `State::new` / `with_genomes` constructors and the version-4/bonds interaction to the list of kernel changes.
7. Check the Rescorla & Wagner page range against a catalogue, or drop it.

No fabricated citation found.
