Title: Are we straying from God’s light?
Author: Conor McGough
Date: 2026-12-17 11:35
Slug: are-we-straying-from-gods-light
Status: published
Category: RL diary
Summary: A short pause between Episodes 2 and 3 to ask what a critic network really is, why adding search feels like cheating, and whether mastering a locked room makes a machine any more intelligent.
Series: RL diary
Series_slug: rl-diary
Series_order: 2.5
Series_label: Interlude 01
Sketch: knight
Featured: true

<p class="kicker">RL diary / Interlude 01</p>

<h2 id="two-learners">The two-player game hiding inside single-agent RL</h2>

After finishing Episode 2, I kept staring at C29's value heatmap and found myself circling back to a deceptively simple question: what is a **critic** actually doing?

Strip away the grand name and a critic is just a regression model. It tries to predict a single number for any state: the expected cumulative discounted reward from here to the end of the episode, *assuming we keep following the current policy*. You can represent that function with a lookup table, approximate it with a neural network, or estimate it on the fly through Monte Carlo rollouts.

That last caveat ("under the current policy") is where things get strange. We call PPO a single-agent algorithm, yet every training run is actually a tightly coupled loop between **two interdependent learners**:

* The **actor** decides which rooms, tiles, and outcomes the critic ever gets to see.
* The **critic** produces the temporal difference errors that tell the actor which actions to reinforce.
* Every time the actor updates its weights, the critic's hard-won value estimates become slightly out of date.

That means several headaches people usually associate with multi-agent reinforcement learning (non-stationarity, co-adaptation, and sudden instability) are already baked into single-agent actor-critic training. We watched it happen in real time in Episode 2. In Sparse A73, every single step across 3,200 transitions returned `0.0`, yet the actor kept updating anyway (gradient norm `0.295`, standardised advantages spanning `−9.12` to `+4.30`) purely by chasing its own critic's shifting guesses. In Arm D, feeding a decaying curiosity bonus into a single critic kept moving the target underneath its feet.

It is a useful mental distinction to carry forward into the rest of this series: **the number of agents in an environment and the number of interacting learning systems inside your code are not the same thing.**

<h2 id="gods-light">Reflexes, chess engines, and straying from God’s light</h2>

Once training stops, watch how a trained PPO agent actually plays. Hand my DoorKey policy an unseen room and it chooses an action in a single forward pass. It does not hesitate at a doorway, trace out two routes in its head, or reconsider a bad turn. All of its intelligence was paid for upfront during training and compiled down into a fast reflex.

Now compare that with how chess engines value a board position. Stockfish combines three distinct mechanisms: a neural network that evaluates positions, a transposition table that caches previously searched states, and a live search algorithm that explores possible futures before committing to a move. AlphaZero takes a cleaner route to the same idea, pairing learned policy and value networks with Monte Carlo Tree Search.

That draws a sharp line between **intelligence compiled into weights during training** and **computation spent deliberating at decision time**.

When I first put those two side by side, my immediate, slightly tongue-in-cheek reaction was: *are we straying from God's light?*

There is something genuinely romantic about watching complex behaviour emerge from a simple neural learning rule. The moment we start bolting on BFS distance potentials (like Arm F in Episode 2), explicit search trees, and hand-engineered pruning heuristics, it starts to feel as though we are smuggling our own intelligence in through the back door and doing half the thinking on the agent's behalf.

<h2 id="evolution">Evolution hit the exact same wall</h2>

Then I thought back to Max S. Bennett's *A Brief History of Intelligence*, and realised nature did not stick to pure reflexes either.

Bennett organises 600 million years of brain evolution into five major breakthroughs:

1. **Steering (early bilaterians):** Hard-wired approach-and-avoid reflexes along local chemical gradients.
2. **Reinforcing (early vertebrates):** Trial-and-error learning powered by prediction errors, dopamine, and an actor-critic loop.
3. **Simulating (early mammals):** Vicarious trial and error, episodic memory, and imagining possible futures before committing your body to an action.
4. **Mentalising (primates):** Modelling your own mind and inferring what other agents know, want, and intend.
5. **Speaking (humans):** Language and shared abstractions that let ideas outlive the organism that discovered them.

