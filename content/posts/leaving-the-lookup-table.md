Title: Things are starting to get messy: leaving the tables behind
Author: Conor McGough
Date: 2026-12-20
Slug: leaving-the-lookup-table
Status: published
Show_contents: no
Sketch: paired-jacks
Shareimage: media/2026/12/leaving-the-lookup-table/paired_jacks.png
Category: MARL diary
Series: MARL diary
Series_slug: marl-diary
Series_order: 3
Series_label: Entry 02
Entry: Entry 02
Summary: Trying to move from tabular solvers to neural networks on Leduc Poker and Liar's Dice, and walking through the surprises that kept overturning my first explanations.

<style>
.prose>.marl2-figure,.prose>.m2{grid-column:1/-1;width:100%}
.marl2-figure img,.marl2-figure picture{display:block;width:100%;height:auto}
.prose>table{font-size:clamp(.78rem,1.4vw,.88rem);display:block;overflow-x:auto;overscroll-behavior-x:contain;max-width:100%;margin-bottom:1.2rem}
.prose>table :is(th,td){hyphens:none;overflow-wrap:normal;padding:.65em .68em}
.prose>table td:not(:first-child)[style*="right"]{white-space:nowrap}
.prose>table th:first-child{min-width:8.5em}

.prose>table caption{text-align:left;color:var(--muted);font:12px/1.5 var(--mono);margin-bottom:.3rem}
.m2-equation{margin:0 0 1.3em;padding:1em .2em;color:var(--green);background:var(--surface);font-size:clamp(12px,4vw,22px);text-align:center}
.m2-equation math{margin:0 auto;max-width:100%}
.prose>table{grid-column:1/-1;width:fit-content;margin-inline:auto}
.prose>table td:not(:first-child){white-space:nowrap}
.prose>table code{font-weight:inherit}
.prose>.m2-equation{grid-column:1/-1;overflow:auto;font-size:clamp(11px,3.35vw,21px)}
@media(max-width:700px){.prose>.m2-hint{display:block!important;text-align:right;color:var(--muted);font-size:.8rem}}
</style>

[Entry 01](../../18/the-moving-floor-why-ppo-loses-its-footing-against-another-learner/) finished in a fairly comfortable spot. On Kuhn Poker, tabular CFR+ handled Independent PPO (IPPO) cleanly. I could have printed the entire strategy on a postcard.

I thought I’d spend this entry comparing ways to replace that lookup table with a neural network. I spent rather a lot of it trying to work out why a poker player couldn’t spot a pair.

<h2 id="neural-tax">What I set out to test</h2>

I wanted a game complicated enough to give the networks trouble, but small enough that I could still check their answers.

**Leduc Poker** has six cards, two each of Jack, Queen and King. Each player gets a private card. A single public card appears between the two rounds of betting. Across both seats there are 936 situations in which a player has to make a decision.

In **Liar’s Dice**, each player rolls one hidden die. The bids go up until somebody challenges. There are 24,576 information states, although in half of them the only legal move is to challenge.

I used OpenSpiel to calculate **exploitability**. Imagine an opponent who knows exactly how the bot plays, but can’t see its private card or die. How much could that opponent gain by switching to the best legal response?

I averaged that gain across the two seats. The lower the score, the safer the strategy. Zero means a Nash equilibrium.

<div class="m2-equation"><math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mtext>Exploitability</mtext><mo>=</mo><mfrac><mn>1</mn><mn>2</mn></mfrac><mrow><mo>[</mo><munder><mo movablelimits="true">max</mo><mrow><mi>x</mi><mo>'</mo></mrow></munder><mi>u</mi><mo stretchy="false">(</mo><mi>x</mi><mo>'</mo><mo>,</mo><mi>y</mi><mo stretchy="false">)</mo><mo>−</mo><munder><mo movablelimits="true">min</mo><mrow><mi>y</mi><mo>'</mo></mrow></munder><mi>u</mi><mo stretchy="false">(</mo><mi>x</mi><mo>,</mo><mi>y</mi><mo>'</mo><mo stretchy="false">)</mo><mo>]</mo></mrow></math></div>

