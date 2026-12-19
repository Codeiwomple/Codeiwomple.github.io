# MARL Diary · 01 · The Moving Floor

**Verification report** · Five paired IPPO seeds · Two deterministic solvers · CPU only

The median final IPPO policy was exploitable for **1.47833 points** in biased RPS and **0.62372 chips per hand** in Kuhn. In Kuhn, changing one decision in each frozen policy pair reduced median exploitability to **0.20800**. The largest change in expected self-play return was **9.52e-06** chips per hand.

Exploitability is half the sum of the two unilateral best-response gains. A lower number is better. All checkpoint evaluations integrate over the policy and all chance outcomes. “Sampled” denotes the stochastic policy itself. Only the separately logged rollout means use samples.

## 1 · Verification before training

| Test | Result |
|---|---:|
| RPS equilibrium, uniform | 0, 1/3 |
| RPS matched pure Rock, Paper, Scissors | 1, 1, 2 |
| Kuhn Nash α = 0.2, OpenSpiel exploitability | 5.55111512313e-17 |
| Kuhn Nash P1 value, target −1/18 | -0.055555555555555525 |
| Max EV error over 2,204 state comparisons | 1.67e-16 |
| Max exploitability error, pure-response enumeration | 2.22e-16 |
| Max difference from OpenSpiel NashConv / 2 | 1.11e-16 |
| Max counterfactual regret difference from recursive traversal | 2.22e-16 |
| Native Kuhn deal × action-bit comparisons | 48 passed |

All gates passed at tolerance 1e−12. RPS pure checks use the same pure move in both seats. Different pure moves can give 1.5. Kuhn checks covered all 58 tree nodes across 38 profiles including the ends of the equilibrium family. A separate best response maximised over 64 complete deterministic policies per seat, respecting private information. The 48 payoff checks include duplicate terminal paths where the last action is unused.

## 2 · Final exact exploitability

The two CFR solvers ran for 10,000 iterations. IPPO ran for 600 updates per seed. A full-tree iteration and an update have different data access and cost. Deterministic rows have n = 1. Ranges describe five seeds and do not quantify uncertainty beyond them. Statistics are computed after scoring each policy separately.

### Biased RPS

| Policy | n | Mean | Median | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| IPPO · sampled | 5 | 1.320224 | 1.478329 | 0.9996741 | 1.49948 |
| IPPO · greedy | 5 | 1.4 | 1.5 | 1 | 1.5 |
| IPPO · time average | 5 | 0.2614687 | 0.2554935 | 0.2195496 | 0.3149578 |
| IPPO, entropy 0 · sampled | 5 | 1.495748 | 1.499045 | 1.489224 | 1.499695 |
| IPPO, entropy 0 · greedy | 5 | 1.5 | 1.5 | 1.5 | 1.5 |
| IPPO, entropy 0 · time average | 5 | 0.2593736 | 0.2119178 | 0.2020093 | 0.3957524 |
| CFR · current | 1 | 1 | 1 | 1 | 1 |
| CFR · avg | 1 | 0.007865804 | 0.007865804 | 0.007865804 | 0.007865804 |
| CFR+ · current | 1 | 0.05553278 | 0.05553278 | 0.05553278 | 0.05553278 |
| CFR+ · avg | 1 | 0.0001060819 | 0.0001060819 | 0.0001060819 | 0.0001060819 |

[Simplex and exploitability · SVG](rps_simplex_and_exploitability.svg) · [300 dpi PNG](rps_simplex_and_exploitability.png)

**Dynamics.** Both IPPO players repeatedly moved towards pure actions. Across 600 updates an individual player's top action changed 7–11 times with entropy 0.01 and 7–11 times with zero entropy. Across both seats and five seeds the totals were 93 and 90. These counts give no clear evidence that entropy slowed the cycle. Final seed rankings depend on the phase of the orbit. Time averaging lowered exploitability for all five main seeds. Vanilla CFR's two policies remained symmetric, giving zero expected self-play return even when its current exploitability reached 1 at iteration 10,000.

### Kuhn poker