Look where this diary has been living. Everything we built in Episodes 1 and 2 (LunarLander, DoorKey, TD errors, GAE, actor-critic PPO) sits squarely inside **Breakthrough 2**. We built a tidy, digital version of a vertebrate reflex loop.

Evolution hit the exact ceiling we just bumped into. Pure trial-and-error reflexes work brilliantly once you have seen a situation ten thousand times, but they are terribly dangerous when the world changes. You cannot learn by trial and error that stepping off a cliff is fatal if the first trial kills you. Early mammals solved that by inventing **Breakthrough 3**: running cheap simulations inside their own heads before risking a real move.

Seen through that lens, planning and deliberation are not straying from God's light at all. Humans imagine futures, evaluate consequences, and change their minds all day long. What felt like cheating in Arm F's BFS potential or Stockfish's search loop was not the act of looking ahead; it was **hand-coding the simulator and the search strategy ourselves**.

The genuinely thrilling question sits one step deeper: could an agent learn its own internal model of how a world works, and learn *when* to think, *what* to simulate, and *when* to stop deliberating and trust its reflexes? Could planning itself become a learned behaviour?

<h2 id="generalisation">Competence is not the same thing as intelligence</h2>

If I am honest, though, my real discomfort after Episode 2 had less to do with engineered search and more to do with **generalisability**.

Arm F solved **500 out of 500** unseen DoorKey rooms in the exact mathematically shortest number of steps. By any narrow benchmark, it is a DoorKey grandmaster. Now take those exact trained weights and drop them into Episode 1's lunar lander. They are completely useless. They do not know what gravity is, what fuel is, or even what the eight numbers on the dashboard mean.

We solved a classic control problem using clean mathematics and reinforcement learning. Did we make the machine any more intelligent?

Contrast that with a modern large language model. Ask an LLM to drive a DoorKey agent raw from coordinates and it will be far slower, clumsier, and less reliable than Arm F. Yet it can reason sensibly about *both* a locked room and a spacecraft landing, drawing on shared ideas like prerequisites, physical constraints, spatial layout, and resource trade-offs.

To be fair, that is a wildly lopsided fight. An LLM has received a vast multidisciplinary education across human text, and it is notoriously hard to tell where genuine first-principles reasoning ends and broad exposure to similar problems begins. My DoorKey network spent its entire existence inside an 8×8 grid.

Even so, think about how many genuinely transferable principles are sitting right inside that tiny locked room:

* Some objectives have strict prerequisites (you need the key before the door will budge).
* Actions have delayed consequences.
* Sometimes you have to move *away* from a goal in order to reach it.
* Exploration reveals rules you did not know at the start.
* Acquiring a resource expands what actions are useful next.

Nothing in our PPO objective gives the network any reason to abstract those principles beyond the exact 139 numbers in front of its nose.

Bennett's evolutionary ladder puts a remarkably sharp frame on why modern AI feels so uncanny. We climbed the ladder backwards. Our RL agents sit solidly at **Breakthrough 2** (fast, grounded reflexes forged through direct experience) with almost nothing built above them. LLMs parachuted straight into **Breakthrough 5** (language and broad concepts) without ever grounding themselves in Breakthroughs 1 through 4.

<h2 id="next">Carrying the question forward</h2>

I do not want this interlude to derail the series. We are still going to build from the ground up, one controlled experiment at a time, moving toward trickier environments and eventually multi-agent worlds (where Bennett's Breakthrough 4 starts to bite).

I simply want to pin this broader question to the wall before we move on.

I started this diary wanting to see whether I could teach a machine to play a game. Two episodes in, I am starting to wonder whether playing a game makes a machine any more intelligent. If an agent spends a million steps mastering one problem, what does it actually know afterwards that makes the next, entirely unfamiliar problem easier?

Before we get anywhere near agents that simulate worlds or model other minds, though, there is a much humbler prerequisite sitting right in front of us. In Episode 3, I am turning off the lights. You cannot plan a future if you cannot even remember what you saw five steps ago.