Here <math xmlns="http://www.w3.org/1998/Math/MathML"><mi>u</mi></math> is Player 1’s expected payoff when the two seats play strategies <math xmlns="http://www.w3.org/1998/Math/MathML"><mi>x</mi></math> and <math xmlns="http://www.w3.org/1998/Math/MathML"><mi>y</mi></math>. I measured it in chips per hand for Leduc and points per game for Dice.

I kept the two methods from Entry 01 as reference points. Tabular CFR+ remembers the regrets for each decision separately. IPPO trains two independent agents against each other’s current strategies.

<h2 id="heavyweight">Why did Deep CFR get worse at poker?</h2>

**Deep CFR** keeps the tree traversals and historical averaging of CFR. It trains neural networks to estimate the advantage of each action and fits another network to the average strategy.

I compared it with **Magnetic Mirror Descent (MMD)**. The version I tested adds two penalties to a PPO update. One discourages large jumps from the previous policy. The other, the magnet, gently pulls the action probabilities towards a uniform mix.

After the first sweep and a follow-up on Dice, fixed MMD had beaten the local Deep CFR implementation on both games.

What bothered me was the direction of the Leduc curve. From iteration 7 to 112, median exploitability climbed from `1.0093` to `1.3389`. Four of the five seeds got worse.

I checked the Round 2 betting decisions. The bot barely changed its behaviour when the board paired its private card.

My first suspicion was a scoring bug. I checked 912 saved policies with an independent calculation. The largest disagreement was <math xmlns="http://www.w3.org/1998/Math/MathML"><mn>1.11</mn><mo>×</mo><msup><mn>10</mn><mrow><mo>−</mo><mn>16</mn></mrow></msup></math>.

I did find a wrinkle in OpenSpiel’s PyTorch interface. It filtered out illegal moves after assigning probabilities, which sometimes left the legal moves adding up to less than one. The scoring code already corrected for that.

I tried OpenSpiel’s PyTorch Deep CFR solver with the same traversal counts, two 128-unit hidden layers, a `0.002` learning rate and 160 advantage updates per seat.

**The result flipped on Leduc.** OpenSpiel’s implementation beat fixed MMD on all five seeds. Fixed MMD still led on Dice.

<figure class="marl2-figure">
<a href="../../../../media/2026/12/leaving-the-lookup-table/deep_cfr.svg"><picture><source type="image/svg+xml" srcset="../../../../media/2026/12/leaving-the-lookup-table/deep_cfr.svg"><img src="../../../../media/2026/12/leaving-the-lookup-table/deep_cfr.png" loading="lazy" alt="Deep CFR on both games. OpenSpiel reverses the Leduc deterioration. Bands show the five-seed range."></picture></a>
<figcaption>Each line follows the median across five training runs. The shading spans the best and worst runs. The dashed line marks the final fixed MMD score. · <a href="../../../../media/2026/12/leaving-the-lookup-table/deep_cfr.png">PNG</a></figcaption>
</figure>

I went back to the examples the local implementation had stored at iteration 112. In those examples, the advantage of betting over checking was 2.521 chips higher with a pair than without one.

I kept the samples, starting weights and minibatch order fixed. In 160 updates, the original SiLU network recovered just **0.246 chips** of that difference. Changing the activation to ReLU brought it to **2.553**.

That was the first thing I’d missed. A lookup table gives each hand its own row. The network got two separate inputs and had to learn that `rank(private) == rank(public)` mattered.

Adding LayerNorm to ReLU brought the relative fitting error down from the original 69.3% to 4.93%. In separate full training runs, that combination brought median exploitability down from 1.3389 to 0.5179. It was enough to change which method I’d have called the winner.

<h2 id="diagnostics">The 140,520 times IPPO folded a winning hand</h2>

Both players check. The public card is a Jack. Player 2 is holding the other Jack. Player 1 bets.

There are only two Jacks in the deck. Nobody else can make a pair. Player 2 has an unbeatable hand.

Against the frozen opponent from Seed 11, folding costs one chip, calling earns five and raising is worth almost nine.

