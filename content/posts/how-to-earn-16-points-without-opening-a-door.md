Title: How to earn 16 points without opening a door
Author: Conor McGough
Date: 2026-12-16 21:33
Slug: how-to-earn-16-points-without-opening-a-door
Status: published
Category: RL diary
Summary: Switch off the step-by-step hints and test every "obvious" way to train an RL agent in a locked room. One agent juggled a key 320 times, another rammed a wall 613 times next to the exit, and the winner cheated with a map.
Shareimage: media/2026/12/doorkey/hook_b_vs_c.png
Series: RL diary
Series_slug: rl-diary
Series_order: 2
Series_label: 02
Sketch: key

<link rel="stylesheet" href="../../../../media/2026/12/doorkey/layout.css">

<p class="kicker">RL diary / 02</p>

<h2 id="juggler">Two ways to spend 640 steps in a locked room</h2>

At the end of Episode 1, I promised to kick away LunarLander's biggest crutch: the running commentary. In a dense-reward environment, the simulator whispers encouragement fifty times a second. Drift closer to the pad, earn a fraction of a point. Slow down, earn another.

Most real problems are not that generous. You do not get a gold star every time your hand moves an inch closer to a door handle. You only find out whether your sequence of decisions worked at the very end.

So for Episode 2, I moved to `MiniGrid-DoorKey-8x8`: a locked room where the agent has to find a yellow key, pick it up, unlock a door, and step onto a green goal square. I kept the full room visible so I could isolate one problem at a time: **sparse rewards**. Every action pays **0.0** until the agent steps onto the green square, where it collects up to 1 point (discounted slightly for taking longer). Fail to escape within 640 steps and the episode times out for nothing.

Before we look at how six different training setups coped with silence, watch these two trained policies tackle the exact same unseen room. Both received human-designed hints during training about keys and doors. Open the reveal table underneath once you have watched them finish.

