Title: Would you get in the rocket?
Author: Conor McGough
Date: 2026-12-16 10:00
Slug: would-you-get-in-the-rocket
Status: published
Category: RL diary
Summary: What does it actually mean for a neural network to learn from trial and error? I trained rocket pilots on LunarLander to look under the bonnet, and immediately ran into three traps that haunt real-world RL.
Shareimage: media/2026/12/rocket/4076.png
Series: RL diary
Series_slug: rl-diary
Series_order: 1
Series_label: 01
Sketch: lander
Series_description: Building from single-agent control toward multi-agent worlds, one controlled experiment at a time.
Series_overview: I train small agents to land a rocket and escape a locked room. Then I replay their decisions to see what the rewards actually reinforced.

<link rel="stylesheet" href="../../../../media/2026/12/rocket/flight.css">

<p class="kicker">RL diary / 01</p>

<h2 id="interview">Two applicants for the job</h2>

I’m starting a series. The eventual goal is to build up to multi-agent open worlds, watching what happens when several learning systems share resources, form alliances, or quietly figure out how to exploit each other. Before getting anywhere near that, though, it seemed sensible to cover the simplest possible case: **one agent, one task, and a clear idea of what "good" looks like.**

So I hired two pilots to land a rocket on the Moon.

One of the flights below earned 285 points and the other earned 267. The two yellow flags mark the landing pad. Have a watch, pick the pilot you’d actually get in with, and then see if you can put the scores back.

<figure class="flight"><video controls playsinline muted preload="metadata" poster="../../../../media/2026/12/rocket/4076.png" aria-label="Two flights from the same start, numbered 01 and 02"><source media="(max-width: 600px)" src="../../../../media/2026/12/rocket/4076-phone.mp4" type="video/mp4"><source src="../../../../media/2026/12/rocket/4076.mp4" type="video/mp4"></video><figcaption>Same terrain, same initial shove. When one flight ends, its final frame stays on screen. I picked this pair after seeing the results.</figcaption></figure>

<details class="bill"><summary>Put the scores back</summary>
<div class="pair"><div><img src="../../../../media/2026/12/rocket/test-A47-512000-4076.png" alt="Flight 01 straddles the left flag."><b>Flight 01</b><output>285.13</output></div><div><img src="../../../../media/2026/12/rocket/test-B47-512000-4076.png" alt="Flight 02 settles inside the pad."><b>Flight 02</b><output>267.27</output></div></div>
<label>Engine charges refunded <strong>0%</strong><input type="range" min="0" max="100" value="0" step="1" aria-label="Percentage of engine charges refunded for the first pair"></label>
<p class="lead" aria-live="polite">Flight 01 leads by 17.86 points.</p>
</details>

Flight 01 has parked astride the flagpole. By the game’s reckoning, it wins by roughly 18 points.

This brings us straight to the first uncomfortable truth of reinforcement learning: **a neural network has no concept of "landing safely."** It doesn’t know what a rocket is, why a flagpole is an inconvenient place to park, or why you might prefer to survive the trip. All you can ever give it is a **reward function**: a crude accounting ledger that turns a messy human wish into a single scalar number at every tick of the clock.

Here is the actual tariff LunarLander hands the pilot. Both flights collected 100 points at the end for coming to rest in one piece. On the way down, the environment continuously pays out for drifting nearer the centre, slowing down, and straightening up. Putting a leg on the ground earns ten points; lifting it back off takes those ten points away.

