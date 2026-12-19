# Proximity · Methods and supplementary results

[Main results](https://codeiwomple.github.io/media/2026/12/proximity/report.html) · [Data dictionary (DATA.md in ZIP)](https://codeiwomple.github.io/media/2026/12/proximity/code.zip) · [Configuration](https://codeiwomple.github.io/media/2026/12/proximity/main.json) · [Editor helpers](https://codeiwomple.github.io/media/2026/12/proximity/native_notes.md)

## 1. Hardware and native data

The experiment used an Intel Core i7-10750H, an NVIDIA GeForce RTX 2070 with Max-Q Design (8,192 MiB), driver 580.82.09, Python 3.12.12, PyTorch 2.9.1+cu128, NumPy 2.3.5 and Numba 0.63.1. The host GPU passed a tensor operation. The CPU handled physics and sensors. CUDA ran both models during collection, optimisation and policy scoring. The game was Proximity 1.1, revision `f9cc3e2cd1b30a1d437b4119c424946c56c06981`, Unity 6000.6.7f1. The main checkout was unchanged.

Unity exported 189 vertices per cross-section at 4 m spacing through 32,800 m. The shared mesh, clock and bank intervals took 17.97 s to export. Ten training layouts took 9.949 s with six workers, excluding start-up. The 364-second clock covers all sensors at the cutoff. Each course stores 1,817 strip records, including obstacle radius, strip anchor, along-track offset and slot. At 360 seconds the route is approximately 32.07 km.

The 30 old probes are development courses. The 128 training courses and 50 test courses exclude the previous 100 identifiers and known QA identifiers. The first eight training identifiers define D. All 208 canonical obstacle hashes are unique both through 360 s and with the buffer. Terrain, lateral profile and speed schedule are shared. This is an obstacle-layout split, not a test on a different mountain. The [manifest](https://codeiwomple.github.io/media/2026/12/proximity/manifest.csv) and [seed generator](https://codeiwomple.github.io/media/2026/12/proximity/course_seeds.py) give the exact lists.

The course manifest was fixed before calibration. The separate Unity process started generating held-out search pilot baselines during calibration, before the PPO configuration was locked. These baseline runs were independent of calibration. The seed 137 networks were scored on development courses only. No test scores, paths or planner decisions entered training, tuning or checkpoint selection. Each main network entered test scoring after its final checkpoint was frozen.

Each command is −1, 0 or +1. Six calls at 1/60 s give 12 substeps with early exit on collision. Steering approaches the input by at most 6 × dt and lateral displacement is 28 × steering × dt. The simulator tests triangle-split terrain at X ± 1.30 m against flight altitude minus 0.65 m, including extra native downhill contact intervals. It uses the swept segment and the native order of subtraction and addition for the strip and obstacle offset. Effective radius is r + 0.35 m for pines and r + 1.30 m for deadwood. The game tests bank contact first. The first impact ends the episode even at a milestone.

The 30 previous dev launches included 26 complete six-minute flights and four early pine hits. Their 94,760 commands and 568,552 frame states matched the Numba implementation with zero differences, including collision identities for the four failures. The wider test replay covers many more contacts. Neither test exhausts the continuous state space. A scan with bisection may miss a very narrow contact interval between samples.

## 2. Observations and reset controls

All models receive steering, speed divided by 108, signed left and right clearance divided by 30 with upper clip 2, lateral offset from the centreline divided by 30, a bounded centred surface-height difference and three mutually exclusive regime flags. No course ID, raw time, global X, earlier observations or planner output enters either network. Speed, geometry and regime can still indicate route position.

* A has six extra pairs of future bank clearances at 0.3, 0.6, 1, 1.5, 2.1 and 2.8 seconds, and up to 16 longitudinally nearest circles, sorted stably, including overlaps just behind. Relative lateral distance, forward distance and effective radius use scales of 30, 250 and 6 m. Empty slots are zero. The network has two 256-unit SiLU layers.
* B through E sample 33 lateral centres, from −28 to +28 m at 1.75 m intervals. Each of 28 rows covers 0.1 seconds of travel using the exported distance curve. The obstacle channel marks any circle intersection at each sampled lateral position over the strip. The bank channel marks collision at the strip endpoint. Centres beyond the horizon are excluded. E receives zeros for the last 16 rows, with no peek at farther circles. These are discretised sensors. Physics uses the full continuous obstacle positions.
* Each radar network uses two 3 × 3 stride-two convolutions with 8 and 16 output channels and padding 1. A 128-unit image projection is concatenated with 32 telemetry units, followed by a 128-unit layer and the output. Hidden activations use SiLU. Convolutions use CUDA FP16 autocast, with other layers and weights in FP32 and a fixed loss scale of 128. The actor has 151,787 parameters and the critic 151,529. A has 84,483 and 83,969 respectively.

A and B always launch from Stage 1. C, D and E choose stages with probabilities 30%, 10%, 10%, 15%, 15% and 20% per reset. These are start probabilities, not fractions of training time. Every later stage has 32 accepted starts per training layout. The sampler draws a time on the 0.1 s grid in the stage excluding its last 1.5 s, then proposes X within 24 m of the centreline 0.75 s ahead. It checks bank and tree geometry and runs a 1.5 s neutral continuation using all 180 physics ticks at zero steering. A post-training repeat verified all 20,480 positions through 180 neutral substeps each. The selection favours locally clear sections. None of these positions is copied from the planner.

All locked fresh launches can last 360 s. Later starts keep the original absolute course clock, reset the segment counter and run for at most 60 s or the remainder of the course. Every evaluation uses the original fresh launch. There is no practice start, continuation after impact, offset retry or model substitution in the test results.

## 3. PPO, calibration and lock

Every completed physics tick contributes 1/1,200 to training reward, including the contact tick. A full 0.1 s decision earns 0.01. There is no completion or collision bonus. Impact sets the continuation value to zero. A live cutoff bootstraps from the last observation before reset. The GAE trace stops at either event. An ordinary rollout cut also uses a bootstrap. With γ = 0.995, a constant full-step reward has an infinite discounted sum of 2.0. This is not a hard bound on network outputs.

Actor and critic have no shared parameters. Each uses a separate fused Adam optimiser with learning rate 0.0007, ε = 10⁻⁵ and separate 0.5 gradient norm clipping. Each rollout has 512 workers × 64 commands. Each of four epochs shuffles 32,768 transitions into 16 minibatches of 2,048. The objective uses GAE λ = 0.95, batch standardisation, PPO clip 0.2, entropy weight 0.006 and value MSE weight 0.5. Course and action draws are reproducible. Paired reset streams address the same worker and episode index, which can occur at different wall-clock updates as episode lengths change.

The initial benchmark used 16 and 32 convolution channels. Its warm combined rate was 13.8–14.2 thousand decisions/s. With the smaller 8 and 16 channel network and mixed-precision convolutions the two warm dry runs reached 29.0 and 35.2 thousand decisions/s. A reached 56.5 and 58.4 thousand. The benchmark updates used synthetic targets and the weights were discarded. These are throughput checks, not estimates of policy quality. The locked training logs sum to 6,489.4 s of rollout and optimisation work, excluding evaluation and other overhead.

The first calibration trained each arm for 8,388,608 decisions on seed 137. Mixed training capped all its episodes at 60 s in this pass. The figures below are the final capped dev observations out of 30, including cutoff times as 360.0 seconds.

| Pilot | Mean | Best | >300 | Capped |
|---|---:|---:|---:|---:|
| A greedy | 4.25 | 7.00 | 0 | 0 |
| A sampled | 4.09 | 7.90 | 0 | 0 |
| B greedy | 219.56 | 360.00 | 9 | 3 |
| B sampled | 161.85 | 360.00 | 3 | 1 |
| C greedy | 220.62 | 360.00 | 8 | 6 |
| C sampled | 212.12 | 360.00 | 5 | 4 |
| D greedy | 212.76 | 360.00 | 5 | 4 |
| D sampled | 147.30 | 287.90 | 0 | 0 |
| E greedy | 242.03 | 360.00 | 10 | 8 |
| E sampled | 187.10 | 360.00 | 6 | 2 |

A second C137 run began from step zero, keeping 60 s only for practice starts so fresh launches had the same limit in all arms. It ran for 12,582,912 decisions. The greedy and sampled means rose from 191.30 and 178.09 s at 8,388,608 decisions to 232.18 and 220.34 s at the end. Ten greedy and nine sampled flights exceeded 300.0 s. The curves fluctuated. The longer tested budget was chosen before the five main seeds, with no clear convergence claim. Neither pilot pass entered test scoring.

The [main lock](https://codeiwomple.github.io/media/2026/12/proximity/main.json) was written at 21:05:50 UTC on 17 December 2026. The main sweep completed 384 updates per network for 314,572,800 decisions and 9,600 updates. The 125 main checkpoints are at 0, 3,145,728, 6,291,456, 9,437,184 and 12,582,912 decisions. Paired B, C, D and E initial actor and critic tensors matched exactly within each seed. Hashes of the parameters reloaded from the initial checkpoints also matched. The A architecture differs. [Initial parameters](https://codeiwomple.github.io/media/2026/12/proximity/weights.csv) · [Training diagnostics](https://codeiwomple.github.io/media/2026/12/proximity/training.csv)

## 4. Learning and test outcomes

Development means use capped displayed time in seconds. Each entry averages 150 flights. [All checkpoint data](https://codeiwomple.github.io/media/2026/12/proximity/curves.csv)

| Development | 0% | 25% | 50% | 75% | 100% |
|---|---:|---:|---:|---:|---:|
| A greedy | 3.89 | 4.21 | 4.45 | 4.06 | 4.14 |
| A sampled | 4.14 | 4.32 | 3.97 | 4.26 | 4.22 |
| B greedy | 4.05 | 146.85 | 201.39 | 215.40 | 227.73 |
| B sampled | 4.16 | 133.61 | 166.23 | 178.77 | 213.91 |
| C greedy | 4.05 | 171.61 | 206.92 | 233.35 | 244.09 |
| C sampled | 4.16 | 141.32 | 170.76 | 193.38 | 206.36 |
| D greedy | 4.05 | 154.34 | 200.74 | 219.30 | 213.24 |
| D sampled | 4.16 | 122.49 | 168.35 | 177.01 | 187.16 |
| E greedy | 4.16 | 207.20 | 232.58 | 273.74 | 277.20 |
| E sampled | 4.16 | 139.29 | 164.11 | 226.93 | 247.00 |

Test action selection uses the first argmax or inverse-CDF sampling with common PCG64 uniforms indexed by training seed, course and decision. Each completed model entered evaluation only at its final checkpoint. There was no search over checkpoint performance. The test planner used its own beam search, 10 Hz commands, single attempt and default offset zero. The nearest-threat heuristic had a 2 s local obstacle window. It projected braking and considered immediate contact without searching a sequence of tree choices. The random controller used a reproducible per-course action stream. All baselines used the same 50 courses.

The table uses the same definitions as the main report. The full per-seed [milestone and contact counts](https://codeiwomple.github.io/media/2026/12/proximity/test_summary.csv) also include the IQR and raw counts.

| Policy | N | Median | Mean | Middle half | Best | > / = / < 300 | Above | At cap |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| idle | 50 | 4.75 | 4.96 | 3.70 to 5.67 | 9.70 | 0/0/50 | 0.00% | 0 |
| uniform | 50 | 4.05 | 4.46 | 3.50 to 5.00 | 8.30 | 0/0/50 | 0.00% | 0 |
| reactive | 50 | 12.50 | 12.82 | 7.80 to 15.82 | 34.30 | 0/0/50 | 0.00% | 0 |
| pilot | 50 | ≥360.00 | ≥347.70 | ≥360.00 to ≥360.00 | ≥360.00 | 48/0/2 | 96.00% | 48 |
| A11 greedy | 50 | 4.10 | 4.31 | 3.20 to 4.67 | 10.20 | 0/0/50 | 0.00% | 0 |
| A11 sampled | 50 | 3.65 | 4.02 | 3.20 to 4.90 | 8.40 | 0/0/50 | 0.00% | 0 |
| A29 greedy | 50 | 3.80 | 4.20 | 3.10 to 4.67 | 10.00 | 0/0/50 | 0.00% | 0 |
| A29 sampled | 50 | 3.70 | 4.30 | 3.20 to 5.07 | 8.80 | 0/0/50 | 0.00% | 0 |
| A47 greedy | 50 | 4.40 | 4.55 | 3.40 to 5.33 | 8.70 | 0/0/50 | 0.00% | 0 |
| A47 sampled | 50 | 4.05 | 4.57 | 3.30 to 5.38 | 12.10 | 0/0/50 | 0.00% | 0 |
| A73 greedy | 50 | 3.95 | 4.46 | 3.32 to 5.07 | 10.30 | 0/0/50 | 0.00% | 0 |
| A73 sampled | 50 | 4.00 | 4.40 | 3.40 to 5.17 | 7.30 | 0/0/50 | 0.00% | 0 |
| A101 greedy | 50 | 4.15 | 4.48 | 3.32 to 5.47 | 9.20 | 0/0/50 | 0.00% | 0 |
| A101 sampled | 50 | 4.00 | 4.25 | 3.12 to 4.90 | 8.40 | 0/0/50 | 0.00% | 0 |
| B11 greedy | 50 | 207.45 | ≥220.88 | 155.88 to 319.60 | ≥360.00 | 14/0/36 | 28.00% | 11 |
| B11 sampled | 50 | 242.40 | ≥240.84 | 154.05 to 341.32 | ≥360.00 | 20/0/30 | 40.00% | 12 |
| B29 greedy | 50 | 249.05 | ≥248.57 | 177.57 to ≥360.00 | ≥360.00 | 19/0/31 | 38.00% | 16 |
| B29 sampled | 50 | 210.20 | ≥210.61 | 141.32 to 321.48 | ≥360.00 | 15/0/35 | 30.00% | 10 |
| B47 greedy | 50 | 207.75 | ≥233.88 | 160.03 to 327.45 | ≥360.00 | 16/1/33 | 32.00% | 11 |
| B47 sampled | 50 | 196.35 | ≥203.40 | 147.57 to 265.40 | ≥360.00 | 11/0/39 | 22.00% | 9 |
| B73 greedy | 50 | 232.70 | ≥228.79 | 145.80 to 329.53 | ≥360.00 | 18/0/32 | 36.00% | 8 |
| B73 sampled | 50 | 186.80 | ≥195.47 | 135.10 to 275.25 | ≥360.00 | 9/0/41 | 18.00% | 5 |
| B101 greedy | 50 | 207.20 | ≥227.14 | 159.90 to 311.52 | ≥360.00 | 13/0/37 | 26.00% | 7 |
| B101 sampled | 50 | 172.85 | ≥196.99 | 143.52 to 262.00 | ≥360.00 | 9/0/41 | 18.00% | 4 |
| C11 greedy | 50 | 222.85 | ≥237.92 | 149.47 to ≥360.00 | ≥360.00 | 20/0/30 | 40.00% | 16 |
| C11 sampled | 50 | 217.35 | ≥211.27 | 130.93 to 332.95 | ≥360.00 | 17/0/33 | 34.00% | 10 |
| C29 greedy | 50 | 311.85 | ≥269.43 | 188.98 to ≥360.00 | ≥360.00 | 26/0/24 | 52.00% | 22 |
| C29 sampled | 50 | 208.30 | ≥225.12 | 154.97 to 350.93 | ≥360.00 | 15/0/35 | 30.00% | 11 |
| C47 greedy | 50 | 280.35 | ≥260.18 | 198.97 to ≥360.00 | ≥360.00 | 20/0/30 | 40.00% | 15 |
| C47 sampled | 50 | 193.45 | ≥214.69 | 143.10 to 308.57 | ≥360.00 | 14/0/36 | 28.00% | 10 |
| C73 greedy | 50 | 238.90 | ≥242.96 | 171.45 to ≥360.00 | ≥360.00 | 18/0/32 | 36.00% | 15 |
| C73 sampled | 50 | 253.20 | ≥249.76 | 169.05 to ≥360.00 | ≥360.00 | 21/0/29 | 42.00% | 14 |
| C101 greedy | 50 | 168.70 | ≥185.81 | 138.62 to 261.32 | ≥360.00 | 8/0/42 | 16.00% | 7 |
| C101 sampled | 50 | 162.20 | ≥167.44 | 134.15 to 209.18 | ≥360.00 | 2/0/48 | 4.00% | 1 |
| D11 greedy | 50 | 194.10 | ≥208.67 | 136.75 to 287.93 | ≥360.00 | 12/0/38 | 24.00% | 9 |
| D11 sampled | 50 | 160.10 | ≥176.04 | 84.60 to 259.10 | ≥360.00 | 8/0/42 | 16.00% | 4 |
| D29 greedy | 50 | 237.25 | ≥235.54 | 147.75 to 354.10 | ≥360.00 | 20/0/30 | 40.00% | 10 |
| D29 sampled | 50 | 190.55 | ≥199.47 | 140.82 to 273.65 | ≥360.00 | 10/0/40 | 20.00% | 5 |
| D47 greedy | 50 | 203.45 | ≥215.85 | 141.78 to 340.62 | ≥360.00 | 15/0/35 | 30.00% | 10 |
| D47 sampled | 50 | 188.45 | ≥190.84 | 149.57 to 255.40 | ≥360.00 | 7/0/43 | 14.00% | 5 |
| D73 greedy | 50 | 226.70 | ≥227.56 | 164.68 to 303.53 | ≥360.00 | 13/0/37 | 26.00% | 10 |
| D73 sampled | 50 | 173.25 | ≥197.67 | 140.20 to 313.55 | ≥360.00 | 13/0/37 | 26.00% | 9 |
| D101 greedy | 50 | 191.30 | ≥213.72 | 139.22 to 335.73 | ≥360.00 | 16/0/34 | 32.00% | 11 |
| D101 sampled | 50 | 179.80 | ≥179.18 | 70.83 to 257.50 | ≥360.00 | 11/0/39 | 22.00% | 2 |
| E11 greedy | 50 | ≥360.00 | ≥324.89 | ≥354.45 to ≥360.00 | ≥360.00 | 41/0/9 | 82.00% | 37 |
| E11 sampled | 50 | 296.65 | ≥259.64 | 158.10 to ≥360.00 | ≥360.00 | 24/0/26 | 48.00% | 22 |
| E29 greedy | 50 | ≥360.00 | ≥275.43 | 192.77 to ≥360.00 | ≥360.00 | 28/0/22 | 56.00% | 27 |
| E29 sampled | 50 | 236.25 | ≥233.97 | 152.95 to ≥360.00 | ≥360.00 | 21/0/29 | 42.00% | 15 |
| E47 greedy | 50 | ≥360.00 | ≥304.36 | 251.05 to ≥360.00 | ≥360.00 | 34/0/16 | 68.00% | 30 |
| E47 sampled | 50 | 242.45 | ≥242.62 | 164.38 to ≥360.00 | ≥360.00 | 20/0/30 | 40.00% | 17 |
| E73 greedy | 50 | 281.90 | ≥259.90 | 182.47 to ≥360.00 | ≥360.00 | 24/0/26 | 48.00% | 22 |
| E73 sampled | 50 | 259.75 | ≥250.93 | 166.80 to ≥360.00 | ≥360.00 | 23/0/27 | 46.00% | 18 |
| E101 greedy | 50 | ≥360.00 | ≥306.11 | 266.62 to ≥360.00 | ≥360.00 | 34/0/16 | 68.00% | 29 |
| E101 sampled | 50 | 217.70 | ≥225.09 | 141.23 to ≥360.00 | ≥360.00 | 18/0/32 | 36.00% | 14 |

## 5. Planner failures

Each learned column is C’s displayed time in seconds on that course. Higher counts strict improvements over the planner’s displayed score. [Exact comparisons](https://codeiwomple.github.io/media/2026/12/proximity/planner_failures.csv)

| Course | Planner | 11 | 29 | 47 | 73 | 101 | Higher |
|---|---:|---:|---:|---:|---:|---:|---:|
| test 125049875 greedy | 55.1 | 137.9 | 64.2 | 61.1 | 137.9 | 174.8 | 5 |
| test 1801301726 greedy | 49.8 | 140.6 | 144.7 | 322.8 | 144.9 | ≥360.0 | 5 |
| test 125049875 sampled | 55.1 | ≥360.0 | 154.2 | 311.6 | 256.2 | 273.5 | 5 |
| test 1801301726 sampled | 49.8 | 24.2 | 263.4 | 154.8 | 133.6 | 144.9 | 4 |
| dev 1817362543 greedy | 35.1 | ≥360.0 | ≥360.0 | 52.3 | 231.3 | 166.0 | 5 |
| dev 1167958433 greedy | 36.5 | 251.1 | ≥360.0 | 245.0 | 165.2 | ≥360.0 | 5 |
| dev 1919934476 greedy | 22.3 | 182.3 | ≥360.0 | 12.7 | 171.3 | 291.0 | 4 |
| dev 687915485 greedy | 21.8 | ≥360.0 | ≥360.0 | 246.1 | 265.1 | 135.4 | 5 |
| dev 1817362543 sampled | 35.1 | ≥360.0 | 296.4 | 199.8 | 74.7 | 163.8 | 5 |
| dev 1167958433 sampled | 36.5 | 141.7 | ≥360.0 | 320.3 | 165.2 | 172.8 | 5 |
| dev 1919934476 sampled | 22.3 | 13.3 | ≥360.0 | 195.4 | 45.2 | 309.9 | 4 |
| dev 687915485 sampled | 21.8 | 328.9 | ≥360.0 | ≥360.0 | 163.3 | 30.5 | 5 |

## 6. Training-course advantage and seed swaps

The two course sets in this table use different denominators. Training means use the eight layouts available to D, also included in C’s training pool. Test means use all 50 held-out layouts. Differences use observed times at the common cutoff. They are not bounds on the difference between uncensored lifetimes.

| Network | 8 train | 50 test | Train minus test | >300 train | >300 test |
|---|---:|---:|---:|---:|---:|
| C11 greedy | ≥270.19 | ≥237.92 | 32.27 | 4 | 20 |
| C11 sampled | ≥216.38 | ≥211.27 | 5.10 | 2 | 17 |
| C29 greedy | ≥228.07 | ≥269.43 | -41.35 | 3 | 26 |
| C29 sampled | 194.01 | ≥225.12 | -31.11 | 1 | 15 |
| C47 greedy | ≥220.15 | ≥260.18 | -40.03 | 1 | 20 |
| C47 sampled | ≥227.70 | ≥214.69 | 13.01 | 2 | 14 |
| C73 greedy | ≥268.38 | ≥242.96 | 25.42 | 4 | 18 |
| C73 sampled | ≥223.95 | ≥249.76 | -25.81 | 3 | 21 |
| C101 greedy | ≥244.69 | ≥185.81 | 58.88 | 3 | 8 |
| C101 sampled | ≥180.41 | ≥167.44 | 12.97 | 1 | 2 |
| D11 greedy | ≥292.80 | ≥208.67 | 84.13 | 5 | 12 |
| D11 sampled | ≥359.40 | ≥176.04 | 183.36 | 8 | 8 |
| D29 greedy | ≥317.36 | ≥235.54 | 81.82 | 7 | 20 |
| D29 sampled | ≥281.82 | ≥199.47 | 82.36 | 4 | 10 |
| D47 greedy | ≥282.74 | ≥215.85 | 66.89 | 4 | 15 |
| D47 sampled | ≥248.50 | ≥190.84 | 57.66 | 2 | 7 |
| D73 greedy | ≥297.32 | ≥227.56 | 69.77 | 6 | 13 |
| D73 sampled | ≥209.86 | ≥197.67 | 12.19 | 2 | 13 |
| D101 greedy | ≥331.45 | ≥213.72 | 117.73 | 7 | 16 |
| D101 sampled | ≥242.88 | ≥179.18 | 63.70 | 4 | 11 |

Each train-to-test comparison pairs all eight training layouts with all 50 held-out layouts for each network. Each test-to-test comparison pairs adjacent test IDs in the locked manifest order. Greedy actions before the first switch are identical. Thus time, terrain, lateral position and steering agree through the decision that first chooses a different command. Total variation is half the sum of absolute probability differences over the three actions. Time is measured from the launch, with the first decision at zero. A pair ending before any switch is censored.

| Pair type | Pairs | Diverged | Censored | Median t | TV at launch | TV at switch |
|---|---:|---:|---:|---:|---:|---:|
| C train8_test | 2000 | 2000 | 0 | 0.50 | 0.00 | 0.31 |
| C test_test | 125 | 125 | 0 | 0.60 | 0.00 | 0.31 |
| D train8_test | 2000 | 2000 | 0 | 0.40 | 0.00 | 0.36 |
| D test_test | 125 | 125 | 0 | 0.40 | 0.00 | 0.35 |

The eight-course agent changed its actions when the forest changed. That is compatible with the observed training advantage. The comparison does not isolate whether a network memorised parts of a layout, learned local patterns or used both. The same layouts occur in many pairs. [All switch times and TV values](https://codeiwomple.github.io/media/2026/12/proximity/swaps.csv)

## 7. Lateral positions and collision margins

Offset is X minus terrain centre X. Negative is left. Each row below gives equal weight to each flight after taking its mean over surviving 120 Hz ticks. Left share is the average fraction of first-stage ticks with negative offset. The full-flight means reflect different survival durations.

| Pilot | N | Absolute (m) | First stage signed (m) | First stage absolute (m) | Left share |
|---|---:|---:|---:|---:|---:|
| pilot | 50 | 2.48 | -0.08 | 3.39 | 52.8% |
| C | 250 | 8.84 | 4.27 | 13.84 | 41.5% |

When both trajectories are cut to equal duration on each of the 250 greedy comparisons, mean absolute offset is 9.03 m for C versus 2.69 m for the planner. C was wider in every pair. During the first stage, the C signed averages for seeds 11, 29, 47, 73 and 101 were −2.52, +13.02, +12.30, +0.02 and −1.47 m. Two seeds account for most of the overall right bias.

Margins below are minima across eligible flights. The number of flights and amount of exposure differ, so the minima do not estimate typical risk. Tree margins are swept centre distance minus effective radius. Bank margins are horizontal distances to the nearest bank-contact boundary at a safe tick. Extra time of 1 s requires the run to remain airborne for at least another 120 ticks. This excludes contacts just before an impact.

| Pilot and surface | Extra time | N | Minimum mm | Trace | Tick |
|---|---:|---:|---:|---:|---:|
| pilot pine | 0 s | 50 | 291.823948 | test_pilot_989122001 | 7806 |
| pilot pine | 1 s | 50 | 291.823948 | test_pilot_989122001 | 7806 |
| pilot deadwood | 0 s | 48 | 400.014629 | test_pilot_1796712342 | 23319 |
| pilot deadwood | 1 s | 48 | 400.014629 | test_pilot_1796712342 | 23319 |
| pilot bank | 0 s | 50 | 168.936729 | test_pilot_1652411262 | 11861 |
| pilot bank | 1 s | 50 | 168.936729 | test_pilot_1652411262 | 11861 |
| C pine | 0 s | 250 | 1.668039 | test_C73_greedy_311796361 | 2467 |
| C pine | 1 s | 250 | 1.668039 | test_C73_greedy_311796361 | 2467 |
| C deadwood | 0 s | 221 | 0.391660 | test_C11_greedy_1558211737 | 42592 |
| C deadwood | 1 s | 220 | 0.391660 | test_C11_greedy_1558211737 | 42592 |
| C bank | 0 s | 250 | 3.433228 | test_C29_greedy_1869812285 | 2862 |
| C bank | 1 s | 250 | 144.622803 | test_C101_greedy_360303594 | 38586 |

The 3.433 mm bank minimum preceded a bank crash on the next tick. The 0.392 mm deadwood pass was followed by more than five seconds of safe flight through cutoff. A separate 120 Hz native check verified the seven distinct extrema. The largest discrepancy from the exported rounded margins was below 0.000001 mm. [Full distributions](https://codeiwomple.github.io/media/2026/12/proximity/lines.csv) · [Equal exposure](https://codeiwomple.github.io/media/2026/12/proximity/lines_matched.csv) · [Native checks](https://codeiwomple.github.io/media/2026/12/proximity/graze_replay.csv)

## 8. Held-command counterfactuals

For each of B, C and E we chose the lower median greedy fatal episode by impact tick, breaking ties by training seed and course. Stock Unity replayed the prefix before each of the last 15 commands. From each boundary it held left, neutral or right until collision or the end of the first complete frame at least 0.30 s after the original impact. There were 135 native continuations. The table gives the latest successful start among those choices. A decision can fall less than 0.1 s before contact.

| Trace | Impact s | Last escape s | Lead s | Successful hold |
|---|---:|---:|---:|---:|
| test_B11_greedy_1468036957 | 191.67 | 191.50 | 0.1667 | right |
| test_C73_greedy_810299123 | 185.83 | 185.70 | 0.1333 | right |
| test_E11_greedy_1308346611 | 199.61 | 199.40 | 0.2083 | right |

These times establish a local limit for three constant inputs. A changing command sequence might still escape. Clearing the local window does not establish survival for the rest of the route. [Branches](https://codeiwomple.github.io/media/2026/12/proximity/held.csv) · [Frame paths](https://codeiwomple.github.io/media/2026/12/proximity/branches.csv)

## 9. Integrity and illustration selection

The stock checks used separate disposable Unity copies with the original runtime and planner sources. The Editor helpers invoke those sources directly. For tree contacts they infer strip and slot from the reported contact point and collision normal, requiring a unique match. The verifier executed each saved command and compared every 60 Hz frame and terminal partial frame. Probability checks separately reconstructed all 6,310,866 actions on the 3,260 recorded neural evaluation tapes from saved policy probabilities and the applicable selection rule. All 5,400 replay input files matched the SHA-256 digests recorded by the Unity monitor. All 4,808,085 commands in those inputs matched the saved action arrays, including the controls. The Unity runtime does not evaluate PyTorch.

| Scope | Flights | Commands | Frames | Substeps | Discrete errors | Max state Δ |
|---|---:|---:|---:|---:|---:|---:|
| PPO | 2500 | 4,622,971 | 27,732,100 | 55,463,211 | 0 | 0.0 |
| Controls | 200 | 185,114 | 1,110,258 | 2,220,450 | 0 | 0.0 |
| All | 2700 | 4,808,085 | 28,842,358 | 57,683,661 | 0 | 0.0 |

The [flight viewer](https://codeiwomple.github.io/2026/12/18/my-son-beat-me-at-my-own-game-so-i-trained-25-neural-networks/#inside-the-flight) passed the [Chrome checks](https://codeiwomple.github.io/media/2026/12/proximity/widget_checks.json) in both standalone and embedded modes at widths of 390 and 1440 px. Each check covered 273 decisions and all 15 intervention points with no horizontal overflow.

The three excerpts are illustrative. They show a longest greedy C flight around 300 s, the greedy C flight with the greatest time gain over a crashed test planner, and the E11 median-failure example with held-command branches. Excerpts show pre-command observations, raw action probabilities and the independent critic. A dashed path is subsequent recorded motion. The sensor covers ±28 m, with longitudinal compression in the default map. No trajectory was selected as an estimate of frequency.

[Complete native replay](https://codeiwomple.github.io/media/2026/12/proximity/replay.csv) · [Cross-checks](https://codeiwomple.github.io/media/2026/12/proximity/integrity.csv) · [Tests before lock](https://codeiwomple.github.io/media/2026/12/proximity/unit_checks.csv)
