Title: The moving floor: what breaks when a second learner enters the room
Author: Conor McGough
Date: 2026-12-18 12:02
Slug: the-moving-floor-why-ppo-loses-its-footing-against-another-learner
Status: published
Category: MARL diary
Series: MARL diary
Series_slug: marl-diary
Series_order: 1
Series_label: 01
Sketch: kuhn
Entry: 01
Shareimage: media/2026/12/moving-floor/rps_simplex_and_exploitability.png
Summary: Put two PPO learners in the same room and the ground stops holding still. Testing Independent PPO against Tabular CFR and CFR+ on Biased Rock-Paper-Scissors and Kuhn Poker exposed endless limit cycles, a misleadingly flat self-play reward curve, and five neural networks that quietly forgot how to call with the best card in the deck.

<style>
.skip:not(:focus){clip-path:inset(100%)}
.prose > .marl1-figure{width:100%;max-width:960px;margin-inline:auto}
.prose > .marl1-figure img{width:100%}
.prose > table {font-size:clamp(.8rem,1.2vw,.93rem);max-width:100%}
.prose > table :is(th,td){overflow-wrap:normal}
@media(max-width:760px){
.prose > table{display:block;overflow-x:auto}
.prose > table th{min-width:8.3rem}
.prose > table th:first-child{min-width:10rem}
}
.m1{--ink:#132d3c;--teal:#176365;--rust:#b44c33;--muted:#4a606c;--rule:#dadbd0;--wash:#f1efe6;--paper:#f8f7f2;--mono:ui-monospace,'DejaVu Sans Mono',monospace;grid-column:1/-1!important;max-width:900px;width:100%;margin:1rem auto 2.3rem;border:1px solid var(--rule);border-top:3px solid var(--teal);padding:clamp(12px,2.3vw,25px);container-type:inline-size;background:var(--paper);font:15px/1.5 system-ui,sans-serif;color:var(--ink);font-variant-numeric:tabular-nums;text-align:left}
.m1,.m1 *{box-sizing:border-box;min-width:0}
.m1 [hidden]{display:none!important}
.m1 .row{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px}
.m1 .meta,.m1 .tag,.m1 .read{font:12px/1.55 var(--mono);color:var(--muted)}
.m1 .tag{letter-spacing:.08em;text-transform:uppercase;font-weight:bold;color:var(--teal)}
.m1 .name{font:32px/1.16 Georgia,serif;letter-spacing:-.035em;margin:.35em 0 .5em}
.m1 :is(button,select){font:600 14px/1.35 system-ui,sans-serif;border:1px solid #91aba3;border-radius:4px;background:var(--paper);color:var(--teal);padding:8px 12px;cursor:pointer;max-width:100%;min-height:38px}
.m1 button[aria-pressed=true],.m1 .go{color:#fff;background:var(--teal);border-color:var(--teal)}
.m1 :disabled{cursor:default;opacity:.55}
.m1 :focus-visible{outline:2px solid var(--rust);outline-offset:3px}
.m1 .tab{display:flex;flex-wrap:wrap;gap:5px}
.m1 .line{border-top:1px solid var(--rule);padding-top:12px;margin-top:12px}
.m1 .note{font-size:13px;color:var(--muted)}
.m1 .split{display:grid;grid-template-columns:1fr 1.05fr;gap:24px;align-items:center}
.m1 svg{width:100%;height:auto;display:block}
.m1 .badge{background:var(--wash);padding:10px 12px}
.m1 .read{font-size:14px;color:var(--ink)}
.m1 .bar{background:#e3e3d9;height:8px;margin:7px 0;overflow:hidden}
.m1 .bar i{background:var(--rust);height:100%;display:block}
.m1 .big{font:30px/1.3 var(--mono);color:var(--rust)}
.m1 .mix{display:grid;grid-template-columns:1fr 1fr 1fr 1fr;text-align:right;gap:6px;font:13px/1.6 var(--mono);margin-bottom:14px}
.m1 .mix b{text-align:left}
.m1 input[type=range]{width:100%;accent-color:var(--teal);cursor:ew-resize;margin:0;min-height:34px}
.m1 label{font:13px/1.5 var(--mono);color:var(--muted)}
.m1 .felt{display:grid;grid-template-columns:1fr 1fr 1fr;align-items:center;padding:18px 5px;text-align:center;margin:14px 0;background:var(--wash);border-block:1px solid var(--rule)}
.m1 .card{background:#fffef9;width:clamp(66px,13cqw,110px);aspect-ratio: .75;border:1px solid #a4b1a9;border-radius:7px;box-shadow:0 3px 0 #132d3c12;margin:8px auto;display:grid;place-items:center;font:600 clamp(40px,7.6cqw,66px)/1 Georgia,serif;color:var(--ink)}
.m1 .back{background:repeating-linear-gradient(45deg,#165f60 0 4px,#307673 4px 6px);border:4px solid #fffef9;outline:1px solid #91aba3;color:#fff}
.m1 .chips{display:flex;gap:3px;justify-content:center;min-height:18px;margin-bottom:8px}
.m1 .chips i{width:16px;height:16px;border-radius:50%;background:var(--rust);border:2px dashed white;outline:1px solid var(--rust)}
.m1 .score{font:600 19px var(--mono);color:var(--teal)}
.m1 summary{cursor:pointer;color:var(--teal);font-weight:600}
.m1 .peek{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.m1 .peek section{border-top:1px solid var(--rule);padding-top:5px}
.m1 .peek .row{padding:3px 0}
.m1 .peek strong{font-size:14px}
.m1 .peek .meta{font-size:11px}
.m1 .peek .action{display:grid;grid-template-columns:10ch minmax(44px,1fr) 11ch;text-align:right;gap:4px;font:12px/1.9 var(--mono)}
.m1 .action span:first-child{text-align:left}
.m1 .peek .mark{color:var(--rust);font-weight:bold}
@container(max-width:620px){
.m1 .split,.m1 .peek{grid-template-columns:1fr;gap:12px}
.m1 .name{font-size:26px}
.m1 :is(button,select){font-size:13px;padding:7px 9px}
.m1 .meta,.m1 .tag{font-size:11px}
.m1 .mix,.m1 .read{font-size:12px}
.m1 .score{font-size:15px}
.m1 .big{font-size:24px}
.m1 svg{max-width:380px;margin:auto}
.m1 .felt{font-size:13px}
}
.m1 .peek .action span{overflow-wrap:anywhere;font-variant-numeric:tabular-nums}
.m1 .peek .action{line-height:1.5;padding:4px 0}
.m1 .peek .action+.action{border-top:1px solid var(--rule)}
.m1 .peek .action.mark{background:#f4e9df}
.m1 .note+button{margin-top:10px}
.m1 .row label{display:flex;gap:8px;align-items:center}
.m1 .tab button{margin:0}
.m1{--slate:#486475;--arm:var(--rust)}
.m1[data-algorithm=CFR]{--arm:var(--slate)}
.m1[data-algorithm="CFR+"]{--arm:var(--teal)}
.m1 :is(button,select):hover:not(:disabled){border-color:var(--ink)}
.m1 .tab [data-arm][aria-pressed=true],.m1 :is(.mix,.instruments) .bar i{background:var(--arm);border-color:var(--arm)}
.m1 .big{color:var(--arm)}
.m1 .key{display:flex;justify-content:center;gap:12px;flex-wrap:wrap;font:12px/1.6 var(--mono);margin:10px 0}
.m1 .key span:first-child,.m1 .mix b{color:var(--arm)}
.m1 .chart{text-align:center}
.m1 .chart .meta{min-height:3.1em}
.m1 .tab [data-arm]{flex:auto;padding-inline:7px}
.m1 .policy{margin-top:10px}
.m1 .policy select{font-size:13px;padding:6px}
.m1 .policy input{accent-color:var(--arm);width:16px;height:16px;margin:0}
.m1 [data-el=play]{min-width:5.5em}
.m1 .mix .bar{height:6px;margin:2px 0}
.m1 .mix .bar i{background:var(--arm)}
.m1 .mix .bar.second i{background:var(--ink)}
.m1 [data-el=counter]{font-size:14px;line-height:1.65}
.m1 [data-el=counter] span{white-space:nowrap;font:12px var(--mono)}
.m1 [data-el=bluff]{border-left:3px solid var(--rust);background:#f5e6db;color:#9d3d29;padding:12px 16px;font-weight:650;margin:12px 0}
.m1 [data-el=controls] button{flex:1;min-height:46px;font-size:16px}
.m1 [data-el=log]{min-height:1.6em}
.m1 .peek .bar{margin:0;height:8px;align-self:center}
.m1 .peek .bar i{background:var(--teal)}
.m1 .peek .mark .bar i{background:var(--rust)}
.m1 .peek .raw{grid-template-columns:10ch 1fr;align-items:center}
.m1 .peek .raw .bar{grid-row:2;grid-column:1/-1}
.m1 [data-el=exact]{overflow-wrap:anywhere}
.m1 [data-el=response]{margin-top:8px}
.m1 .setup label{flex:1 1 17rem}
.m1 .setup select{flex:1}
.m1 .setup select,.m1 select{min-width:0}
@container(max-width:620px){
 .m1 .chart svg{max-width:305px}
 .m1 .chart .meta{min-height:0}
 .m1 .mix{margin-bottom:8px}
 .m1 .key{gap:8px;font-size:11px}
 .m1 .setup select{font-size:12px}
 .m1 .setup label{justify-content:space-between}
 .m1 .badge{padding:9px}
 .m1 .policy label{font-size:11px;gap:4px}
 .m1 [data-el=counter]{font-size:13px}
}
.m1 .mix span.bar{display:block}
.m1 .peek .action span:first-child{white-space:nowrap}
.m1 .peek .action.raw{grid-template-columns:9ch 1fr}
.m1 .setup label{font-weight:600}
.m1 .peek section{border-top:2px solid var(--rule)}
.m1 .peek .row.meta{font-size:11px}
.m1 .setup label select{font-weight:500}
</style>

Across the entire first series of my RL diary, every experiment shared one quiet luxury: the world held still. LunarLander's gravity never changed its mind mid-flight. The DoorKey grid never moved the lock once I figured out where the key lived. Even the trees in *Proximity* stayed politely rooted in the ground while 25 neural networks learned to dodge them at 240 mph.

In multi-agent reinforcement learning (MARL), that luxury evaporates on step one. Put a second learning agent in the room and your "environment" is suddenly watching you back, adapting to your habits, and rewriting your reward landscape underneath your feet.

To kick off this new **MARL diary**, I wanted to break out of the PPO monoculture and see this failure mode up close before touching anything large or spatial. So I ran a clean self-play comparison pitting our trusty Season 1 PPO setup (now duplicated into two independent learners, **Independent PPO** or **IPPO**) against two classic game-theoretic solvers that do not use neural networks or gradients at all: **Tabular CFR** and **CFR+**.

Importantly, every arm here is pure **self-play**: the algorithms never train against each other. In IPPO, two completely separate fresh PPO agents (Player 1 and Player 2, with zero shared weights) play exclusively against each other's current snapshot; in CFR and CFR+, both seats update against each other's tabular strategies. Instead of cross-play tournaments, we ask a sharper question: can an algorithm discover a sound strategy on its own, and how badly does an omniscient mathematical **best-response oracle** punish the frozen result? (Even if you froze a solved Nash bot and trained a cold-start IPPO against it, the floor would turn solid again, yet IPPO would only learn a brittle deterministic counter to that single opponent rather than a balanced strategy.)

I tested all three arms on two tiny two-player zero-sum games: **Biased Rock-Paper-Scissors** and **Kuhn Poker**. I expected IPPO to spin in circles on both. Instead, the experiments delivered two completely different multi-agent failure modes, including one genuinely bizarre discovery in poker where all five trained neural networks quietly forgot that you should not fold the unbeatable best card in the deck.

<h2 id="endless-orbit">1. Biased Rock-Paper-Scissors and the endless orbit</h2>

Standard Rock-Paper-Scissors is too symmetric to hide anything interesting, so I added one tiny twist: **Rock beats Scissors for +2 points** instead of +1. Paper still beats Rock for +1, Scissors still beats Paper for +1, and everything is zero-sum (your gain is my loss).

If you hand that game to a human, instinct says: *"Rock pays double, so I should throw Rock more often."* And yes, I did shamelessly test this theory on my two kids.

Game theory does the exact opposite. The unique Nash equilibrium for both players is **25% Rock, 50% Paper, 25% Scissors**. Because Rock is now tempting, you flood the board with Paper half the time to punish greedy Rock-throwers, which pushes your own Rock frequency *down* to a quarter. If both players stick to `(0.25, 0.50, 0.25)`, neither can squeeze a single extra point out of the other.

To score our agents honestly, we cannot just look at who won the last training batch. Instead, we measure **exploitability**: half the sum of what an omniscient, optimal counter-player could steal from Player 1 and Player 2 on average. Lower is better. An exploitability of `0.0` means you are sitting on the exact Nash equilibrium; playing pure Scissors all day in this game gives an exploitability of `2.0`, because a counter-player just throws Rock forever and collects +2 every round.

I ran **five paired IPPO seeds** (`11, 29, 47, 73, 101`) for 600 updates (1,024 games per update), keeping the clean decoupled actor-critic recipe from Season 1: four completely separate modules with separate Adam optimisers and gradient clips. In Biased RPS, each IPPO player has **no round-to-round history buffer** (every hand is one-shot; the agent is literally just three learnable action logits plus a scalar value baseline) and **no replay buffer across updates** (strictly on-policy: play 1,024 games against the opponent's current snapshot, take four PPO gradient steps, and throw the batch away). Alongside them, I ran **Tabular CFR** and **CFR+** for 10,000 iterations each.

| Policy (Biased RPS) | Median exploitability | Min / Max across 5 seeds |
|---|---:|---:|
| **IPPO (sampled)** | **1.478** | 1.000 / 1.499 |
| **IPPO (greedy `argmax`)** | **1.500** | 1.000 / 1.500 |
| **IPPO (time-averaged history)** | 0.255 | 0.220 / 0.315 |
| **CFR (current iterate)** | 1.000 | deterministic |
| **CFR (time average)** | **0.0079** | deterministic |
| **CFR+ (current iterate)** | 0.0555 | deterministic |
| **CFR+ (time average)** | **0.00011** | deterministic |

*Exact analytical exploitability at the final step (600 updates for IPPO, 10,000 iterations for CFR/CFR+). Full per-seed tables live in the [lab report](../../../../media/2026/12/moving-floor/REPORT.md).*

<figure class="marl1-figure" style="grid-column:1/-1;margin-inline:auto;max-width:100%">
<a href="../../../../media/2026/12/moving-floor/rps_simplex_and_exploitability.svg" aria-label="Open full-size figure"><img loading="lazy" src="../../../../media/2026/12/moving-floor/rps_simplex_and_exploitability.svg" style="display:block;width:100%;height:auto" alt="Two-panel plot showing IPPO spiralling around the 25-50-25 Nash equilibrium inside a Rock-Paper-Scissors probability triangle while CFR and CFR+ converge, paired with log-scale exploitability curves."></a>
<figcaption>Left: policy trajectories inside the Rock-Paper-Scissors triangle, where each corner is a pure move and the star marks the exact (25%, 50%, 25%) equilibrium. Right: exact exploitability on a log scale. · <a href="../../../../media/2026/12/moving-floor/rps_simplex_and_exploitability.png">PNG</a></figcaption>
</figure>

Watching the triangle on the left makes **non-stationarity** click immediately. Neither IPPO player ever settles near the star. Because IPPO has no memory of past batches beyond its current weights and Adam momentum, it overreacts to whoever its partner happens to be right now: Player 1 leans toward Rock, Player 2 notices and piles into Paper, Player 1 pivots to Scissors to punish Paper (overwriting the older lessons that warned it away from Scissors), and both chase each other out into the pure corners over and over again. Across 600 updates, each individual player's top action flipped **7 to 11 times**, finishing almost as exploitable as a player smashing one button on repeat (**1.478** median; **1.500** under greedy `argmax`).

Two extra checks surprised me:

* **Adding entropy did not even slow the orbit.** I ran a paired ablation turning PPO's entropy bonus completely off (`0.0` instead of `0.01`) expecting much faster spinning. Across both seats and all five seeds, top-action flips totalled **93 with entropy** versus **90 without**. Entropy barely nudged the cycle.
* **Averaging IPPO's history helps, yet still misses the bullseye.** Even if you take the running time-average of IPPO's past policies, median exploitability only drops to **0.255**, because its orbits are lopsided rather than cleanly centred on Nash.

<div class="m1" id="orbit-tracker" data-base="../../../../media/2026/12/moving-floor/" data-file="rps_orbits.json">
<div class="row"><span class="tag">01 / Biased RPS</span><span class="read" data-el="step"></span></div>
<div class="name" role="heading" aria-level="3">Orbit tracker</div>
<div class="split">
<div class="chart">
<div data-el="plot"></div>
<div class="key"><span>● P1</span><span>◆ P2</span><span>★ Nash · 25 / 50 / 25%</span></div>
<div class="meta" data-el="legend"></div>
</div>
<div class="instruments">
<div class="tab" role="group" aria-label="Algorithm"><button data-arm="IPPO">IPPO (Seed 11)</button><button data-arm="CFR">CFR</button><button data-arm="CFR+">CFR+</button></div>
<div class="row policy" data-el="compare" hidden><label>Focus <select data-el="policy"><option value="1">Current iterate</option><option value="2">Average strategy</option></select></label><label><input type="checkbox" data-el="both" checked> Show both</label></div>
<div class="row line"><button class="go" data-el="play">Play</button><label>Speed <select data-el="speed"><option value="0.25">¼×</option><option value="0.5">½×</option><option value="1" selected>1×</option><option value="2">2×</option><option value="4">4×</option></select></label><button data-el="end">Final</button></div>
<input type="range" aria-label="Saved checkpoint" min="0" value="0" data-el="slider">
<div class="row meta"><span>0</span><b data-el="stamp"></b><span data-el="run"></span></div>
<div class="mix line" data-el="mix"></div>
<div class="row"><strong>Exploitability</strong><span class="big" data-el="exp"></span></div>
<div class="bar"><i data-el="fill"></i></div>
<div class="row meta"><span>0 · Nash</span><span>2 · Maximum</span></div>
<div data-el="greedy" class="meta"></div>
<div class="badge line"><div class="tag">Best counter-move</div><div data-el="counter"></div></div>
</div></div>
<div class="note line">Each dot shows a player's current mix of moves. Trails fade with age. Drag through the recorded checkpoints or press Play. Each counter-move is tested separately. Its score is the expected payoff in points per round. Exploitability averages the gains from switching. Moves within 0.000003 points count as tied because the saved mixes use six decimal places.</div>
<div role="status" data-el="loading">Loading trajectories…</div>
</div>

<h2 id="regret">2. How CFR escapes the loop (and why averages matter)</h2>

Look closely at the Vanilla CFR row in the table above. At iteration 10,000, Vanilla CFR's *current* strategy had an exploitability of **1.000**. It was still swinging too. Yet its *time-averaged* strategy sat at **0.0079**, and **CFR+** drove that down to **0.00011**, more than 13,000 times tighter than IPPO.

Why does **Counterfactual Regret Minimisation (CFR)** succeed where PPO spins its wheels?

PPO is a hill-climber with short-term amnesia. It plays a batch of games against today's opponent, reinforces whatever just won, and forgets yesterday. In a cyclical game, climbing today's hill guarantees you will be standing in tomorrow's valley.

CFR takes a completely different view, built around an explicit cumulative memory across the entire run. Instead of asking *"what just scored well?"*, it walks the game tree and asks a counterfactual question at every decision point:

> *"Holding my opponent's strategy fixed, how much better would I have done if I had chosen action <var>a</var> instead of the mix I actually played?"*

That gap is **instantaneous regret**. CFR adds those regrets into a running ledger per state and chooses its next mix in proportion to positive cumulative regret (**regret matching**). A remarkable theorem from game theory guarantees that if both players minimise their average regret over time in a two-player zero-sum game, their **time-averaged strategies** converge cleanly to a Nash equilibrium.

Vanilla CFR (introduced by Martin Zinkevich, Michael Johanson, Michael Bowling, and Carmelo Piccione in 2007) guarantees convergence, yet in large games it crawls: deep negative regrets take ages to dig back out of, and clumsy early rounds linger in the uniform average. In 2014, Oskari Tammelin introduced **CFR+** (which he then paired with Michael Bowling, Neil Burch, and Michael Johanson in 2015 to essentially solve Heads-Up Limit Texas Hold'em with *Cepheus*), pushing convergence an order of magnitude faster and making large regret tables far easier to compress with three surgical tweaks to the vanilla loop:

1. **Floor negative regrets at zero (`Regret Matching+`):** If an action racked up huge negative regret early on, do not let that ancient grudge trap it at zero forever once the opponent adapts.
2. **Alternate updates:** Update Player 1 first, then update Player 2 immediately against Player 1's fresh mix instead of updating both blindly at once.
3. **Linear averaging:** Weight iteration <var>t</var> by <var>t</var> when building the average strategy so noisy early rounds fade out fast.

Those three lines of code are why the teal curve in the plot plunges straight through the floor.

<h2 id="self-play-mirage">3. Kuhn Poker and the self-play mirage</h2>

Rock-Paper-Scissors has no secrets: both players move at once. To bring in **hidden information** (and set the stage for everything we want to study later in this series), I moved to **Kuhn Poker** inside OpenSpiel.

The rules take ten seconds to learn:

* A three-card deck: **Jack, Queen, King**.
* Both players ante 1 chip and receive one private card (each of the 6 possible deals happens with probability 1/6).
* Player 1 can **Check** or **Bet** 1 chip. Player 2 can then respond, with at most one bet in the hand. Fold or unbet showdown moves 1 chip; a called bet moves 2 chips.

Across both players, there are only **12 possible decision states** (card + betting history). Yet Kuhn Poker is the smallest game in existence where pure mathematics *forces* you to bluff.

In the exact Nash equilibrium family (where Player 1 loses 1/18 ≈ 0.056 chips per hand due to acting first):

* Player 1 picks a Jack bluff rate α ∈ [0, 1/3], bets King at 3α, and calls a bet with Queen after checking at α + 1/3.
* Player 2 bluffs Jack 1/3 of the time after a check, always bets or calls with King, and hero-calls an opening bet with Queen 1/3 of the time.

Play purely "honestly" (only betting or calling with King, folding everything else) and your exploitability is **0.250 chips per hand**, because any sharp opponent simply folds whenever you bet and bluffs you off every Queen.

I trained five paired IPPO seeds here too (two 64-unit SiLU hidden layers per network, 2,048 hands per update, 600 updates) alongside CFR and CFR+, scoring every single checkpoint against OpenSpiel's exact exploitability oracle.

| Policy (Kuhn Poker) | Median exploitability | Expected P1 return |
|---|---:|---:|
| Always honest (bet/call King only) | 0.25000 | 0.0000 |
| **IPPO (sampled)** | **0.62372** | ~0.0000 |
| **IPPO (greedy `argmax`)** | **0.58333** | 0.0000 |
| **IPPO (time-averaged)** | 0.51622 | +0.0383 |
| **CFR (current iterate)** | 0.14950 | +0.0343 |
| **CFR (time average)** | **0.00232** | -0.0555 |
| **CFR+ (current iterate)** | 0.00854 | -0.0558 |
| **CFR+ (time average)** | **0.0000096** | **-0.0556** |

*Exact analytical exploitability and expected Player 1 value per hand. Kuhn Nash P1 value is -1/18 ≈ -0.0556.*

<figure class="marl1-figure" style="grid-column:1/-1;margin-inline:auto;max-width:100%">
<a href="../../../../media/2026/12/moving-floor/kuhn_exploitability_and_strategies.svg" aria-label="Open full-size figure"><img loading="lazy" src="../../../../media/2026/12/moving-floor/kuhn_exploitability_and_strategies.svg" style="display:block;width:100%;height:auto" alt="Three-panel Kuhn Poker diagnostic figure showing IPPO's flat self-play return near zero, exact exploitability on a log scale where IPPO stays above 0.58 while CFR+ drops below 0.00001, and learned betting probabilities across all 12 information states."></a>
<figcaption>Top left: the self-play mirage, where IPPO's head-to-head return looks completely flat and calm near zero. Top right: exact exploitability exposes the illusion. Bottom: betting and calling probabilities across all 12 decision states. · <a href="../../../../media/2026/12/moving-floor/kuhn_exploitability_and_strategies.png">PNG</a></figcaption>
</figure>

Look at the top-left panel first. That is **the self-play mirage**.

Over the final 100 updates, IPPO's exact expected Player 1 return sat dead flat within `0.000004` chips of zero (realised batch mean `-0.00045`). If you only looked at the training reward curve like we did in single-agent RL, you would think the networks had smoothly converged.

In reality, the curve was sitting *above* the true equilibrium value (`0.00` instead of `-0.056`) because both players had effectively stopped bluffing and agreed to check each other into oblivion. Their median exploitability was **0.624 chips per hand**: more than **2.5 times worse than the naive Always Honest bot** (`0.250`), and roughly **65,000 times worse than CFR+** (`0.0000096`).

*(One honest prediction check before we move on: I assumed greedy `argmax` would always be strictly worse than sampled play in zero-sum games. It was in Biased RPS, where greedy hit `1.500`, yet in Kuhn Poker greedy IPPO actually had a slightly lower median exploitability (`0.583`) than sampled IPPO (`0.624`) because the networks had already collapsed almost all the way to deterministic moves anyway.)*

<h2 id="the-king-that-folded">4. The King that folded</h2>

Wait a second. How on earth can a trained neural network be **2.5 times more exploitable than a bot that only ever bets or calls with King**?

When I opened the final 12-state strategy table, one row jumped straight off the screen. Look at **CFR+** versus **IPPO** across the key hands:

| Decision state | Exact Nash family | CFR+ (10k) | IPPO (Seed 11, update 600) |
|---|---|---:|---:|
| P1 opens with **Jack** (bluff) | α ∈ [0, 33.3%] | 22.3% | **0.00%** |
| P1 opens with **King** | 3α | 66.8% | 51.9% |
| P2 bets after check with **Jack** (bluff) | 33.3% | 33.3% | **0.00%** |
| P2 calls opening bet with **Queen** | 33.3% | 33.3% | **0.00%** |
| P1 calls after check with **Queen** | α + 33.3% | 55.6% | **0.00%** |
| **P2 calls opening bet with King (`2b`)** | **100.0%** | **100.0%** | **0.0009%** |

CFR+ discovered the exact mathematical equilibrium automatically: a `22.3%` Jack bluff paired with a `66.8%` King opening bet (`3 × 22.3%`), a `55.6%` Queen check-call (`22.3% + 33.3%`), and exact `33.3%` bluffing and hero-calling from Player 2.

Meanwhile, look at the bottom row for IPPO: **Player 2 holding King facing an opening bet (`2b`)**.

In Kuhn Poker, King is the unbeatable nuts. There is literally no card higher than a King. Calling an opening bet with King is a guaranteed +2 chips. Yet at update 600, **every single one of my five IPPO seeds folded the King more than 99.8% of the time** (on Seed 11, it called less than once in 100,000 hands!). Against that Player 2, an adversary can bet *every single hand* (Jack, Queen, or King) and print **+1.00 chip per hand** without ever seeing a showdown.

At first I assumed there was a bug in the training loop. So I had Codex replay the exact training RNG and audit both the early checkpoints and the state visit counts across all 600 updates.

There was no bug. At **update 50**, all five Player 2 networks called an opening bet with King **99.96%+ of the time**. They *knew* King was unbeatable. Then they unlearned it.

Here is why: if Player 2 is holding the King, Player 1 can only be holding a **Jack** or a **Queen**. The chance of reaching state `2b` on any given deal is simply `(P1 Jack bet + P1 Queen bet) / 6`. Once Player 1 stopped bluffing Jacks and stopped betting Queens, state `2b` turned into a ghost town:

* **Updates 1 to 100 (across all 5 seeds):** `107,525` visits in 1,024,000 hands.
* **Updates 301 to 600 (across all 5 seeds):** **`1` single visit in 3,072,000 hands.**

With zero training samples left to anchor `2b`, ongoing gradient updates teaching Player 2's shared network weights to fold Jacks and Queens against Player 1's King-only bets were free to drift straight over the unvisited King-calling output. *(To stay strictly honest about causation: we reconstructed the visit collapse and verified the sampler, without running a separate retraining ablation to isolate weight sharing from entropy drift, so rare exposure plus shared weights is a strong diagnosis rather than an isolated causal proof.)*

To check how much damage that single forgotten move caused, we ran a clean surgical intervention on the five frozen update-600 networks: flip **only** Player 2's King-call probability against an opening bet back to `1.0`, leave every other mistake untouched, and re-score in OpenSpiel.

* **Median exploitability plunged from `0.624` to `0.208`** (improving all five seeds at once).
* **Expected self-play return moved by at most `0.0000095` chips per hand.**

In self-play, forgetting how to call with the best card in the deck cost almost literally nothing, because the training partner never tested it. Against a real opponent, it was catastrophic.

That single failure captures the deepest structural weakness of on-policy self-play RL in hidden-information games. **If your training partner stops bluffing, you stop seeing bluffs, and your neural network quietly forgets how to beat them.** Tabular CFR never develops that blind spot because it updates counterfactual regrets across the entire tree, including off-path branches that neither player currently visits.

<h2 id="bluff-the-network">5. Bluff the neural network yourself</h2>

Tables are fun, though nothing beats bluffing a trained neural network off a King in person. Below is a tiny Kuhn Poker table loaded with three frozen bots from this experiment (all scored exactly in OpenSpiel):

1. **CFR+ (10k iterations):** Near-exact Nash equilibrium (`0.00001` exploitability). Expect it to bluff you with Jacks and call you down with Queens.
2. **IPPO (Seed 11, update 600):** Our trained neural network (`0.628` exploitability). Deal yourself Seat 1 and try betting every single hand, even with a Jack.
3. **Always Honest:** Bets and calls only with King (`0.250` exploitability).

Toggle **Peek at strategy** at any time to see the bot's exact probabilities across all 12 states.

<div class="m1" id="kuhn-table" data-base="../../../../media/2026/12/moving-floor/" data-file="kuhn_bots.json">
<div class="row"><span class="tag">02 / Kuhn Poker</span><span class="meta">Exploitability <b data-el="exp"></b> chips</span></div>
<div class="name" role="heading" aria-level="3">Bluff the bot</div>
<div class="row setup">
<label>Opponent <select data-el="bot"><option value="ippo_late_sampled">IPPO (Seed 11)</option><option value="cfr_plus_10k">CFR+ (Nash)</option><option value="always_honest">Always Honest</option><option value="ippo_late_greedy">IPPO (Seed 11, greedy)</option></select></label>
<label>Your seat <select data-el="seat"><option value="0">Play as Seat 1 (First)</option><option value="1">Play as Seat 2 (Second)</option></select></label>
</div>
<div class="row line"><div><span class="score" data-el="score"></span> <span class="meta" data-el="hands"></span></div><button data-el="reset">Reset score</button></div>
<div class="felt">
<div><strong data-el="you"></strong><div class="card" data-el="mine"></div><div class="meta" data-el="myrank"></div></div>
<div><div class="chips" data-el="chips"></div><div class="read" data-el="pot"></div><div class="meta">Ante 1 each</div></div>
<div><strong data-el="other"></strong><div class="card back" data-el="theirs"></div><div class="meta" data-el="rank"></div></div>
</div>
<div role="status" data-el="log"></div>
<div data-el="bluff" role="status" hidden>You just bluffed the neural network off an unbeatable King!</div>
<div class="tab line" data-el="controls"></div>
<div class="note line">Each hand costs one chip to enter. Calling a bet doubles the stakes. The tally counts completed hands. Cards stay hidden until the hand ends, even if someone folds. Changing opponent or seat resets the score.</div>
<details class="line"><summary>Peek at strategy</summary>
<div class="badge line">
<div class="row"><span class="tag">OpenSpiel exploitability</span><b class="meta" data-el="exact"></b></div>
<div class="note" data-el="note"></div>
<div data-el="response" class="note"></div>
</div>
<div class="note line">The bars show the probability of betting or calling. Select Raw values to see the stored probabilities. The highlighted King is the decision from Section 4.</div>
<button data-el="precision" aria-pressed="false">Raw values</button>
<div class="peek line" data-el="rows"></div>
</details>
<div role="status" data-el="loading">Loading policies…</div>
</div>

<h2 id="leaving-the-table">6. Leaving the lookup table behind</h2>

Putting a second learner in the room broke three single-agent instincts in a single afternoon:

* **Non-stationarity turns hill-climbing into orbits** (Biased RPS).
* **Self-play reward curves lie** (Kuhn Poker looked dead flat while sitting 2.5x worse than a trivial honest bot).
* **On-policy self-play develops catastrophic off-path amnesia** (when your partner stops bluffing, your network forgets how to call with a King).

Tabular **CFR+** solved all three cleanly without a single gradient step, driving Kuhn Poker exploitability below `0.00001`. Yet it came with a glaring catch: CFR+ walked every single one of those 12 states explicitly in a lookup table and stored a running average across history. You cannot build a lookup table for Leduc Poker, Liar's Dice, or a 3D survival clearing.

Before I tackle how modern MARL scales equilibrium solving up to deep neural networks (**Deep CFR** versus **Magnetic Mirror Descent** in Entry 02), I am taking a short breather for a zero-code **Game Theory Interlude** on Nash equilibria: why "stable" almost never means "good," how adding a new road can make traffic worse, and what happens the moment a game stops being zero-sum.

---

*All locked configurations ([`config.json`](../../../../media/2026/12/moving-floor/config.json)), exact per-seed logs ([`summary.csv`](../../../../media/2026/12/moving-floor/summary.csv), [`kuhn_final_strategies.csv`](../../../../media/2026/12/moving-floor/kuhn_final_strategies.csv)), visit audits ([`visits.csv`](../../../../media/2026/12/moving-floor/visits.csv)), and the full [verification report](../../../../media/2026/12/moving-floor/REPORT.md) are archived alongside this entry.*

<script>
(() => {
  "use strict";
  async function mount(id, init) {
    const root = document.getElementById(id);
    const el = key => root.querySelector('[data-el="'+key+'"]');
    try {
      const inline = root.querySelector('script[type="application/json"]');
      let data;
      if (inline) data = JSON.parse(inline.textContent);
      else {
        const response = await fetch(root.dataset.base + root.dataset.file);
        if (!response.ok) throw Error(response.status);
        data = await response.json();
      }
      init(root,el,data);
      el('loading').hidden=true;
      root.dataset.ready='yes';
    } catch(error) {
      el('loading').textContent = 'Could not load the saved policies. Please reload this page.';
      console.error(id,error);
    }
  }

  mount('orbit-tracker', (root,el,data) => {
    const slider=el('slider'), select=el('policy'), tabs=root.querySelectorAll('.tab button');
    if(data.fields.join(',')!=='p1_R,p1_P,p1_S,p2_R,p2_P,p2_S,exploitability,greedy_exploitability') throw Error('Unexpected trajectory layout');
    let solver, path, timer;
    // Rock at the apex, Paper on the left and Scissors on the right.
    const vertices=[[190,32],[34,302.2],[346,302.2]];
    function point(p) {
      return [0,1].map(axis=>vertices.reduce((sum,v,i)=>sum+v[axis]*p[i],0));
    }
    const xy = p=>p.map(x=>x.toFixed(2)).join(',');
    const line=(points,colour,width,extra='')=>'<polyline points="'+points.map(xy).join(' ')+'" fill="none" stroke="'+colour+'" stroke-width="'+width+'" stroke-linejoin="round" '+extra+'/>';
    let grid='<polygon points="'+vertices.map(xy).join(' ')+'" fill="#f1efe6" stroke="#92a7a6" stroke-width="1.5"/>';
    for(let v=0;v<3;v++) for(let j=1;j<10;j++) {
      const ends=[1,2].map(k=>vertices[v].map((x,i)=>x+(vertices[(v+k)%3][i]-x)*j/10));
      grid+=line(ends,j===5?'#c3c8bd':'#dadbd0',j===5?1.5:1);
    }
    const star=point(data.nash);
    const tips=Array.from({length:10},(_,i)=>{
      const a=Math.PI*i/5, r=i%2?5:12;
      return xy([star[0]+r*Math.sin(a),star[1]-r*Math.cos(a)]);
    });
    for(const [i,[x,y]] of [[190,16],[34,329],[344,329]].entries())
      grid+='<text x="'+x+'" y="'+y+'" text-anchor="middle" fill="#132d3c" font-size="15" font-weight="600">'+data.actions[i]+'</text>';

    function response(mix) {
      // The same matrix works for the second player since -Aᵀ = A.
      const values=data.matrix.map(row=>row.reduce((total,v,i)=>total+v*mix[i],0));
      const best=Math.max(...values);
      const moves=data.actions.filter((m,i)=>best-values[i]<=0.000003);
      return {move:moves.length===3?'Any move':moves.join(' or '), best:best<0.000003?0:best};
    }
    const fmt=n=>n.toFixed(n<.01?6:4);
    function render() {
      const i=+slider.value, policy=+select.value, [step]=path[i], p=path[i][policy];
      const compare=solver!=='IPPO' && el('both').checked, other=3-policy;
      const formatStep=n=>n.toLocaleString('en-GB');
      const label=(solver==='IPPO'?'Update ':'Iteration ')+formatStep(step);
      el('step').textContent=el('stamp').textContent=label;
      slider.setAttribute('aria-valuetext',label);
      el('run').textContent=formatStep(path.at(-1)[0]);
      const focus=solver==='IPPO'?'Sampled policy':select.selectedOptions[0].text;
      const alt=compare?select.options[other-1].text:'';
      el('legend').textContent=focus+' · solid'+(compare?' / '+alt+' · hollow':'');
      let svg=grid, mix='<span></span><span>Rock</span><span>Paper</span><span>Scissors</span>';
      const marks=[];
      for(const mode of (compare?[other,policy]:[policy])) {
        const ghost=mode!==policy;
        for(const seat of [0,1]) {
          const s=seat*3, colour=seat?'#132d3c':'var(--arm)';
          // Fade the last 40 checkpoint segments. Keep both seats legible when they coincide.
          const pts=path.slice(Math.max(0,i-40),i+1).map(row=>point(row[mode].slice(s,s+3)));
          for(let j=1;j<pts.length;j++) {
            const opacity=(1-(pts.length-1-j)/41)*(ghost ? .32 : .92);
            svg+=line([pts[j-1],pts[j]],colour,seat?1.8:3.4,'opacity="'+opacity+'" '+(ghost?'stroke-dasharray="4 4"':''));
          }
          const [x,y]=pts.at(-1);
          const r=(seat?5.8:9)+(ghost?5:0);
          const style=' fill="'+(ghost?'none':colour)+'" stroke="'+(ghost?colour:'white')+'" stroke-width="1.6"';
          marks.push(seat?'<polygon points="'+[[x,y-r],[x+r,y],[x,y+r],[x-r,y]].map(xy).join(' ')+'"'+style+'/>':
            '<circle cx="'+x+'" cy="'+y+'" r="'+r+'"'+style+'/>');
          if(!ghost) mix+='<b style="color:'+colour+'">'+(seat?'◆ P2':'● P1')+'</b>'+
            p.slice(s,s+3).map(v=>'<span>'+(100*v).toFixed(1)+'%<span class="bar '+(seat?'second':'')+'"><i style="width:'+(100*v)+'%"></i></span></span>').join('');
        }
      }
      el('plot').innerHTML='<svg viewBox="0 0 380 340" role="img" aria-label="Both players’ mixed strategies at '+label+'">'+svg+
        '<polygon points="'+tips.join(' ')+'" stroke="#132d3c" stroke-width="2" fill="#fffef9"/>'+marks.join('')+'</svg>';
      el('mix').innerHTML=mix;
      el('exp').textContent=fmt(p[6]);
      el('fill').style.width=p[6]*50+'%';
      el('counter').innerHTML=[1,0].map(seat=>{
        const {move,best}=response(p.slice(3*seat,3*seat+3));
        return '<b>P'+(seat+1)+'</b> '+(move==='Any move'?'faces a tie across all moves':'is vulnerable to <b>'+move+'</b>')+
          ' <span>(+'+best.toFixed(best>0&&best<.01?6:2)+' pts/round)</span>';
      }).join('<br>');
      el('greedy').textContent='Greedy pair · '+p[7].toFixed(2)+(compare?' / '+alt+' · '+fmt(path[i][other][6]):'');
    }
    function stop(){
      clearInterval(timer); timer=null;
      el('play').textContent=slider.value===slider.max?'Replay':'Play';
    }
    function play(){
      if(slider.value===slider.max) {slider.value=0;render();}
      el('play').textContent='Pause';
      timer=setInterval(()=>{
        slider.stepUp();render();
        if(slider.value===slider.max) stop();
      },100/Number(el('speed').value));
    }
    function choose(tab) {
      solver=tab.dataset.arm; path=data.trajectories[solver];
      root.dataset.algorithm=solver;
      tabs.forEach(b=>b.setAttribute('aria-pressed',b===tab));
      el('compare').hidden=solver==='IPPO';
      select.value='1';
      slider.max=path.length-1;slider.value=0;stop();render();
    }
    tabs.forEach(b=>b.onclick=()=>choose(b));
    slider.oninput=()=>{stop();render();};
    select.onchange=el('both').onchange=render;
    el('end').onclick=()=>{slider.value=slider.max;stop();render();};
    el('play').onclick=()=>timer?stop():play();
    el('speed').onchange=()=>{if(timer){stop();play();}};
    document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
    choose(tabs[0]);
  });
  mount('kuhn-table',(root,el,data)=>{
    const bot=()=>data.bots[el('bot').value];
    const choices=h=>h.endsWith('b')?['Fold','Call']:['Check','Bet'];
    const signed=n=>(n>=0?'+':'')+n;
    let cards, seat, history, log, score, hands, raw=false;
    function peek() {
      const b=bot(), key='P'+(seat+1);
      el('note').textContent=b.note;
      el('exp').textContent=b.exploitability.toPrecision(4);
      el('exact').textContent=String(b.exploitability)+' chips per hand';
      const br=b.responses[key];
      const gain=br.gain<.001?br.gain.toPrecision(4):br.gain.toFixed(4);
      const bets=data.order.filter(id=>br.actions[id]===1).map(id=>{
        const h=id.slice(1);
        return choices(h)[1].toLowerCase()+' '+data.cards[+id[0]]+({'':' on opening',p:' after a check',b:' facing a bet',pb:' after checking'}[h]);
      });
      el('response').textContent='One best response from your seat ('+key+') gains '+gain+
        ' chips per hand over the stored '+key+' strategy. '+(bets.length?'You can '+bets.join(', ')+', and check or fold elsewhere.':'Check or fold at every decision.');
      function fmt(p) {
        if(raw) return String(p);
        if(p===0||p===1) return p*100+'%';
        if(p<.000001)return '&lt;0.0001%';
        if(p>.999999)return '&gt;99.9999%';
        return (100*p).toFixed(4)+'%';
      }
      // Rely on the explicit infoset order, including integer-like keys.
      const groups={'':'P1 opens',p:'P2 after a check',b:'P2 facing a bet',pb:'P1 after checking, facing a bet'};
      let last=null, html='';
      for(const id of data.order) {
        const h=id.slice(1), p=b.policy[id][1];
        if(last!==h) {
          html+=(last===null?'':'</section>')+'<section><strong>'+groups[h]+'</strong>'+
            '<div class="row meta"><span>State · Card</span><span>P('+choices(h)[1]+')</span></div>';
          last=h;
        }
        html+='<div data-state="'+id+'" class="action'+(id==='2b'?' mark':'')+(raw?' raw':'')+'" title="'+p+'">'+
          '<span>'+id+' '+data.cards[+id[0]]+'</span><span class="bar"><i style="width:'+(100*p)+'%"></i></span>'+
          '<span>'+fmt(p)+'</span></div>';
      }
      el('rows').innerHTML=html+'</section>';
    }
    function action(a) {
      const human=history.length%2===seat;
      log.push((human?'You ':'Bot ')+choices(history)[a].toLowerCase()+(human?'':'s'));
      history+=a?'b':'p';
    }
    function button(label,click,go) {
      const b=document.createElement('button');
      b.type='button'; b.textContent=label; b.onclick=click;
      if(go)b.className='go';
      el('controls').append(b);
    }
    function advance() {
      const live=()=>['','p','b','pb'].includes(history);
      if(cards && live() && history.length%2!==seat)
        action(Math.random()<bot().policy[cards[1-seat]+history][1]?1:0);
      const active=!!cards&&live();
      for(const id of ['seat','bot','reset']) el(id).disabled=active;
      el('controls').replaceChildren();
      if(active) {
        choices(history).forEach((name,i)=>button(name,()=>{action(i);advance();},i));
      } else {
        if(cards) {
          const winner=history==='bp'?0:history==='pbp'?1:Number(cards[1]>cards[0]);
          const delta=(seat===winner?1:-1)*(history.endsWith('bb')?2:1);
          score+=delta;hands++;
          log.push((delta>0?'You win ':'You lose ')+Math.abs(delta)+(Math.abs(delta)===1?' chip':' chips'));
        }
        button('Deal Next Hand',()=>{
          const first=Math.floor(Math.random()*3);
          cards=[first,(first+1+Math.floor(Math.random()*2))%3];
          history='';log=['You ante 1','Bot antes 1'];advance();
        },true);
      }
      const mine=cards?data.cards[cards[seat]]:'', other=cards&&!active?data.cards[cards[1-seat]]:'';
      el('mine').textContent=mine[0]||'·'; el('myrank').textContent=mine||'Undealt';
      el('theirs').textContent=other[0]||''; el('rank').textContent=other||(active?'Hidden':'Undealt');
      el('theirs').classList.toggle('back',!other);
      const pot=cards?2+history.split('b').length-1:0;
      el('chips').innerHTML='<i></i>'.repeat(pot);
      el('pot').textContent=cards?'Pot '+pot:'Pot 0';
      el('score').textContent='You: '+signed(score)+(Math.abs(score)===1?' chip':' chips');
      el('hands').textContent='across '+hands+(hands===1?' hand':' hands');
      el('log').textContent=cards?log.join(' · ')+(active?' · Your turn':''):'Deal to begin.';
      el('bluff').hidden=!(seat===0 && el('bot').value==='ippo_late_sampled' &&
        history==='bp' && cards[0]<2 && cards[1]===2);
    }
    function reset() {
      seat=+el('seat').value;cards=null;history='';log=[];score=hands=0;
      el('you').textContent='Your card';el('other').textContent="Bot’s card";
      peek();advance();
    }
    el('precision').onclick=()=>{raw=!raw;el('precision').setAttribute('aria-pressed',raw);peek();};
    el('bot').onchange=el('seat').onchange=el('reset').onclick=reset;
    reset();
  });
})();
</script>
