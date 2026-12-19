Title: My son beat me at my own game: the details
Author: Conor McGough
Date: 2026-12-18 12:01
Slug: my-son-beat-me-at-my-own-game-the-details
Status: published
Category: RL diary
Series: RL diary
Series_slug: rl-diary
Series_order: 5
Series_label: 05
Sketch: radar
Entry: 05
Shareimage: media/2026/12/proximity/diagnostics_grid.png
Summary: The engineering teardown behind Episode 4: cloning Unity physics into Numba with zero drift, catching three sneaky traps in my own game code, carrying forward the PPO fixes from Episodes 1 to 3, and dissecting why a shorter radar beat my flagship network on every seed.

<style>
.prose > .ep4-figure {width:100%;max-width:900px!important}
.prose > table {display:block;max-width:100%;overflow-x:auto;font-size:.9rem;line-height:1.5}
.prose > table td {vertical-align:top}
.prose > table:first-of-type th {min-width:9rem}
.prose > table:first-of-type th:nth-child(2) {min-width:13rem}
.prose > table:first-of-type th:last-child {min-width:19rem}
.prose > table:nth-of-type(2) th {min-width:8rem}
.prose > table:nth-of-type(2) th:nth-child(2) {min-width:17rem}
.prose > table:nth-of-type(2) th:nth-child(3) {min-width:10rem}
.prose > table:nth-of-type(2) th:last-child {min-width:10rem}
.prose > table:nth-of-type(3) {font-size:clamp(.78rem,1.2vw,.88rem)}
.prose > table:nth-of-type(3) :is(td,th):not(:first-child) {white-space:nowrap}
.prose > table:nth-of-type(3) :is(td,th):first-child {min-width:10rem}
@media(max-width:800px){
 .prose > table:is(:nth-of-type(2),:nth-of-type(3)) :is(th,td):first-child {position:sticky;left:0;background:var(--paper);border-right:1px solid var(--hair);min-width:7.5rem;max-width:7.5rem;overflow-wrap:break-word;hyphens:none}
 .prose > table:is(:nth-of-type(2),:nth-of-type(3)) th:first-child {background:var(--surface)}
 .prose > table:nth-of-type(2) th:nth-child(2) {min-width:12rem}
 .prose > table:nth-of-type(2) th:nth-child(3) {min-width:8.5rem}
}
.prose > table:last-of-type td {white-space:nowrap}
</style>

In [Part 1](../my-son-beat-me-at-my-own-game-so-i-trained-25-neural-networks/), I told the story of training 25 neural networks to chase my son's 300-second record in my iPhone wingsuit game, [*Proximity*](https://apps.apple.com/gb/app/proximity-find-your-line/id6831708339). The short-sighted radar pilot beat five minutes on 64.4% of greedy flights on unseen courses, no greedy radar pilot ever hit a canyon wall, and one network skimmed past a deadwood trunk by 0.392 millimetres at 108 m/s.

This post opens the bonnet. Episodes 1 through 3 lived inside neat Gymnasium environments where someone else had already solved the plumbing. Wrapping a real Unity game I wrote myself forced every messy, practical RL decision onto the table at once: simulator parity, sneaky bugs in the training wrapper, GPU throughput, reward scaling, sensor design and overfitting on procedural levels.

<h2 id="cloning-unity">1. Cloning Unity without breaking physics (and three traps in my game code)</h2>

The first obstacle with running RL against a real game is raw speed. Unity is built to render 3D graphics at 60 frames per second, not step through 314.6 million steering decisions. Driving a live game editor inside a Python training loop would have taken weeks.

Writing a loose Python approximation of the game is worse. At 108 m/s, half a millimetre of floating-point drift can decide whether a pilot threads a gap or dies, so an approximate simulator risks training your network to exploit physics bugs that do not exist in the real app.

Fortunately, the game's core physics (`FlightRun`) sit in pure C#, cleanly separated from the UI, cameras and animations. Rather than approximating the mountain, I had Codex export the exact terrain cross-sections, speed schedule, bank boundaries and 208 seeded tree layouts straight out of Unity, then wrap them in a fast Numba stepper on my laptop CPU while PyTorch ran on my RTX 2070. Each 10 Hz steering command runs the exact same six frames and 12 internal physics substeps as the iPhone build, down to the native order of bank and tree collision checks.

