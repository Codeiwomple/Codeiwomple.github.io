Title: My son beat me at my own game, so I trained 25 neural networks
Author: Conor McGough
Date: 2026-12-18 12:00
Slug: my-son-beat-me-at-my-own-game-so-i-trained-25-neural-networks
Status: published
Category: RL diary
Series: RL diary
Series_slug: rl-diary
Series_order: 4
Series_label: 04
Sketch: wingsuit
Featured: true
Entry: 04
Shareimage: media/2026/12/proximity/hook_proximity.png
Summary: My son beat me at my own iPhone wingsuit game with a 300-second run. I spent a weekend cloning the physics engine and training 25 neural networks to settle the score. Along the way, the first-draft AI flew worse than letting go of the phone, and blinding the far half of the sensor somehow doubled the win rate.

<style>
.prose > .ep4-figure {width:100%;max-width:900px!important}
.prose > table {font-size:clamp(.78rem,1.28vw,.88rem)}
.prose > table :is(th,td) {overflow-wrap:normal;hyphens:none}
.prose > table td:not(:first-child){white-space:nowrap}
@media(max-width:1050px){
 .prose > table {display:block;overflow:auto}
 .prose > table :is(td,th):first-child {position:sticky;left:0;max-width:9rem;min-width:6rem;background:var(--paper);border-right:1px solid var(--hair)}
 .prose > table th:first-child {background:var(--surface)}
 .prose > table th {min-width:10ch}
 .prose > table td:first-child {min-width:9.5rem}
}
</style>