And then there is the fuel bill. In Appendix D.4.2 of [their paper on multi-objective reinforcement learning](https://openreview.net/pdf/d081f8523dc15ba0d3dfe5ec102ca44a3d6437f5.pdf#page=22), Jayden Teoh, Pradeep Varakantham and Peter Vamplew itemise the exact charges: 0.30 points for every burst of main thrust, and 0.03 for a side thruster. Flight 02 fired its main engine 130 more times than Flight 01, a 39-point surcharge before you even look at the side thrusters.

Notice what *isn’t* on the ledger. The game rewards moving the rocket’s centre toward the middle of the pad, but it has no explicit rule saying both feet must actually end up between the flags. So when I wrote my own strict definition of a clean landing (intact, both feet down, every physics contact point inside the flags), the game’s scoreboard and my common sense immediately fell out.

Drag the refund slider all the way across and Flight 02 jumps ahead by about 24 points. Better yet, this isn’t a cherry-picked fluke. <span id="spreadsheet">Across 300 matched pairs of flights from identical starting states, there were 120 occasions where exactly one pilot landed cleanly.</span> Picking the higher raw score got the right pilot **100 times out of 120**. Refunding the engine charges on the recordings pushed that to **119 out of 120**. That fixed all 20 mistakes and introduced one very interesting new one.

That felt like a tidy afternoon’s work in a spreadsheet. Of course, editing a scoreboard after the fact doesn’t teach anybody to fly.

<p id="fuel">The real RL question is what happens when you move that exact same edit <em>inside</em> the training loop. I trained two pilots from identical starting weights: <strong>A, The Graduate</strong>, paid the standard fuel bill, while <strong>B, Company Fuel Card</strong>, had every engine charge refunded on the spot.</p>

My bet was straightforward: **B would fire the main engine more often per flight.** Whether that would actually produce cleaner landings was far less obvious. Free thrust lets you cushion a brisk descent, but it also removes the financial incentive to get out of the sky.

<h2 id="cockpit">What actually sits inside the cockpit?</h2>

Before looking at how those pilots learn, it is worth stripping away the word "pilot" altogether.

You watch a charming little animation of a lander drifting toward lunar craters. The neural network sees none of it. At 50 frames a second, the environment hands it an array of **eight numbers**: two for position, two for velocity, one each for angle and angular spin, and a pair of binary flags saying whether the left or right leg is touching the ground.

<figure class="flight cockpit"><video controls playsinline muted preload="metadata" poster="../../../../media/2026/12/rocket/cockpit.png" aria-label="Live instruments, four action probabilities and the command with the highest probability"><source src="../../../../media/2026/12/rocket/cockpit.mp4" type="video/mp4"></video><figcaption>A different flight, chosen before training. The highlighted command comes next. The score and engine counts cover everything up to this frame.</figcaption></figure>

Those eight numbers pass through two tiny hidden layers of 64 units apiece and pop out as four raw scores. A softmax converts them into probabilities for the four possible commands: coast, fire the left thruster, fire the main engine, or fire the right thruster.

That entire mapping (4,996 floating-point weights and biases) is the **policy**. There is no planning module, no internal physics simulator, no intuition about gravity. Just a learned reflex mapping eight readings to four percentages.

To make that concrete, I froze the instruments one frame before touchdown and fed those exact same eight numbers to Pilot A at five different stages of training.

<figure class="instrument"><img src="../../../../media/2026/12/rocket/approach.png" alt="The lander just above the ground to the left of the pad."><label>Training steps <select aria-label="Choose a checkpoint"><option value="0">0</option><option value="1">128,000</option><option value="2">256,000</option><option value="3">384,000</option><option value="4" selected>512,000</option></select></label><div class="instruments" aria-live="polite"></div><figcaption>Same eight numbers at every checkpoint. Change the training step to see the four probabilities. <a href="../../../../media/2026/12/rocket/frozen.csv">Raw inputs and outputs</a></figcaption></figure>

At step zero, the untrained network is effectively guessing: roughly 25% on every button, with coasting edging ahead only in the decimal places. By 512,000 steps, the same eight numbers put about 66% on the main engine.

There is a subtle real-world ML detail hiding right here in how we turn those probabilities into actions. During training, I **sample** from the distribution so the agent keeps exploring. During evaluation, I switch to the **greedy** rule and always pick the highest probability. That makes evaluation cleanly deterministic, but it also introduces a razor’s edge: a tiny shift in weights can flip which action sits in first place, send the lander onto a different trajectory on the very next frame, and change the rest of the flight.

Slide the selector to 384,000 steps and the right thruster tops the list instead of the main engine. Sure enough, when flown from the start, the 384,000-step version landed cleanly while the final 512,000-step version missed. Only the final version ever reached this exact frame, so I can’t blame that single burst, but it is a good reminder that in RL, "more training" does not smoothly dial up competence.

<details class="notebook"><summary>Watch A learn to fly</summary>
<figure class="flight"><video controls playsinline muted preload="metadata" poster="../../../../media/2026/12/rocket/learning.png" aria-label="Pilot A from the same reset before training, halfway through and at the final checkpoint"><source media="(max-width: 600px)" src="../../../../media/2026/12/rocket/learning-phone.mp4" type="video/mp4"><source src="../../../../media/2026/12/rocket/learning.mp4" type="video/mp4"></video><figcaption>Before training, halfway through and at the end. All three start on the same frame. The untrained version fires the main engine for all 82 steps of its brief career.</figcaption></figure>
</details>

<h2 id="update">What does it actually mean for a computer to “learn”?</h2>

In supervised learning, learning is straightforward: you show a network a picture of a cat, tell it the answer is "cat", and nudge the weights to make "cat" more likely.

In reinforcement learning, nobody tells the rocket which button was right. You only get a dribble of points along the way, and the real payoff (landing or exploding) arrives dozens or hundreds of steps later. Somehow the algorithm has to work backwards and decide which earlier button presses deserve the credit.

To see what that actually looks like without textbook hand-waving, I opened up the very first training update for Pilot A on seed 29 and traced **one single action**: the first command sampled in the first simulator, which happened to be a burst of main thrust.

Before the update, the untrained policy gave main thrust about a 25% chance on those opening readings. After the update, the same readings gave it about a 30% chance. I kept the [full training record](../../../../media/2026/12/rocket/update.csv), because what happened in between is hilarious: **before I had changed a single weight, my mathematical answer to “was that burst a good idea?” changed sign twice.**

Here is the chain of blame-passing that [Proximal Policy Optimisation (PPO)](https://arxiv.org/abs/1707.06347) runs to decide whether to reinforce that burst:

| Same burst of main thrust | Value | What it says |
|---|---:|---|
| One-step TD error | +0.01834 | Better than expected right now |
| Advantage including later steps (GAE) | −0.20673 | Worse than expected once the flight plays out |
| Mean advantage across the batch | −0.34184 | The rest of the batch flew even worse |
| Standardised advantage for this burst | **+0.397** | Better than average: reinforce it |

First, a second neural network, the **critic**, acts as a bookmaker, guessing how many discounted points are left in the flight from any given state. I took the immediate reward for that opening burst (fuel charge included), added the critic’s discounted forecast for the next frame, and subtracted what the critic had forecast a moment earlier. The result came out slightly positive (`+0.01834`). On the immediate evidence, firing the engine beat expectations. That surprise is the one-step **temporal difference (TD) error**.

Of course, one frame tells you almost nothing about whether you are about to crater into the Moon. So next, I folded in the downstream TD errors from the rest of the flight, discounting each future step a little more than the last. This is **generalised advantage estimation (GAE)**. Once the dismal rest of that untrained flight was factored in, the verdict flipped to negative (`−0.20673`). That first burst now inherited part of the blame for a bad flight, including the consequences of other random button presses sampled later on.

Then came the second flip. Before updating the weights, PPO standardises all 1,600 transitions in the rollout batch by subtracting the batch mean and dividing by the standard deviation. Because an untrained rocket flies terribly almost everywhere, the batch average (`−0.34184`) was even gloomier than this burst. Relative to the rest of the batch, firing the main engine suddenly looked respectable again (`+0.397`).

Only *now* do the policy’s weights move. On each pass over the batch, PPO checks the ratio between the action’s new probability and its old one, multiplies by that standardised advantage, and nudges the weights via backpropagation to make positive-advantage actions more likely. To stop one noisy batch from wrecking the policy in a single leap, PPO clips the incentive once the probability hits 1.2 times its old value. After eight passes over the minibatches, main thrust rose from about 25% to 30%. *(Strictly speaking, that shift is the combined handiwork of all 1,600 records; to isolate this single burst’s exact share, I’d have to [replay the update with it silenced](https://codeiwomple.github.io/2026/12/02/what-does-a-neural-network-learn-from-a-successful-bluff/).)*

Pause on that mechanism for a second, because **this is why changing a reward function is nothing like editing a spreadsheet.**

When I refund fuel during training, a charge removed halfway down the descent flows *backwards* through GAE and changes the credit assigned to an earlier command to coast, even though coasting was free all along. It shifts the batch mean every other action is judged against. And the moment the weights update, the rocket flies a slightly different route, stays aloft longer, and collects an entirely different dataset for the *next* update. In a spreadsheet, the flights sit still while you tweak the formula. In RL, the data moves underneath your feet.

<h2 id="reality">Three ways this goes sideways in practice</h2>

That neat little loop (state in, probabilities out, advantage back, weights nudged) is the textbook heart of modern RL. What makes RL genuinely hard (and what separates reading the paper from running the code) is what happens when you leave it running and audit the results honestly.

Even on an eight-number toy rocket, three classic real-world ML traps showed up immediately.

<h3 id="pairs">1. Variance will happily write whatever blog post you want</h3>

I trained three pairs of networks (A and B) from scratch using three different random seeds. Within each pair, both pilots started from identical weights, trained for 512,000 steps, and flew the exact same 100 test starts using their final checkpoint.

| Seed | A clean landings | B clean landings | B minus A | Extra main-engine steps per flight |
|---|---:|---:|---:|---:|
| 11 | 85 | 60 | −25 | +33.10 |
| 29 | 25 | 15 | −10 | +62.92 |
| 47 | 43 | 70 | +27 | +52.34 |

Look at that table. If I had run seed 47 alone (the pair you watched in the opening video), I could have published a triumphant post about how removing the fuel penalty unlocks 27 extra clean landings. Had I run seed 11 instead, I would have written the exact opposite post about how free fuel ruins your pilot by 25 landings.

My one safe prediction held up: B fired the main engine more often on all three seeds, averaging roughly 49 extra firings per flight and lingering in the air about 1.6 seconds longer. *(Even that needs a sanity check: crashing early is a brutally effective way to save fuel. On seed 11, B actually fired its main engine for a smaller fraction of the flight, about 36% versus A’s 41%, simply because its flights lasted longer. Restricting to the 89 pairs where both pilots landed cleanly still leaves B averaging about 36 extra firings.)*

On landings, though, the story dissolves into noise. Across all 300 test starts, A landed cleanly 153 times and B managed 145. Worse, even without touching the reward at all, identical runs of A ranged from **25 to 85 clean landings out of 100**. A hundred test flights tell you a lot about one finished set of weights; three random seeds barely scratch the surface of how reliable the *training procedure* is.

And it isn’t just which seed you roll. It is **when you stop the clock**. On a separate 30-flight development set for seed 47, A led B by 17 clean landings to 4 at 384,000 steps. By 512,000 steps, B led A by 23 to 14. Taking the last checkpoint kept me from cherry-picking a favourite after the fact, but there is nothing magical about the moment your compute budget runs out.

<h3 id="foot">2. Silent bugs in your environment become the agent’s reality</h3>

Remember the one pair out of 120 where refunding fuel made the scoreboard *worse*? I went back to figure out how a clean landing lost to a miss by nearly eight points.

<figure class="flight"><video controls playsinline muted preload="metadata" poster="../../../../media/2026/12/rocket/4018.png" aria-label="The one matched pair where refunding fuel reverses a correct ranking"><source media="(max-width: 600px)" src="../../../../media/2026/12/rocket/4018-phone.mp4" type="video/mp4"><source src="../../../../media/2026/12/rocket/4018.mp4" type="video/mp4"></video><figcaption>Seed 11, start 4018. Watch the foot nearest the left flag. The pole is at x = 8.</figcaption></figure>

<details class="bill"><summary>Check the feet and refund the fuel</summary>
<div class="pair"><div><img src="../../../../media/2026/12/rocket/test-A11-512000-4018.png" alt="Flight 01 just inside the left flag"><b>01 · x = 8.024</b><output>270.47</output></div><div><img src="../../../../media/2026/12/rocket/test-B11-512000-4018.png" alt="Flight 02 just outside the left flag"><b>02 · x = 7.869</b><output>255.06</output></div></div>
<label>Engine charges refunded <strong>0%</strong><input type="range" min="0" max="100" value="0" step="1" aria-label="Percentage of engine charges refunded for the second pair"></label>
<p class="lead" aria-live="polite">Flight 01 leads by 15.41 points.</p>
</details>

Flight 01’s left foot settled just inside the flag; Flight 02’s landed just outside. Yet right before settlement, the game credited Flight 01 with only *one* foot on the ground, quietly docking it ten points.

Replaying the commands against the underlying Box2D physics engine exposed why:

<figure class="footlog">
<table><thead><tr><th>Step</th><th>Contact points</th><th>Leg indicator</th></tr></thead><tbody>
<tr><td>205</td><td>2</td><td>On</td></tr>
<tr><td>206</td><td>1</td><td>Off</td></tr>
<tr><td>234 · settled</td><td>1</td><td>Off</td></tr>
</tbody></table>
<figcaption>Flight 01, left leg. Box2D still reports contact when the indicator switches off. <a href="../../../../media/2026/12/rocket/left-foot.csv">Inspect all 234 steps</a>.</figcaption>
</figure>

The leg touched the terrain in two places. When one contact ended at step 206, [Gymnasium’s contact handler](https://github.com/Farama-Foundation/Gymnasium/blob/v1.2.3/gymnasium/envs/box2d/lunar_lander.py#L54-L77) flipped the boolean leg indicator straight to `False`, even though the second contact was still firmly planted on the Moon. Put that missing tenner back and Flight 01 wins.

Across A and B, that single boolean bug undercounted grounded legs just before settlement on [74 of 490 intact landings](../../../../media/2026/12/rocket/contacts.csv), roughly **15% of the time**. The ML lesson isn’t just "watch out for Box2D." That same broken bit fed both the reward calculation *and* the pilot’s eight-number observation vector. You will never spot a 15% sensor bug by squinting at a smoothed training curve; you only catch it when you audit individual trajectories against ground truth.

<h3 id="safety-record">3. Bad metrics will make a terrible policy look heroic</h3>

Suppose I got tired of arguing about flagpoles and fuel bills and picked a simpler safety metric: **crash rate.** On that measure, one of my test models, **D, The Minimalist**, has an impeccable record. Zero crashes in 300 flights.

<figure class="flight"><video controls playsinline muted preload="metadata" poster="../../../../media/2026/12/rocket/grid.png" aria-label="Four pilots flying from one starting state. C exits horizontally. D is still airborne at the time limit."><source src="../../../../media/2026/12/rocket/grid.mp4" type="video/mp4"></video><figcaption>Same start as the cockpit film. A and B above, an untuned A2C baseline (C) below left and D below right. I’ve held each final frame so you can see who’s still flying.</figcaption></figure>

Pilot D is a linear PPO policy with just 36 weights and biases mapping the eight inputs straight to four action scores, trained on the standard reward. On all 300 test flights, it hovered nervously until the 20-second simulator clock ran out. Neither foot ever touched the Moon.

It is tempting to tell a clever AI-safety story about Pilot D "gaming" my safety benchmark. In reality, that one is entirely on me: D never saw crash rate during training. I invented a sloppy evaluation KPI afterwards that gave a textbook landing and a 20-second refusal to land the exact same gold star. In real deployments, we manage to produce misleading safety leaderboards all by ourselves, without needing a clever optimiser to trick us.

<h2 id="next-flight">Taking off the training wheels</h2>

Step back and look at how easy I made this problem. One agent. Eight clean, noiseless numbers. Deterministic test physics. And crucially, a **dense reward function**: a constant running commentary nudging the pilot every fiftieth of a second for drifting closer, slowing down, and levelling out.

Even in that cosy laboratory, changing one line in the reward rippled backwards through credit assignment, got swamped by seed and checkpoint variance, ran straight into a 15% sensor bug, and showed how easily a headline score can part company from the behaviour you actually want.

That is a useful baseline to carry forward as this diary scales up toward trickier games and, eventually, multi-agent worlds where the other players are learning right alongside you.

Before adding a second agent, though, there is one huge crutch left to kick away: **the running commentary.** In Episode 2, I want to see what happens when you switch off the step-by-step hints, when the environment stays silent until the very end, and the agent has to figure out which choices mattered from sparse rewards alone.

<details class="notebook"><summary>Lab notes, sources and flight records</summary>
<p>I ran Gymnasium 1.2.3’s <a href="https://github.com/Farama-Foundation/Gymnasium/blob/v1.2.3/gymnasium/envs/box2d/lunar_lander.py">LunarLander-v3</a> on CPU with Box2D 2.3.10 and PyTorch 2.9.1. Discrete actions, standard physics, wind off. A separate calibration run preceded the 12 training runs. I kept the last checkpoint for every test.</p>
<p>I required every contact point on both legs to fall inside the closed interval [8, 12] at intact settlement. I counted engine firings as a proxy for fuel use. For B I refunded only charges the game actually deducted. A crash or settlement overwrites the last reward.</p>
<p>A and B each had an actor with two hidden layers of 64 units and 4,996 parameters, plus a separate critic. I divided rewards by 100 for training. For the worked example I used worker 0, step 0, seed 29.</p>
<p>I standardised across the full rollout before splitting it into minibatches. The clipping example covers the policy term. I also included an entropy bonus in the actor update.</p>
<table><thead><tr><th>Worked update</th><th>Calculation</th></tr></thead><tbody><tr><td>TD error</td><td>0.02587 + 0.99 × 0.34518 − 0.34925</td></tr><tr><td>Weight per further step</td><td>0.99 × 0.95</td></tr></tbody></table>
<p>On the 89 matched starts where both pilots landed cleanly, B still averaged about 36 extra main-engine steps. That comparison selects on the outcome. Seed 11 supplied 53 of those pairs and seed 29 supplied four.</p>
<p>I included C, a single untuned synchronous A2C configuration, for context in the grid and the full results.</p>
<p>I used <a href="https://marl-book.com/">Albrecht, Christianos and Schäfer</a> for the reinforcement learning and actor-critic background, <a href="https://arxiv.org/abs/1707.06347">Schulman et al.</a> for PPO and <a href="https://openreview.net/pdf/d081f8523dc15ba0d3dfe5ec102ca44a3d6437f5.pdf#page=22">Teoh et al.</a> for the reward breakdown. The comparison here is my own.</p>
<p>Flights 01 and 02 are A and B respectively in both pairs of numbered flights. I chose the examples from the test recordings to illustrate the retrospective score check. The cockpit and four-way comparison use a separate start I fixed in advance, seed 29 on reset 3000. I replayed the recorded commands and checked the rendered trajectories against the saved states and rewards.</p>
<p><a href="../../../../media/2026/12/rocket/matched.csv">All 300 matched pairs</a> · <a href="../../../../media/2026/12/rocket/paired.csv">Differences by seed</a> · <a href="../../../../media/2026/12/rocket/duty.csv">Engine use per step</a> · <a href="../../../../media/2026/12/rocket/learning.svg">Learning curves</a> · <a href="../../../../media/2026/12/rocket/curves.csv">Curve data</a></p>
<figure><a href="../../../../media/2026/12/rocket/outcomes.svg"><img src="../../../../media/2026/12/rocket/outcomes.svg" alt="Counts per 100 test flights for all 12 networks. A and B land with varying success. Every C flight exits or times out and every D flight times out."></a><figcaption>Each row is one trained network. “Other” means the craft settled intact but missed the landing criterion. <a href="../../../../media/2026/12/rocket/seeds.csv">All twelve runs</a></figcaption></figure>
</details>

<script defer src="../../../../media/2026/12/rocket/flight.js"></script>