| Policy | n | Mean | Median | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| IPPO · sampled | 5 | 0.6168585 | 0.6237195 | 0.5836034 | 0.6279151 |
| IPPO · greedy | 5 | 0.6 | 0.5833333 | 0.5833333 | 0.6666667 |
| IPPO · time average | 5 | 0.4980534 | 0.5162201 | 0.4577942 | 0.5266768 |
| CFR · current | 1 | 0.1495002 | 0.1495002 | 0.1495002 | 0.1495002 |
| CFR · avg | 1 | 0.002317786 | 0.002317786 | 0.002317786 | 0.002317786 |
| CFR+ · current | 1 | 0.008542409 | 0.008542409 | 0.008542409 | 0.008542409 |
| CFR+ · avg | 1 | 9.632757e-06 | 9.632757e-06 | 9.632757e-06 | 9.632757e-06 |

[Kuhn diagnostics · SVG](kuhn_exploitability_and_strategies.svg) · [300 dpi PNG](kuhn_exploitability_and_strategies.png)

**The self-play mirage.** Over updates 501–600, the largest absolute expected P1 return across all seeds and updates was 4.3075e-06 chips. The pooled realised batch mean was -0.0004492. The flat region sat near zero, **above** the equilibrium value of −0.055556. Greedy play was vulnerable but did not maximise exploitability. Across all 4,096 pure joint policies, exploitability ranged from 0.166667 to 1.416667. Greedy IPPO even had lower median exploitability than sampled IPPO at the final update.

### Paired endpoints

Entries are exploitabilities except the last column. Avg denotes an equal weight per post-update strategy, adjusted for each seat's own reach.

| Seed | RPS sampled | RPS avg | RPS entropy 0 | Kuhn sampled | Kuhn greedy | Kuhn avg | Kuhn P1 value |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 11 | 1.49948 | 0.2898572 | 1.499695 | 0.6279151 | 0.6666667 | 0.5266768 | -4.947549e-08 |
| 29 | 1.478329 | 0.3149578 | 1.499414 | 0.6235565 | 0.5833333 | 0.5165512 | -2.746921e-07 |
| 47 | 1.49935 | 0.2274854 | 1.499045 | 0.6254982 | 0.5833333 | 0.5162201 | 5.753417e-07 |
| 73 | 1.124288 | 0.2554935 | 1.489224 | 0.5836034 | 0.5833333 | 0.4577942 | -2.141554e-06 |
| 101 | 0.9996741 | 0.2195496 | 1.491361 | 0.6237195 | 0.5833333 | 0.4730249 | -6.290885e-07 |

## 3 · Betting and calling

P(action 1), rounded to six significant digits. I denotes sampled IPPO at update 600. CFR columns use the average. The [full table](kuhn_final_strategies.csv) retains the unrounded stored probabilities.

| State · probability of action 1 | Nash | CFR | CFR+ | I11 | I29 | I47 | I73 | I101 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 · P1 opens · J | 0.2 | 0.207755 | 0.222593 | 4.67653e-09 | 4.41888e-10 | 1.67596e-08 | 7.43884e-13 | 4.02809e-10 |
| 1 · P1 opens · Q | 0 | 0.000345833 | 2.24849e-07 | 2.81506e-06 | 2.46467e-07 | 1.9063e-05 | 2.47391e-09 | 6.42177e-07 |
| 2 · P1 opens · K | 0.6 | 0.612593 | 0.667797 | 0.518619 | 0.483012 | 0.499548 | 0.000604362 | 0.49463 |
| 0p · P2 bets after check · J | 0.333333 | 0.334545 | 0.333329 | 1.95175e-07 | 7.41793e-07 | 1.93831e-07 | 7.45661e-10 | 2.87135e-09 |
| 1p · P2 bets after check · Q | 0 | 0.000377273 | 9.999e-08 | 1.32094e-05 | 7.69104e-06 | 1.06857e-05 | 3.2939e-06 | 1.2606e-05 |
| 2p · P2 bets after check · K | 1 | 0.99995 | 1 | 0.499525 | 0.521333 | 0.505265 | 0.504346 | 0.578232 |
| 0b · P2 calls opening bet · J | 0 | 5e-05 | 9.999e-09 | 3.00291e-12 | 3.07255e-10 | 6.87105e-11 | 6.61619e-13 | 2.13776e-12 |
| 1b · P2 calls opening bet · Q | 0.333333 | 0.339285 | 0.333387 | 1.75636e-10 | 1.60861e-09 | 7.00893e-09 | 2.18433e-09 | 1.60777e-08 |
| 2b · P2 calls opening bet · K | 1 | 0.99995 | 1 | 9.33599e-06 | 0.000134781 | 0.00177209 | 0.000453949 | 0.00188449 |
| 0pb · P1 calls after check · J | 0 | 3.15559e-05 | 6.43099e-09 | 7.71294e-09 | 2.74674e-09 | 8.15463e-09 | 1.22052e-09 | 7.4194e-10 |
| 1pb · P1 calls after check · Q | 0.533333 | 0.550787 | 0.555979 | 2.35898e-05 | 9.61816e-06 | 7.81954e-05 | 3.1976e-05 | 1.97393e-05 |
| 2pb · P1 calls after check · K | 1 | 0.999935 | 1 | 0.988605 | 0.999687 | 0.988525 | 0.998192 | 0.999117 |

