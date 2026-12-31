Title: Can private harvesters protect a shared orchard?
Author: Conor McGough
Date: 2026-12-31
Slug: can-private-harvesters-protect-a-shared-orchard
Status: published
Sketch: orchard
Shareimage: media/2026/12/can-private-harvesters-protect-a-shared-orchard/crossover.png
Category: MARL diary
Series: MARL diary
Series_slug: marl-diary
Series_order: 4
Series_label: Entry 03
Entry: Entry 03
Summary: Dropping zero-sum games and exact tree solvers for a four-agent orchard commons. Bare IPPO emptied the grid, pooled rewards learnt to watch the clock, and private policing broke in three different ways.
Show_contents: no

<style>
.prose>.orchard,.prose>table{grid-column:1/-1;width:100%;max-width:100%;margin:1rem auto 1.6rem}
.orchard img,.orchard picture{display:block;width:100%;height:auto}
.prose>table{display:block;width:fit-content;overflow:auto;font-size:clamp(.81rem,1.5vw,.94rem)}
.prose>table :is(td,th){padding:.65em;hyphens:none;overflow-wrap:normal;vertical-align:top}
.prose>table td code{white-space:nowrap;font-weight:inherit}
.prose>.orchard-film{grid-column:1/-1;width:min(100%,730px);margin:1rem auto 2rem;background:#f8f7f2;color:#132d3c;border:1px solid #dadbd0;border-top:3px solid #1d6363;padding:clamp(9px,2vw,20px);font:14px/1.45 system-ui,sans-serif;font-variant-numeric:tabular-nums;box-sizing:border-box;color-scheme:light}
.orchard-film .duo{display:grid;grid-template-columns:1fr 1fr;gap:clamp(7px,2vw,18px)}
.orchard-film .duo>div{min-width:0}
.orchard-film canvas{display:block;width:100%;aspect-ratio:1;margin:7px 0}
.orchard-film .counts,.orchard-film .transport{display:flex;align-items:center;justify-content:space-between;gap:6px;flex-wrap:wrap}
.orchard-film .counts{font-size:clamp(11px,2.9vw,14px);gap:0 3px}
.orchard-film .transport{border-top:1px solid #dadbd0;padding-top:12px;margin:12px 0}
.orchard-film input{min-width:70px;width:auto;flex:1;accent-color:#1d6363;cursor:pointer}
.orchard-film button,.orchard-film select{font:600 13px system-ui;color:#132d3c;background:#f1efe6;border:1px solid #c4c8bf;border-radius:5px;padding:0 8px;height:36px;cursor:pointer}
.orchard-film button:first-child{background:#1d6363;color:white;width:68px}
.orchard-film b{font:600 clamp(13px,3.4vw,17px) system-ui}
.orchard-film .note{color:#34495e;font-size:14px}
.orchard-film .stamp{font:600 12px/1.6 monospace;color:#1d6363;letter-spacing:.05em;display:flex;justify-content:space-between;margin-bottom:12px}
@media(max-width:490px){.orchard-film input{flex-basis:100%;order:-1}.orchard-film .transport{justify-content:center}}
.prose>.orchard-extra{grid-column:1/-1;width:100%;margin:.35rem auto 1.6rem;min-width:0}
.orchard-extra iframe{display:block;width:100%;border:0;background:#f8f7f2}
.orchard-zoom button{font:600 14px/1.4 system-ui;color:#195758;border:1px solid #9bb6ae;background:#f8f7f2;padding:.65rem 1rem;border-radius:6px;cursor:pointer}
.orchard-zoom button:hover{background:#dfece6}
.orchard-extra .clock-wrap{border-block:1px solid #dadbd0;margin-bottom:1rem}
.orchard picture{cursor:zoom-in}
.orchard-zoom{border:none;background:#f8f7f2;padding:0;width:96vw;max-width:1440px;max-height:94dvh;color:#132d3c}
.orchard-zoom::backdrop{background:#102331bb}
.orchard-zoom header{display:flex;gap:8px;justify-content:flex-end;align-items:center;padding:8px;border-bottom:1px solid #dadbd0}
.orchard-zoom div{overflow:auto;max-height:calc(94dvh - 66px);overscroll-behavior:contain}
.orchard-zoom img{display:block;max-width:none;cursor:zoom-in;margin:auto}
body:has(.orchard-zoom[open]){overflow:hidden}
.prose .chart-view{display:block;width:100%;padding:0;border:0;cursor:zoom-in;background:transparent}
.prose .phase{width:fit-content;font:600 15px system-ui;color:var(--green);text-decoration:underline}
.orchard-extra{border-block:1px solid var(--rule)}
.prose>.study,.prose>.orchard-extra,.prose>.orchard{grid-column:1/-1;width:min(100%,720px);min-width:0;margin:1rem auto 1.8rem}
.study .modes{display:flex;gap:1.3rem;align-items:center;justify-content:center}
.study .modes button{font:600 14px/1.3 system-ui;padding:12px 0;background:none;color:var(--muted);cursor:pointer;border:none;border-bottom:3px solid transparent}
.study .modes button[aria-pressed=true]{color:var(--green);border-color:currentColor}
.study .orchard-film{padding:clamp(8px,2vw,18px);background:#f8f7f2;color:#132d3c;border-block:1px solid #dadbd0;font:14px/1.45 system-ui;letter-spacing:normal;font-variant-numeric:tabular-nums;color-scheme:light}
.study [hidden]{display:none!important}
.prose>table{max-width:100%;grid-column:1/-1}
.prose .phase{font:500 .92rem/1.4 system-ui;text-align:left}

.prose>.study:has(.orchard-film[hidden]){width:100%}
.study .modes button:focus-visible{outline:2px solid currentColor}
.prose>table :is(th,td){min-width:0;overflow-wrap:normal;line-height:1.35}
@media(max-width:480px){.prose>table :is(th,td){padding:.55em .32em;font-size:13px}}
.prose>table:last-of-type{overscroll-behavior-x:contain}
.prose>table:last-of-type th{min-width:8em}
.prose>table:last-of-type th:nth-child(2),.prose>table:last-of-type th:nth-child(3){min-width:11em}
.prose>table:last-of-type th:last-child{min-width:20em}
</style>

[Entry 02](../../20/leaving-the-lookup-table/) ended with neural networks handling Leduc Poker and Liar's Dice, though the lab harness was still quietly walking complete game trees behind the scenes to grade them. For this entry, I wanted to drop two crutches at once. The first was zero-sum play, where every chip one player wins comes straight out of the other's pocket. The second was exact tree enumeration.

This time I gave four agents a shared orchard. Each agent gets a point for every fruit it picks. The catch is that the fruit left on the trees determines how much grows back. If I take the last one, I get my point and all four players lose a source of food.

**Can four independent learners find a way to keep the orchard productive when each gets paid only for what it picks?** And if they do, what happens when a stranger turns up who has no intention of playing along?

Whenever behaviour looked clever or broken, I wanted to know whether the agents had discovered something on their own, or were simply following the exact arithmetic I had built into the world.

## What is the fifth fruit worth?

There are four 3 × 3 patches on an 11 × 11 grid. Each starts with nine fruit. After every simultaneous move, every empty soil tile gets an independent chance to regrow. That chance depends on how many fruit survived in its patch.

Say there are five fruit left. Four empty tiles each have a 2.4% chance of growing one back. That gives me 0.096 new fruit per patch per step on average, the same peak rate as leaving six. Pick one more and the five empty tiles each have just a 0.8% chance. Expected growth drops to 0.040, a **58.3% cut**. Empty the patch and it stays dead for the rest of the 200 steps.

I tuned the regrowth curve to make restraint worthwhile for the group while giving an individual a reason to break ranks. Then I checked it on 600 fresh, seat-balanced games per team mix. Both scripts could see every tree. Greedy headed for the nearest fruit. Restrained aimed for a patch where picking alone would leave at least five.

| Team | Each restrained player | Each greedy player | Team harvest |
| :--- | ---: | ---: | ---: |
| Four restrained | 20.51 | · | 82.05 |
| Three restrained, one greedy | 6.79 | **23.76** | 44.13 |
| Four greedy | · | 9.41 | 37.63 |

I would much rather live in the first orchard than the last. But if the other three keep holding back, I can pocket an extra 3.25 fruit by switching to Greedy. The cost falls mostly on them. That is the externality.

## Why everyone learnt to rush

I then trained four agents using Independent PPO (IPPO) across five locked seeds (`11, 29, 47, 73, 101`) after calibrating on excluded seed `137`. Each seat had separate actor and critic networks (`2 × 64` ReLU layers with LayerNorm before the output, carrying forward the Entry 02 lesson), seeing a local 5 × 5 view, its position, remaining time, global stock fraction, and recent harvest rate.

No parameters, rewards, or observations were pooled. The full baseline and its later exploiter tests ran 36.48 million sampled joint transitions on CPU in under five minutes.

**Bare IPPO emptied all 1,000 held-out orchards.** The median game ran out of fruit at step 15. I had given the agents another 185 steps to walk around an empty grid.

<div class="study" data-study="0"><div class="modes" role="group" aria-label="Replays & sandbox"><button aria-pressed="true">Side by side</button><button aria-pressed="false">Replays & sandbox</button></div><div class="orchard-film" data-scene="0" hidden></div><div class="orchard-extra" hidden><iframe title="Orchard replays and live sandbox" loading="lazy" height="820" src="../../../../media/2026/12/can-private-harvesters-protect-a-shared-orchard/viewer.html?embedded=3"></iframe></div></div>

One awkward benchmark was a random walk. It collected 49.26 fruit against IPPO's 38.01. Wandering around gave the orchard time to grow. Even the Gini score looked reassuringly low at 0.065. Everyone got an almost equal share of a dead orchard.

I went back to the first ten updates. I froze three actors, swapped in the fourth actor's new weights and replayed the same worlds. I did that for every seat on every seed.

In **200 out of 200 comparisons**, the updated player gained fruit and its partners collectively lost fruit. The average gain was 1.10 fruit. The other three lost 1.37 between them.

When I put all four updated players back together, harvest per agent fell from 12.37 to 9.95 over those ten updates. Yet the discounted return they were chasing rose from 6.75 to 8.84.

Bare IPPO wasn't broken. Under private rewards, stripping the orchard faster *was* progress according to the discounted return it was optimising. To separate impatience from the externality itself, I checked what happened when I changed the discount and the payout.

## What happens when the clock stops?

I changed two things independently. I could let each player keep its own harvest or split every fruit equally. And I could discount future rewards by 1% each step or give every step equal weight. I evaluated the same five training seeds on a fresh set of games.

| Mean team harvest | Private | Equally pooled |
| :--- | ---: | ---: |
| Discounted (γ = 0.99) | 38.12 | **100.29** |
| Undiscounted (γ = 1) | 38.74 | 99.77 |

Patience bought the private teams 0.62 extra fruit. Every orchard still emptied. Sharing at the original discount bought over 62 extra fruit. Somehow those local-view agents had even beaten the global-view Restrained script by nearly 18 fruit.

The pooled team kept patches at peak regrowth for 90.1% of patch observations through step 150. Then, in over half the games, the orchard emptied in the final 20 moves. Standing fruit is worth nothing when the episode ends.

I wanted to know whether the agents were using that deadline. Halfway through the episode I froze just the clock they could see. The game itself kept running. With team `C` (discounted, pooled harvest) selected in the chart, follow the two lines after step 180.

<div class="orchard-extra"><iframe title="Clock experiment and incentive comparisons" loading="lazy" height="820" src="../../../../media/2026/12/can-private-harvesters-protect-a-shared-orchard/clock.html?embedded=3"></iframe></div>

With the ordinary clock, 61.52% of the discounted pooled games ended empty. With the clock held at halfway, just **0.16%** did. I had put a deadline in the game and given the agents a clock. They had found their own use for it.

There was still room for the learning algorithm to surprise me. In the undiscounted pooled game I changed only how PPO estimated the advantage of an action, raising GAE λ from 0.95 to 1.00. Harvest fell on all five seeds, by 9.68 fruit on average. Even with identical incentives, the route to learning mattered.

## Would a preference for fairness do the trick?

Pooling had answered the question by removing the conflict. I went back to private harvest. This time I counted an orchard as productive only if the team picked at least 60 fruit, including ten during steps 101 to 180, and kept two patches alive at step 180.

First, I added **inequity aversion**. Each agent tracked an exponentially smoothed recent harvest rate and paid a penalty when falling behind (`α = 1.0`) or pulling ahead (`β = 0.6`). From first principles, the maximum extra discounted penalty a persistent leader can incur from grabbing one more fruit at `β = 0.6` is just `0.55`, still well below the `+1.0` immediate harvest.

As predicted, inequity aversion cut harvest Gini across all five seeds (`0.046` down to `0.026`) while **99.9% of orchards still collapsed** (`37.96` fruit). Four agents racing at the same speed pay zero inequality penalty.

So I crossed the analytical threshold. Setting `β = 1.5` (above the `1.09` single-fruit break-even and the `1.335` full-episode scripted threshold) flipped the incentive on paper. Against three restrained scripts, switching to Greedy now *lost* `1.36` discounted units (close to the `-1.41` calculation). Against three greedy scripts, however, Greedy still gained `+2.96`.

When I retrained all five neural seeds at `β = 1.5`, **every single team still collapsed**, averaging `38.04` fruit. The two scripts now faced a coordination problem. Restraint paid against restrained partners, but independent PPO still got stuck in mutual greed.

To verify that the networks and local sensors *could* learn restraint under private harvest, I ran a positive control that directly charged `-1.5` whenever a pick left a patch below five fruit. That made a destructive pick worth `-0.5` even on the last move. Every team in this phase could see the same local patch-density cues.

That one charge changed the result on all five seeds. The teams collected **89.82 fruit** on average with zero collapses. I also trained teams with the same charge and the option to tag a neighbour, temporarily stopping them from picking. They collected 87.21 fruit and kept every orchard alive too.

I replaced the fourth player with a stranger trained under the same rule on a different seed. Without tags, 90.0% of games stayed productive. With tags, 94.5% did. The newcomers shared patches with residents more often and yield fell by 14.2% and 12.0% respectively. The convention travelled reasonably well between teams who shared its incentives.

The `-1.5` charge produced restraint on every seed, but I had written the five-fruit rule straight into the reward. At `β = 1.5`, making restraint pay against restrained partners gave independent learners no guarantee of finding it.

## What if the newcomer ignores the charge?

Without `NashConv / 2`, my main test of whether behaviour holds up was an **empirical exploiter probe**. I froze three trained residents, dropped a fresh PPO learner into seat four with **purely private harvest rewards** (no pooling, no fairness penalty, no conservation charge), and trained it to exploit them.

The probe proved its worth straight away on bare IPPO. Even inside an orchard typically dying on step 15, the adaptive newcomer gained **`+4.38` fruit per game** over the seat it replaced (winning on 4 of 5 hosts). On Seed 101 it raided `+8.26` fruit while crushing resident A3 from `11.12` down to `2.70`.

On Seed 29 the original agent actually beat the probe by `0.32` fruit, a useful reminder that an RL probe can miss a better response.

The conservation teams had left a well-stocked pantry for the first visitor who ignored the charge. A single selfish newcomer emptied **97.3%** of orchards without tags and **93.4%** with them. In the latter games the visitor took 28.17 fruit on average. Each resident took 6.53.

A tag costs the sender its current turn and its next chance to pick. The target keeps its current move, then loses four opportunities to pick or tag. Watch player 4 after the ban expires.

<div class="study" data-study="1"><div class="modes" role="group" aria-label="All 16 replays"><button aria-pressed="true">Side by side</button><button aria-pressed="false">All 16 replays</button></div><div class="orchard-film" data-scene="1" hidden></div><div class="orchard-extra" hidden><iframe title="Local tagging replays" loading="lazy" height="820" src="../../../../media/2026/12/can-private-harvesters-protect-a-shared-orchard/local-tags.html?embedded=3"></iframe></div></div>

### Did the tags actually help?

Across the games with tags, the visitor helped destroy 5,012 patches. In 3,021 cases it had been out of sight for all four preceding moves. In another 1,567 it was visible but ineligible. That left just **424 patch losses** where a resident could have tagged the visitor in time.

Even so, visitors took slightly less fruit against teams trained with tags. I nearly took that as evidence of deterrence. Then I realised I was comparing different teams.

I froze all four policies and replayed the same worlds twice. Only the residents’ permission to tag changed. I plotted the difference in the visitor’s running harvest. Below zero, tagging is costing the visitor fruit.

<figure class="orchard"><button type="button" class="chart-view" aria-haspopup="dialog" data-src="../../../../media/2026/12/can-private-harvesters-protect-a-shared-orchard/crossover.svg"><picture><source type="image/svg+xml" srcset="../../../../media/2026/12/can-private-harvesters-protect-a-shared-orchard/crossover.svg"><img src="../../../../media/2026/12/can-private-harvesters-protect-a-shared-orchard/crossover.png" loading="lazy" alt="The visitor falls behind by 1.59 fruit at step 20, pulls ahead at step 73 and finishes 1.98 fruit ahead."></picture></button>
<figcaption>Same four players, with and without resident tags. Each point is the mean difference across five hosts.</figcaption></figure>

Had I stopped at step 20, I would have reported that policing worked. At step 73 the visitor pulled ahead on average. By the end, **the visitor had gained on all five hosts**.

The orchard lasted about 23 steps longer and grew 2.99 extra fruit on average. Even with regrowth switched off, the visitor gained 0.65 fruit. One possible reason is that a resident busy tagging has given up a turn it could have spent picking.

## Could I design a tag worth using?

That reversal exposed a gap in my design. I had tested a short-range, four-turn tag without checking whether *any* private-reward policing rule actually worked on paper.

I decided to run another neural experiment only if the incentives worked for simple scripts first. Did a selfish picker lose by going greedy? Did policing pay the player who spent a turn on it, even if others also policed? Could that same player earn more by using the tag offensively?

I tried 96 combinations of reach, ban length, sender cost, mark duration and targeting rules. Each used 3,072 matched worlds. I checked the closest case under each targeting rule on 12,288 fresh worlds. I counted only each player's own fruit, discounted by 1% per step.

I split the mechanics into two classes to stay honest about what was baked in. **Class A** allowed tagging any eligible neighbour in range, while **Class B** built the ecological rule into the legal action mask so only players marked for dropping a patch below five could be tagged.

In both classes, an enforcer followed the restrained route and tagged the nearest eligible marked player whenever possible. An opportunist followed the same route but tagged any eligible rival between planned picks, at most once every four turns. I also tried that tactic on the greedy route.

At a range of two tiles, Greedy always gained. At ten, anyone on the board could intervene, and joining one existing enforcer always cost the second player fruit. Only **five tiles and a 48-turn ban** both deterred Greedy and made policing pay with zero, one or two other enforcers.

In the closest rule-gated case, three enforcers facing Greedy cut collapse from 95.94% to 0.12% compared with three restrained players who never tagged. Team harvest climbed from 44.14 to 70.12.

But unrestricted tagging paid the opportunist in all 48 Class A settings. At that same five-tile reach and 48-turn ban, with a two-turn sender cost and a one-turn mark, it gained 4.11 discounted fruit. Almost all its targets were unmarked.

### Who gives up the next fruit?

Switching the legal mask to **Class B** cut the opportunist's gain from `+4.11` down to **`+0.0331`**, yet the strongest setting still missed the final gate.

Two restrained players can pick at the same time and accidentally cross the five-fruit threshold. Now suppose two neighbours both see the mark. The first tag imposes a 48-turn ban. What does the second buy?

<div class="study" data-study="2"><div class="modes" role="group" aria-label="All 14 replays"><button aria-pressed="true">Side by side</button><button aria-pressed="false">All 14 replays</button></div><div class="orchard-film" data-scene="2" hidden></div><div class="orchard-extra" hidden><iframe title="Matched policing replays" loading="lazy" height="820" src="../../../../media/2026/12/can-private-harvesters-protect-a-shared-orchard/enforcement.html?embedded=3"></iframe></div></div>

The second tag adds **zero turns**. The sender still gives up the chance to pick. In 1,567 of the 1,653 games where the opportunist first acted differently, it prioritised a planned pick over a tag. In 1,533 of those cases somebody else was already tagging the target.

I checked one more player who followed the restrained route and never tagged. Against three enforcers it earned 10.2026 discounted fruit. The opportunist earned 10.1201 and the always-enforcing player 10.0870. The small advantage came from leaving some of the work to somebody else.

No setting cleared all three tests, so I stopped before another neural sweep. Three other rule-gated settings remained statistically unresolved. I can say where these scripts broke down. Whether learners could discover a better division of labour is still open.

<button type="button" class="chart-view phase" aria-haspopup="dialog" data-src="../../../../media/2026/12/can-private-harvesters-protect-a-shared-orchard/phase_diagram.svg">Zoom in on the full phase diagram</button>

## What did I put in, and what did the agents learn?

I can get four independent learners to keep an orchard productive. I can even swap in a stranger, provided the stranger shares the same incentive. **I haven't shown that four players paid only for their own harvest can learn to protect it against a selfish newcomer.**

| Experiment | Supplied by design | Predicted on paper | What actually happened |
| :--- | :--- | :--- | :--- |
| **Baseline & probes** | Regrowth dilemma, 200-step horizon, local 5 × 5 view | Restrained scripts beat greedy ones. Private IPPO collapses. | Bare IPPO emptied 1,000/1,000 orchards (median step 15, `38.01` fruit). The selfish probe still gained `+4.38` fruit. |
| **Incentives & clock** | Private vs. pooled fruit, `γ = 0.99` vs. `1.00`, `λ = 0.95` vs. `1.00`, visible clock | Removing the discount leaves the externality intact. Pooling rewards regrowth. | Private `γ = 1.00` still saw `100%` collapse. Pooled `γ = 0.99` hit `100.29` fruit with endgame stripping. Freezing the clock cut collapse from `61.52%` to `0.16%`. Raising `λ` to `1.00` cost `9.68` fruit on average, with losses on 5/5 seeds. |
| **Preferences & tags** | Inequity aversion (`β = 0.6`, `1.5`), local 4-turn tags, `-1.5` charge below five fruit | `β = 1.5` reverses the gain from defection against restraint. The charge sustains stock. | Scripted defection lost `1.36` at `β = 1.5`, yet 5/5 PPO teams collapsed (`38.04` fruit). The charge worked on 5/5 seeds (`89.82`) and with swaps, then saw `97.3%` collapse against a selfish probe. Residents lacked a timely tag for `91.5%` of losses. Tags gave the visitor `+1.98` fruit. |
| **Private policing** | 96 settings for reach, bans, cost, marks and targeting. Class B protected unmarked players. | Longer reach and bans deter greed. Unrestricted tags invite mugging, wide reach invites free-riding. | Range 5 and a 48-turn ban cut collapse against Greedy from `95.94%` to `0.12%`. Mugging paid in 48/48 Class A settings (`+4.11` at that reach and ban). Skipping duplicate tags paid `+0.0331` in Class B. I stopped before neural training. |

I had strong control whenever I paid directly for the outcome I wanted, and freezing the clock let me separate the rules I supplied from the endgame stripping the networks discovered on their own. Even with the incentives in place, changing GAE `λ` cost nearly ten fruit under the same objective, all five teams missed the restrained outcome that fairness made viable on paper, and policing broke down through blindness, mugging and duplicate effort.

That leaves me wondering whether players could take turns, or keep a threat of enforcement alive if they met the occasional defector during training. Both questions run into **partial observability and communication**.

**Entry 04** will step into a clean, minimal asymmetric-information world with a **rally-style driver and co-driver**, where one agent sees the road ahead and has to pass learned pace notes to a driver with limited visibility.

The goal is to find out whether independent learners actually learn to send and listen to messages, whether those protocols survive partner swaps, and what happens to a working channel the moment incentives stop lining up.

<script defer src="../../../../media/2026/12/can-private-harvesters-protect-a-shared-orchard/orchard.js?v=reading4"></script>