**Across all five seeds, IPPO folded on every one of 140,520 visits to this spot in the final quarter of training.**

I initially blamed the critic, the network that predicts how much the actor will earn. By the end it expected a loss of one chip. Given what the actor kept doing, that was an excellent prediction.

What I couldn’t tell from the final policy was whether the actor had ever tried calling. So I replayed the early batches.

In the first 140 batches I counted 4,486 calls and 1,361 raises with paired Jacks. Every one earned at least five chips. The trouble was that at peak calling, IPPO also continued at least 96% of the time with unpaired Jacks on Queen and King boards.

On Seed 11, I looked at the updates between batches 81 and 110. In 24 of those 30 batches, the paired and unpaired hands pushed the actor in opposing directions. Over that stretch, folding with a pair rose from 2.69% to 93.24%.

After batch 167 I never saw another call in these spots. By then, calling was so unlikely that the actor had little chance of sampling another winning example.

I tried giving the network one extra bit of information. **Do the cards match?** I could give that clue to the actor choosing the move, the critic predicting the return, or both. I ran each combination on five fresh seeds.

<figure class="marl2-figure">
<a href="../../../../media/2026/12/leaving-the-lookup-table/paired_jacks.svg"><picture><source type="image/svg+xml" srcset="../../../../media/2026/12/leaving-the-lookup-table/paired_jacks.svg"><img src="../../../../media/2026/12/leaving-the-lookup-table/paired_jacks.png" loading="lazy" alt="Seed 11 starts folding paired Jacks. The fresh five-seed test shows what changed when the actor or critic could see the pair directly."></picture></a>
<figcaption>The left panel follows the original Seed 11 collapse. On the right, each dot represents a fresh run. Lower scores mean a safer policy across the whole game. · <a href="../../../../media/2026/12/leaving-the-lookup-table/paired_jacks.png">PNG</a></figcaption>
</figure>

<div class="pair-test">
<div id="pair-switch" hidden><b>Who gets the clue?</b> <label><input type="checkbox"> Actor</label> <label><input type="checkbox"> Critic</label></div>
<table aria-label="Results of giving the pair cue to each network">
<thead><tr><th>Pair cue</th><th>Fold with Jacks</th><th>Late visits</th><th>Exploitability</th></tr></thead>
<tbody>
<tr><th>Neither</th><td>≈100%</td><td>155,973</td><td>1.4564</td></tr>
<tr><th>Actor only</th><td>&lt;0.001%</td><td>55</td><td>1.6179</td></tr>
<tr><th>Critic only</th><td>≈100%</td><td>88,479</td><td>1.2049</td></tr>
<tr><th>Both</th><td>&lt;0.001%</td><td>0</td><td>1.8543</td></tr>
</tbody></table>
<div id="pair-result" aria-live="polite" aria-atomic="true" hidden></div>
<small>Fold rates and exploitability are five-seed medians. Visits are totals. I queried the final policies directly, even when the hand never came up in late training.</small>
</div>

Giving the clue to the critic alone barely changed the folding. Giving it to the actor fixed that particular mistake on every seed, yet the median score for the whole game got worse.

Look at the visit counts. The extra input also changed how the bots played the first round. By the time I checked their response to a bet in the second round, they were hardly ever getting there with paired Jacks.

I tried a narrower fix. I took the original frozen bots and made them call in just those two states, one for each way round the Jacks could be dealt.

Player 2 gained 0.20 to 0.40 chips per deal against its training partner. Against an optimal opponent, median exploitability fell by just `0.000921`. There were plenty of other mistakes to choose from.

<h2 id="magnet">Was the magnet too strong?</h2>

I wondered whether the stronger magnet on Leduc pulled the policy too far towards uniform play. If so, even a perfectly trained network might struggle to beat OpenSpiel’s Deep CFR.

I calculated the equilibrium implied by that magnet across the entire game tree. At each decision, the more valuable an action is, the more likely it becomes. The temperature <math xmlns="http://www.w3.org/1998/Math/MathML"><mi>α</mi></math> controls how sharply the probabilities favour the better moves.