Before trusting a single training update, I ran a hard parity check against 30 historical flights from my native test bot (including 26 complete six-minute runs). Across more than half a million frames, the Numba simulator matched unmodified Unity C# with zero drift and exact collision matches on every crash.

**Three bugs I could have introduced in my own wrapper.** One unexpected perk of wiring RL into a real codebase is that it acts like a ruthless QA audit. Thanks to Codex and Astra doing the heavy lifting through the C# source, I caught three subtle issues before training even started:

1. **Order of operations on impact:** Inside the game loop, elapsed time and stage progress update *before* the collision check. If a training wrapper checks the milestone clock before checking the crash flag, a fatal impact right on a stage boundary gets logged as a completion. My wrapper checks collision first and ends the episode on impact even at a milestone.
2. **Practice-clock freebies:** Spawning a practice run in Stage 6 sets the internal game clock to 125 seconds. Crediting raw elapsed time as reward would hand an agent 125 seconds of unearned survival on step zero. I tied training reward strictly to real physics ticks survived during that segment, and ran every evaluation from a fresh Stage 1 launch.
3. **Clean course splits:** Because the mountain slope, river bends and speed curve never change while the seed only moves the trees, duplicate or leaky layouts can masquerade as generalisation. I hashed the sorted obstacle geometry of every exported course to verify all 208 were unique, then locked disjoint splits: **128 training courses**, **30 development courses** and **50 fresh held-out test courses** that never touched training, tuning or checkpoint selection.

<h2 id="earlier-lessons">2. Carrying forward the scars from Episodes 1 to 3</h2>

When a task gets harder, it is tempting to blame the algorithm and swap in something exotic. I stayed on **PPO** and deliberately engineered the training loop around the exact failure modes I diagnosed earlier in the series.