In the displayed equilibrium family the P1 jack bluff is α, the king opening bet is 3α and the queen call after checking is α + 1/3, for 0 ≤ α ≤ 1/3. P2 calls with a queen against an opening bet with probability 1/3. CFR+ can approach a different α than the pre-flight example. The rates are linked, so separate ranges alone are insufficient to establish equilibrium.

### Post-hoc check · The king that folded

P2 holds a king facing an opening bet at state 2b. At update 50, all five P2 networks called there at least 99.96% of the time. At update 600 every rate was below 0.19%. P1 can only hold a jack or queen in that situation. Its probability per deal is (P1 jack bet + P1 queen bet) / 6.

| Seed | Visits 1–100 | Visits 301–600 | Call at 50 | Call at 600 | Expl. before | Expl. after |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 11 | 23000 | 0 | 0.999886 | 9.335989e-06 | 0.6279151 | 0.2112531 |
| 29 | 19731 | 0 | 0.9998589 | 0.0001347813 | 0.6235565 | 0.2069571 |
| 47 | 19438 | 1 | 0.9996046 | 0.001772091 | 0.6254982 | 0.2097176 |
| 73 | 23071 | 0 | 0.9996371 | 0.0004539485 | 0.5836034 | 0.1671637 |
| 101 | 22285 | 0 | 0.9999241 | 0.00188449 | 0.6237195 | 0.2079951 |

The training RNG replay reconstructed **107,525 visits in 1,024,000 hands** in the first 100 updates and **1 in 3,072,000 hands** over the last 300. It matched all 3,000 recorded Kuhn batch returns. These are reconstructed visits. The vectorised sampler also matched native state indices, action choices and independent backward GAE on 108 forced decisions. Rare exposure and shared weights within each actor are plausible contributors to drift. No causal test of the training mechanism was run.

**Intervention.** I set only P2’s king call probability against an opening bet to 1 and re-evaluated each frozen pair in OpenSpiel. Median exploitability fell from 0.623720 to 0.207995. All five improved. This isolates the effect of that decision on the final score. It leaves other mistakes in place and says nothing about how retraining would respond. [Visits](visits.csv) · [Before and after](king_call_check.csv)

### Browser bots

| Bot | P1 value | Exploitability | P1 BR gain | P2 BR gain |
| --- | ---: | ---: | ---: | ---: |
| cfr_plus_10k | -0.05555556 | 9.632757e-06 | 1.047279e-05 | 8.792725e-06 |
| ippo_late_sampled | -4.947549e-08 | 0.6279151 | 0.9999929 | 0.2558373 |
| ippo_late_greedy | 0 | 0.6666667 | 1 | 0.3333333 |
| always_honest | 0 | 0.25 | 0.1666667 | 0.3333333 |