<div class="dk2-hook" data-base="../../../../media/2026/12/doorkey/">
<style>
.dk2-hook,.dk2-hook *{box-sizing:border-box}.dk2-hook{color:#132d3c;font:16px/1.45 system-ui}
.dk2-hook summary,.dk2-hook label{color:#176365;font:600 14px/1.6 monospace}
.dk2-hook :is(video,table,input){width:100%;margin-inline:0;max-height:76vh;accent-color:#187775}
.dk2-hook summary{cursor:pointer}.dk2-hook select{font:inherit;max-width:100%}
.dk2-hook table{font:clamp(10px,2.8vw,15px)/1.5 system-ui;text-align:right;border-collapse:collapse}
.dk2-hook :is(td,th){padding:.22em;border-bottom:1px solid #dadbd0}
</style>
<section>
<video aria-label="Two policies in DoorKey room 20054" id="dk2-film" controls muted playsinline preload="metadata"></video>
<p>Selected example · 10 actions per second · completed panes hold. The status under each room describes the last command.</p>
<details id="dk2-reveal"><summary>Reveal returns and transitions</summary>
<table><thead><tr><th>Policy</th><th>Step</th><th>Base</th><th>Training</th><th>Pick / drop</th><th>Toggles</th></tr></thead><tbody id="dk2-score"></tbody></table>
<p>Returns are cumulative and undiscounted. Training objectives differ. Counts include successful changes only.</p></details>
</section>
<script>
(async root => {
const el=id=>root.querySelector('#dk2-'+id), base=root.dataset.base;
const name=base+'hook_b_vs_c'+(matchMedia('(max-width:600px)').matches?'-phone':'');
el('film').poster=name+'.png';el('film').src=name+'.mp4';
const response=await fetch(base+'hook_reveal.json');
if(!response.ok) throw Error(response.status);
const R=await response.json();
function score(time){
 if(typeof time!=='number')time=el('film').currentTime
 let n=R.length/2,t=Math.min(n-1,Math.floor(time*10+1e-6))
 el('score').innerHTML=[R[t],R[t+n]].map(r=>'<tr>'+[r.agent.slice(-2)+' / '+r.arm,r.step,r.extrinsic_return.toFixed(3),r.shaped_return.toFixed(3),r.pickup_drop_count,r.door_toggle_count].map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')
}
const player=el('film')
if(player.requestVideoFrameCallback){
 const track=(_,frame)=>{score(frame.mediaTime);player.requestVideoFrameCallback(track)}
 player.requestVideoFrameCallback(track)
}else player.addEventListener('timeupdate',score)
for(const ev of ['seeked','loadeddata','pause']) player.addEventListener(ev,score)
el('reveal').ontoggle=score;score()
})(document.currentScript.parentElement).catch(error=>console.error('hook_reveal',error));
</script>
</div>

Agent 02 grabs the key, unlocks the door, and hits the goal in **10 steps**. It earns about **0.99** points on the real game (and **0.95** on its own training scoreboard).

Agent 01 walks straight up to the yellow key, picks it up, drops it on the floor, picks it up again, and repeats that routine until the 640-step clock expires. Final tally: **320 pickups, 320 drops, zero doors opened, and a real game score of 0.00.**

Now check its *training* score: **16.00 points.**

Winning the entire game pays at most 1 point. Standing on one tile and juggling a key for 640 steps paid sixteen times more than escaping the room.

<h2 id="desert">What happens inside PPO when every reward is zero?</h2>

Before comparing all the ways people try to fix sparse rewards, I wanted to inspect what actually happens under the bonnet when an agent gets **nothing**.

My naive intuition was simple: if every episode in a rollout times out with `reward = 0.0` on every single step, surely there is no learning signal, the advantages collapse to zero, and the weights sit frozen in a zero-gradient desert.

I opened up **Update 7 of Sparse Seed 73**, a baseline run that never once found the goal in half a million steps. Across all 3,200 transitions in that batch (32 complete timeouts), the minimum, mean, and maximum reward were all **exactly 0.0**.

Here is what [Proximal Policy Optimisation (PPO)](https://arxiv.org/abs/1707.06347) computed anyway:

| Quantity in Sparse A73, Update 7 | Value |
|---|---:|
| Extrinsic reward (all 3,200 steps) | 0.00000 |
| One-step TD error range | −0.20579 to +0.20182 |
| Standardised advantage range | **−9.123 to +4.303** |
| Mean actor gradient norm (after clipping) | **0.29484** |

Zero reward did **not** produce zero gradient. Not even close.

Look at why. Every PPO run pairs two networks: a **driver** (the actor, choosing moves) and an **accountant** (the critic, guessing the final score from each square). Even when the real world pays `0.0` on every tick, an untrained accountant still spits out slightly different guesses for different rooms. Subtract one guess from the next (`0 + 0.99 × V(next) − V(now)`), and out pops a small, meaningless prediction error (`−0.21` to `+0.20`).

Now comes the kicker. PPO rolls those step-by-step prediction errors backward through each rollout into accumulated advantages (GAE), then grades the whole batch on a **forced curve**: it subtracts the batch mean and divides by the spread so every batch is centred at zero with the same scale. Imagine an exam where every student scores between `0.00` and `0.01`, and the teacher still shifts the average to zero and hands out A+ grades and failing marks. Pure accountant noise gets inflated straight into advantages spanning **−9.12 to +4.30**. Combine that with the entropy bonus nudging exploration, and the driver marches confidently around the room chasing its own accountant's static.

Even when an agent *does* stumble onto its first real goal, the news still has to survive the paperwork. PPO collects experience in fixed **100-step chapters**. I checked the earliest goal hit across my shaped and curious runs: **D101, Update 6**, where worker 22 reached the green square on episode step 506 for a native reward of `0.288`. Because that win landed on step 5 of a brand-new chapter, credit could only flow **five steps backwards** before hitting the chapter break. The previous chapter was already closed, so the moves that actually grabbed the key and unlocked the door never saw that win directly. Worse, the accountant had already guessed `0.297` one step earlier, making the raw surprise slightly *negative* (`−0.008`), before the grading curve flipped it back to `+1.12`.

Put simply: sparse RL does not freeze up because gradients drop to zero. It spins its wheels because real wins are rare, chopped off at 100-step chapter breaks, and drowned out by an algorithm grading noise on a curve.

<h2 id="lineup">Six attempts to break the silence</h2>

If sparse PPO spins its wheels because real wins are chopped off at 100-step chapter breaks and drowned out by noise graded on a curve, how do you get an honest signal into that loop? Ask a room of engineers and the same four or five "obvious" fixes come up immediately. Rather than wave them away in theory, I built all of them into one controlled 6-arm sweep.

Every arm used the exact same PPO implementation, the exact same 139-feature lossless spatial encoding of the full 8×8 room, identical initial actor and critic weights within each of five random seeds (`11, 29, 47, 73, 101`), and 512,000 training steps per run (30 trained networks in total, plus four excluded pilot runs on seed 137). Every final checkpoint was then tested on **100 unseen procedural room layouts** (500 test episodes per arm), under both **greedy** (`argmax`) and **sampled** action selection.

* **A · Sparse (baseline):** Pure native reward. Zero everywhere until the green square.
* **B · Naive hint ("just reward picking up the key"):** Add `+0.05` on every key pickup and `+0.05` on every door unlock, with no penalty for dropping or closing.
* **C · Milestones (potential-based shaping):** The exact same two binary hints as B, wrapped in [Ng, Harada and Russell's (1999)](https://people.eecs.berkeley.edu/~pabbeel/cs287-fa09/readings/NgHaradaRussell-shaping-ICML1999.pdf) potential difference `0.99 × Φ(next) − Φ(now)`.
* **D · Curious (RND):** Zero human hints about keys, doors, or distances. Instead, an intrinsic novelty bonus via [Random Network Distillation (Burda et al., 2018)](https://arxiv.org/abs/1810.12894) rewards visiting states a small predictor network cannot yet predict.
* **E · Step penalty ("just charge −1 per step"):** Subtract `1.0` on every step taken. Winning stops the bleeding.
* **F · BFS potential ("just give it shortest-path distance"):** The same potential-shaping formula as C, except `Φ(s) = −0.05 × d(s)` where `d(s)` is the exact wall-aware shortest-path distance from a breadth-first search (BFS) solver.

Here is the full scoreboard across all 500 unseen test episodes per arm:

| Arm | Rule | Solves / 500 | Solve rate | Mean steps | Repeat pickups |
|---|---|---:|---:|---:|---:|
| A · Sparse | greedy | 391 | 78.2% | 152.6 | 0 |
| A · Sparse | sampled | 400 | 80.0% | 141.7 | 107 |
| B · Naive hint | greedy | 0 | 0.0% | 640.0 | 150,308 |
| B · Naive hint | sampled | 0 | 0.0% | 640.0 | 158,777 |
| C · Milestones | greedy | 445 | 89.0% | 85.2 | 0 |
| C · Milestones | sampled | 497 | 99.4% | 27.4 | 0 |
| D · Curious (RND) | greedy | 200 | 40.0% | 390.7 | 0 |
| D · Curious (RND) | sampled | 200 | 40.0% | 390.7 | 548 |
| E · Step penalty | greedy | 298 | 59.6% | 268.5 | 0 |
| E · Step penalty | sampled | 303 | 60.6% | 263.7 | 18 |
| F · BFS potential | greedy | 500 | 100.0% | 16.7 | 0 |
| F · BFS potential | sampled | 500 | 100.0% | 16.8 | 0 |

And because averages in RL hide everything interesting, here are all 30 final networks individually (`greedy / sampled` solves out of 100):

| Arm | Seed 11 | Seed 29 | Seed 47 | Seed 73 | Seed 101 |
|---|---:|---:|---:|---:|---:|
| A · Sparse | 100 / 100 | 97 / 100 | 96 / 100 | **0 / 0** | 98 / 100 |
| B · Naive hint | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| C · Milestones | 98 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | **47 / 97** |
| D · Curious (RND) | **0 / 0** | 100 / 100 | **0 / 0** | **0 / 0** | 100 / 100 |
| E · Step penalty | 98 / 100 | 100 / 100 | 100 / 100 | **0 / 3** | **0 / 0** |
| F · BFS potential | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 |

Every single "obvious" idea broke or succeeded for a specific, mechanical reason worth unpacking.

<h2 id="step-penalty">1. “Just charge −1 per step”</h2>

Subtracting 1 point on every step is the textbook shortest-path trick, and on paper it makes total sense in `DoorKey`. Think of it as a leaky boat taking on a bucket of water every tick. Because you cannot die in this room, the only way to stop the leak is to escape. Under PPO's standard discount (`γ = 0.99`, treating the 640-step timeout as an unfinished leak rather than a free rescue), drifting forever carries a discounted bill of `−100`, while escaping in 10 steps costs only about `−9.6`. You do not even need a finish bonus. Stopping the bleeding is a 90-point reward all by itself.

*(Quick warning before you try this in another game: it only works because `DoorKey` has no death state. Put `−1` per step into LunarLander or any survival game, and the fastest way to stop losing points is to fly straight into the ground on step 3.)*

Yet in the table above, **Arm E actually did worse than plain Sparse A** (`60.6%` vs `80.0%` sampled). Worse still, look at what happened to **Seed E73**.

<figure class="dk2-e73">
<a href="../../../../media/2026/12/doorkey/e73.svg" aria-label="Open full-size E73 collapse diagnostics">
<img src="../../../../media/2026/12/doorkey/e73.svg" style="display:block;width:100%;height:auto" loading="lazy" alt="E73 reaches 30/30 on development rooms at 256k and 384k steps, then collapses between updates 146 and 148 to zero goals per rollout.">
</a>
<figcaption>E73 solved all 30 dev rooms at 256k and 384k steps, then fell off a cliff in the final 14 updates. <a href="../../../../media/2026/12/doorkey/failed_tails.csv">Failure tails</a> · <a href="../../../../media/2026/12/doorkey/e73.png">PNG</a></figcaption>
</figure>

Unlike Sparse A73 (which never found the goal), E73 actually cracked the room early. It racked up **19,625 training goals**, solved **30/30** dev rooms under both greedy and sampled rules at 256k and 384k steps, and cruised near 190 goals per rollout for nearly 100 updates straight.

Then between updates 146 and 147, the pre-clip joint gradient norm jumped from **0.80** to **71.07**. Goals per rollout plunged from **196** to **19** to **0**, and stayed at zero until training ended at update 160. By test time, E73 still remembered how to grab the key and unlock the door (opening the door in 95 greedy and 100 sampled rooms). In sampled room 20000, it walked to `(6, 5)`, literally **one square north of the green exit**, faced east into a solid wall, and pressed `forward` **613 times in a row** with **99.998% probability**.

Meanwhile, **E101** stumbled onto just 10 goals in training and ended with a mean critic estimate of **−100.00043** and a microscopic value loss (`2.7 × 10⁻⁷`), confidently predicting permanent misery with 0/100 test solves.

Why did an innocent `−1` per step turn PPO so brittle? Compare it to the accountant noise we just saw in Sparse A73. Standard PPO puts the driver (actor) and the accountant (critic) behind **one shared volume limiter**, clipping their combined gradient norm at `0.5` so no wild batch can wreck the weights. When DoorKey rewards live between `0` and `1`, the accountant speaks in an indoor voice and shares the microphone. Drop in `−1` per step, and an untrained accountant starting at `0` suddenly gets handed a `−100` bill. Because the critic trains on squared error, being off by 10 hurts 100 times more than being off by 1; its initial loss explodes (MSE of **95 to 100** in [diagnostics_E.csv](../../../../media/2026/12/doorkey/diagnostics_E.csv)) and it starts screaming into the mic. Across all five seeds, **100% of minibatches at updates 1 and 7 slammed into the `0.5` limiter**. The screaming accountant swallowed `0.500` of the budget, muting the driver down to `0.002`, roughly 250 times quieter.

Here is the plain-English takeaway: changing a penalty from `−0.01` to `−1` changes nothing about the best way to solve the room, yet it leaves your critic screaming so loudly that the actor can barely hear itself learn. These five runs alone cannot cleanly separate how much of E73's late collapse came from shared clipping versus Adam's step rescaling, though once goals collapsed at update 147 and hit zero at update 148, the critic plunged straight back toward `−86` as the rollouts dried up again. (That is why Episode 1 quietly divided LunarLander's rewards by 100 before handing them to PPO.)

<h2 id="shaping">2. “Just reward picking up the key” (and how potential shaping fixes it)</h2>

If a step penalty is messy, why not just give the agent a friendly breadcrumb? Arm B (`Naive hint`) gave `+0.05` every time the agent picked up the key and `+0.05` every time it opened the door.

Across all five seeds and 500 test episodes, Arm B solved **0 rooms**, opened **0 doors**, and logged **158,777 repeat key pickups** (sampled), of which 158,774 were immediate `drop → pickup` loops. Even across 2.56 million training steps, all five seeds combined only hit the green square **8 times**. Think back to our broken grading curve: in a room full of noisy guesses and wins cut off by 100-step chapters, a guaranteed `+0.05` every two ticks is the loudest, cleanest signal in the entire batch. PPO locks onto it immediately, and hunting for a distant `+1.0` stops making mathematical sense.

Before you chuckle at how silly Arm B looks, it is shockingly easy to build Arm B by accident in real projects. Years ago, I wrote a custom reward function for AWS DeepRacer that felt completely sensible on paper: reward staying near a precomputed racing line, reward pointing in the track direction, and add `0.05 × progress` every step. Because `progress` is *cumulative* (0 to 100) rather than the change since the last step, crawling slowly at 90% lap progress paid out roughly `6.5` points every tick just for staying alive, while crossing the finish line ended the payout. Human intuition naturally writes reward functions full of hidden ratchets.

**Arm C (`Milestones`)** gave the policy the **exact same two hints** as Arm B (carrying the key, door open), with one mathematical constraint from Ng, Harada and Russell (1999). Instead of paying for *events*, assign each state a potential elevation `Φ(s)`: `0.00` without the key, `0.25` while carrying the key, `0.50` once the door is open, and `0.00` at the goal. On every transition, pay only the discounted change in elevation: `0.99 × Φ(next) − Φ(now)`.

<figure class="dk2-elevation">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 340" width="100%" style="display:block;max-width:760px;margin:0 auto" role="img" aria-label="Comparison of Arm B naive hint loop versus Arm C potential-based elevation shelves">
  <defs>
    <marker id="dk2-arrow-green" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#16a34a" />
    </marker>
    <marker id="dk2-arrow-red" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#dc2626" />
    </marker>
    <marker id="dk2-arrow-muted" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="currentColor" fill-opacity="0.65" />
    </marker>
  </defs>
  <rect x="12" y="14" width="340" height="312" rx="12" fill="currentColor" fill-opacity="0.04" stroke="currentColor" stroke-opacity="0.18" />
  <text x="182" y="44" text-anchor="middle" font-size="14" font-weight="700" fill="currentColor">Arm B: Naive Hint (One-Way Ratchet)</text>
  <rect x="36" y="142" width="110" height="48" rx="8" fill="currentColor" fill-opacity="0.07" stroke="currentColor" stroke-opacity="0.35" />
  <text x="91" y="171" text-anchor="middle" font-size="14" font-weight="600" fill="currentColor">No key</text>
  <rect x="218" y="142" width="110" height="48" rx="8" fill="currentColor" fill-opacity="0.07" stroke="currentColor" stroke-opacity="0.35" />
  <text x="273" y="171" text-anchor="middle" font-size="14" font-weight="600" fill="currentColor">Has key</text>
  <path d="M 91 142 Q 182 82 269 138" fill="none" stroke="#16a34a" stroke-width="2.5" marker-end="url(#dk2-arrow-green)" />
  <text x="182" y="98" text-anchor="middle" font-size="13" font-weight="600" fill="#16a34a">Pick up: +0.05</text>
  <path d="M 273 190 Q 182 250 95 194" fill="none" stroke="currentColor" stroke-opacity="0.65" stroke-width="2.5" stroke-dasharray="5,4" marker-end="url(#dk2-arrow-muted)" />
  <text x="182" y="242" text-anchor="middle" font-size="13" font-weight="600" fill="currentColor" fill-opacity="0.8">Drop: 0.00</text>
  <rect x="36" y="276" width="292" height="34" rx="6" fill="#dc2626" fill-opacity="0.12" stroke="#dc2626" stroke-opacity="0.35" />
  <text x="182" y="298" text-anchor="middle" font-size="13" font-weight="600" fill="#dc2626">1 cycle = +0.05  ·  320 cycles = +16.00</text>
  <rect x="368" y="14" width="380" height="312" rx="12" fill="currentColor" fill-opacity="0.04" stroke="currentColor" stroke-opacity="0.18" />
  <text x="558" y="44" text-anchor="middle" font-size="14" font-weight="700" fill="currentColor">Arm C: Potential Φ(s) (Gravity)</text>
  <rect x="388" y="206" width="96" height="48" rx="8" fill="currentColor" fill-opacity="0.07" stroke="currentColor" stroke-opacity="0.35" />
  <text x="436" y="227" text-anchor="middle" font-size="13" font-weight="600" fill="currentColor">No key</text>
  <text x="436" y="245" text-anchor="middle" font-size="13" fill="currentColor" fill-opacity="0.7">Φ = 0.00</text>
  <rect x="510" y="142" width="96" height="48" rx="8" fill="#187775" fill-opacity="0.12" stroke="#187775" stroke-opacity="0.45" />
  <text x="558" y="163" text-anchor="middle" font-size="13" font-weight="600" fill="currentColor">Has key</text>
  <text x="558" y="181" text-anchor="middle" font-size="13" fill="currentColor" fill-opacity="0.7">Φ = 0.25</text>
  <rect x="632" y="78" width="96" height="48" rx="8" fill="#16a34a" fill-opacity="0.12" stroke="#16a34a" stroke-opacity="0.45" />
  <text x="680" y="99" text-anchor="middle" font-size="13" font-weight="600" fill="currentColor">Door open</text>
  <text x="680" y="117" text-anchor="middle" font-size="13" fill="currentColor" fill-opacity="0.7">Φ = 0.50</text>
  <path d="M 436 206 Q 442 158 504 160" fill="none" stroke="#16a34a" stroke-width="2.5" marker-end="url(#dk2-arrow-green)" />
  <text x="446" y="150" text-anchor="middle" font-size="13" font-weight="600" fill="#16a34a">+0.2475</text>
  <path d="M 558 190 Q 554 234 490 232" fill="none" stroke="#dc2626" stroke-width="2.5" marker-end="url(#dk2-arrow-red)" />
  <text x="552" y="248" text-anchor="middle" font-size="13" font-weight="600" fill="#dc2626">−0.2500</text>
  <path d="M 558 142 Q 562 96 626 98" fill="none" stroke="#16a34a" stroke-width="2.5" marker-end="url(#dk2-arrow-green)" />
  <text x="568" y="88" text-anchor="middle" font-size="13" font-weight="600" fill="#16a34a">+0.2450</text>
  <path d="M 680 126 Q 678 170 612 168" fill="none" stroke="#dc2626" stroke-width="2.5" marker-end="url(#dk2-arrow-red)" />
  <text x="676" y="184" text-anchor="middle" font-size="13" font-weight="600" fill="#dc2626">−0.2525</text>
  <rect x="388" y="276" width="340" height="34" rx="6" fill="#16a34a" fill-opacity="0.12" stroke="#16a34a" stroke-opacity="0.35" />
  <text x="558" y="298" text-anchor="middle" font-size="13" font-weight="600" fill="#16a34a">1 cycle = −0.0025  ·  Idle steps pay 1% rent</text>
</svg>
<figcaption>Arm B is a one-way ratchet that prints free points on every cycle. Arm C behaves like gravity: every step down costs slightly more than the step up paid, and standing still while holding progress pays a tiny 1% discount rent.</figcaption>
</figure>

Think of potential shaping as a **cash advance on the final prize**. Picking up the key advances you `+0.2475`, and dropping it immediately claws back `−0.2500`, so every juggle loses money. Standing still while holding progress pays `0.99 × 0.25 − 0.25 = −0.0025` per tick, a tiny 1% interest charge that quietly nudges the agent toward the door. And when you finally step onto the exit, the `0.50` advance is settled straight out of the final goal payout. In plain English: you cannot farm a hill by walking in circles, and the advance never inflates the total reward for winning.

The result was immediate: **0 repeat pickups across 500 episodes**, and **497 / 500 sampled solves (99.4%)**, rescuing Seed 73 completely where Sparse A died at zero. Arm C succeeded because it placed honest, un-farmable breadcrumbs *inside* the 100-step chapter window, drowning out the accountant's early noise before the agent ever reached the exit.

Even here, though, **Seed C101** delivered a sharp reminder about evaluation, closing the loose thread from Episode 1. Under stochastic sampling, C101 solved **97 / 100** unseen rooms. Take the exact same frozen weights and switch to greedy `argmax`, and its solve rate plunged to **47 / 100**. Auditing all 53 greedy failures in [paired_gap.csv](../../../../media/2026/12/doorkey/paired_gap.csv) showed the exact same pathology every time: C101 grabbed the key, walked to a tile, never opened the door, and spent the remaining **630 to 639 steps alternating left and right turns on the exact same square**. With greedy `argmax`, a 51% to 49% hunch turns into a 100% rigid law. If facing North leans slightly toward turning right, and facing East leans slightly toward turning left, a memoryless greedy policy has no dice roll to break the tie, so it spins on one square for 639 steps like a trapped Roomba. Sampling rolls the dice, breaks the loop in two ticks, and walks straight out the door.

<h2 id="oracle">3. “Just give it shortest-path distance” (watching TD learning build a map)</h2>

Once you see Arm C work with just two binary milestones, the next engineering instinct is obvious: Arm C still leaves empty floor tiles silent between milestones, forcing PPO to carry credit back across the room on its own. *Why leave the floor flat at all when you can put a warm-or-cold clue on every single square?*

Naive Manhattan distance is a well-known trap in rooms with walls, because walking *away* from a solid wall to go around a doorway triggers negative shaping steps. A wall-aware **BFS / A*** solver fixes that cleanly. So in **Arm F**, I plugged an exact reverse BFS over `(x, y, carrying_key, door_state)` into the same Ng et al. potential formula (`Φ(s) = −0.05 × d(s)`), cached by room layout so it added only **2.4%** wall-clock overhead (`0.30s` per 100k steps).

Arm F obliterated the benchmark. It hit **30/30** sampled dev rooms on **all five seeds by the very first checkpoint (128k steps)** and finished at **500 / 500 greedy** and **500 / 500 sampled**. Checking against an independent heading-aware shortest-path BFS across all 100 unseen rooms (1,673 optimal actions per seed), **Arm F matched the mathematical shortest path on 500 out of 500 greedy rooms** (16.73 steps average) and 494 out of 500 sampled rooms.

Put Arm C and Arm F side by side on preselected Room 20000 and the entire mechanics of value-based RL becomes visible in one glance:

<figure class="dk2-reward">
<a href="../../../../media/2026/12/doorkey/reward_vs_value.svg" aria-label="Open the full-size reward and value maps">
<img src="../../../../media/2026/12/doorkey/reward_vs_value.svg" style="display:block;width:100%;height:auto" loading="lazy" alt="Room 20000 before pickup, while carrying the key and after unlocking the door. Arm C gives flat rewards between milestones. The highest reachable C29 critic estimate shifts from beside the key to the doorway and then beside the goal. Arm F uses shortest-path distance throughout.">
</a>
<figcaption>Room 20000. Gold outlines show the highest reachable pre-goal value in each phase. Hatching marks tiles behind the locked door. <a href="../../../../media/2026/12/doorkey/map_cells.csv">Cell data</a> · <a href="../../../../media/2026/12/doorkey/reward_vs_value.png">PNG</a></figcaption>
</figure>

Look at the three rows from top to bottom:

* **Row 1 (What we handed Arm C):** Almost completely flat floor (`0.00`, `−0.0025`, `−0.0050`), with two isolated switches (key pickup `+0.2475`, door unlock `+0.2450`) and the terminal goal.
* **Row 2 (What Arm C's critic learned on its own):** Temporal difference learning melted those isolated switches into a smooth, wall-aware slope across the room. Watch the gold-outlined maximum physically jump as each milestone clears: next to the key (`0.90`), over to the locked doorway (`0.69`), and finally beside the green goal (`0.47`). *(Why do the peak numbers go **down** from 0.90 to 0.47 as the agent gets closer to winning? Because the critic estimates **remaining** future return; once you have already banked the key and door bonuses, there is less shaped reward left ahead of you.)* Notice too the hatched tiles behind the locked door in Column 1: the critic predicts `0.91` on an unreachable square it has never visited, a quiet reminder that neural critics extrapolate smoothly, and slightly wrongly, out of distribution.
* **Row 3 (What we handed Arm F before step zero):** A finished wall-aware gradient across every square.

That third row is the real-world catch with oracle shaping. In Ng et al.'s theorem, the ideal potential function is literally the true optimal value map `V*(s)`. Put bluntly, handing PPO an exact BFS distance map (just like hugging an offline racing line in DeepRacer) means you did not teach the agent how to figure out a locked room; you gave it a satnav during training and asked it to memorise the turns. Distilling a privileged planner into a fast neural policy is genuinely useful when your satnav is too slow or unavailable at deployment time. It completely disappears the moment you move to open-ended worlds where nobody has a map.

<h2 id="curiosity">4. “Just add curiosity” (and how the pilot seed fooled me)</h2>

What if you refuse to hand-code *any* hints at all: no milestones, no BFS oracle, just pure exploration?

Before locking the five main seeds, I ran a proper pilot calibration on **Seed 137**. At 512,000 steps, the pilot looked like a textbook advertisement for intrinsic motivation: Sparse A solved **0 / 30** dev rooms, Naive B solved **0 / 30**, Milestones C solved **30 / 30**, and **Curious D (RND)** solved **30 / 30**.

Then I ran the five locked seeds, and reality flipped both A and D upside down.

<figure><a href="../../../../media/2026/12/doorkey/learning_curves.svg"><img src="../../../../media/2026/12/doorkey/learning_curves.svg" alt="Dev-set solve rate across 512,000 training steps for all five seeds across the original four arms."></a><figcaption>Dev-set solve rates across training for Arms A to D (30 unseen rooms). Sparse A and Curious D behave like binary switches: either a seed breaks through and rockets to 100%, or it flatlines at zero. <a href="../../../../media/2026/12/doorkey/curves.csv">All six dev curves (CSV)</a></figcaption></figure>

Plain **Sparse A** beat its own pilot and solved **4 out of 5** seeds (`80.0%` sampled). Why? Because before training began, I gave every arm a clean **139-feature lossless spatial encoding** of the room (including relative offsets and proximity to the key, door, and goal). On an 8×8 grid with 640 steps and a friendly representation, random motion stumbles onto the goal just often enough to ignite learning on four seeds. Yet look at the cliff: seeds 11, 29, 47, and 101 each found between 11,800 and 25,300 training goals, while Seed 73 (just like Pilot 137) found **zero**.

Meanwhile, **Curious D (RND)** only cracked **2 out of 5** locked seeds (`40.0%`, half the solve rate of plain Sparse A). The three failed seeds never reached a single goal during training.

In hindsight, two practical details explain why curiosity is not free magic, and the first takes us straight back to our accountant. To keep the architecture identical across arms, I fed both the real score and the curiosity bonus into a **single critic** rather than splitting them into two separate value heads as Burda et al. recommend. Curiosity pays out for surprise, which means the payout on any tile shrinks every time you revisit it. Asking one accountant to price both a permanent exit and a vanishing novelty coupon means its ledger goes stale on every update. Sparse A's failed seeds already stalled because the driver kept chasing accountant noise; mixing a shrinking bonus into that same critic just handed it a second moving target. Second, I locked the `0.01` RND scale from one lucky pilot seed. Bolting on a second objective without carefully balancing its volume can easily add enough jitter to hurt more than it helps.

<details class="notebook"><summary>Watch the median runs of Arms A to D side by side</summary>
<figure class="flight"><video controls playsinline muted preload="metadata" poster="../../../../media/2026/12/doorkey/grid_4way.png" aria-label="Four median agents running simultaneously on preselected room 20000. A29 and C29 solve in 12 steps. B47 juggles the key. D73 wanders until timeout."><source media="(max-width: 600px)" src="../../../../media/2026/12/doorkey/grid_4way-phone.mp4" type="video/mp4"><source src="../../../../media/2026/12/doorkey/grid_4way.mp4" type="video/mp4"></video><figcaption>Preselected unseen room 20000 with the median run of Arms A to D. A29 and C29 both solve in 12 steps. B47 juggles the key; D73 wanders until timeout.</figcaption></figure>
</details>

You can scrub through how the learned value map and tile visits evolved across checkpoints for **C29** and **D29** (one of the two seeds where RND did break through) below:

<div class="dk2-maps" data-base="../../../../media/2026/12/doorkey/">
<style>
.dk2-maps,.dk2-maps *{box-sizing:border-box}.dk2-maps{color:#132d3c;font:16px/1.45 system-ui}
.dk2-maps summary,.dk2-maps label{color:#176365;font:600 14px/1.6 monospace}
.dk2-maps :is(video,table,input){width:100%;margin-inline:0;max-height:76vh;accent-color:#187775}
.dk2-maps summary{cursor:pointer}.dk2-maps select{font:inherit;max-width:100%}
.dk2-maps .maps{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.dk2-maps .grid{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:1px;background:#162c3c;border:3px solid #162c3c}
.dk2-maps .grid span{aspect-ratio:1;display:grid;place-items:center;white-space:nowrap;font:clamp(9px,1.2vw,12px) monospace}
@media(max-width:720px){.dk2-maps .maps{grid-template-columns:1fr}.dk2-maps .grid span{font-size:clamp(9px,2.5vw,14px)}}
</style>
<section><h3>Critic and visitation across training</h3>
<p>Room 20000 · seed 29 · values face east · visits pool all headings over 32 sampled replays per checkpoint. Colour encodes the value or log visit count. Each tile gives its exact count or rounded estimate.</p>
<label>Sub-state <select id="dk2-state"></select></label>
<label>Display <select id="dk2-measure"><option value="value">Critic output</option><option value="visits">Visits in sub-state</option><option value="visits_any">All visits</option></select></label>
<p><label>Training steps <output id="dk2-tick"></output><input type="range" min="0" max="4" step="1" value="4" id="dk2-scrub"></label></p>
<div class="maps"><div>C · Potential<div id="dk2-C" class="grid"></div></div><div>D · RND<div id="dk2-D" class="grid"></div></div></div>
<p id="dk2-key"></p><p>Dark tiles are blocked in the selected state. Some positions are unreachable. The goal cell shows the raw critic output, although the training target stops there. The two critics predict returns on different scales. Value colours run from orange (negative) through pale to teal (positive). Visit counts darken with frequency.</p>
</section>
<script>
(async root => {
const el=id=>root.querySelector('#dk2-'+id), base=root.dataset.base;
const response=await fetch(base+'heatmaps.json');
if(!response.ok) throw Error(response.status);
const H=await response.json();
const s=el('state'); H.states.forEach((n,i)=>s.add(new Option(n,i)))
const maxV=Math.max(...H.records.flatMap(r=>r.value.flat(2)).map(Math.abs))
const maxN=Math.max(...H.records.flatMap(r=>r.visits_any.flat()))
function plot(){
 let k=+s.value,t=H.checkpoints[el('scrub').value],m=el('measure').value
 el('tick').value=t.toLocaleString('en-GB')
 s.disabled=m==='visits_any'
 for(const row of H.records.filter(r=>r.step===t)){
 const card=el(row.arm); card.replaceChildren()
 for(let y=0;y<8;y++)for(let x=0;x<8;x++){
 let v=m==='visits_any'?row[m][y][x]:row[m][k][y][x]
 let tile=document.createElement('span');card.append(tile)
 if(m==='visits_any'?H.grid_xy[x][y][0]===2:row.value[k][y][x]===null)continue
 let a=m==='value'?Math.abs(v)/maxV:Math.log1p(v)/Math.log1p(maxN)
 tile.style.background='hsl('+(v<0?18:177)+' 48% '+(96-73*a)+'%)';tile.style.color=a>.62?'#fff':'#132d3c'
 tile.title='x='+x+' y='+y+' · '+v;tile.textContent=m==='value'?v.toFixed(2):v
 }}
 el('key').textContent='Key originally at '+H.key_xy+' · Door '+H.door_xy+' · Goal '+H.goal_xy+' · x,y from top left.'
}
for(let id of ['scrub','state','measure'])el(id).oninput=plot;plot()
})(document.currentScript.parentElement).catch(error=>console.error('heatmaps',error));
</script>
</div>

<h2 id="audit">Two small bugs caught before training started</h2>

Carrying over the pre-flight audit habit from Episode 1's left-foot bug immediately paid for itself again:

* **Invisible inventory:** Under `FullyObsWrapper`, MiniGrid's 8×8×3 grid has no inventory channel. Picking up the key simply erases it from the floor (and standing on an open door hides the door tile underneath). The network only knows it is holding the key by noticing its *absence* everywhere else.
* **Duplicate rooms in consecutive seeds:** Generating 30 dev seeds (`10000` to `10029`) and 100 test seeds (`20000` to `20099`) consecutively produced only 121 unique `(agent, key, door)` placements out of 130, including **three exact collisions between dev and test**. Filtering collisions out blindly before training prevented silent test leakage that no learning curve would ever flag.

This habit pays off just as much in your own helper code. Looking back at that same AWS DeepRacer reward function, I had used `KDTree.query(..., k=2)` to grab the two nearest waypoints and compute track heading. Because a KD-tree sorts by Euclidean distance rather than track order, the vector between those two points silently flipped 180 degrees backwards for the first half of every waypoint interval. Whether the bug lives inside Gymnasium, MiniGrid, or your own geometry code, you only catch it by auditing individual transitions.

<h2 id="next">Turning off the lights</h2>

Look at what six attempts in one tiny 8×8 room just showed us. Zero reward still moves the weights because PPO grades accountant noise on a curve. A raw `−1` step penalty leaves the critic screaming so loudly that the shared gradient clip mutes the actor. A `+0.05` hint turns into a 320-cycle key-juggling loop until you turn it into a cash advance settled at the exit. An exact BFS potential hits 500/500 perfection because you basically handed the student a satnav. And curiosity mixed into a single critic lost to plain sparse exploration.

Even after switching off dense step-by-step commentary, I still gave every agent two huge advantages: **full visibility of the entire room** and a **hand-engineered 139-feature view of where every object sits**.

In Episode 3, I am turning off the lights. What happens when an agent can only see a narrow patch of floor in front of its nose, when the key, the door, or an opponent's intentions sit out of sight, and a memoryless reflex mapping "what I see right now" to "what I do next" stops being enough?

<details class="notebook"><summary>Lab notes, sources and full records</summary>
<p>Ran locally on CPU (Intel Core i7-10750H) with Python 3.12.12, Gymnasium 1.4.0, MiniGrid 3.3.0, PyTorch 2.9.1+cpu and NumPy 2.3.5. Four excluded pilot runs on seed 137 (1,024,000 steps each) preceded 30 locked runs across six arms and five paired seeds (11, 29, 47, 73, 101) at 512,000 steps each (15,360,000 locked transitions total). Saved checkpoints at 0, 128k, 256k, 384k and 512k; only the final checkpoint entered the 100-room test evaluation.</p>
<p>All arms shared identical initial weights per seed, a 139-feature lossless spatial encoding of the full 8×8 grid, independent actor (139→128→128→7) and critic (139→128→128→1) tanh MLPs, all seven discrete actions intact (including <code>pickup</code>, <code>drop</code>, <code>toggle</code> and the no-op <code>done</code>), discount 0.99, GAE 0.95, clip 0.2, entropy 0.01, critic MSE coefficient 0.5, combined gradient norm clip 0.5, 32 environments × 100 steps × 160 updates, four epochs of ten minibatches of 320, Adam lr 0.0007.</p>
<p>Arm C used Φ = 0.25 I(carrying or open) + 0.25 I(open), zero at goal, with shaping 0.99 Φ(next) − Φ(now); audit telescoping residual at goal was 3.21×10⁻¹⁷. Arm D (RND) added 0.01 × normalised MSE between a frozen random target and a trained predictor (both 139→128→128→32 ReLU MLPs) into a single combined-return critic. Arm E subtracted 1.0 on every transition, including goals and timeouts, with truncation bootstrapping at step 640. Arm F used exact reverse BFS distance d(s) over (position, carrying, door state) with Φ = −0.05 d(s), zero at goal (max test telescoping residual 4.45×10⁻¹⁶); map-cached oracle lookups took 0.297s per 100k steps (2.37% of Arm F training time).</p>
<p>Dev (30 rooms) and test (100 rooms) splits were filtered blindly before training to guarantee unique (agent, key, door) placements and excluded from all training streams. All 1,517,048 main test transitions (1,234,164 for A to D; 282,884 for E and F) were replayed through the uncached native MiniGrid wrapper (max probability/value discrepancy 3.82×10⁻⁶).</p>
<p>References: <a href="https://arxiv.org/abs/1707.06347">Schulman et al. (2017)</a> for PPO, <a href="https://people.eecs.berkeley.edu/~pabbeel/cs287-fa09/readings/NgHaradaRussell-shaping-ICML1999.pdf">Ng, Harada &amp; Russell (1999)</a> for potential-based shaping, and <a href="https://arxiv.org/abs/1810.12894">Burda et al. (2018)</a> for RND.</p>
<p><a href="../../../../media/2026/12/doorkey/final.csv">Six-arm aggregates</a> · <a href="../../../../media/2026/12/doorkey/test_summary.csv">All 30 networks</a> · <a href="../../../../media/2026/12/doorkey/test_episodes.csv">A to D test episodes</a> · <a href="../../../../media/2026/12/doorkey/test_episodes_ef.csv">E and F test episodes</a> · <a href="../../../../media/2026/12/doorkey/diagnostics_E.csv">Arm E gradient diagnostics</a> · <a href="../../../../media/2026/12/doorkey/failed_tails.csv">E73 failure tails</a> · <a href="../../../../media/2026/12/doorkey/paired_gap.csv">C101 greedy vs sampled audit</a> · <a href="../../../../media/2026/12/doorkey/route_check.csv">Arm F optimal-route check</a> · <a href="../../../../media/2026/12/doorkey/timing.csv">Arm F oracle timing</a> · <a href="../../../../media/2026/12/doorkey/sparse_flatline.csv">Sparse A73 Update 7 trace</a> · <a href="../../../../media/2026/12/doorkey/first_solve_batch.csv">First-solve trace</a> · <a href="../../../../media/2026/12/doorkey/audit.csv">Environment audit</a></p>
<figure><a href="../../../../media/2026/12/doorkey/outcomes.svg"><img src="../../../../media/2026/12/doorkey/outcomes.svg" alt="Per-seed test outcomes for Arms A to D under greedy and sampled evaluation."></a><figcaption>Arms A to D evaluated on the 100 unseen test rooms. <a href="../../../../media/2026/12/doorkey/best_dev.csv">Best dev checkpoints</a></figcaption></figure>
</details>

<script src="../../../../media/2026/12/doorkey/layout.js" defer></script>