The technical name is agent quantal response equilibrium (AQRE). At information state <math xmlns="http://www.w3.org/1998/Math/MathML"><mi>I</mi></math>, the action probabilities satisfy <math xmlns="http://www.w3.org/1998/Math/MathML"><mi>π</mi><mo stretchy="false">(</mo><mi>a</mi><mo>∣</mo><mi>I</mi><mo stretchy="false">)</mo><mo>∝</mo><mi>exp</mi><mo>&ApplyFunction;</mo><mo stretchy="false">(</mo><msup><mi>Q</mi><mi>π</mi></msup><mo stretchy="false">(</mo><mi>I</mi><mo>,</mo><mi>a</mi><mo stretchy="false">)</mo><mo stretchy="false">/</mo><mi>α</mi><mo stretchy="false">)</mo></math>.

At Leduc’s temperature of 0.60, that target had exploitability **0.2722**. The neural policy finished at **0.6727**. The target itself would have beaten four of OpenSpiel Deep CFR’s five runs.

I replaced just the 600 second-round responses to wagers with the calculated probabilities. The median fell to 0.3839. All five seeds improved.

On Dice, the neural score at a fixed temperature of 0.18 came much closer to its target (0.1765 against 0.1608). In an exploratory run at 0.06, the target improved to 0.0391 while the network settled at 0.3609.

That last policy barely changed towards the end of training. I’m rather less reassured by a flat learning curve than I used to be.

### Why did the scores turn back up?

When I gradually weakened the magnet, both neural policies improved at first, then gave back much of the gain. I suspected that noise from sampled games was overwhelming the weaker magnet.

I repeated the schedule with exact action values at every state. That took the sampling noise out of the experiment.

<figure class="marl2-figure">
<a href="../../../../media/2026/12/leaving-the-lookup-table/temperature.svg"><picture><source type="image/svg+xml" srcset="../../../../media/2026/12/leaving-the-lookup-table/temperature.svg"><img src="../../../../media/2026/12/leaving-the-lookup-table/temperature.png" loading="lazy" alt="Annealing with neural and exact feedback. Reducing the tabular step removes the Leduc rebound."></picture></a>
<figcaption>Solid lines show the neural runs. The other two use exact feedback. Only the dotted line reduces the step size as the magnet weakens. · <a href="../../../../media/2026/12/leaving-the-lookup-table/temperature.png">PNG</a></figcaption>
</figure>

Leduc still rebounded with a fixed step of `η = 0.15`. Reducing the step alongside the magnet removed the rebound in this control.

On Dice I couldn’t reproduce the large neural reversal with exact feedback. I still don’t know what drove it.

<h2 id="psro">What if the opponent held still?</h2>

I went back to Albrecht, Christianos and Schäfer’s *Multi-Agent Reinforcement Learning* and tried Policy Space Response Oracles (PSRO).

I froze a roster of bots and played every pairing to build a small payoff table. Solving that table gave me the odds of picking each opponent at the start of a hand. Those odds stayed fixed while a fresh PPO agent learnt to respond.

I added the new bots and repeated the process for 24 rounds on Leduc and 14 on Dice.

On Leduc, splitting the budget left a median of just 47 PPO updates per new bot. Over the last four rounds, PPO captured only 21.6% of the gain available to an exact best response.

On Dice it captured 82.7%. Yet simply giving every bot equal weight during training and evaluation beat the Nash version on four of five seeds.

I wanted to separate the choice of bots from the odds of picking them. I kept the Nash-trained rosters frozen and changed only the final weights.

**Equal weights helped every Dice seed and hurt every Leduc seed.** On Dice, median exploitability fell from 0.4225 to 0.3287. On Leduc it rose from 0.5394 to 0.6657.

Then I gave the weight calculation access to the full game. How safe could those same bots have been against an opponent outside the roster?