| Earlier episode | Failure mode I diagnosed | How I handled it in [*Proximity*](https://apps.apple.com/gb/app/proximity-find-your-line/id6831708339) |
|---|---|---|
| **Episode 1 · LunarLander** | Shaped rewards and arbitrary bonuses can distract the policy from the real goal. | Pure survival reward only: zero centreline penalty, zero near-miss points, zero completion or crash bonus. |
| **Episode 2 · DoorKey** | Large reward scales blow up critic MSE and joint gradient clipping can drown out the actor. | Pay `1 / 1,200` per completed 120 Hz tick (`+0.01` per full 0.1 s decision) with `γ = 0.995`, keeping steady-state discounted return calmly near `2.0`. Zero shared parameters between actor and critic, separate Adam optimisers (`lr = 0.0007`) and separate `0.5` gradient clips. |
| **Episode 3 · Memory** | Bolting a GRU onto PPO introduces sneaky gradient-truncation traps. | Make the state nearly Markov through the sensor instead of paying the recurrence tax. Feed current smoothed steering, speed, clearances and upcoming hazards in one snapshot so a feedforward network can fly without hidden state. |
| **Interlude 01 · Search** | Reactive reflexes are fast but short-sighted compared to tree search over a simulator. | Pit pure reactive neural policies directly against my built-in beam-search test bot (`TreeFieldPilot`, restricted to one attempt at zero offset) on the exact same 50 unseen courses. |

One quiet plumbing detail mattered a lot over 3,000-decision flights: **termination versus truncation**. Hitting a tree or bank sets the continuation value to zero (`terminated`), whereas hitting the 60-second practice cap or the 360-second cutoff while still flying bootstraps cleanly from `V(s_T)` (`truncated`). Without that distinction, the network learns to treat reaching the end of a practice clip as identical to dying.

<h2 id="representation">3. The eyes and the five experimental arms</h2>

Every network received the same **9 baseline flight scalars**: current smoothed steering, normalised speed, immediate left and right bank clearances, centreline offset, local cross-slope, and three flags for the terrain regime. I deliberately withheld course ID, global position, and raw clock time `t` so the networks could not memorise a timed steering script for the fixed river bends (though speed and local terrain still leak indirect hints about where you are).

On top of those 9 scalars, I locked **five experimental arms** across five training seeds (`11, 29, 47, 73, 101`), changing one engineering lever at a time:

| Arm | Input & encoder (per network) | Training resets | Courses | What it tests |
|---|---|---|---|---|
| **A · Tree list** | 16 nearest trees (relative X, forward metres, radius) + 6 future bank-clearance pairs; 2-layer MLP (~84k params) | Launch only (`t = 0`) | 128 | The naive first-draft observation |
| **B · Full radar** | `2 × 28 × 33` time-space grid (`2.8 s` ahead, `±28 m` wide, `0.1 s` per row); 2-layer Conv2D + telemetry (~152k params) | Launch only (`t = 0`) | 128 | Representation design (and late-stage coverage starvation) |
| **C · Mixed starts** | Same `2.8 s` Ego Radar + Conv2D (~152k params) | Mixed Stages 1–6 (30 / 10 / 10 / 15 / 15 / 20%) | 128 | Whether mid-course practice fixes late-stage starvation |
| **D · Eight courses** | Same `2.8 s` Ego Radar + Conv2D (~152k params) | Mixed Stages 1–6 | **8** | Procedural overfitting on a small training pool |
| **E · Short radar** | Identical `2 × 28 × 33` grid with rows beyond `1.2 s` zeroed out (~152k params) | Mixed Stages 1–6 | 128 | How much look-ahead a reactive pilot actually needs at 108 m/s |

If `2 × 28 × 33` looks slightly odd for a flat top-down map, the leading `2` works just like the colour channels in a photo. Rather than squashing every hazard into one grid (or encoding trees as `1` and banks as `2`, which would force the maths to treat a canyon wall as literally twice as much tree), we stack two aligned `28 × 33` binary sheets into a single input tensor: one layer for trees, one for canyon walls. Passing that stack into a `Conv2d` layer lets each filter slide in two dimensions (forward in time and side to side across the valley) while reading both channels together in one bite. Even on the very first layer, the network can spot joint geometry straight away, such as a rock wall closing in on the left with a trunk dead ahead.

Two details in the table above matter when reading the results below. First, **Arm A was not blind to the canyon walls**: it had six look-ahead bank pairs alongside the tree list, yet it still failed before ever reaching the river. Second, **Arms B, C, D, and E share the exact same input shape, network architecture, and parameter count**, and started from bit-identical initial weights within each seed. Blinding the far half of Arm E's radar did not shrink the network; it simply zeroed out the far 16 rows.

<figure class="ep4-figure ep4-eyes" style="grid-column:1/-1;margin-inline:auto;max-width:100%">
<a href="../../../../media/2026/12/proximity/network_eyes.svg" aria-label="Open full-size illustration">
<picture>
<source media="(max-width: 680px)" type="image/svg+xml" srcset="../../../../media/2026/12/proximity/network_eyes-phone.svg">
<source type="image/svg+xml" srcset="../../../../media/2026/12/proximity/network_eyes.svg">
<img loading="lazy" src="../../../../media/2026/12/proximity/network_eyes.png" style="display:block;width:100%;height:auto" alt="Three-panel illustration showing the same flight instant through Arm A's coordinate list, Arms B to D's 2.8-second radar grid, and Arm E's 1.2-second masked radar grid.">
</picture>
</a>
<figcaption>What the networks actually see at the exact same instant: shifting coordinate rows in metres (A), a full 2.8-second time-space radar (B–D), and the same grid masked to zero past 1.2 seconds (E). · <a href="../../../../media/2026/12/proximity/network_eyes.png">PNG</a></figcaption>
</figure>

### Calibration catches and safe mid-course spawns

Before locking the main 25-run sweep, running a quick pilot on an excluded seed (`137`) caught two practical bottlenecks that would have quietly degraded the experiment:

1. **Shrinking the Conv2D to double throughput.** My first radar prototype used 16 and 32 convolutional channels and ran at roughly 14,000 decisions per second. Trimming it to a lean 8-and-16-channel Conv2D with FP16 mixed-precision convolutions more than doubled warm throughput to **29,000–35,000 decisions per second**, bringing all 25 runs (about 12.6 million decisions each across 512 parallel workers) down to just under two hours on my laptop GPU.
2. **Catching a silent episode-cap bug.** In the first pilot run, mixed-stage training accidentally capped *all* episodes at 60 seconds, including fresh Stage 1 launches. That meant the mixed-stage arms never practised uninterrupted long flights from the start. Restricting the 60-second cap strictly to mid-course practice starts and bumping training to 384 updates lifted the pilot development mean from 191 s to 232 s greedy. Only then did we freeze `main.json` and run the five locked seeds.

Finally, to build the mid-course spawns for Arms C, D, and E without ever leaking my beam-search planner's flight lines, every candidate spawn point had to pass an automated 1.5-second neutral-steering collision check first. That gave us over 20,000 verified safe starts with zero planner bias.

<h2 id="results">4. The scoreboard and what the ablations actually proved</h2>

Every trained network ran for **12,582,912 decisions** (384 PPO updates), was frozen at its final checkpoint with zero cherry-picking, and flew all **50 unseen test courses** from a fresh Stage 1 launch out to impact or the 360-second cutoff (250 test flights per arm across the five seeds). Alongside them sit four non-RL reference pilots on the exact same 50 courses, including **Nearest threat** (a hand-coded 2-second dodge reflex) and **TreeFieldPilot** (my built-in beam-search test bot, restricted to a single attempt at zero offset).

| Policy | Flights | Median (s) | Mean (s) | Best (s) | > 300.0 s | Share > 300 | At 360 s cap |
|---|---:|---:|---:|---:|---:|---:|---:|
| Idle | 50 | 4.75 | 4.96 | 9.70 | 0 | 0.0% | 0 |
| Uniform random | 50 | 4.05 | 4.46 | 8.30 | 0 | 0.0% | 0 |
| Nearest threat (reflex) | 50 | 12.50 | 12.82 | 34.30 | 0 | 0.0% | 0 |
| TreeFieldPilot (beam search) | 50 | ≥360.00 | ≥347.70 | ≥360.00 | 48 | 96.0% | 48 |
| **A · Tree list** (greedy) | 250 | 4.10 | 4.40 | 10.30 | 0 | 0.0% | 0 |
| **B · Full radar** (greedy) | 250 | 227.40 | ≥231.85 | ≥360.00 | 80 | 32.0% | 53 |
| **C · Mixed starts** (greedy) | 250 | 238.90 | ≥239.26 | ≥360.00 | 92 | 36.8% | 75 |
| **D · Eight courses** (greedy) | 250 | 209.15 | ≥220.26 | ≥360.00 | 76 | 30.4% | 50 |
| **E · Short radar** (greedy) | 250 | **≥360.00** | **≥294.14** | **≥360.00** | **161** | **64.4%** | **145** |
| **E · Short radar** (sampled) | 250 | 255.25 | ≥242.45 | ≥360.00 | 106 | 42.4% | 86 |

*Displayed times are rounded down to tenths before aggregation; `≥` marks lower bounds due to the 360 s cutoff. B greedy also recorded one exact 300.0 s tie. Full greedy and sampled per-seed tables live in [`test_summary.csv`](../../../../media/2026/12/proximity/test_summary.csv).*

<figure class="ep4-figure" style="grid-column:1/-1;margin-inline:auto;max-width:100%">
<a href="../../../../media/2026/12/proximity/diagnostics_grid.svg" aria-label="Open full-size figure"><img loading="lazy" src="../../../../media/2026/12/proximity/diagnostics_grid.svg" style="display:block;width:100%;height:auto" alt="Development survival over five checkpoints, paired scores on eight training courses and 50 test courses, and flight-level offsets and clearances for C and the search pilot."></a>
<figcaption>Greedy runs from Stage 1. Panel 01 tracks pooled development means across checkpoints. Panel 02 pairs each network's mean on D's eight training layouts against the 50 unseen test layouts. The bottom strip compares C and the search pilot's offsets and surviving margins. · <a href="../../../../media/2026/12/proximity/curves.csv">Development data</a> · <a href="../../../../media/2026/12/proximity/episodes.csv">Flights</a> · <a href="../../../../media/2026/12/proximity/lines.csv">Flight geometry</a> · <a href="../../../../media/2026/12/proximity/diagnostics_grid.png">PNG</a></figcaption>
</figure>

**1. Why the Tree List died at 4 seconds (and an honest caveat).**
Arm A never got off the floor across all five checkpoints (`4.10 s` greedy median on test, worse than letting go of the controls). As obstacles fly past, slot 1 disappears and every remaining tree jumps up one index, forcing a plain MLP to re-learn spatial geometry across shifting slots while metre distances stretch with speed. Still, intellectual honesty matters here: moving from A to B changes the input encoding, the network family (MLP to Conv2D) and the parameter count (~84k to ~152k) all at once. A permutation-invariant set encoder over the exact same tree list might well fly fine. The naive sorted-list MLP failed here where a spatial time grid clicked immediately.

**2. Why the river wall never showed up (and why mixed-stage practice barely moved the needle).**
In long sequential games, always resetting to the start line (`t = 0`) usually causes **coverage starvation**: the agent spends thousands of updates crashing in the early stages and barely ever survives long enough to practise the harder sections later on. That is why I built Arm C with mixed-stage practice starts, dropping the pilot straight into Stages 2 through 6 so it could rehearse the river bends and 108 m/s deadwood from day one.

I expected launch-only Arm B to starve for late-stage experience and slam straight into the narrow rock shoulders of `Woodland River` (`75 s`) and `River Chicane` (`100 s`). Instead, Arm B reached the river on **226 greedy flights**, and **all 226 of 226** sailed through both canyons without a single bank hit. Across all 1,000 greedy flights from the four radar arms, river and chicane bank crashes were **zero** (only noisy sampled runs occasionally clipped a canyon wall). Once Channel 1 drew the gorge cleanly in time-space, steering the river transferred straight out of early-stage bank avoidance.

Almost all crashes happened later in Endless Forest (`125 s` onward), dodging 108 m/s deadwood trunks. Because launch-only Arm B already survived long enough to reach Endless Forest 90.4% of the time on its own, giving Arm C direct mid-course practice delivered a real but modest lift: **+12 greedy flights** above 300 seconds overall (`+6, +7, +4, 0, -5` across the five seeds). Mixed-stage practice helped on average, yet late-stage coverage was nowhere near the bottleneck I predicted.

**3. Why blinding the far 1.6 seconds won from checkpoint one.**
Look at Panel 01 above. Arm E (the 1.2-second short radar) pulled clear of C by the very first 25% checkpoint and stayed ahead all the way to the end. On the 50 unseen test courses, E beat C on **all five paired seeds** by `+21, +2, +14, +6` and `+26` greedy flights (`161 / 250` versus `92 / 250`), with four of five seeds hitting a greedy median of `≥ 360.0 s`.

It is worth being disciplined about what this proves. Masking the far 16 rows helped across every seed, without isolating the exact internal cause. The strongest practical hypothesis is signal-to-noise ratio in a tiny convolutional network. At 108 m/s, 1.2 seconds still spans roughly **130 metres** ahead (nearly four times the `0.33 s` full steering-reversal time), whereas 2.8 seconds packs over **300 metres** of overlapping trunks into an 8-to-16-channel Conv2D. If most of those distant trees do not matter until you clear the next three turns, they could flood the feature maps and inject noise into critic targets. Cutting the horizon may have stripped away clutter faster than it stripped away useful foresight.

**4. Procedural overfitting without a blind tape (Arm D versus Arm C).**
Training on just **8 fixed courses** (Arm D) produced a much subtler failure mode than I expected. D still cleared 300 seconds on **30.4%** of unseen greedy flights (`76 / 250`). Eight six-minute runs still show a local radar network thousands of distinct tree clusters.

To check whether D had simply memorised an open-loop steering tape down the fixed mountain, I ran **paired-seed swaps**: launch on the identical mountain with two different obstacle seeds and measure the exact instant the greedy policy first changes its command. D diverged in every single pair tested (median **0.40 seconds**, versus 0.50 to 0.60 seconds for C). D was genuinely reading its radar.

Yet Panel 02 exposes the real cost of a small training pool. On its 8 training courses, D averaged **304.3 s** versus **220.3 s** on the 50 unseen test courses, an **84-second generalisation gap**. On those exact same two splits, 128-course C stayed almost flat (**246.3 s** versus **239.3 s**). A local sensor can hide overfitting behind respectable test scores while your training metrics quietly flatter you.

<h2 id="playtesting">5. Adversarial playtesting and point-of-no-return forensics</h2>

Because the networks received pure survival reward with no centreline penalty, comparing their flight lines against my hand-tuned `TreeFieldPilot` acted like an automated playtest of [*Proximity*](https://apps.apple.com/gb/app/proximity-find-your-line/id6831708339):

* **Wider, seed-specific corridors:** Cut to equal flight durations across all 250 greedy comparisons, Arm C flew wider than `TreeFieldPilot` in **every single pair** (`9.03 m` versus `2.69 m` mean absolute offset). Nor did it find one universal flank exploit on Stage 1's angled shelf: two seeds drifted strongly right (`+12 m` to `+13 m`), two leaned slightly left, and one stayed near zero. Each seed broke symmetry into its own habit.
* **Verified millimetre margins:** Excluding the final second before a crash, my search bot's tightest surviving deadwood pass across the test set left **400.0 mm** of clearance. Arm C's tightest surviving passes dropped to **1.67 mm** on a pine and **0.392 mm** on a deadwood trunk (`C11` at `354.93 s`, followed by more than five seconds of safe flight through the cutoff), all independently re-checked at 120 Hz inside stock Unity.
* **How avoidable were the crashes?** To check whether late-game crashes were sloppy errors or razor-thin traps, I took the lower-median greedy fatal run from each of B, C and E and ran 135 stock Unity counterfactual branches, holding Left, Neutral or Right from each of the final 15 decisions before impact. In all three runs, the last moment a constant held turn could still escape fell just **0.13 to 0.21 seconds** before impact. (You can scrub E11's exact branching paths inside [Flight 03 of the interactive widget in Part 1](../my-son-beat-me-at-my-own-game-so-i-trained-25-neural-networks/#flight-03).) At 108 m/s, one mistimed tenth of a second ruled out all three tested options.

<h2 id="replay-audit">6. The 57.68-million-substep audit and closing Season 1</h2>

Fast surrogate simulators are notoriously easy to fool, so after all 25 final checkpoints were frozen, Codex replayed **every single final test action tape** (all 2,500 neural flights plus all 200 baseline runs) inside a fresh, unmodified copy of Unity running the original `FlightRun` source code.

| Scope | Flights | Commands | 60 Hz frames | 120 Hz substeps | Discrete errors | Max state Δ |
|---|---:|---:|---:|---:|---:|---:|
| Neural networks | 2,500 | 4,622,971 | 27,732,100 | 55,463,211 | 0 | 0.0 |
| Controls | 200 | 185,114 | 1,110,258 | 2,220,450 | 0 | 0.0 |
| **Total** | **2,700** | **4,808,085** | **28,842,358** | **57,683,661** | **0** | **0.0** |

I also ran automated integrity checks reconstructing actions from the saved probability tapes and verifying the replay input hashes end to end. The recorded physics states matched the real game bit for bit across all 2,700 final test flights.

The caveats stay plain. Everything here tests fresh launches on a shared mountain geometry under fixed 10 Hz discrete control with a geometric radar, not raw iPhone pixels, touch latency or an uncapped endless record.

That wraps up Season 1 of the RL Diary. Across LunarLander, DoorKey, dark memory corridors and 32 kilometres of Unity wingsuit physics, the update rule barely changed. Every real jump came from practical engineering: honest rewards, calm decoupled critics, unbroken gradient wires, clean parity checks and matching the sensor to the physics.

Next time, I am starting a new **MARL diary** series and breaking the quietest assumption shared by every experiment so far: I am putting a second learning agent in the room.

---

*For anyone who genuinely wants every hyperparameter, hardware spec, export timing and per-seed breakdown, the full [methods supplement](../../../../media/2026/12/proximity/SUPPLEMENT.md), locked configuration ([`main.json`](../../../../media/2026/12/proximity/main.json)), raw flight logs ([`episodes.csv`](../../../../media/2026/12/proximity/episodes.csv)) and stock Unity replay audit ([`replay.csv`](../../../../media/2026/12/proximity/replay.csv)) are archived alongside this post.*