I built an iPhone wingsuit game called [*Proximity*](https://apps.apple.com/gb/app/proximity-find-your-line/id6831708339). Then my son casually beat me at my own game with a run of roughly 300 seconds.

A normal person might practise, or simply admit defeat. I turned to reinforcement learning to help preserve nature's hierarchy: cloning the Unity physics engine over a weekend, firing up my laptop GPU, and training 25 neural networks across 314.6 million steering decisions to settle the score.

Before anyone calls child protective services on the benchmarking methodology, let me get the fair-fight disclaimer out of the way immediately. He flew for five minutes with two thumbs on a phone screen looking at 3D graphics. I gave my neural networks a clean geometric radar built directly from the game's collision geometry, clicking left, neutral, or right ten times a second. This is an RL field notebook, not a fair fight. The 300-second line is simply a shared yardstick on the exact same physics, not a claim of human-equivalent vision, and no score went anywhere near a leaderboard.

Here is what one of the trained networks actually looks like flying the real Unity build past the five-minute mark. The clip speeds through the opening stages, drops to real time for the rock chicane, skips the middle of the forest, and drops back to real time as it crosses 300 seconds at 108 m/s (roughly 240 mph):

<figure class="ep4-figure" style="grid-column:1/-1;margin-inline:auto;max-width:100%">
<video controls playsinline preload="metadata" poster="../../../../media/2026/12/proximity/hook_proximity.png" style="display:block;width:100%;height:auto;border:1px solid #dadbd0">
  <source src="../../../../media/2026/12/proximity/e11_linkedin_reel.mp4" type="video/mp4">
</video>
<figcaption>Real stock Unity 3D replay driven strictly from saved 10 Hz network commands, paired with the live Ego Radar HUD (54.8 s highlight cut; zero replay drift). · <a href="../../../../media/2026/12/proximity/e11_full_hud.mp4">Full 6-minute HUD video</a> · <a href="../../../../media/2026/12/proximity/e11_full_raw.mp4">Full raw gameplay</a></figcaption>
</figure>

Below is what happened when I turned reinforcement learning loose on my own game, including the two predictions the data blew up and a 0.392-millimetre near miss at top speed. You can also read a more detailed, sciency companion post ([Part 2 · My son beat me at my own game: the details](../my-son-beat-me-at-my-own-game-the-details/)) that explains the inner workings in depth and applies the lessons from earlier entries in my RL diary.

<h2 id="leaving-the-toy-box">1. The game (and the rules of the rematch)</h2>

If you have not played [*Proximity*](https://apps.apple.com/gb/app/proximity-find-your-line/id6831708339), the rules fit on a napkin. You pilot a wingsuit down a procedurally forested mountain. Forward motion is automatic and you cannot brake. You get three controls: **Left**, **Neutral**, or **Right**. Steering has momentum, so reversing direction takes a beat. There are no pickups, no extra lives, no near-miss bonus points, and no finish line. The first contact with a tree or canyon wall ends the run, and your score is simply how long you stayed alive, rounded down to tenths of a second.

Every 25 seconds, the mountain changes character:

1. **Glacier Crevasse (`0–25 s`):** Seeded pine trees on an angled mountain shelf.
2. **Alpine Basin (`25–50 s`):** Faster pines across a wider basin.
3. **Pine Forest (`50–75 s`):** Denser pines through a weaving valley.
4. **Woodland River (`75–100 s`):** No trees, just tight canyon bank slalom.
5. **River Chicane (`100–125 s`):** Rapid alternating rock shoulders narrowing the gorge.
6. **Endless Forest (`125 s` onward):** Bare deadwood trunks with a much less forgiving hitbox. By 145 seconds, forward speed locks at **108 m/s**.

Surviving 300.0 seconds means stringing together 3,000 consecutive steering decisions across **25.59 kilometres** of mountain. By the 360-second safety cutoff, the pilot has flown **32.07 kilometres**.

Running a live 3D game engine inside a training loop would have taken weeks, so I exported the exact mountain geometry and obstacle layouts out of Unity into a fast Python physics clone (about 1.8 hours of GPU training time for all 25 networks combined). To make sure the fast simulator never cheated by a single millimetre, I replayed **every single final test flight** back inside an unmodified copy of the real Unity game. Every frame matched bit for bit.

<h2 id="deliberate-design">2. Giving a neural network eyes</h2>

When you train an AI on a textbook benchmark, someone has already decided what the network gets to see. On your own game, you have to build its eyes yourself.

There is one immediate catch with [*Proximity*](https://apps.apple.com/gb/app/proximity-find-your-line/id6831708339): between launch and Endless Forest, forward speed more than triples. Sixty metres ahead gives you nearly two seconds to react at the start, and barely half a second at top speed.

So I tested two very different ways of showing the mountain to the same reinforcement learning algorithm (**PPO**), alongside a few tweaks to see what actually mattered:

* **The Tree List (Arm A):** Hand the network a sorted table of the 16 nearest trees ahead (how far left or right, how far ahead in metres, and how wide), plus upcoming distances to the canyon walls and basic flight telemetry. Clean, obvious, and the first thing most engineers try.
* **The Full Radar (Arm B):** Project the next **2.8 seconds** of flight onto a small top-down grid centred on the pilot. One layer lights up trees; the second lights up canyon banks. Crucially, the vertical axis is **seconds away**, not metres. A tree one second ahead sits on the exact same row whether you are gliding at launch or screaming down Endless Forest at 108 m/s.
* **Three targeted twists (Arms C, D, and E):** Using that exact same radar, I tested whether practising mid-course starts in later stages helped (**Arm C · Mixed starts**), what happened when a network only ever practised on 8 forests instead of 128 (**Arm D · Eight courses**), and what happened if I deliberately **masked the furthest 16 rows of the radar** so it could only see **1.2 seconds** ahead (**Arm E · Short radar**).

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

To keep myself honest, I also ran two non-AI baselines on the exact same **50 unseen test courses**: a simple hand-coded **Nearest threat** dodge reflex, and **TreeFieldPilot**, a built-in search bot I originally wrote to test the game. Unlike the neural networks, my search bot gets to cheat with a crystal ball: it looks directly into the game's geometry and simulates dozens of future flight paths before picking every turn.

<h2 id="the-scoreboard">3. Did it beat my son? (And three things that surprised me)</h2>

Every network trained for 12.6 million decisions, was frozen with zero cherry-picking, and flew all **50 unseen test courses** from a fresh Stage 1 launch out to impact or the six-minute cutoff (five independent training runs per setup, for 250 test flights each).

The short verdict: **yes, the neural networks beat 300 seconds.** The much better story is *which* one won.

| Pilot | Flights | Median time | Best time | Beat 300.0 s | Still flying at 360 s |
|---|---:|---:|---:|---:|---:|
| Hands off (Idle) | 50 | 4.75 s | 9.70 s | 0.0% | 0 |
| Random buttons | 50 | 4.05 s | 8.30 s | 0.0% | 0 |
| Simple dodge reflex | 50 | 12.50 s | 34.30 s | 0.0% | 0 |
| My search bot (`TreeFieldPilot`) | 50 | ≥360.00 s | ≥360.00 s | 96.0% | 48 |
| **A · Tree list** | 250 | 4.10 s | 10.30 s | 0.0% | 0 |
| **B · Full radar (2.8 s)** | 250 | 227.40 s | ≥360.00 s | 32.0% | 53 |
| **C · Mixed starts (2.8 s)** | 250 | 238.90 s | ≥360.00 s | 36.8% | 75 |
| **D · Eight courses (2.8 s)** | 250 | 209.15 s | ≥360.00 s | 30.4% | 50 |
| **E · Short radar (1.2 s)** | 250 | **≥360.00 s** | **≥360.00 s** | **64.4%** | **145** |

*Greedy control from fresh Stage 1 launches on 50 unseen courses; displayed times round down to tenths. `≥` marks flights still airborne at the 360 s cutoff. Full greedy and sampled breakdowns live in [the test summary](../../../../media/2026/12/proximity/test_summary.csv).*

<figure class="ep4-figure" style="grid-column:1/-1;margin-inline:auto;max-width:100%">
<a href="../../../../media/2026/12/proximity/survival_stages.svg" aria-label="Open full-size figure"><img loading="lazy" src="../../../../media/2026/12/proximity/survival_stages.svg" style="display:block;width:100%;height:auto" alt="Share of pilots still flying over six stages. Greedy and sampled PPO on the same 50 held-out courses, with two reference controllers and a magnified view of the opening 25 seconds."></a>
<figcaption>Share of pilots still airborne from launch to 360 seconds. The rust line marks the approximate five-minute human record. · <a href="../../../../media/2026/12/proximity/episodes.csv">Flights</a> · <a href="../../../../media/2026/12/proximity/survival_stages.png">PNG</a></figcaption>
</figure>

Three results jumped straight off that chart:

**1. The "obvious" input flew worse than letting go of the phone.**
Arm A (the sorted list of 16 nearest trees) completely flatlined. Its median flight lasted **4.10 seconds**, slightly worse than doing nothing at all (**4.75 seconds**), and its longest run out of 500 greedy and sampled attempts was **12.10 seconds**. Switching to the time-space radar in Arm B jumped median survival straight to **227.40 seconds**, clearing the five-minute mark on **80 of 250 flights**. How you show a world to a neural network matters enormously.

**2. Zero greedy canyon crashes.**
Before running the sweep, I was sure launch-only Arm B would barely ever survive long enough to practise Woodland River (`75 s`) and River Chicane (`100 s`), and would slam straight into the rock walls. Look at the completely flat shelf between 75 and 125 seconds in the top panel above. Arm B reached the river on **226 greedy flights**, and **all 226 sailed cleanly through both canyons into Endless Forest**. Across all **1,000 greedy flights** from the four radar setups, **not a single network ever hit a river or chicane bank**. Once the canyon walls lit up cleanly on the radar, steering the gorge was effortless. Almost all crashes happened later, weaving through 108 m/s deadwood.

**3. The "handicapped" short-sighted pilot crushed everyone.**
Arm E was supposed to be a cautionary tale proving that cutting vision from 2.8 seconds down to 1.2 seconds gets you killed at top speed. Instead, **Arm E beat my flagship 2.8-second pilot on all five independent training seeds**, clearing 300 seconds on **161 of 250 unseen flights (64.4%)**, with **145 flights still flying at six minutes**. My single strongest network (`E11`) beat 300 seconds on **41 of 50 unseen courses (82.0%)**.

Why did taking away the far 1.6 seconds of vision help so much? My experiment proves the effect cleanly across every seed without pinning down the exact internal cause. Still, looking at the radar frames gives a strong clue: even at 108 m/s, 1.2 seconds still spans roughly 130 metres ahead, plenty of room to dodge, while 2.8 seconds packs over 300 metres of overlapping trunks into a tiny network. Sometimes giving an AI less horizon does not rob it of foresight; it just clears the clutter from its view.

<h2 id="inside-the-flight">4. Climb inside the cockpit</h2>

Tables only tell half the story. Below is an interactive flight recorder loaded with three real test excerpts, showing the top-down course beside the exact radar grid the network saw, its live Left / Neutral / Right confidence bars, and its internal estimate of how safe it feels (`Critic V(t)`):

1. **01 · Five minutes (`C11`):** Weaving through Endless Forest at 108 m/s right across the 300.0-second mark.
2. **02 · Past the planner (`C101`):** Flying straight through an unseen pine forest that killed my built-in search bot at 49.8 seconds, then continuing all the way to six minutes.
3. **03 · Point of no return (`E11`):** Hit **Key moment** to freeze just before a crash at 199.61 seconds and see what happened when I tested holding Left, Neutral, or Right from each preceding step. Holding Right still escaped cleanly 0.21 seconds before impact; a tenth of a second later, every single option hit the tree.

<div class="ep4-flight" id="flight-03" data-base="../../../../media/2026/12/proximity/" data-source="flight_scrubber.json">
<style>
.ep4-flight{
 --ink:#132d3c;--muted:#4a606c;--green:#176365;--rust:#b44c33;--rule:#dadbd0;
 --paper:#f8f7f2;--wash:#f1efe6;--mono:ui-monospace,"DejaVu Sans Mono",monospace;
 grid-column:1/-1!important;display:block;min-width:0;width:100%;max-width:900px;
 padding:clamp(11px,2vw,23px);margin:1.5rem auto 2rem;color:var(--ink);
 border:1px solid var(--rule);border-top:3px solid var(--green);background:var(--paper);
 font:15px/1.44 system-ui,sans-serif;font-variant-numeric:tabular-nums;letter-spacing:normal;text-align:left;
 container-type:inline-size;overflow-wrap:anywhere
}
.ep4-flight,.ep4-flight *{box-sizing:border-box;min-width:0}
.ep4-flight [hidden]{display:none!important}
.ep4-flight .ep4-flex,.ep4-flight .ep4-legend{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:6px 12px}
.ep4-flight .ep4-tag,.ep4-flight .ep4-label span,.ep4-flight .ep4-count,.ep4-flight .ep4-caption,.ep4-flight .ep4-legend,.ep4-flight .ep4-picker,.ep4-flight .ep4-forks span,.ep4-flight summary{
 color:var(--muted);font:12px/1.45 var(--mono);font-variant-numeric:tabular-nums
}
.ep4-flight .ep4-tag>span:first-child{
 color:var(--green);font-weight:700;text-transform:uppercase;letter-spacing:.1em
}
.ep4-flight .ep4-titleline{margin:10px 0 12px}
.ep4-flight .ep4-title{font:500 32px/1.15 Georgia,"DejaVu Serif",serif;letter-spacing:-.03em}
.ep4-flight .ep4-picker{display:flex;align-items:center;gap:8px}
.ep4-flight :is(button,select){margin:0;max-width:100%;padding:7px 11px;border:1px solid #93b1a9;border-radius:4px;background:var(--paper);color:var(--green);font:600 13px/1.4 system-ui,sans-serif;min-height:36px;cursor:pointer}
.ep4-flight .ep4-picker select{max-width:min(328px,70cqw);text-overflow:ellipsis}
.ep4-flight :is(button,select):hover{border-color:var(--green)}
.ep4-flight button.ep4-play{background:var(--green);border-color:var(--green);color:white}
.ep4-flight button:disabled{opacity:.5;cursor:default}
.ep4-flight :focus-visible{outline:2px solid var(--rust);outline-offset:3px}
.ep4-flight .ep4-line{border-top:1px solid var(--rule);padding-top:11px;margin-top:11px}
.ep4-flight .ep4-state{font-weight:600;background:var(--wash);border:0;padding:8px 10px}
.ep4-flight .ep4-count{display:flex;gap:20px;justify-content:space-between;font-size:14px;color:var(--ink)}
.ep4-flight .ep4-count span:first-child{color:var(--green);font-weight:700}
.ep4-flight .ep4-pair,.ep4-flight .ep4-readouts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
.ep4-flight .ep4-pair{margin-top:11px}
.ep4-flight .ep4-label{margin:0 0 6px;align-items:baseline;font-size:14px}
.ep4-flight .ep4-label b{font-weight:650}
.ep4-flight canvas{display:block;width:100%;height:auto;aspect-ratio:380/318}
.ep4-flight .ep4-legend{justify-content:flex-start;gap:5px 12px;font-size:11px;padding:6px 0}
.ep4-flight .ep4-legend i{display:inline-block;width:9px;height:9px;background:#486475;margin-right:5px}
.ep4-flight i.ep4-tree{border-radius:50%;background:var(--rust)}
.ep4-flight i.ep4-path{background:var(--green);height:3px;width:12px;vertical-align:middle}
.ep4-flight .ep4-slide{display:grid;grid-template-columns:86px minmax(50px,1fr) auto;align-items:center;gap:14px;margin:7px 0 11px}
.ep4-flight input[type=range]{accent-color:#187775;display:block;width:100%;margin:0;min-height:28px;cursor:ew-resize}
.ep4-flight input[type=checkbox]{accent-color:#187775;vertical-align:middle;margin:0 4px 1px 0}
.ep4-flight .ep4-switches label{color:var(--green);font-size:13px;font-weight:500;cursor:pointer}
.ep4-flight .ep4-buttons{gap:6px}
.ep4-flight .ep4-policy>div{display:grid;grid-template-columns:5.1em 1fr 4.7em;gap:.6em;align-items:center;margin:5px 0;font:13px/2 var(--mono);color:var(--muted)}
.ep4-flight .ep4-policy .ep4-chosen{color:var(--green);font-weight:700}
.ep4-flight .ep4-policy div div{height:10px;background:#e2e3d9}
.ep4-flight .ep4-policy i{height:100%;display:block;background:#87a5a6}
.ep4-flight .ep4-policy .ep4-chosen i{background:var(--green)}
.ep4-flight .ep4-policy div span:last-child{text-align:right}
.ep4-flight .ep4-gauge{padding:5px 3px 0}
.ep4-flight .ep4-axis{height:5px;background:#d4ded6;position:relative}
.ep4-flight .ep4-axis:before{content:"";width:1px;position:absolute;left:50%;top:-3px;height:11px;background:var(--ink)}
.ep4-flight .ep4-axis div{position:absolute;top:-4px;width:13px;height:13px;border-radius:50%;background:var(--green);border:1px solid var(--paper);transform:translateX(-50%)}
.ep4-flight .ep4-gauge .ep4-caption{margin-top:3px;font-size:11px}
.ep4-flight .ep4-value{margin:3px 0}
.ep4-flight .ep4-chart{cursor:crosshair;aspect-ratio:auto;height:60px}
.ep4-flight .ep4-note{font-size:13px;line-height:1.5;color:var(--muted)}
.ep4-flight .ep4-note b{color:var(--ink);display:block;margin-bottom:4px}
.ep4-flight summary{font-weight:600;color:var(--green);cursor:pointer;margin-top:10px}
.ep4-flight .ep4-notes .ep4-note{margin-top:7px}
.ep4-flight .ep4-forks{margin:11px 0;padding:10px 12px;background:var(--wash);font-size:14px}
.ep4-flight .ep4-outcomes{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));margin:8px 0;gap:9px}
.ep4-flight .ep4-outcomes>div{padding:5px 0;border-top:2px solid var(--rust);font:12px/1.4 var(--mono);color:var(--rust)}
.ep4-flight .ep4-outcomes .ep4-clear{color:var(--green);border-top-color:var(--green)}
.ep4-flight .ep4-outcomes b{margin-right:5px;color:var(--ink)}
@container(max-width:640px){
 .ep4-flight .ep4-title{font-size:25px}
 .ep4-flight .ep4-tag,.ep4-flight .ep4-label span,.ep4-flight .ep4-caption,.ep4-flight .ep4-forks span{font-size:11px}
 .ep4-flight .ep4-picker{flex:1 1 100%;margin-top:3px}
 .ep4-flight .ep4-picker select{max-width:none;flex:1}
 .ep4-flight .ep4-state{font-size:14px;padding:6px 8px}
 .ep4-flight .ep4-count{font-size:12px}
 .ep4-flight .ep4-label{font-size:13px}
 .ep4-flight .ep4-pair{gap:8px}
 .ep4-flight .ep4-pair .ep4-label{gap:3px}
 .ep4-flight .ep4-legend{gap:4px 6px;font-size:10px}
 .ep4-flight .ep4-legend i{width:6px;height:6px;margin-right:3px}
 .ep4-flight i.ep4-path{height:2px;width:8px}
 .ep4-flight .ep4-slide{gap:8px;grid-template-columns:66px minmax(40px,1fr) auto;margin-top:2px}
 .ep4-flight :is(button,select){padding:6px 8px;font-size:12px}
 .ep4-flight .ep4-switches label{font-size:12px}
 .ep4-flight .ep4-buttons{width:100%;display:grid;grid-template-columns:1fr 1fr auto}
 .ep4-flight .ep4-readouts{grid-template-columns:1fr;gap:4px}
 .ep4-flight .ep4-policy>div{font-size:12px;line-height:1.5;margin:4px 0}
 .ep4-flight .ep4-outcomes b{display:block}
 .ep4-flight .ep4-note,.ep4-flight .ep4-outcomes>div{font-size:12px}
}
@container(max-width:385px){
 .ep4-flight .ep4-tag{display:grid;gap:3px}
 .ep4-flight .ep4-count{width:100%}
 .ep4-flight .ep4-pair .ep4-label{display:grid;gap:1px}
}
@container(max-width:260px){
 .ep4-flight .ep4-pair{grid-template-columns:1fr}
 .ep4-flight .ep4-buttons{display:flex}
}
</style>
<div class="ep4-flex ep4-tag"><span>RL diary / 04 &nbsp; <a href="https://apps.apple.com/gb/app/proximity-find-your-line/id6831708339">Proximity</a></span><span data-e4="reference"></span></div>
<div class="ep4-flex ep4-titleline">
 <div class="ep4-title" role="heading" aria-level="3">Inside the flight</div>
 <label class="ep4-picker">Flight <select data-e4="flight" aria-label="Recorded flight"></select></label>
</div>
<div class="ep4-flex ep4-line ep4-state">
 <div data-e4="stage"></div>
 <div class="ep4-count"><span data-e4="time"></span> <span data-e4="speed"></span></div>
</div>
<div class="ep4-pair">
 <div>
  <div class="ep4-flex ep4-label"><b>Course</b><span data-e4="scale"></span></div>
  <canvas data-e4="world" role="img" aria-label="Top-down course and recorded flight path"></canvas>
  <div class="ep4-legend">
   <span><i class="ep4-tree"></i>Trees</span><span><i class="ep4-bank"></i>Banks</span><span><i class="ep4-path"></i>Path</span>
  </div>
 </div>
 <div>
  <div class="ep4-flex ep4-label"><b>Ego radar</b><span data-e4="range"></span></div>
  <canvas data-e4="radar" role="img" aria-label="Obstacle and bank occupancy ahead"></canvas>
  <div class="ep4-legend"><span>2 × 28 × 33</span><span>0.1 s / row</span></div>
 </div>
</div>
<div class="ep4-slide">
 <button type="button" data-e4="play" class="ep4-play">Play</button>
 <div class="ep4-timeline">
  <input type="range" data-e4="step" aria-label="Decision in this flight" min="0" max="1" value="0" step="1">
  <div class="ep4-flex ep4-caption"><span data-e4="start"></span><span data-e4="stop"></span></div>
 </div>
 <select data-e4="rate" aria-label="Replay speed"><option value="0.25">¼×</option><option value="0.5" selected>½×</option><option value="1">1×</option><option value="2">2×</option></select>
</div>
<div class="ep4-flex ep4-options">
 <div class="ep4-flex ep4-buttons"><button type="button" data-e4="prev" aria-label="Previous command">−0.1 s</button><button type="button" data-e4="next" aria-label="Next command">+0.1 s</button><button type="button" data-e4="event">Key moment</button></div>
 <div class="ep4-flex ep4-switches">
  <label><input type="checkbox" data-e4="equal"> Equal scale</label>
  <label><input type="checkbox" data-e4="future" checked> Show recorded path ahead</label>
 </div>
</div>
<div class="ep4-forks" data-e4="fork" hidden>
 <div class="ep4-flex"><b>Hold one command</b><span data-e4="lead"></span></div>
 <div data-e4="outcomes" class="ep4-outcomes"></div>
 <div class="ep4-note" data-e4="cut"></div>
</div>
<div class="ep4-readouts ep4-line">
 <div>
  <div class="ep4-flex ep4-label"><b>Action probabilities</b><span data-e4="actual"></span></div>
  <div data-e4="policy" class="ep4-policy"></div>
 </div>
 <div>
  <div class="ep4-flex ep4-label"><b>Smoothed steering</b><span data-e4="steer"></span></div>
  <div class="ep4-gauge">
   <div class="ep4-axis"><div data-e4="needle"></div></div>
   <div class="ep4-flex ep4-caption"><span>−1</span><span>0</span><span>+1</span></div>
  </div>
  <div class="ep4-flex ep4-label ep4-value"><b>Critic V(t)</b><span data-e4="val"></span></div>
  <canvas class="ep4-chart" data-e4="trace" role="img" aria-label="Critic values along this excerpt"></canvas>
 </div>
</div>
<div class="ep4-line ep4-note"><b data-e4="result"></b><div data-e4="explain"></div></div>
<details class="ep4-notes"><summary>Reading the instruments</summary>
 <div class="ep4-note" data-e4="methods"></div>
</details>
<div data-e4="loading" role="status">Loading flight data…</div>
<script>
(async root => {
  "use strict";
  const el = name => root.querySelector('[data-e4="' + name + '"]');
  const inline = root.querySelector('script[type="application/json"]');
  let data;
  try {
    if (inline) data = JSON.parse(inline.textContent);
    else {
      const res = await fetch(root.dataset.base + root.dataset.source);
      if (!res.ok) throw Error('HTTP ' + res.status);
      data = await res.json();
    }
  } catch (err) {
    el('loading').textContent = 'Could not load this flight. Check the JSON path or open the offline preview.';
    throw err;
  }
  const flights = data.flights;
  const colors = {ink:'#132d3c',muted:'#4a606c',paper:'#f8f7f2',teal:'#176365',
    bank:'#486475',tree:'#b44c33',faint:'#dadbd0',wash:'#f1efe6'};
  const names = ['Left','Neutral','Right'];
  const stages = ['Glacier Crevasse','Alpine Basin','Pine Forest','Woodland River','River Chicane','Endless Forest'];
  const secs = t => Number(t).toFixed(1)+' s';
  const index = () => Number(el('step').value);
  const current = () => flights[Number(el('flight').value)];
  const text = (name,s) => {el(name).textContent = s;};
  let timer = 0;
  function canvas(name, w=380, h=318) {
    const box = el(name), width = Math.max(1,Math.ceil(box.clientWidth*devicePixelRatio));
    const height = Math.max(1,Math.ceil(box.clientHeight*devicePixelRatio));
    if (box.width!==width || box.height!==height) {box.width=width;box.height=height;}
    const c=box.getContext('2d');
    c.setTransform(width/w,0,0,height/h,0,0);
    c.clearRect(0,0,w,h);
    c.lineJoin='round';
    return c;
  }
  function line(c,pts,ink,lw=1,dash=[]) {
    if (!pts.length) return;
    c.beginPath();
    for (const [x,y] of pts) c.lineTo(x,y);
    c.setLineDash(dash); c.strokeStyle=ink; c.lineWidth=lw; c.stroke(); c.setLineDash([]);
  }
  function label(c,x,y,s,color=colors.muted,align='center',size=12) {
    c.font=size+'px monospace'; c.textAlign=align; c.textBaseline='middle';
    c.fillStyle=color; c.fillText(s,x,y);
  }
  function dot(c,x,y,r,color) {
    c.beginPath(); c.arc(x,y,r,0,2*Math.PI); c.fillStyle=color;c.fill();
  }
  function pilot(c,x,y,angle=0) {
    c.save(); c.translate(x,y); c.rotate(angle);
    c.beginPath(); c.moveTo(0,-10); c.lineTo(8,7);c.lineTo(0,4);c.lineTo(-8,7);c.closePath();
    c.strokeStyle='#fff';c.lineWidth=3.5;c.stroke();c.fillStyle=colors.ink;c.fill();c.restore();
  }
  function drawCourse(r,f,fork) {
    const c = canvas('world');
    const end = f.z_bins[27]-f.z, sy = 254/end;
    const sx = el('equal').checked ? sy : 380/68;
    const X = x => 190 + (x-f.x)*sx, Y = z => 268-(z-f.z)*sy;
    const zm = f.z_bins[Math.round(r.lookahead*10)-1];
    const x0=X(f.x-28), x1=X(f.x+28), y0=Y(zm);
    c.fillStyle=colors.bank; c.fillRect(0,0,380,318);
    c.fillStyle='#fcfbf6';
    // The exported bank samples can include more than one safe interval.
    for (let i=0;i<r.banks.length-1;i++) {
      const row=r.banks[i], next=r.banks[i+1], a=Y(row[0]),b=Y(next[0]);
      if (a<0 || b>318) continue;
      for(let j=1;j+1<row.length;j+=2) {
        const right=row.length===next.length?next:row;
        c.beginPath();c.moveTo(X(row[j]),a+.55);c.lineTo(X(row[j+1]),a+.55);
        c.lineTo(X(right[j+1]),b-.55);c.lineTo(X(right[j]),b-.55);c.closePath();c.fill();
      }
    }
    c.fillStyle='rgba(96,184,165,.15)'; c.fillRect(x0,y0,x1-x0,268-y0);
    for(const m of [-14,0,14]) line(c,[[X(f.x+m),0],[X(f.x+m),318]],'rgba(39,88,97,.22)',1,[3,4]);
    for (let j=3;j<28;j+=4) line(c,[[x0,Y(f.z_bins[j])],[x1,Y(f.z_bins[j])]],'rgba(46,90,98,.23)',1);
    for (const [x,z,radius,kind] of r.trees) {
      const px=X(x),py=Y(z),rx=radius*sx,ry=radius*sy;
      if(px+rx<0||px-rx>380||py+ry<0||py-ry>318) continue;
      c.beginPath();c.ellipse(px,py,rx,ry,0,0,2*Math.PI);c.fillStyle=colors.tree;c.fill();
      c.strokeStyle='#813823';c.lineWidth=.65;c.stroke();
      if (ry>2.4) dot(c,px,py,Math.min(ry*.48,2.2),kind==='deadwood'?'#522b23':'#f6d3ae');
    }
    c.setLineDash([5,4]); c.strokeStyle=colors.teal;c.lineWidth=1.6;c.strokeRect(x0,y0,x1-x0,268-y0);c.setLineDash([]);
    if (r.lookahead<2.8) {c.fillStyle='rgba(248,247,242,.55)';c.fillRect(0,0,380,y0);}
    const mapPath = points => points.map(([x,z])=>[X(x),Y(z)]);
    const before = r.path.filter(([x,z])=>z<=f.z && Y(z)<328);
    const after = r.path.filter(([x,z])=>z>f.z && Y(z)>-8);
    const here=[f.x,f.z];
    const trail=mapPath([...before,here]);
    line(c,trail,colors.paper,6);line(c,trail,colors.teal,3.7);
    if (el('future').checked) {
      const ahead=mapPath([here,...after]);
      line(c,ahead,'rgba(248,247,242,.88)',4,[5,4]);line(c,ahead,colors.teal,2.2,[5,4]);
    }
    if (fork) for (const branch of fork.branches) {
      const path = mapPath([here,...branch.path]);
      const shade = branch.clear?colors.teal:colors.tree;
      line(c,path,colors.paper,5);
      line(c,path,shade,2.8,branch.clear?[]:[4,3]);
      const [x,y]=path[path.length-1];
      dot(c,x,y,10,colors.paper);dot(c,x,y,8,shade);
      label(c,x,y,names[branch.a+1][0],'white');
    }
    pilot(c,190,268,Math.atan2(28*f.steer,f.speed));
    c.fillStyle=colors.paper;c.fillRect(0,0,78,21);
    label(c,39,11,'+'+Math.round(end)+' m',colors.ink);
    const length=sx<2.5?50:10;
    c.fillStyle=colors.paper;c.fillRect(0,294,length*sx+19,24);
    line(c,[[9,310],[9,314],[9+length*sx,314],[9+length*sx,310]],colors.ink,1.5);
    label(c,9+length*sx/2,303,length+' m',colors.ink);
    text('scale',el('equal').checked?'Equal scale':'Top down');
    el('world').setAttribute('aria-label','Flight at '+secs(f.t)+'. '+Math.round(end)+' m ahead. '+
      (el('equal').checked?'Equal scale.':'Forward distance compressed.')+(fork?' Three held commands overlaid.':''));
  }
  function drawRadar(r,f) {
    const c=canvas('radar'), rows=Math.round(10*r.lookahead);
    const cells=typeof f.radar==='string'?Uint8Array.from(atob(f.radar),k=>k.charCodeAt(0)):Uint8Array.from(f.radar.flat(2));
    if (cells.length!==1848) throw Error('Expected two 28 × 33 channels');
    // Each radar cell represents one 0.1 s slice. The near row is at the bottom.
    c.fillStyle='#d6e0da';c.fillRect(0,0,380,318);
    const sx=330/33,sy=254/28;
    for(let j=0;j<28;j++)for(let k=0;k<33;k++){
      const x=25+k*sx,y=268-(j+1)*sy;
      const tree=cells[j*33+k],bank=cells[924+j*33+k];
      if(j>=rows&&(tree||bank))throw Error('Masked radar row is non-zero');
      c.fillStyle=j>=rows?'#e9e8df':bank?colors.bank:tree?colors.tree:k===16?'#d4ebe2':'#fcfbf6';
      c.fillRect(x+.45,y+.45,sx-.88,sy-.88);
      if(tree&&bank){
        c.beginPath();c.moveTo(x+.5,y+.5);c.lineTo(x+sx-.5,y+.5);c.lineTo(x+.5,y+sy-.5);c.closePath();c.fillStyle=colors.tree;c.fill();
      }
    }
    const border=268-sy*rows;
    if(rows<28) {
      c.save(); c.beginPath(); c.rect(25,14,330,border-14); c.clip();
      for(let x=-318;x<380;x+=11)line(c,[[x,14],[x+318,332]],'#cbcdbf');
      c.fillStyle=colors.paper;c.fillRect(126,border/2-4,128,23);
      label(c,190,border/2+8,'Masked to zero',colors.muted);c.restore();
    }
    c.strokeStyle=colors.teal;c.lineWidth=1.5;c.strokeRect(25,border,330,268-border);
    for(let j=0;j<=28;j+=4){
      const y=268-sy*j;
      line(c,[[355,y],[360,y]],colors.muted);label(c,21,y,(j/10).toFixed(1),colors.muted,'right',11);
    }
    pilot(c,190,275);
    label(c,30,298,'−28 m',colors.muted,'start');
    label(c,190,298,'0',colors.muted);
    label(c,350,298,'+28 m',colors.muted,'end');
    text('range',r.lookahead.toFixed(1)+' s ahead');
    const n0=cells.subarray(0,924).filter(Boolean).length,n1=cells.subarray(924).filter(Boolean).length;
    el('radar').setAttribute('aria-label',n0+' obstacle cells and '+n1+' bank cells. '+(28-rows)+' rows masked.');
  }
  function drawTrace(r,i){
    const c=canvas('trace',360,60),v=r.frames.map(f=>f.v);
    let lo=Math.min(...v),hi=Math.max(...v);
    lo=Math.floor(lo*10)/10;hi=Math.max(lo+.1,Math.ceil(hi*10)/10);
    const X=j=>40+j*314/Math.max(1,v.length-1);
    const Y=k=>51-(k-lo)*42/(hi-lo);
    for(const k of [hi,lo]){
      line(c,[[39,Y(k)],[359,Y(k)]],colors.faint);
      label(c,32,Y(k),k.toFixed(1),colors.muted,'right',11);
    }
    line(c,v.map((k,j)=>[X(j),Y(k)]),colors.teal,2);
    line(c,[[X(i),2],[X(i),58]],colors.ink,1.3);
    dot(c,X(i),Y(v[i]),5,colors.paper); dot(c,X(i),Y(v[i]),3.5,colors.tree);
    text('val',v[i].toFixed(3));
    el('trace').setAttribute('aria-label','Critic value '+v[i].toFixed(3)+' at '+secs(r.frames[i].t));
  }
  function render() {
    const r=current(),i=index(),f=r.frames[i],fork=(r.forks||[]).find(k=>k.i===i);
    const stage=Math.min(5,Math.floor(f.t/25));
    drawCourse(r,f,fork); drawRadar(r,f); drawTrace(r,i);
    text('stage',(stage+1)+' / '+stages[stage]);
    text('time',secs(f.t)); text('speed',f.speed.toFixed(1)+' m/s');
    text('steer',(f.steer>0?'+':'')+f.steer.toFixed(2));
    el('needle').style.left=((f.steer+1)*50)+'%';
    text('actual','Took '+names[f.a+1].toLowerCase());
    el('policy').innerHTML=f.p.map((p,j)=>'<div class="'+(j===f.a+1?'ep4-chosen':'')+'" title="'+p.toFixed(8)+'"><span>'+names[j]+'</span><div><i style="width:'+p*100+'%"></i></div><span>'+(p*100).toFixed(1)+'%</span></div>').join('');
    el('step').setAttribute('aria-valuetext',secs(f.t));
    el('prev').disabled=!i;el('next').disabled=i===r.frames.length-1;
    el('fork').hidden=!fork;
    if(fork){
      const lead=(r.impact_t??r.frames.at(-1).t+.1)-f.t;
      text('lead',lead.toFixed(2)+' s before contact');
      el('outcomes').innerHTML=fork.branches.map(b=>'<div class="'+(b.clear?'ep4-clear':'')+'"><b>'+names[b.a+1]+'</b>'+(b.clear?'Cleared':'Hit')+'</div>').join('');
      const safe=[...r.forks].reverse().find(k=>k.branches.some(b=>b.clear));
      text('cut',(safe?'Last tested escape at '+secs(r.frames[safe.i].t)+'. ':'No tested hold cleared the hazard. ')+(r.branch_note||'Cleared means airborne 0.30 s beyond the original impact. Only three fixed commands were tested.'));
    }
  }
  function stop(){
    clearInterval(timer);timer=0;
    text('play',index()===+el('step').max?'Replay':'Play');
  }
  function seek(i){ el('step').value=String(i);stop();render(); }
  function play(){
    if(index()===+el('step').max)seek(0);
    text('play','Pause');
    timer=setInterval(()=>{
      el('step').value=String(index()+1);
      render();
      if(index()===+el('step').max)stop();
    },100/Number(el('rate').value));
  }
  function keyMoment(r) {
    const forks=r.forks||[];
    const escape=Array.from(forks).reverse().find(k=>k.branches.some(b=>b.clear));
    return r.highlight ?? escape?.i ?? forks[0]?.i ?? Math.floor(r.frames.length/2);
  }
  function choose(){
    const r=current(),n=r.frames.length;
    el('step').max=n-1;
    text('reference',r.arm+r.seed+' · '+r.rule+' · '+r.split);
    text('start',secs(r.frames[0].t)); text('stop',secs(r.frames[n-1].t));
    text('result','Course '+r.course+' · '+(r.score>=360&&!r.impact_t?'Airborne at the 360 s cutoff':r.end+' · '+secs(r.score)));
    text('explain',(r.planner_score?'The search pilot crashed at '+secs(r.planner_score)+' on this course. ':'')+'One command every 0.1 s. The teal box marks the sensor window. The dashed flight path shows later recorded positions. '+(r.forks?.length?'Select Key moment to inspect the held turns.':''));
    text('methods','The course shows collision radii and bank boundaries in metres. Forward distance is compressed unless Equal scale is on. The radar combines two input channels. Rust marks tree occupancy and slate marks banks. Split cells contain both. Read upwards in tenths of a second. Each row scans a strip for trees and samples the banks at its far edge. The network also received steering, speed and local terrain telemetry. The critic trace covers this excerpt. Its units are discounted training reward.');
    el('flight').title=r.label;seek(0);
  }
  flights.forEach((r,i)=>el('flight').add(new Option(String(i+1).padStart(2,'0')+' · '+r.label,String(i))));
  el('flight').onchange=choose;
  el('step').oninput=()=>seek(index());
  el('play').onclick=()=>timer?stop():play();
  el('rate').onchange=()=>{if(timer){stop();play();}};
  el('next').onclick=()=>seek(index()+1);el('prev').onclick=()=>seek(index()-1);
  el('event').onclick=()=>seek(keyMoment(current()));
  el('equal').onchange=el('future').onchange=render;
  el('trace').onclick=ev=>{
    const box=el('trace').getBoundingClientRect();
    seek(Math.round(((ev.clientX-box.left)*360/box.width-40)/314*Number(el('step').max)));
  };
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
  function openFlight(){
    if(location.hash==='#flight-03'){
      el('flight').value='2';
      choose();
      seek(keyMoment(current()));
      root.scrollIntoView();
    }
  }
  choose();
  window.addEventListener('hashchange',openFlight);
  openFlight();
  el('loading').hidden=true;
  if(window.ResizeObserver) new ResizeObserver(render).observe(root);
  else window.addEventListener('resize',render);
  root.dataset.ready='yes';
})(document.currentScript.parentElement).catch(error=>console.error('Proximity flight',error));
</script>
</div>

<h2 id="in-the-wild">5. How a neural network flies differently from a human</h2>

Watching PPO play a game you built yourself is strangely unsettling. Because the networks were only rewarded for staying alive (no style points, no penalty for drifting wide), they immediately developed habits no human player or hand-coded bot would ever pick.

* **It outflew my own search bot on its worst days.** My built-in beam-search bot cleared 48 of the 50 unseen courses (96.0%), crashing twice in early pines (at 49.8 s and 55.1 s). On those two courses, **all 10 greedy flights from Arm C beat my search bot**, with one (`C101`) flying all the way to the six-minute cutoff. A pure reactive network still trails a full-state search bot overall, yet it never gets trapped by the search bot's hard-coded habit of pulling back toward the middle of the valley.
* **It flew more than three times wider.** Across all 250 equal-duration comparisons, Arm C flew farther from the centreline than my search bot in **every single pair**, averaging **9.03 metres** off centre versus **2.69 metres**.
* **It had zero respect for personal space.** My search bot's closest deadwood pass across the entire test set left **400.0 mm** of breathing room. At 354.93 seconds into an unseen run, flying at 108 m/s, network `C11` skimmed past a deadwood collision circle by **0.392 millimetres** and sailed straight past the six-minute cutoff. (That margin is measured against the game's simulated hitbox, which includes my built-in player forgiveness.) Here is that pass in slow motion, frozen for four seconds on the exact closest frame:

<figure class="ep4-figure" style="grid-column:1/-1;margin-inline:auto;max-width:100%">
<video controls playsinline loop preload="metadata" style="display:block;width:100%;height:auto;border:1px solid #dadbd0">
  <source src="../../../../media/2026/12/proximity/c11_graze_slowmo.mp4" type="video/mp4">
</video>
<figcaption>C11 greedy on unseen test course 1558211737 at 354.93 s (108 m/s), freezing on the 0.392 mm hitbox pass before continuing safely to the 360 s cutoff.</figcaption>
</figure>

<h2 id="verification-and-rematch">6. Score settled (on a technicality)</h2>

To be completely sure none of these flights were a simulator hallucination, I replayed all **2,700 final test flights** (28.8 million 60 Hz frames and **57.68 million** physics substeps) back through the unmodified Unity runtime. Zero mismatches, zero drift.

So technically, the GPU cleared the five-minute mark. Realistically, my son's record still stands on human hardware, with two thumbs and a phone screen, and I am pretty sure he is not intimidated by a 152,000-parameter radar pilot.

If you want to try beating 300 seconds the honest way, [*Proximity* is on the App Store](https://apps.apple.com/gb/app/proximity-find-your-line/id6831708339).

And if you are here for the practical RL engineering (how I kept PPO stable over 3,000-step flights using lessons from Episodes 1 to 3, the three sneaky Unity harness bugs I caught before training, why training on only 8 forests still generalised surprisingly well, and the full audit), read **[Part 2 · My son beat me at my own game: the details](../my-son-beat-me-at-my-own-game-the-details/)**.