<figure class="marl2-figure">
<a href="../../../../media/2026/12/leaving-the-lookup-table/rosters.svg"><picture><source type="image/svg+xml" srcset="../../../../media/2026/12/leaving-the-lookup-table/rosters.svg"><img src="../../../../media/2026/12/leaving-the-lookup-table/rosters.png" loading="lazy" alt="Same frozen bots, different mixing weights. The full-game optimisation measures how much better each roster could defend."></picture></a>
<figcaption>Each pair of bars uses identical bots. The green bars show a retrospective calculation requiring access to the full game. · <a href="../../../../media/2026/12/leaving-the-lookup-table/rosters.png">PNG</a></figcaption>
</figure>

On Dice, more than half the mean exploitability came from the choice of weights. The mixture defended well against the bots I’d put in the room. It left gaps for an outsider.

<h2 id="cross-play">How the methods compared</h2>

I ran the main neural comparisons on seeds `11, 29, 47, 73, 101`. The caps were 17,393,708 rollout nodes on Leduc and 8,768,749 on Dice.

I took the last checkpoint inside each cap and the final checkpoint at each method’s own budget. Bold scores mark the safest neural policies in each column.

<div class="m2-hint" hidden>Scroll sideways for the full table <span aria-hidden="true">→</span></div>
<table tabindex="0" aria-label="Exact exploitability">
<thead>
<tr>
<th scope="col" style="text-align: left;">Strategy</th>
<th scope="col" style="text-align: center;">Leduc at cap</th>
<th scope="col" style="text-align: center;">Dice at cap</th>
<th scope="col" style="text-align: center;">Leduc final</th>
<th scope="col" style="text-align: center;">Dice final</th>
</tr>
</thead>
<tbody>
<tr>
<td style="text-align: left;"><strong>Tabular CFR+</strong> <em>(reference)</em></td>
<td style="text-align: center;"><code>0.000392</code></td>
<td style="text-align: center;"><code>0.141601</code>†</td>
<td style="text-align: center;"><code>0.000024</code></td>
<td style="text-align: center;"><code>0.000121</code></td>
</tr>
<tr>
<td style="text-align: left;"><strong>IPPO</strong></td>
<td style="text-align: center;"><code>1.1591</code></td>
<td style="text-align: center;"><code>0.5261</code></td>
<td style="text-align: center;"><code>1.3030</code></td>
<td style="text-align: center;"><code>0.4646</code></td>
</tr>
<tr>
<td style="text-align: left;"><strong>MMD, annealed</strong></td>
<td style="text-align: center;"><code>1.0783</code></td>
<td style="text-align: center;"><code>0.3576</code></td>
<td style="text-align: center;"><code>0.9986</code></td>
<td style="text-align: center;"><code>0.3013</code></td>
</tr>
<tr>
<td style="text-align: left;"><strong>MMD, fixed (<code>0.60</code> / <code>0.18</code>)</strong></td>
<td style="text-align: center;"><code>0.6575</code></td>
<td style="text-align: center;"><strong><code>0.1880</code></strong></td>
<td style="text-align: center;"><code>0.6727</code></td>
<td style="text-align: center;"><strong><code>0.1765</code></strong></td>
</tr>
<tr>
<td style="text-align: left;"><strong>Deep CFR, original local fit</strong></td>
<td style="text-align: center;"><code>1.2851</code></td>
<td style="text-align: center;"><code>0.2313</code></td>
<td style="text-align: center;"><code>1.3389</code></td>
<td style="text-align: center;"><code>0.2216</code></td>
</tr>
<tr>
<td style="text-align: left;"><strong>Deep CFR, OpenSpiel</strong></td>
<td style="text-align: center;"><strong><code>0.3100</code></strong></td>
<td style="text-align: center;"><code>0.2529</code></td>
<td style="text-align: center;"><strong><code>0.2909</code></strong></td>
<td style="text-align: center;"><code>0.2278</code></td>
</tr>
<tr>
<td style="text-align: left;"><strong>PPO-PSRO, restricted Nash</strong></td>
<td style="text-align: center;"><code>0.5394</code></td>
<td style="text-align: center;"><code>0.4225</code></td>
<td style="text-align: center;"><code>0.5394</code></td>
<td style="text-align: center;"><code>0.4225</code></td>
</tr>
<tr>
<td style="text-align: left;"><strong>PPO-PSRO, uniform</strong></td>
<td style="text-align: center;"><code>0.6917</code></td>
<td style="text-align: center;"><code>0.3502</code></td>
<td style="text-align: center;"><code>0.6917</code></td>
<td style="text-align: center;"><code>0.3502</code></td>
</tr>
</tbody>
</table>
*† The last eligible Dice CFR+ checkpoint was at 5,897,660 nodes. Neural scores are five-seed medians. CFR+ is deterministic. I excluded exact PSRO payoff calculations from rollout counts, so equal node ceilings can involve different amounts of computation.*

