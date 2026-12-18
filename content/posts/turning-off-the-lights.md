Title: Turning off the lights
Author: Conor McGough
Date: 2026-12-18 10:00
Slug: turning-off-the-lights
Status: published
Category: RL diary
Series: RL diary
Series_slug: rl-diary
Series_order: 3
Series_label: 03
Sketch: memory
Summary: Take away the bird's-eye view and test five ways to give an RL agent memory in a dark hallway. One agent invented a stutter to smuggle a clue past its own frame buffer, a broken recurrent loop aced training and failed on longer rooms, and a cheat-sheet critic forgot that the driver was still blindfolded.
Shareimage: media/2026/12/memory/hook_aliasing.png

<link rel="stylesheet" href="../../../../media/2026/12/memory/layout.css">

<p class="kicker">RL diary / 03</p>

<h2 id="aliasing">Identical pixels, opposite answers</h2>

In Episode 2, we took away the step-by-step hints and watched PPO struggle in silence. Even then, every agent still enjoyed one huge cheat: a full, God's-eye view of the entire room on every tick.

Real problems rarely hand you the whole board. A poker player cannot see your cards. A robot cannot see behind a shelf. The moment you shrink an agent's field of view, a textbook rule of reinforcement learning quietly snaps in half: **the current frame is no longer enough to tell you what to do next.**

So for Episode 3, I turned off the lights and moved to `MiniGrid-Memory` (`MiniGrid-MemoryS13Random-v0`). The rules fit in one breath. Somewhere near the start of a corridor sits a green clue: either a **key** or a **ball**. Walk down the hallway to a T-junction where both objects sit on opposite sides, and step next to the matching one. Pick right and you score up to 1 point (slightly discounted for taking longer). Pick wrong and the episode ends for `0.0`. Every step in between pays `0.0`.

There are two catches. First, the agent only sees a narrow `7 × 7` patch directly in front of its nose, blocked by walls. Second, in **92 out of 100** held-out test rooms, the agent spawns *facing away from the clue*, looking straight down the empty corridor. To win reliably, it has to learn to turn around, inspect the clue behind its back, remember that single bit while walking down a dark hallway, and use it at the fork.

Hit **Play** (or jump straight to **Junction**) on these two unseen rooms to see the exact problem at step 8:

<div class="ep3-widget ep3-hook" data-base="../../../../media/2026/12/memory/" data-source="hook_aliasing.json">
<style>
.ep3-widget {
  --ink:#132d3c;--quiet:#4a606c;--rule:#dadbd0;--paper:#f8f7f2;--wash:#f1efe6;
  --teal:#176365;--rust:#b44c33;--mono:ui-monospace,"DejaVu Sans Mono",monospace;
  grid-column:1/-1!important;width:100%;max-width:900px;min-width:0;display:block;
  margin:1.5rem auto 2rem;padding:clamp(12px,2vw,24px);background:var(--paper);
  border:1px solid var(--rule);border-top:3px solid var(--teal);color:var(--ink);
  font:15px/1.45 system-ui,sans-serif;font-variant-numeric:tabular-nums;
  container-type:inline-size;overflow-wrap:anywhere;text-align:left
}
.ep3-widget,.ep3-widget *{box-sizing:border-box}
.ep3-widget [hidden]{display:none!important}
.ep3-widget *{min-width:0}
.ep3-widget .ep3-row{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}
.ep3-widget .ep3-meta,.ep3-widget .ep3-num,.ep3-widget .ep3-kicker{
  font:12px/1.5 var(--mono);color:var(--quiet);letter-spacing:0
}
.ep3-widget .ep3-kicker{color:var(--teal);font-weight:bold;letter-spacing:.09em;text-transform:uppercase}
.ep3-widget .ep3-title{font:500 32px/1.16 Georgia,"DejaVu Serif",serif;letter-spacing:-.035em;margin:10px 0 14px}
.ep3-widget label,.ep3-widget button,.ep3-widget select{font:600 13px/1.4 system-ui,sans-serif;color:var(--teal)}
.ep3-widget :is(button,select){cursor:pointer;padding:7px 12px;background:var(--paper);border:1px solid #8baba3;border-radius:4px;max-width:100%;min-height:37px}
.ep3-widget button[aria-pressed=true],.ep3-widget .ep3-play{background:var(--teal);color:white;border-color:var(--teal)}
.ep3-widget :is(button,select):hover{border-color:var(--ink)}
.ep3-widget :focus-visible{outline:2px solid var(--rust);outline-offset:3px}
.ep3-widget input[type=range]{accent-color:#187775;min-height:34px;width:100%;margin:0;cursor:ew-resize}
.ep3-widget input[type=checkbox]{accent-color:#187775;vertical-align:middle;margin:0 5px 1px 0}
.ep3-widget .ep3-controls{display:grid;grid-template-columns:86px minmax(40px,1fr) max-content;gap:14px;align-items:center;margin:12px 0}
.ep3-widget .ep3-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.ep3-widget svg{display:block;width:100%;height:auto;max-height:none}
.ep3-widget .ep3-room{padding-top:10px;border-top:1px solid var(--rule)}
.ep3-widget .ep3-map{margin-top:10px}
.ep3-widget .ep3-roomname{font-size:16px;color:var(--ink);font-weight:650}
.ep3-widget .ep3-observe{display:grid;grid-template-columns:minmax(92px,37%) minmax(0,1fr);gap:14px;align-items:center;margin-top:12px}
.ep3-widget .ep3-pred{padding-block:7px;font:12px/1.5 var(--mono)}
.ep3-widget .ep3-pred b{font:600 13px/1.5 system-ui,sans-serif}
.ep3-widget .ep3-bar{height:6px;display:flex;background:#deded5;width:100%;margin:5px 0}
.ep3-widget .ep3-rule{padding:10px 0;border-top:1px solid var(--rule)}
.ep3-widget .ep3-note{color:var(--quiet);font-size:13px;line-height:1.48}
.ep3-widget .ep3-summary{background:var(--wash);padding:9px 12px;margin-top:12px}
.ep3-widget .ep3-ok{color:var(--teal)}
.ep3-widget .ep3-warn{color:var(--rust)}
.ep3-widget .ep3-gap{margin-block:10px}
.ep3-widget .ep3-correct{font:600 15px/1.45 system-ui,sans-serif;color:var(--teal);margin-top:6px}
.ep3-widget .ep3-views{display:grid;grid-template-columns:minmax(0,1fr) 24%;align-items:center;gap:18px;padding-block:12px}
.ep3-widget .ep3-lines{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.ep3-widget .ep3-plot{border-top:1px solid var(--rule);padding-top:10px}
.ep3-widget .ep3-plot svg{cursor:crosshair;touch-action:pan-y}
.ep3-widget .ep3-policies{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:4px}
.ep3-widget .ep3-choice{padding:6px;text-align:center;font:11px/1.4 var(--mono);background:var(--wash);border-bottom:3px solid transparent}
.ep3-widget .ep3-choice b{display:block;font-size:13px}
.ep3-widget .ep3-choice.ep3-best{background:#d9ebe4;color:var(--teal);border-color:var(--teal)}
.ep3-widget .ep3-tabs{display:flex;flex-wrap:wrap;gap:6px}
.ep3-widget .ep3-caption{margin-top:12px;border-top:1px solid var(--rule);padding-top:9px}
.ep3-widget .ep3-info{color:var(--ink);font-weight:600}
.ep3-widget .ep3-under{margin:6px 0 0}
@container (max-width:620px){
 .ep3-widget .ep3-meta,.ep3-widget .ep3-kicker,.ep3-widget .ep3-num{font-size:11px}
 .ep3-widget .ep3-title{font-size:25px}
 .ep3-widget .ep3-roomname{font-size:14px}
 .ep3-widget .ep3-observe,.ep3-widget .ep3-lines{grid-template-columns:1fr;gap:8px}
 .ep3-widget .ep3-ego{max-width:136px;width:100%;justify-self:center}
 .ep3-widget .ep3-pred{font-size:11px;padding-block:4px}
 .ep3-widget .ep3-grid{gap:10px}
 .ep3-widget :is(button,select){padding:7px 9px;font-size:12px}
 .ep3-widget .ep3-controls{grid-template-columns:68px minmax(40px,1fr) max-content;gap:8px}
 .ep3-widget .ep3-views{grid-template-columns:1fr;gap:10px}
 .ep3-widget .ep3-inset{display:grid;grid-template-columns:minmax(104px,42%) 1fr;align-items:center;gap:14px}
 .ep3-widget .ep3-policies{grid-template-columns:repeat(4,minmax(0,1fr))}
 .ep3-widget .ep3-choice{font-size:10px;padding:4px 1px}
 .ep3-widget .ep3-choice b{font-size:11px}
 .ep3-widget .ep3-tabs{margin-bottom:4px}
 .ep3-widget .ep3-note{font-size:12px}
 .ep3-widget .ep3-summary{padding:8px}
 .ep3-widget .ep3-correct{font-size:13px}
}
.ep3-widget .ep3-title{text-wrap:balance}
.ep3-widget .ep3-plot .ep3-meta{font-variant-numeric:tabular-nums}
.ep3-widget .ep3-observe [title]{cursor:help}
</style>
<div class="ep3-row"><span class="ep3-kicker">01 / Matched rooms</span><span data-ep3="tick" class="ep3-num"></span></div>
<div class="ep3-title" role="heading" aria-level="3">Identical Pixels, Opposite Answers</div>
<div class="ep3-grid" data-ep3="rooms"></div>
<div class="ep3-row ep3-summary">
 <strong data-ep3="delta"></strong>
 <span class="ep3-meta" data-ep3="heading"></span>
</div>
<div class="ep3-controls">
 <button class="ep3-play" type="button" data-ep3="play">Play</button>
 <input type="range" min="0" step="1" value="0" data-ep3="step" aria-label="Matched walk step">
 <button type="button" data-ep3="end">Junction</button>
</div>
<div class="ep3-row">
 <label><input type="checkbox" data-ep3="view" checked>Show both 7 × 7 views</label>
 <span class="ep3-meta">Key and ball in green · heading in rust</span>
</div>
<div class="ep3-note ep3-caption" data-ep3="caption"></div>
<script>
(async root=>{
const $=name=>root.querySelector('[data-ep3="'+name+'"]')
const cfg=root.dataset
const inline=root.querySelector('script[type="application/json"]')
const data=inline?JSON.parse(inline.textContent):await (async()=>{
  const response=await fetch(cfg.base+cfg.source)
  if(!response.ok)throw Error('HTTP '+response.status)
  return response.json()
})()
const pct=v=>(v*100).toFixed(1)+'%'
const ink='#132d3c',teal='#176365',rust='#b44c33',slate='#4a606c',blue='#435d99'
const svg=(w,h,s,label)=>'<svg viewBox="0 0 '+w+' '+h+'" role="img" aria-label="'+label+'">'+s+'</svg>'
const rect=(x,y,w,h,c)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'"/>'
const line=(x,y,X,Y,c,w=1)=>'<path d="M'+x+' '+y+' L'+X+' '+Y+'" fill="none" stroke="'+c+'" stroke-width="'+w+'"/>'
const txt=(x,y,s,c=slate,align='start')=>'<text x="'+x+'" y="'+y+'" font-family="monospace" font-size="12" text-anchor="'+align+'" fill="'+c+'">'+s+'</text>'
const circ=(x,y,r,c)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>'
function board(room,f,ego=false,full=false){
  const cells=ego?f.image:room.grid
  const n=cells.length, y0=ego||full?0:Math.floor(n/2)-2
  const W=ego||full?n:room.tx+2,H=ego||full?n:5
  const active=new Set(f.fov.map(x=>x.join(',')))
  const [ax,ay,dir]=ego?[3,6,3]:f.pose
  let body=rect(0,0,W*24,H*24,'#c5cfc9')
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){
    const i=x*24,j=y*24,Y=y+y0,type=cells[x][Y][0]
    const lit=!ego&&active.has(x+','+Y)
    let bg=type===0?'#e5e5dd':type===2?(lit?'#536f76':'#243e4e'):(lit?'#bee1d7':'#fcfbf6')
    body+=rect(i+.38,j+.38,23.24,23.24,bg)
    if(type===0)body+=circ(i+12,j+12,1.15,'#adb8b5')
    if(type===2&&lit)body+=rect(i+1,j+1,22,1,'#9ab6b2')
    if(type===6)body+=circ(i+12,j+12,8.7,'#096549')+circ(i+12,j+12,6.8,'#47af7b')+circ(i+10,j+9,2.1,'#d6f4d8')
    if(type===5)body+='<g transform="translate('+i+' '+j+')" stroke="#08603d" fill="none" stroke-width="3"><circle cx="7.4" cy="7" r="4.4"/><path d="M10 10 L20 20 M15 15 l4 -4 M18 18 l3 -3"/></g>'
    if(x===ax&&Y===ay)body+='<g transform="translate('+(i+12)+' '+(j+12)+') rotate('+(dir*90)+')"><path d="M-9 -10 L11 0 L-9 10 L-5 0Z" fill="'+rust+'" stroke="#fff" stroke-width="1.4"/></g>'
    if(!ego&&f.at_fork&&x===room.tx&&Y===Math.floor(n/2))body+='<rect x="'+(i+1)+'" y="'+(j+1)+'" width="22" height="22" stroke="'+rust+'" stroke-width="2" fill="none"/>'
  }
  const label=ego?'7 by 7 egocentric input. '+(f.visible?'Start clue visible.':'Start clue hidden.'):'Map. Agent at '+f.pose.slice(0,2).join(', ')+' facing '+['east','south','west','north'][dir]+'. Teal marks visible floor.'
  return svg(W*24,H*24,body,label)
}
let timer=null
function stop(){
  clearInterval(timer);timer=null
  $('play').textContent=+$('step').value===+$('step').max?'Replay':'Play'
}
function show(t){
  $('step').value=t
  render(+$('step').value)
  if(+$('step').value===+$('step').max)stop()
  if(!timer)stop()
}
$('play').onclick=()=>{
  if(timer){stop();return}
  if(+$('step').value===+$('step').max)show(0)
  $('play').textContent='Pause'
  timer=setInterval(()=>show(+$('step').value+1),520)
}
$('step').oninput=()=>{stop();show(+$('step').value)}
$('end').onclick=()=>{stop();show(+$('step').max)}
$('step').max=data.differences.length-1
$('view').onchange=()=>render(+$('step').value)
function odds(name,probs){
  return '<div class="ep3-pred" title="Left '+probs[0].toFixed(6)+' / Right '+probs[1].toFixed(6)+'"><b>'+name+'</b><div class="ep3-bar"><span style="background:'+teal+';width:'+100*probs[0]+'%"></span><span style="flex:1"></span><span style="background:'+rust+';width:'+100*probs[1]+'%"></span></div><div class="ep3-row"><span class="ep3-ok">L '+pct(probs[0])+'</span><span class="ep3-warn">R '+pct(probs[1])+'</span></div></div>'
}
function render(t){
  const end=t===+$('step').max
  $('tick').textContent='Step '+t+' / '+$('step').max
  $('rooms').innerHTML=data.rooms.map((room,i)=>{
    const f=room.frames[t]
    const ans=room.answer==='Left'?'← Left':'Right →'
    return '<div class="ep3-room"><div class="ep3-row"><span class="ep3-roomname">'+(room.key?'Key':'Ball')+' clue</span><span class="ep3-meta">#'+room.seed+'</span></div>'+
    '<div class="ep3-map">'+board(room,f)+'</div><div class="ep3-observe"><div class="ep3-ego" '+($('view').checked?'':'hidden')+'>'+board(room,f,true)+'</div>'+
    '<div style="grid-column:'+($('view').checked?'auto':'1/-1')+'">'+odds('A · One frame',f.A.p)+odds('D · GRU',f.D.p)+'</div></div>'+
    '<div class="ep3-correct">'+(end?'Correct turn '+ans:f.visible?'Clue visible':'Clue out of view')+'</div></div>'
  }).join('')
  const d=data.differences[t]
  $('delta').textContent=d+(d===1?' difference':' differences')+' / 147'
  $('delta').className=d?'ep3-warn':'ep3-ok'
  $('heading').textContent='Both face east · '+(end?'At junction':'Fixed forward actions')
}
$('caption').textContent='Held-out pair · training seed '+data.training_seed+'. Both policies score the same scripted walk. It stops just before the turn. L and R are raw turn probabilities. Grey is the other five actions. The tinted floor is visible. Dots mark unseen cells. Arrows show orientation. The upper maps crop unused space.'
show(0)
root.dataset.ready="yes"
})(document.currentScript.parentElement).catch(error=>console.error("Memory",error))
</script>
</div>

Look at the two `7 × 7` grids at step 8: **0 differences out of 147 numbers.** The heading is identical. The step count is identical. Yet Room `#100030` demands **Left** and Room `#100090` demands **Right**.

That is **perceptual aliasing**: two situations that look mathematically identical right now, yet require opposite actions because of something that happened eight steps ago.

Watch what our two networks do at that junction. **Arm A** (which only sees the current frame) cannot tell the two rooms apart, so it does not even try to hedge 50/50. It stubbornly votes **91.6% Left** in *both* rooms, winning the first and walking straight into failure on the second. **Arm D** (which carries a recurrent memory vector down the hallway) flips cleanly from **99.3% Left** to **100.0% Right**.

<h2 id="lineup">Five attempts to remember a hallway</h2>

Just like Episode 2 tested every "obvious" shortcut for sparse rewards, I built a controlled 5-arm sweep testing the standard ways engineers handle partial visibility.

Every arm ran the exact same PPO core, the exact same 7-action native interface, the exact same `7 × 7` egocentric image encoder for the actor (200 features, with zero global coordinates or clue leaks), paired step-zero weights across matching layers within five random seeds (`11, 29, 47, 73, 101`), and **1,572,864 training steps** per network (25 trained networks and 39.3 million training transitions in total, after two excluded calibration runs on seed 137).

* **A · One frame (stateless MLP):** Feed only the current `7 × 7` view into PPO.
* **B · Four frames (frame stacking):** Skip recurrent networks and stack the last `k = 4` frames, just like classic Atari DQN.
* **C · Shuffled GRU (the silent bug):** Swap the MLP for a GRU so it carries a hidden state `h_t` down the hallway during rollouts, then flatten and randomly shuffle individual steps (`seq_len = 1`) into PPO minibatches just like our Episode 2 training loop.
* **D · Sequence GRU (proper recurrent PPO):** The exact same GRU as C, trained on contiguous **32-step sequence chunks** with hidden states reset cleanly at episode boundaries so gradients can travel back down the corridor.
* **E · Privileged critic (asymmetric actor-critic):** Keep the driver (actor) completely blindfolded with the exact same GRU as D, but hand the accountant (critic) the full ground-truth cheat sheet during training (exact clue, target side, `(x, y)` position, heading, and shortest-path distance). Throw the critic away at test time.

To stop an agent from faking memory by memorising a fixed hallway length, I evaluated every frozen final checkpoint on two separate benchmarks under both **greedy** (`argmax`) and **sampled** rules:

1. **Main test (100 held-out starts):** Drawn from the training hallway lengths (`h = 4` to `10`, blind gaps up to 10 steps).
2. **Frozen long-corridor transfer (344 unseen longer starts):** Corridors stretched well past anything seen in training (`S = 15` up to `S = 25`, blind gaps up to 22 steps), with **zero additional training**.

Here is the full scoreboard across all five seeds:

| Arm | Rule | Main test (500) | Long halls (1,720) | Long timeouts | Saw clue (main) |
|---|---|---:|---:|---:|---:|
| A · One frame | greedy | 42.2% | 40.0% | 20.0% | 17.6% |
| A · One frame | sampled | 53.8% | 50.5% | 0.0% | 17.6% |
| B · Four frames | greedy | 59.6% | 44.8% | 10.6% | 29.2% |
| B · Four frames | sampled | 62.0% | 51.3% | 0.0% | 35.2% |
| C · Shuffled GRU | greedy | 77.6% | 37.6% | 29.8% | 66.0% |
| C · Shuffled GRU | sampled | 76.6% | 54.5% | 4.5% | 65.6% |
| D · Sequence GRU | greedy | 89.4% | 76.5% | 8.0% | 82.8% |
| D · Sequence GRU | sampled | 89.6% | 82.6% | 0.1% | 83.2% |
| E · Privileged critic | greedy | 98.4% | 87.0% | 9.1% | 99.6% |
| E · Privileged critic | sampled | 97.2% | 90.8% | 3.8% | 98.0% |

And as always, here are all 25 final networks individually on the 100 main test starts (`greedy / sampled`):

| Arm | Seed 11 | Seed 29 | Seed 47 | Seed 73 | Seed 101 |
|---|---:|---:|---:|---:|---:|
| A · One frame | 32 / 55 | 50 / 60 | 43 / 51 | 36 / 54 | 50 / 49 |
| B · Four frames | 53 / 60 | 56 / 53 | 61 / 61 | 75 / 77 | 53 / 59 |
| C · Shuffled GRU | 58 / 57 | 90 / 93 | 81 / 80 | **100 / 93** | 59 / 60 |
| D · Sequence GRU | **74 / 74** | 99 / 99 | **74 / 77** | 100 / 98 | 100 / 100 |
| E · Privileged critic | 99 / 99 | 99 / 95 | 100 / 99 | 95 / 95 | 99 / 98 |

Three things in those tables immediately surprised me. Arm B cheated its own 4-frame horizon. Broken Arm C looked suspiciously healthy until we stretched the hallway. And Arm E won the scoreboard while exposing a subtle blind spot in its privileged accountant.

<h2 id="stateless">1. “Just feed the current frame” (and why A11 spun 843 times)</h2>

Arm A behaved almost exactly as the math predicts. Under sampling, it hovered right around a coin flip (**53.8%** on the main test, **50.5%** on long hallways).

Notice two revealing numbers sitting next to that 50%. First, **Arm A saw the clue in just 17.6% of greedy episodes**, including the 8% where it was already sitting in view at reset. Even more telling: every single one of the remaining 48 sightings happened *after* A had already reached the junction facing east. Under greedy control, A never once turned around to inspect the clue before arriving at the fork. That makes cold economic sense: if you have no way to carry a memory down the hall, checking behind you is wasted effort. Sprint to the fork and pick a side.

Second, switching Arm A to greedy `argmax` dragged it down to **42.2%** (`40.0%` on long halls) with **21.4% timeouts**. Every single one of A11's 43 greedy timeouts on the main test ended in the exact same Episode 2 Roomba trap: alternating left and right turns on one square, including **843 consecutive alternating turns** in room `#100507`. Sampling breaks the tie, walks to the fork, and flips its coin in 8.7 steps.

<h2 id="stacking">2. “Skip RNNs, just stack four frames” (and the agent that stuttered to cheat)</h2>

Ask an RL practitioner how to avoid recurrent networks and the first answer is almost always **frame stacking**: bolt the last four observations together (`[o(t−3), o(t−2), o(t−1), o(t)]`) and feed them to a plain MLP. On Atari, four frames give you velocity and direction for free without touching backpropagation through time.

In a hallway, four frames give you a **hard 4-step horizon**. On controlled walks where we forced identical footsteps down the corridor, the math held with zero exceptions: across all **1,060 matched seed-pairs** where the clue had been out of sight for 4 or more steps, Arm B's entire 7-action probability vector matched bit for bit (`0.000000` difference, `50.0%` turn accuracy). Once the clue slides off the back of your 4-frame buffer, it is gone forever.

Or so I thought. When I let Arm B walk *freely* under greedy control, **Seed B73** somehow solved **75 / 100** main test rooms, including paired rooms where the clue had been out of sight for **6 and 7 steps**, well beyond its 4-frame memory.

How can a network with a 4-step buffer remember something from 7 steps ago? Look at the exact four frames entering B73 at step 11 in rooms `#100295` (key) and `#100283` (ball):

<figure class="ep3-figure" style="grid-column:1/-1">
<a href="../../../../media/2026/12/memory/stack_pair.svg"><img loading="lazy" style="display:block;width:100%;height:auto" src="../../../../media/2026/12/memory/stack_pair.svg" alt="Two stacks with different oldest frames and opposite correct turns. The clue itself is out of view."></a>
<figcaption>B73, two greedy test trajectories at the first junction. The last three frames match. A drop action on the key walk repeated a frame. <a href="../../../../media/2026/12/memory/stack_pairs.csv">Data</a> · <a href="../../../../media/2026/12/memory/stack_pair.png">PNG</a></figcaption>
</figure>

Look at the leftmost frame (`t − 3`), outlined in rust. On the ball walk (`#100283`), B73 marched straight forward, so its 4-frame stack arrived at the fork showing positions `x = 7, 8, 9, 10`. On the key walk (`#100295`), B73 deliberately pressed `drop` (a useless no-op in `MemoryEnv`) to pause for one tick at `x = 8`, arriving with `x = 8, 8, 9, 10`.

The network had zero memory cells and zero action history. So it invented **physical steganography**: it hid one bit of information inside its own walking rhythm. Seeing two identical frames back to back at `t − 3` and `t − 2` meant *key* (**99.90% Left**); seeing four moving frames meant *ball* (**99.92% Right**). Across all 250 greedy B test pairs, 19 pairs arrived at least four steps blind with only that oldest frame differing. B changed its preferred action in all 19, flipped between opposite turns in 16, and solved both rooms in 16.

Plain English: give a frame-stacked policy a dummy button and it will try to leave breadcrumbs in its own gait. Still, a pause only stretches your horizon by a step or two. Once we stretched the corridor past training lengths (`h > 10`), the trick ran out of room and Arm B sank straight back to chance (**44.8% greedy / 51.3% sampled**).

<h2 id="shuffled-gru">3. “Drop a GRU into our Episode 2 loop” (the bug that passes your first test)</h2>

If frame stacking hits a wall, the standard next step is a Gated Recurrent Unit (**GRU**), which carries a 64-number hidden state (`h_t`) forward from one step to the next.

Here is the single most common implementation gotcha when people bolt a GRU onto PPO. During gameplay, you pass `h_t` down the corridor normally and save each step's previous hidden state (`h_{t−1}`) in your rollout buffer. Then, when it is time to run the PPO update, you reuse the exact same shuffling loop from Episode 2: chop the rollout into single frames (`seq_len = 1`), shuffle them into random minibatches so Adam does not get whipsawed by clumps of identical hallway walls, and feed each isolated `(frame_t, stored h_{t−1})` back through the GRU.

Nothing crashes. No shape error fires. In fact, on our main test, **Arm C scored 77.6% greedy** (`76.6%` sampled), and **Seed C73 solved 100 out of 100 test rooms greedily**.

If you only checked training-length hallways (or worse, celebrated one lucky seed like C73), you would ship this bug convinced your GRU had learned memory.

So what is actually broken? For a recurrent network to link a **cause** (seeing the green key at step 0) to an **effect** (turning left at step 8), both events have to sit inside the **same unbroken forward pass** during the update. In Arm C, step 8 sits alone in a shuffled minibatch with `h_7` pulled out of storage as a frozen, detached vector. When the agent turns the wrong way at the fork, the gradient stops dead right there. Imagine a blurry photo sent down a hallway: Arm C can learn to squint harder at the blurry photo when it arrives at step 8, but it can never reach back to step 0 to focus the camera before the photo is taken.

Why did Arm C still hit 77.6% on short halls? A GRU starts with its update gate biased open, so even **untrained random weights** carry a short fading echo of the clue (our linear probe still decoded the clue at **65.6%** accuracy from an untrained Step-0 GRU on training hallways). Arm C's short-range scores are consistent with exploiting that kind of fading echo, though this experiment does not isolate the exact mechanism inside C. *(And if you make the cruder version of this bug and reset `h = 0` during updates instead of storing `h_{t−1}`, our calibration check showed it immediately flips 32.1% of top actions.)*

Now watch what happens the instant we freeze all 25 networks and drop them into **unseen longer corridors** (`S = 15` to `S = 25`, gaps up to 22 steps):

<figure class="ep3-figure" style="grid-column:1/-1">
<a href="../../../../media/2026/12/memory/hallway_cliff.svg"><img loading="lazy" style="display:block;width:100%;height:auto" src="../../../../media/2026/12/memory/hallway_cliff.svg" alt="Solve rates by blind gap for five policies with individual seed marks."></a>
<figcaption>Final frozen policies on fixed-size rooms. The gap refers to a common clue-seeking route. <a href="../../../../media/2026/12/memory/cliff.csv">Data</a> · <a href="../../../../media/2026/12/memory/hallway_cliff.png">PNG</a></figcaption>
</figure>

Stretch the corridors beyond the training lengths (`h > 10`) and **Arm C falls off a cliff**. Its greedy score collapses from 77.6% to **37.6%** (with **29.8%** timeouts), and its sampled score slides down to **54.5%**. Restrict the comparison strictly past the vertical dashed line (walks requiring more than 10 blind steps) and greedy accuracy falls further still, to **35.4%** (**53.9%** sampled). Even C73, our 100/100 hero on the main test, froze into 202 timeouts on the fixed sweep.

**Arm D (Sequence GRU)** fixed the bug without giving up shuffling. Instead of chopping rollouts into single frames, it slices them into **contiguous 32-step clips** and shuffles the *clips* into minibatches, resetting hidden states whenever an episode ends mid-clip. Because the longest optimal training route is 12 actions, most clean walks fit whole inside one 32-step forward pass, keeping the gradient wire intact from the fork all the way back to the clue. *(Every chunk boundary is still a pair of scissors: if an agent wanders for 40 steps before turning, clue and fork land in different clips, which is why your clip length has to comfortably outlast the memory gap you want to learn.)*

The payoff is immediate. Arm D jumped to **89.4% greedy / 89.6% sampled** on the main test and held at **76.5% greedy / 82.6% sampled** on unseen extra-long hallways. Better yet, **D73 and D101 solved 344 out of 344** unseen long hallways greedily without missing a single turn. They did not break when the corridor more than doubled in length; whatever internal representation they learned persisted cleanly across every distance we tested.

*(Why did D's average sit at 89.4% instead of 100%? Look at the per-seed table: **D11** and **D47** both stalled at **74 / 100**. On the 344 long hallways, D11 never even turned around to look at the clue in 284 rooms. Learning both "turn around first" and "remember it down the hall" from a single sparse terminal reward is still a tough bootstrap.)*

<h2 id="asymmetric">4. “Turn the lights on for the accountant” (asymmetric actor-critic)</h2>

Remember our **driver and accountant** pair from Episode 2? In Arm D, *both* the driver (actor) and the accountant (critic) are blindfolded. Before the agent turns around to see the clue, the accountant is guessing the final score in the dark, and noisy value estimates slow down the driver's learning.

**Arm E (Asymmetric Actor-Critic)** uses a classic sim-to-real trick: keep the driver completely blindfolded (the exact same 64-unit GRU as Arm D), but **hand the accountant the full cheat sheet during training**: the exact clue, the winning side, `(x, y)` coordinates, heading, and exact shortest-path distance. Once training ends, throw the critic in the bin. At test time, Arm E's actor is just as blindfolded as Arm D's.

On the scoreboard, the cheat-sheet accountant paid off right away:

* **Faster breakthrough:** Halfway through training (`786k` steps), Arm E was already solving **81.3%** of sampled dev rooms versus **61.3%** for Arm D.
* **Lower value residuals:** On the 460 initially blind starts, E's critic showed roughly half the value MSE (**0.0301** vs D's **0.0664**) and lower retrospective corridor GAE residuals (**0.0803** vs **0.1073**). Because D and E evaluated different policies on different trajectories, smaller residuals alone do not prove that quieter policy gradients caused the speedup.
* **Every seed learned to check the clue:** Whereas D11 and D47 skipped inspecting the clue on chunks of the test set (`82.8%` overall), **all five E seeds** learned to look behind them (**99.6%** greedy). That pushed Arm E to **98.4% greedy / 97.2% sampled** on the main test and **87.0% greedy / 90.8% sampled** on unseen long hallways.

*(Honest 5-seed caveat: E beat D by `+9.0` points greedy and `+7.6` points sampled on average, and the paired sampled gaps `E − D` across our five seeds were **`+25, −4, +22, −3, −2`**. Two big rescues on seeds 11 and 47 drove the entire average; on the three seeds where D already cracked the clue-checking habit, D and E finished neck and neck.)*

There is, however, a quiet catch with privileged critics. Giving your accountant a map of the **world** does not give it a map of **what the driver actually knows**.

To test that, I ran a controlled check across all 460 initially blind starts. For every room, we fed two scripted walks that arrived at the exact same east-facing junction square on the exact same step: one walk turned around and inspected the clue first; the other simply waited in place with `done` and marched straight to the fork blind.

<figure class="ep3-history">
<style>
.ep3-history{padding:clamp(12px,2vw,22px);border:1px solid #dadbd0;border-top:3px solid #176365;font:15px/1.45 system-ui;color:#132d3c;container-type:inline-size}
.ep3-history .eh-pair{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.ep3-history .eh-row{display:flex;align-items:center;justify-content:space-between;gap:6px;flex-wrap:wrap}
.ep3-history svg{width:100%;display:block;margin:8px 0}
.ep3-history small,.ep3-history output{font:12px/1.5 ui-monospace,monospace;color:#4a606c}
.ep3-history .eh-play{display:grid;grid-template-columns:74px 1fr 78px;align-items:center;gap:12px;margin:16px 0 10px}
.ep3-history input{margin:0;min-width:0;width:100%;height:36px;accent-color:#187775}
.ep3-history button{color:#176365;border:1px solid #8baba3;background:transparent;border-radius:4px;font:600 13px system-ui;cursor:pointer;padding:9px 4px}
.ep3-history button:first-child{color:white;background:#176365}
.ep3-history .eh-msg{background:#f1efe6;padding:10px 12px;margin-top:10px;font-size:14px}
.ep3-history .eh-status{color:#176365;font-weight:600;font-size:14px}
.ep3-history figcaption{margin:12px 0 0;font:13px/1.5 system-ui;color:#4a606c}
@container (max-width:600px){.ep3-history .eh-pair{grid-template-columns:1fr;gap:14px}}
</style>
<div class="eh-pair">
<div><div class="eh-row"><strong>Inspect the clue</strong><small></small></div><div class="eh-map"></div><div class="eh-status"></div></div>
<div><div class="eh-row"><strong>Skip the clue</strong><small></small></div><div class="eh-map"></div><div class="eh-status"></div></div>
</div>
<div class="eh-play"><button type="button">Play</button><input type="range" aria-label="Step through both walks" min="0" max="10" value="0"><button type="button">Junction</button></div>
<div class="eh-row"><output></output><small>Teal floor is in view</small></div>
<div class="eh-msg"></div>
<figcaption>Room #100071 · Two scripted walks. Four left turns or four waits, then six steps forward. At the fork, E29’s actor gives the correct left turn 99.8% after inspecting the key and 12.8% after waiting. Its critic gives both walks the same value (0.937). <a href="../../../../media/2026/12/memory/history_check.csv">Data</a></figcaption>
<script>
(root=>{
 const cells=[2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 2, 5, 2, 2, 5, 1, 1, 2, 2, 2, 2, 2, 2, 2, 1, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 2, 6, 2], walks=[[[5, 0, [11, 24, 31, 32, 33, 34, 35, 36, 37, 50, 63]], [5, 3, [15, 16, 28, 29, 30, 31, 32, 33, 34]], [5, 2, [14, 15, 16, 27, 28, 29, 30, 31, 40, 41, 42]], [5, 1, [28, 29, 30, 31, 32, 33, 34, 41, 42]], [5, 0, [11, 24, 31, 32, 33, 34, 35, 36, 37, 50, 63]], [6, 0, [11, 24, 32, 33, 34, 35, 36, 37, 50, 63]], [7, 0, [11, 24, 33, 34, 35, 36, 37, 50, 63]], [8, 0, [11, 24, 34, 35, 36, 37, 50, 63]], [9, 0, [11, 24, 35, 36, 37, 50, 63]], [10, 0, [11, 24, 36, 37, 50, 63]], [11, 0, [11, 24, 37, 50, 63]]], [[5, 0, [11, 24, 31, 32, 33, 34, 35, 36, 37, 50, 63]], [5, 0, [11, 24, 31, 32, 33, 34, 35, 36, 37, 50, 63]], [5, 0, [11, 24, 31, 32, 33, 34, 35, 36, 37, 50, 63]], [5, 0, [11, 24, 31, 32, 33, 34, 35, 36, 37, 50, 63]], [5, 0, [11, 24, 31, 32, 33, 34, 35, 36, 37, 50, 63]], [6, 0, [11, 24, 32, 33, 34, 35, 36, 37, 50, 63]], [7, 0, [11, 24, 33, 34, 35, 36, 37, 50, 63]], [8, 0, [11, 24, 34, 35, 36, 37, 50, 63]], [9, 0, [11, 24, 35, 36, 37, 50, 63]], [10, 0, [11, 24, 36, 37, 50, 63]], [11, 0, [11, 24, 37, 50, 63]]]]
 const slider=root.querySelector('input'), [play,end]=root.querySelectorAll('button')
 let timer
 function draw(){
  const t=+slider.value
  root.querySelectorAll('.eh-pair>div').forEach((panel,j)=>{
   const [x,d,seen]=walks[j][t], visible=seen.includes(14)
   const facing=['east','south','west','north'][d]
   panel.querySelector('small').textContent=t===0?'Start':t>4?'Forward':j?'Wait · done':'Turn left'
   const state=visible?'Key in view':!j&&t>2?'Key seen at step 2':'Clue unseen'
   panel.querySelector('.eh-status').textContent=state+' · facing '+facing
   let pic='<rect width="312" height="120" fill="#243e4e"/>'
   cells.forEach((k,i)=>{
    const c=i%13,r=Math.floor(i/13)
    if(k===2)return
    const colour=i===14&&visible?'#f7dda2':seen.includes(i)?'#bee1d7':'#fcfbf6'
    pic+='<g transform="translate('+c*24+' '+r*24+')"><rect x=".4" y=".4" width="23.2" height="23.2" fill="'+colour+'"/>'
    if(k===5)pic+='<g stroke="#08603d" stroke-width="3" fill="none"><circle cx="7" cy="7" r="4.5"/><path d="M10 10L20 20M14 14l4 -4M17 17l3 -3"/></g>'
    if(k===6)pic+='<circle cx="12" cy="12" r="8" fill="#47af7b" stroke="#08603d" stroke-width="2"/>'
    if(i===14)pic+='<rect x="1" y="1" width="22" height="22" fill="none" stroke="'+(visible?'#b44c33':'#c99539')+'" stroke-width="2"/>'
    pic+='</g>'
   })
   pic+='<path transform="translate('+(24*x+12)+' 60) rotate('+90*d+')" d="M-9 -10L11 0L-9 10L-5 0Z" fill="#b44c33" stroke="white" stroke-width="1.5"/>'
   panel.querySelector('.eh-map').innerHTML='<svg role="img" aria-label="Column '+x+', '+state+', facing '+facing+'" viewBox="0 0 312 120">'+pic+'</svg>'
  })
  root.querySelector('output').textContent='Step '+t+' / 10'
  root.querySelector('.eh-msg').textContent=t===10?'Same square, same heading, identical 7 × 7 view. Only the first walk saw the clue.':t===2?'The first agent can now see the key in the gold square. The second is still facing down the hall.':t>=4?'The views now match. Both agents take the same six steps to the fork.':'The gold square marks the starting clue. Watch which way the arrows point.'
  play.textContent=timer?'Pause':t===10?'Replay':'Play'
 }
 function stop(){clearInterval(timer);timer=null}
 play.onclick=()=>{
  if(timer)stop()
  else{
   if(+slider.value===10)slider.value=0
   timer=setInterval(()=>{slider.stepUp();if(+slider.value===10)stop();draw()},750)
  }
  draw()
 }
 slider.oninput=()=>{stop();draw()}
 end.onclick=()=>{stop();slider.value=10;draw()}
 draw()
})(document.currentScript.parentElement)
</script>
</figure>

* **D's blindfolded critic** distinguished the two histories immediately: its value estimate shifted by an average absolute amount of **0.1542**, with mean predictions of **0.822** after inspecting the clue versus **0.718** after skipping it (noting that the two scripted prefixes also differ in movement).
* **E's privileged critic** predicted **0.971** in both cases (**exact `0.0000`** difference across all 460 pairs), even though E's own actor dropped its correct-turn probability from **74.5%** down to **28.4%** when blind.

Put simply: a state-only privileged accountant can see the key behind the wall, so it forgets that the driver has not looked at it yet. In a simple hallway that optimism (`V − return = +0.074` at blind resets) did not stop E from outscoring D overall. In trickier partially observable games (like poker or a fog-of-war mission where information gathering is risky), an accountant that ignores the driver's ignorance can actively discourage the agent from gathering information at all.

<h2 id="probe">Peeking inside the GRU’s head</h2>

Accuracy tables tell us *which* agents solved the room, not *what* is sitting inside their 64-number hidden state while they walk down a pitch-black corridor.

So after freezing the **15 trained recurrent actors** (Arms C, D, and E across five seeds) plus **five shared untrained Step-0 controls** (Arms A and B have no GRU hidden state to probe), I ran a simple mechanistic check with zero changes to RL training. For each recurrent actor, I fit one plain L2 logistic regression classifier (**a linear probe**) strictly on the 168 blind frames from the 30 development rooms, asking one question: *given only the 64 numbers inside `h_t`, can a straight line tell whether the agent saw a key or a ball?* Then I scored that frozen decoder out of sample on the 100 main test rooms and all 344 unseen extra-long rooms.

You can scrub through **D29's recorded greedy trajectory** step by step right here (with C and E rescoring that exact same observation history to show their counterfactual decisions). Try two things: switch to **Extra long** (`S25`, 22 blind steps), and toggle the **Readout** dropdown between **C**, **D**, and **E**:

<div class="ep3-widget ep3-scrub" data-base="../../../../media/2026/12/memory/" data-source="memory_scrubber.json">
<style>
.ep3-widget {
  --ink:#132d3c;--quiet:#4a606c;--rule:#dadbd0;--paper:#f8f7f2;--wash:#f1efe6;
  --teal:#176365;--rust:#b44c33;--mono:ui-monospace,"DejaVu Sans Mono",monospace;
  grid-column:1/-1!important;width:100%;max-width:900px;min-width:0;display:block;
  margin:1.5rem auto 2rem;padding:clamp(12px,2vw,24px);background:var(--paper);
  border:1px solid var(--rule);border-top:3px solid var(--teal);color:var(--ink);
  font:15px/1.45 system-ui,sans-serif;font-variant-numeric:tabular-nums;
  container-type:inline-size;overflow-wrap:anywhere;text-align:left
}
.ep3-widget,.ep3-widget *{box-sizing:border-box}
.ep3-widget [hidden]{display:none!important}
.ep3-widget *{min-width:0}
.ep3-widget .ep3-row{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}
.ep3-widget .ep3-meta,.ep3-widget .ep3-num,.ep3-widget .ep3-kicker{
  font:12px/1.5 var(--mono);color:var(--quiet);letter-spacing:0
}
.ep3-widget .ep3-kicker{color:var(--teal);font-weight:bold;letter-spacing:.09em;text-transform:uppercase}
.ep3-widget .ep3-title{font:500 32px/1.16 Georgia,"DejaVu Serif",serif;letter-spacing:-.035em;margin:10px 0 14px}
.ep3-widget label,.ep3-widget button,.ep3-widget select{font:600 13px/1.4 system-ui,sans-serif;color:var(--teal)}
.ep3-widget :is(button,select){cursor:pointer;padding:7px 12px;background:var(--paper);border:1px solid #8baba3;border-radius:4px;max-width:100%;min-height:37px}
.ep3-widget button[aria-pressed=true],.ep3-widget .ep3-play{background:var(--teal);color:white;border-color:var(--teal)}
.ep3-widget :is(button,select):hover{border-color:var(--ink)}
.ep3-widget :focus-visible{outline:2px solid var(--rust);outline-offset:3px}
.ep3-widget input[type=range]{accent-color:#187775;min-height:34px;width:100%;margin:0;cursor:ew-resize}
.ep3-widget input[type=checkbox]{accent-color:#187775;vertical-align:middle;margin:0 5px 1px 0}
.ep3-widget .ep3-controls{display:grid;grid-template-columns:86px minmax(40px,1fr) max-content;gap:14px;align-items:center;margin:12px 0}
.ep3-widget .ep3-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.ep3-widget svg{display:block;width:100%;height:auto;max-height:none}
.ep3-widget .ep3-room{padding-top:10px;border-top:1px solid var(--rule)}
.ep3-widget .ep3-map{margin-top:10px}
.ep3-widget .ep3-roomname{font-size:16px;color:var(--ink);font-weight:650}
.ep3-widget .ep3-observe{display:grid;grid-template-columns:minmax(92px,37%) minmax(0,1fr);gap:14px;align-items:center;margin-top:12px}
.ep3-widget .ep3-pred{padding-block:7px;font:12px/1.5 var(--mono)}
.ep3-widget .ep3-pred b{font:600 13px/1.5 system-ui,sans-serif}
.ep3-widget .ep3-bar{height:6px;display:flex;background:#deded5;width:100%;margin:5px 0}
.ep3-widget .ep3-rule{padding:10px 0;border-top:1px solid var(--rule)}
.ep3-widget .ep3-note{color:var(--quiet);font-size:13px;line-height:1.48}
.ep3-widget .ep3-summary{background:var(--wash);padding:9px 12px;margin-top:12px}
.ep3-widget .ep3-ok{color:var(--teal)}
.ep3-widget .ep3-warn{color:var(--rust)}
.ep3-widget .ep3-gap{margin-block:10px}
.ep3-widget .ep3-correct{font:600 15px/1.45 system-ui,sans-serif;color:var(--teal);margin-top:6px}
.ep3-widget .ep3-views{display:grid;grid-template-columns:minmax(0,1fr) 24%;align-items:center;gap:18px;padding-block:12px}
.ep3-widget .ep3-lines{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.ep3-widget .ep3-plot{border-top:1px solid var(--rule);padding-top:10px}
.ep3-widget .ep3-plot svg{cursor:crosshair;touch-action:pan-y}
.ep3-widget .ep3-policies{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:4px}
.ep3-widget .ep3-choice{padding:6px;text-align:center;font:11px/1.4 var(--mono);background:var(--wash);border-bottom:3px solid transparent}
.ep3-widget .ep3-choice b{display:block;font-size:13px}
.ep3-widget .ep3-choice.ep3-best{background:#d9ebe4;color:var(--teal);border-color:var(--teal)}
.ep3-widget .ep3-tabs{display:flex;flex-wrap:wrap;gap:6px}
.ep3-widget .ep3-caption{margin-top:12px;border-top:1px solid var(--rule);padding-top:9px}
.ep3-widget .ep3-info{color:var(--ink);font-weight:600}
.ep3-widget .ep3-under{margin:6px 0 0}
@container (max-width:620px){
 .ep3-widget .ep3-meta,.ep3-widget .ep3-kicker,.ep3-widget .ep3-num{font-size:11px}
 .ep3-widget .ep3-title{font-size:25px}
 .ep3-widget .ep3-roomname{font-size:14px}
 .ep3-widget .ep3-observe,.ep3-widget .ep3-lines{grid-template-columns:1fr;gap:8px}
 .ep3-widget .ep3-ego{max-width:136px;width:100%;justify-self:center}
 .ep3-widget .ep3-pred{font-size:11px;padding-block:4px}
 .ep3-widget .ep3-grid{gap:10px}
 .ep3-widget :is(button,select){padding:7px 9px;font-size:12px}
 .ep3-widget .ep3-controls{grid-template-columns:68px minmax(40px,1fr) max-content;gap:8px}
 .ep3-widget .ep3-views{grid-template-columns:1fr;gap:10px}
 .ep3-widget .ep3-inset{display:grid;grid-template-columns:minmax(104px,42%) 1fr;align-items:center;gap:14px}
 .ep3-widget .ep3-policies{grid-template-columns:repeat(4,minmax(0,1fr))}
 .ep3-widget .ep3-choice{font-size:10px;padding:4px 1px}
 .ep3-widget .ep3-choice b{font-size:11px}
 .ep3-widget .ep3-tabs{margin-bottom:4px}
 .ep3-widget .ep3-note{font-size:12px}
 .ep3-widget .ep3-summary{padding:8px}
 .ep3-widget .ep3-correct{font-size:13px}
}
.ep3-widget .ep3-title{text-wrap:balance}
.ep3-widget .ep3-plot .ep3-meta{font-variant-numeric:tabular-nums}
.ep3-widget .ep3-observe [title]{cursor:help}
</style>
<div class="ep3-row"><span class="ep3-kicker">02 / Memory trace</span><span class="ep3-num" data-ep3="tick"></span></div>
<div class="ep3-title" role="heading" aria-level="3">Following the clue</div>
<div class="ep3-row">
 <div class="ep3-tabs" role="group" aria-label="Corridor">
  <button type="button" data-ep3="regular">Standard</button>
  <button type="button" data-ep3="long">Extra long</button>
 </div>
 <label>Readout <select data-ep3="model" aria-label="Actor readout">
  <option value="C">C · Shuffled GRU</option>
  <option value="D" selected>D · Sequence GRU</option>
  <option value="E">E · Asymmetric</option>
 </select></label>
</div>
<div class="ep3-row ep3-summary">
 <strong data-ep3="facts"></strong>
 <span class="ep3-meta" data-ep3="room"></span>
</div>
<div class="ep3-views">
 <div>
  <div data-ep3="world"></div>
  <div class="ep3-row ep3-under">
   <label><input type="checkbox" data-ep3="full">Full grid</label>
   <span class="ep3-meta">Teal floor in view</span>
  </div>
 </div>
 <div class="ep3-inset"><div data-ep3="eye"></div><div class="ep3-meta ep3-under">7 × 7 input<br><span data-ep3="pose"></span></div></div>
</div>
<div class="ep3-controls">
 <button class="ep3-play" type="button" data-ep3="play">Play</button>
 <input type="range" min="0" step="1" value="0" data-ep3="step" aria-label="History step">
 <button type="button" data-ep3="end">Last step</button>
</div>
<div class="ep3-lines">
 <div class="ep3-plot"><div class="ep3-info" data-ep3="pname"></div><div data-ep3="probe"></div><div class="ep3-row ep3-meta" data-ep3="pvalues"></div></div>
 <div class="ep3-plot"><div class="ep3-info">Critic estimates · V(t)</div><div data-ep3="values"></div><div class="ep3-row ep3-meta" data-ep3="vvalues"></div></div>
</div>
<div class="ep3-row ep3-rule ep3-gap"><strong data-ep3="actor"></strong><span class="ep3-meta" data-ep3="actual"></span></div>
<div class="ep3-policies" data-ep3="actions"></div>
<div class="ep3-note ep3-caption" data-ep3="caption"></div>
<script>
(async root=>{
const $=name=>root.querySelector('[data-ep3="'+name+'"]')
const cfg=root.dataset
const inline=root.querySelector('script[type="application/json"]')
const data=inline?JSON.parse(inline.textContent):await (async()=>{
  const response=await fetch(cfg.base+cfg.source)
  if(!response.ok)throw Error('HTTP '+response.status)
  return response.json()
})()
const pct=v=>(v*100).toFixed(1)+'%'
const ink='#132d3c',teal='#176365',rust='#b44c33',slate='#4a606c',blue='#435d99'
const svg=(w,h,s,label)=>'<svg viewBox="0 0 '+w+' '+h+'" role="img" aria-label="'+label+'">'+s+'</svg>'
const rect=(x,y,w,h,c)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'"/>'
const line=(x,y,X,Y,c,w=1)=>'<path d="M'+x+' '+y+' L'+X+' '+Y+'" fill="none" stroke="'+c+'" stroke-width="'+w+'"/>'
const txt=(x,y,s,c=slate,align='start')=>'<text x="'+x+'" y="'+y+'" font-family="monospace" font-size="12" text-anchor="'+align+'" fill="'+c+'">'+s+'</text>'
const circ=(x,y,r,c)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>'
function board(room,f,ego=false,full=false){
  const cells=ego?f.image:room.grid
  const n=cells.length, y0=ego||full?0:Math.floor(n/2)-2
  const W=ego||full?n:room.tx+2,H=ego||full?n:5
  const active=new Set(f.fov.map(x=>x.join(',')))
  const [ax,ay,dir]=ego?[3,6,3]:f.pose
  let body=rect(0,0,W*24,H*24,'#c5cfc9')
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){
    const i=x*24,j=y*24,Y=y+y0,type=cells[x][Y][0]
    const lit=!ego&&active.has(x+','+Y)
    let bg=type===0?'#e5e5dd':type===2?(lit?'#536f76':'#243e4e'):(lit?'#bee1d7':'#fcfbf6')
    body+=rect(i+.38,j+.38,23.24,23.24,bg)
    if(type===0)body+=circ(i+12,j+12,1.15,'#adb8b5')
    if(type===2&&lit)body+=rect(i+1,j+1,22,1,'#9ab6b2')
    if(type===6)body+=circ(i+12,j+12,8.7,'#096549')+circ(i+12,j+12,6.8,'#47af7b')+circ(i+10,j+9,2.1,'#d6f4d8')
    if(type===5)body+='<g transform="translate('+i+' '+j+')" stroke="#08603d" fill="none" stroke-width="3"><circle cx="7.4" cy="7" r="4.4"/><path d="M10 10 L20 20 M15 15 l4 -4 M18 18 l3 -3"/></g>'
    if(x===ax&&Y===ay)body+='<g transform="translate('+(i+12)+' '+(j+12)+') rotate('+(dir*90)+')"><path d="M-9 -10 L11 0 L-9 10 L-5 0Z" fill="'+rust+'" stroke="#fff" stroke-width="1.4"/></g>'
    if(!ego&&f.at_fork&&x===room.tx&&Y===Math.floor(n/2))body+='<rect x="'+(i+1)+'" y="'+(j+1)+'" width="22" height="22" stroke="'+rust+'" stroke-width="2" fill="none"/>'
  }
  const label=ego?'7 by 7 egocentric input. '+(f.visible?'Start clue visible.':'Start clue hidden.'):'Map. Agent at '+f.pose.slice(0,2).join(', ')+' facing '+['east','south','west','north'][dir]+'. Teal marks visible floor.'
  return svg(W*24,H*24,body,label)
}
let timer=null
function stop(){
  clearInterval(timer);timer=null
  $('play').textContent=+$('step').value===+$('step').max?'Replay':'Play'
}
function show(t){
  $('step').value=t
  render(+$('step').value)
  if(+$('step').value===+$('step').max)stop()
  if(!timer)stop()
}
$('play').onclick=()=>{
  if(timer){stop();return}
  if(+$('step').value===+$('step').max)show(0)
  $('play').textContent='Pause'
  timer=setInterval(()=>show(+$('step').value+1),520)
}
$('step').oninput=()=>{stop();show(+$('step').value)}
$('end').onclick=()=>{stop();show(+$('step').max)}
let current=0
const colours={A:'#684977',D:teal,E:rust}
const status=(x,c)=>'<span style="color:'+c+'">'+x+'</span>'
const room=()=>data.rooms[current]
function plot(id,series,t,lo,hi,label){
  const el=$(id),w=360,h=154,x0=45,x1=342,y0=12,y1=126,N=series[0][0].length
  const x=i=>x0+(x1-x0)*i/(N-1)
  const y=v=>y1-(v-lo)*(y1-y0)/(hi-lo)
  let out=''
  room().frames.forEach((f,i)=>{
    if(f.visible)out+=rect(Math.max(x0,x(i-.5)),y0,Math.min(x1,x(i+.5))-Math.max(x0,x(i-.5)),y1-y0,'#d9ebe4')
  })
  for(const v of [lo,(lo+hi)/2,hi]){
    out+=line(x0,y(v),x1,y(v),'#c5cec7')+txt(x0-6,y(v)+4,id==='probe'?Math.round(100*v)+'%':v.toFixed(2),slate,'end')
  }
  out+=line(x(t),y0,x(t),y1,ink,1.5)
  for(const [z,c,dash] of series){
    const coords=z.map((v,i)=>x(i)+','+y(v)).join(' ')
    out+='<polyline points="'+coords+'" fill="none" stroke="'+c+'" stroke-width="2.4" stroke-linejoin="round" stroke-dasharray="'+dash+'"/>'
    out+=circ(x(t),y(z[t]),5,'#f8f7f2')+circ(x(t),y(z[t]),3.7,c)
  }
  for(const j of [0,Math.floor((N-1)/2),N-1])out+=txt(x(j),145,j,slate,'middle')
  el.innerHTML=svg(w,h,out,label)
  el.onclick=ev=>{
    const box=el.getBoundingClientRect()
    const rel=(w*(ev.clientX-box.left)/box.width-x0)/(x1-x0)
    stop();show(Math.round(rel*(N-1)))
  }
}
function choose(i){
  current=i;stop()
  $('regular').setAttribute('aria-pressed',i===0)
  $('long').setAttribute('aria-pressed',i===1)
  $('step').max=room().frames.length-1
  show(0)
}
function render(t){
  const r=room(),f=r.frames[t],arm=$('model').value
  const label=r.key?'Key':'Ball'
  $('tick').textContent='Step '+t+' / '+$('step').max
  $('room').textContent='S'+r.size+' · #'+r.seed+' · reference gap '+r.reference_gap
  $('facts').textContent=label+' · '+(f.visible?'visible':f.since<0?'not yet seen':f.since+' steps since last seen')
  $('world').innerHTML=board(r,f,false,$('full').checked)
  $('eye').innerHTML=board(r,f,true)
  $('pose').textContent='('+f.pose[0]+', '+f.pose[1]+') · '+['East','South','West','North'][f.pose[2]]
  $('pname').textContent=arm+' · Linear probe'
  const pk=r.frames.map(v=>v[arm].pk)
  plot('probe',[[pk,teal,'none'],[pk.map(p=>1-p),rust,'6 4']],t,0,1,'Key and ball probabilities by step')
  $('pvalues').innerHTML=status('Key '+pct(pk[t]),teal)+status('Ball '+pct(1-pk[t]),rust)
  const v=Object.keys(colours).map((a,i)=>[r.frames.map(z=>z[a].v),colours[a],['2 3','none','7 4'][i]])
  const all=v.flatMap(z=>z[0])
  plot('values',v,t,Math.min(0,Math.floor(10*Math.min(...all))/10),Math.max(1,Math.ceil(10*Math.max(...all))/10),'Value estimates for A, D and E by step')
  $('vvalues').innerHTML=Object.keys(colours).map(a=>status(a+' '+f[a].v.toFixed(3),colours[a])).join('')
  $('actor').textContent=arm+' · Action probabilities'
  $('actual').textContent='D took '+data.labels[f.action]+(f.at_fork?' at junction':'')
  const probs=f[arm].p
  $('actions').innerHTML=data.labels.map((label,i)=>'<div class="ep3-choice '+(i===probs.indexOf(Math.max(...probs))?'ep3-best':'')+'" title="'+probs[i].toFixed(8)+'">'+label+'<b>'+pct(probs[i])+'</b></div>').join('')
  $('caption').textContent='Recorded greedy run D'+data.training_seed+' · '+(r.solved?'correct':r.timeout?'timeout':'wrong branch')+' after '+r.steps+' steps. '+(r.steps>r.frames.length?'First '+r.frames.length+' decisions shown. ':'')+'Other models rescore the same observations. E’s critic alone sees the full state. Shading marks the visible clue. The probe estimates clue identity from the selected actor’s state. Its fit used blind dev frames only.'
}
$('model').onchange=$('full').onchange=()=>render(+$('step').value)
$('regular').onclick=()=>choose(0)
$('long').onclick=()=>choose(1)
choose(0)
root.dataset.ready="yes"
})(document.currentScript.parentElement).catch(error=>console.error("Memory",error))
</script>
</div>

Watch two things happen on the **Extra long** (`S25`, 22 blind steps) corridor:

* **Sustained readout vs. fading signal:** On D29's recorded walk, D's probe starts at **99.2%** and E's at **96.2%**. By the first blind step, both exceed **99%** and stay pinned there through all 22 consecutive blind steps, reaching **100.0%** (D) and **99.6%** (E) at the fork while voting `Left` at **99.5%** and **99.8%**. Switch the dropdown to **C** and watch its counterfactual readout slide from **68.2%** down to **57.7%** at the junction while C confidently picks the *wrong* branch (**99.9% Right**).
* **The out-of-distribution critic bonus:** Look at the right-hand `Critic estimates` chart on `S25`. D's blindfolded critic climbs smoothly from `0.894` to `0.977` as the fork approaches. Meanwhile, E's privileged critic actually drifts *downward* from `0.865` to `0.610`. Because its privileged coordinates and distances were divided by 13 during training, `x = 23` extends well past its training range, making out-of-distribution extrapolation a plausible explanation (though I did not run a coordinate-scaling ablation to prove causality). Either way, the privileged accountant stays home at test time, so E's blindfolded driver still nails the turn effortlessly.

Across all 15 trained recurrent actors and five untrained controls, the matched-walk probes separate sustained memory from short-lived echoes cleanly:

<figure class="ep3-figure" style="grid-column:1/-1">
<a href="../../../../media/2026/12/memory/learning_and_probe.svg"><img loading="lazy" style="display:block;width:100%;height:auto" src="../../../../media/2026/12/memory/learning_and_probe.svg" alt="Five checkpoints and blind clue readout curves including an untrained GRU."></a>
<figcaption>Unsmoothed development scores and held-out clue decoding. Dots show training seeds. <a href="../../../../media/2026/12/memory/probe_results.csv">Data</a> · <a href="../../../../media/2026/12/memory/curves.csv">Dev curves</a> · <a href="../../../../media/2026/12/memory/learning_and_probe.png">PNG</a></figcaption>
</figure>

Notice the bottom dotted curve (`U`, the untrained Step-0 GRU). Random recurrent weights echo the clue for a handful of steps before fading toward chance, reaching **51.8%** by lag 8 and **50.0%** by lag 22. Shuffled Arm C sits modestly above it (**66.8%** across long corridors, **55.0%** at lag 22). Proper sequence-chunked **D** holds at **76.0%** across long rooms (**90.0%** at lag 22), and privileged-critic **E** holds at **97.5%** across both long rooms and lag 22. *(At lag 22 only eight matched histories per seed remain, so the final points on the right rest on thin support.)*

Best of all, the probe solved a mystery sitting inside our long-hallway failure table. On the 344 unseen extra-long rooms, **Seed E101** saw the clue in all 344 rooms, solved 195, and **timed out in 149 with zero wrong turns**. Did E101 forget the clue partway down an unfamiliar corridor? I ran our dev-fit decoder on E101's 144 blind timeout endpoints: it still decoded **98 / 98 keys** and **32 / 46 balls** (`130 / 144` correct). E101 had not forgotten what it saw; it froze up inside an unfamiliar hallway length. *(As always, a linear probe proves the clue bit is still decodable inside `h_t`; it does not prove by itself which dimensions the actor chose to read.)*

<h2 id="audit">Two small catches from the pre-flight audit</h2>

Checking the environment before launching 39 million steps caught two quiet traps again:

* **Only 196 unique rooms exist in `MemoryS13Random-v0`:** Combine 49 `(hallway end, spawn x)` pairs with two clues and two target sides, and the entire native task has just **196 distinct full starts**. Generating random train, dev, and test seeds naively guarantees massive overlap across splits. Partitioning all 196 starts cleanly up front (`64` train, `30` dev, `100` test, `2` unused) with balanced clue and target sides eliminated silent leakage completely.
* **Floating-point operation order on rewards:** On the first full replay pass, 79 terminal float64 exports differed from native MiniGrid by `1.11 × 10⁻¹⁶` because our audit code multiplied by `0.9` before dividing by the step limit (training float32 rewards were already identical across all 845 step counts). Matching native operation order restored bit-exact `0` error across all **4,645,976** replayed final transitions.

<h2 id="next">Out of the toy box</h2>

Look at what turning off the lights in one dark corridor just showed us. Without memory, PPO hits a 50% coin-flip wall and stops bothering to look for clues. Stack four frames and PPO invents a physical stutter to smuggle one bit past its own buffer until longer hallways break the trick. Drop a GRU into a shuffled minibatch loop and short-range scores fool you on training rooms before collapsing on longer corridors. Chunk the sequences properly and PPO carries the clue across 22 blind steps. Give the accountant the full cheat sheet during training and learning speeds up dramatically, even though a state-only accountant forgets that the driver is still in the dark.

Across Episodes 1, 2, and 3, we have knocked away the three biggest crutches in introductory RL: dense step-by-step hints, full visibility of the board, and clean Markov frames. Next, it is time to carry all three lessons out of clean benchmark corridors and into a messy custom world nobody wrote a textbook cheat sheet for, before we eventually put a second agent in the room and turn the lights back down.

<details class="notebook"><summary>Lab notes, sources and full records</summary>
<p>Ran locally on CPU (Intel Core i7-10750H) with Python 3.12.12, Gymnasium 1.4.0, MiniGrid 3.3.0, PyTorch 2.9.1+cpu and NumPy 2.3.5. Two excluded calibration passes on seed 137 (1,048,576 and 1,572,864 steps) preceded 25 locked runs across five arms and five paired seeds (11, 29, 47, 73, 101) at 1,572,864 transitions each (39,321,600 locked training transitions total). Saved checkpoints at 0%, 25%, 50%, 75% and 100%; only the final checkpoint entered main test and fixed-corridor evaluations.</p>
<p>All actors received the 7×7×3 egocentric image plus heading encoded into 200 features (four object planes with per-plane unit norm if present, zero for unseen cells, plus one-hot heading) and kept all seven native actions intact. Actor and critic used independent parameters: a 64-unit tanh projection followed by 64 tanh units (Arms A, B and E's critic) or a 64-unit GRU with update-gate bias 1 (Arms C, D and E's actor), then seven logits or a scalar value. Arm B stacked the last four frames with repeated reset padding. Arm C flattened rollouts into shuffled single-step minibatches using stored detached previous hidden states; Arms D and E trained on contiguous 32-step sequences with hidden-state resets at episode boundaries. E's privileged critic received clue identity, target side, coordinates (x, y), one-hot heading and exact heading-aware shortest action distance (coordinates and distance divided by 13), and was discarded at test time.</p>
<p>PPO used 64 workers × 128 steps × 192 updates, four epochs of 512-step minibatches, Adam lr 0.0015 (ε = 10⁻⁵), γ = 0.99, GAE λ = 0.95, batch-standardised advantages, clip 0.2, joint gradient norm cap 0.5, entropy 0.01 and value MSE coefficient 0.5. Matching layers across arms shared identical step-zero tensors per seed (verified by SHA-256 and exact tensor checks).</p>
<p>All 196 distinct full starts in <code>MiniGrid-MemoryS13Random-v0</code> were partitioned cleanly into 64 train, 30 dev, 100 test and 2 unused with balanced clue and target sides. The fixed-corridor transfer sweep covered 404 distinct starts across nine odd sizes (S = 7 to 25): 60 repeating main-test tuples under size-specific limits and 344 truly new longer hallways (h &gt; 10, never treated as overlapping replication). Linear probes fit one L2-regularised logistic regression per actor strictly on the 168 blind centre-line dev frames (84 key, 84 ball) and scored out of sample on matched reference walks and free sampled trajectories. All 4,645,976 final test and fixed-sweep transitions passed uncached native MiniGrid replay with Max ΔP = 0, Max ΔV = 0 and Max Δh = 0.</p>
<p>References: <a href="https://arxiv.org/abs/1707.06347">Schulman et al. (2017)</a> for PPO, <a href="https://arxiv.org/abs/1406.1078">Cho et al. (2014)</a> for GRUs, and <a href="https://arxiv.org/abs/1710.06542">Pinto et al. (2018)</a> for asymmetric actor-critic.</p>
<p><a href="../../../../media/2026/12/memory/final.csv">Main aggregates</a> · <a href="../../../../media/2026/12/memory/test_summary.csv">All 25 networks</a> · <a href="../../../../media/2026/12/memory/cliff.csv">Corridor sweep by gap</a> · <a href="../../../../media/2026/12/memory/cliff_seeds.csv">Per-seed corridor sweep</a> · <a href="../../../../media/2026/12/memory/curves.csv">Dev learning curves</a> · <a href="../../../../media/2026/12/memory/probe_results.csv">Linear probe results</a> · <a href="../../../../media/2026/12/memory/probe_endpoints.csv">E101 timeout endpoints</a> · <a href="../../../../media/2026/12/memory/stack_pairs.csv">B73 frame-stack pairs</a> · <a href="../../../../media/2026/12/memory/critic.csv">D vs E critic slices</a> · <a href="../../../../media/2026/12/memory/history_check.csv">Seen vs skipped history check</a> · <a href="../../../../media/2026/12/memory/tails.csv">Rule-gap failure tails</a> · <a href="../../../../media/2026/12/memory/audit.csv">Pre-flight audit</a> · <a href="../../../../media/2026/12/memory/replay.csv">Replay verification</a></p>
</details>