Seed 11 was fixed before training. Against its sampled P2, a best-responding P1 earns 0.999993 chips per hand. The honest baseline bets or calls only with a king. The JSON includes one legal best response per seat. Ties at unreachable information sets can have multiple solutions.

## 4 · Final exact P1 self-play values

Values below 1e−14 in absolute magnitude display as zero. Signed values indicate P1's net payoff. [Summary CSV](summary.csv) includes the final observed training returns and the greedy versions of current CFR policies.

### Biased RPS

| Policy | n | Mean | Median | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| IPPO · sampled | 5 | -0.841965 | -0.9990208 | -1.998706 | 0.7441448 |
| IPPO · greedy | 5 | -0.8 | -1 | -2 | 1 |
| IPPO · time average | 5 | 0.01641075 | 0.007573385 | -0.03888696 | 0.06736267 |
| IPPO, entropy 0 · sampled | 5 | -0.2049011 | 0.9786431 | -1.998651 | 0.9996635 |
| IPPO, entropy 0 · greedy | 5 | -0.2 | 1 | -2 | 1 |
| IPPO, entropy 0 · time average | 5 | 0.003824686 | 0.02603224 | -0.07692906 | 0.05804654 |
| CFR · current | 1 | 0 | 0 | 0 | 0 |
| CFR · avg | 1 | 0 | 0 | 0 | 0 |
| CFR+ · current | 1 | 0.001107669 | 0.001107669 | 0.001107669 | 0.001107669 |
| CFR+ · avg | 1 | -1.79721e-08 | -1.79721e-08 | -1.79721e-08 | -1.79721e-08 |

### Kuhn poker

| Policy | n | Mean | Median | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| IPPO · sampled | 5 | -5.038937e-07 | -2.746921e-07 | -2.141554e-06 | 5.753417e-07 |
| IPPO · greedy | 5 | 0 | 0 | 0 | 0 |
| IPPO · time average | 5 | 0.04053196 | 0.03828661 | 0.03222463 | 0.05380364 |
| CFR · current | 1 | 0.03433302 | 0.03433302 | 0.03433302 | 0.03433302 |
| CFR · avg | 1 | -0.0555464 | -0.0555464 | -0.0555464 | -0.0555464 |
| CFR+ · current | 1 | -0.05577172 | -0.05577172 | -0.05577172 | -0.05577172 |
| CFR+ · avg | 1 | -0.05555556 | -0.05555556 | -0.05555556 | -0.05555556 |

## 5 · Run and integrity record

- Configuration SHA-256 `dc8dc5b59123ab3d75185e23b0dff48659cd78b3ed11449ac788be2557928529`. Python 3.12.10, PyTorch 2.9.1+cu128, NumPy 2.3.5, OpenSpiel 1.6.9. CPU execution, one Torch thread per worker. Seeds 11, 29, 47, 73 and 101.
- Four deterministic solver runs, ten main IPPO runs and five paired entropy ablations. Each IPPO RPS run sampled 614,400 games and each IPPO Kuhn run 1,228,800 hands. In total 12,288,000 sampled games across the 15 IPPO runs, including the ablation. Step zero is the untrained policy.
- A development run stopped on a reused PyTorch graph in the direct RPS critic. Detaching and cloning its old value fixed the snapshot. The entire locked suite restarted from zero after the gates. No partial runs were used.
- Main run **55.02 s** including 0.23 s for gates, training, evaluation and CSV writes with 4 workers. Independent three-worker repeat **63.92 s**. All three CSVs and pre-flight JSON matched byte-for-byte. Standalone score verification **24.78 s**. Timings exclude figure rendering and packaging.
- OpenSpiel exploitability and policy value were called for current, greedy and average at every Kuhn checkpoint (13,539 policy evaluations). Maximum independent errors were 3.61e-16 for P1 value and 3.33e-16 for exploitability. A separate pass re-read and rescored all 12,031 CSV rows from both games.
- The orbit JSON is 78,684 bytes. Both SVGs use vector paths with no raster images. The figure builder checks all text bounds, label intersections and 300 dpi PNG dimensions. See [README](../README.md) for methods and reproduction.