Then I played the final policies directly against each other, swapping seats and testing all 25 seed pairings for each matchup.

On Dice, the Nash PSRO mixture was more than twice as exploitable as fixed MMD. **It still beat fixed MMD in all 25 pairings.** It did the same against OpenSpiel Deep CFR.

That distinction matters for the next experiment. A score against a particular partner tells me how those two policies interact. It leaves open what happens when somebody new turns up.

<h2 id="open-questions">What I still can’t explain</h2>

I don’t know why the neural Dice runs turned back up as the magnet weakened. I also can’t tell from a short training run whether a network lacks the capacity to learn a relationship or whether I’ve given it too few updates.

Those are questions I can come back to. The one I need to tackle next is how to spot a convincing but fragile policy once I lose the exact calculation that caught so many of the mistakes here.

<h2 id="verdict">So, am I ready to leave the tables behind?</h2>

I think the honest answer is yes, with a fair bit more caution than I started with.

The strongest neural methods in the main comparison cut exploitability by 87.7% on Leduc and 77.4% on Dice relative to uniform random play.

There’s a catch. I used neural policies, but the lab still built complete game trees, scanned every information state and scored entire populations exactly. I’ll keep both games as diagnostic checks.

In **Entry 03**, I’ll drop full-tree enumeration and move into **social dilemmas**. I’ll start with a small renewable-resource commons where restraint benefits everyone and selfishness pays in the short term.

I want to find out whether cooperation survives a change of partner, and how I can test that without an exact solver.

<style>
.pair-test {margin:0 0 1.6rem;padding:1rem 0;border-block:1px solid var(--rule);font:15px/1.5 Arial,sans-serif;color:var(--ink);font-variant-numeric:tabular-nums}
.pair-test label {display:inline-flex;align-items:center;gap:.35rem;min-height:44px;margin-left:.8em;cursor:pointer}
.pair-test input {width:18px;height:18px;margin:0;accent-color:#1d6363}
.pair-test small {display:block;color:var(--muted);font-size:13px}
.pair-test table {width:100%;text-align:right;font-size:clamp(11px,2.4vw,14px)}
.pair-test th:first-child {text-align:left}
#pair-result {margin:.45rem 0 .75rem;font:18px/1.45 Spectral,serif}
#pair-result b {color:#1d6363}
.prose>table td:not(:first-child) strong {color:#1d6363;font-weight:bold}
@media(max-width:520px){#pair-switch b{display:block}.pair-test label{margin:0 1.3rem 0 0}}
</style>
<script>
(() => {
  const controls = document.getElementById('pair-switch');
  const [actor, critic] = controls.querySelectorAll('input');
  const result = document.getElementById('pair-result');
  const table = controls.nextElementSibling;
  function update() {
    const index = Number(actor.checked) + 2 * Number(critic.checked);
    const [name, fold, visits, score] = Array.from(table.tBodies[0].rows[index].cells, cell => cell.textContent);
    const summary = document.createElement('b');
    summary.textContent = name + ' · ' + fold + " fold probability";
    result.replaceChildren(summary, ' · ' + visits + ' late visits · ' + score + ' exploitability.' +
      (index === 3 ? ' Seed 233 was the exception, folding 97.60% of the time.' : ''));
  }
  update();
  controls.addEventListener('change', update);
  table.hidden = true;
  controls.hidden = result.hidden = false;
})();
</script>
