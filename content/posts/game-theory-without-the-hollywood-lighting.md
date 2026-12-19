Title: Game theory without the Hollywood lighting
Author: Conor McGough
Date: 2026-12-19
Slug: game-theory-without-the-hollywood-lighting
Status: published
Category: MARL diary
Series: MARL diary
Series_slug: marl-diary
Series_order: 2
Series_label: Interlude 01
Entry: Interlude 01
Sketch: traffic-light
Summary: Game theory has Nobel Prizes, Cold War mystique, and Russell Crowe scribbling glowing chalk across library windows. I am no game theorist, so here is my honest scratchpad from stumbling through the literature and trying to pin down the four strange ideas that snapped Entry 01 into focus.

Putting "Game Theory" in the title of a blog post feels a bit like turning up to a village pub quiz in a dinner jacket.

It could be one of the grandest, most glamorous phrases in mathematics. There are even Hollywood films about it. Say the words *"Nash equilibrium"* in a meeting and people instinctively picture Russell Crowe staring through frosted Princeton glass, orchestral strings swelling as glowing Greek symbols float past his forehead. Mention it on a CV and it sounds like you spend your weekends advising Cold War diplomats in dimly lit bunkers, rather than sitting in your spare room trying to work out why five PyTorch networks forgot not to fold a King in a three-card poker game.

So before I embarrass myself by writing about two criminals in separate interrogation rooms (which would be the intellectual equivalent of promising Formula 1 telemetry and handing you an AWS DeepRacer), I want to try and do something much more useful.

Mr Hopwood was my A-Level Maths teacher, and likely the best teacher I ever had. He had a healthy allergic reaction to academic theatre. Whenever a textbook spent four pages flexing its notation to prove something miserable, Mr Hopwood would sigh, ignore it all, and write down three crisp lines of logic that made the answer fall out into your lap. No showmanship, no ritual chanting of axioms, just the mechanical cheat code hiding underneath the velvet curtain.

So with him as my motivation, I am going to dive into the literature in the laziest, most curiosity-guided way possible, and try to relate the genuinely interesting corners of game theory back to what actually broke in [Entry 01](../../18/the-moving-floor-why-ppo-loses-its-footing-against-another-learner/). I spent that entire post treating Nash equilibrium like a sacred scoreboard without really questioning it. Here are the four ideas I stumbled across that snapped the experiments into focus.

<h2 id="indifference">1. The indifference trick (and why a "perfect" bot ties a toddler)</h2>

When I first tried to understand *why* the equilibrium of our Biased Rock-Paper-Scissors game (`Rock beats Scissors for +2`, `Paper beats Rock for +1`, `Scissors beats Paper for +1`) came out to `(25%, 50%, 25%)`, I opened a textbook and immediately ran headfirst into simplex geometry, linear programming duality, and Kakutani's fixed-point theorem. I quietly closed the tab.

Once I actually sat down with a biro and tried to work out what the maths was doing, the core requirement turned out to be oddly down-to-earth: if your opponent plays Rock, Paper, and Scissors with probabilities <math xmlns="http://www.w3.org/1998/Math/MathML"><mo stretchy="false">(</mo><mi>r</mi><mo>,</mo><mi>p</mi><mo>,</mo><mi>s</mi><mo stretchy="false">)</mo></math>, a fully mixed equilibrium has to make all three of *your* moves earn the exact same average score (`0`) so you have no obvious angle to exploit.

Scribbling that out on the back of an envelope took three lines of school algebra:

* Throwing **Rock** loses `1` to their Paper and wins `2` against their Scissors: <math xmlns="http://www.w3.org/1998/Math/MathML"><mo>−</mo><mi>p</mi><mo>+</mo><mn>2</mn><mi>s</mi><mo>=</mo><mn>0</mn></math>, so **<math xmlns="http://www.w3.org/1998/Math/MathML"><mi>p</mi><mo>=</mo><mn>2</mn><mi>s</mi></math>**.
* Throwing **Paper** wins `1` against their Rock and loses `1` to their Scissors: <math xmlns="http://www.w3.org/1998/Math/MathML"><mi>r</mi><mo>−</mo><mi>s</mi><mo>=</mo><mn>0</mn></math>, so **<math xmlns="http://www.w3.org/1998/Math/MathML"><mi>r</mi><mo>=</mo><mi>s</mi></math>**.
* Probabilities have to add up to `1`: <math xmlns="http://www.w3.org/1998/Math/MathML"><mi>s</mi><mo>+</mo><mn>2</mn><mi>s</mi><mo>+</mo><mi>s</mi><mo>=</mo><mn>1</mn></math>, leaving **<math xmlns="http://www.w3.org/1998/Math/MathML"><mi>s</mi><mo>=</mo><mn>1</mn><mo stretchy="false">/</mo><mn>4</mn></math>, <math xmlns="http://www.w3.org/1998/Math/MathML"><mi>r</mi><mo>=</mo><mn>1</mn><mo stretchy="false">/</mo><mn>4</mn></math>, and <math xmlns="http://www.w3.org/1998/Math/MathML"><mi>p</mi><mo>=</mo><mn>1</mn><mo stretchy="false">/</mo><mn>2</mn></math>**.

Seeing those three lines fall out was satisfying enough, yet staring at *why* they worked gave me a much bigger surprise. To find a Nash equilibrium, you do not ask *"how do I crush this opponent?"* You ask *"what exact cocktail of moves makes my opponent completely indifferent between everything they could possibly do?"*

Which leads to a slightly hilarious consequence I had never actually worked through before: **Nash equilibrium is not "smart." It is defensive paranoia.**

Picture sitting our mathematically immaculate, 10,000-iteration **CFR+ Nash bot** `(25% Rock, 50% Paper, 25% Scissors)` down opposite a six-year-old who giggles and throws **Rock 100% of the time**:

* 25% of the time, the bot throws Rock (`0` points).
* 50% of the time, the bot throws Paper (`+1` point).
* 25% of the time, the bot throws Scissors and gets flattened (`-2` points).

Expected score: <math style="font-size:min(1em, 4.6vw)" xmlns="http://www.w3.org/1998/Math/MathML"><mn>0.25</mn><mo stretchy="false">(</mo><mn>0</mn><mo stretchy="false">)</mo><mo>+</mo><mn>0.50</mn><mo stretchy="false">(</mo><mo>+</mo><mn>1</mn><mo stretchy="false">)</mo><mo>+</mo><mn>0.25</mn><mo stretchy="false">(</mo><mo form="prefix">−</mo><mn>2</mn><mo stretchy="false">)</mo><mo>=</mo><mn>𝟎.𝟎𝟎</mn></math>.

Our shiny, Nobel-pedigree equilibrium literally **breaks even against a rock**. Any half-asleep human would switch to 100% Paper by round three and clear the table. Nash refuses, because the very indifference equation that makes it unexploitable against a grandmaster guarantees that *every* pure opponent scores zero against it.

That was my first big calibration check for this diary: **unexploitability and maximum score are different goals.** A Nash bot buys invincibility against a shark by giving up its right to mug a fish.

<h2 id="trembling-hands">2. Ghost towns and trembling hands</h2>

The weirdest result in Entry 01 was watching all five of my IPPO poker networks forget how to call with an unbeatable King (`2b`). Once Player 1 stopped bluffing Jacks, visits to state `2b` collapsed from `107,525` in the first 100 updates (`1,024,000` hands) to **`1` single visit across `3,072,000` hands** in the last 300. Nobody walked down that street anymore, so the policy quietly rotted in the dark.

Folding a King in Kuhn Poker is *not* a Nash equilibrium (an adversary can walk straight down that dark street and print nearly `+1.00` chip per hand). Still, digging into the literature to understand off-path decay threw up a twist I did not see coming: **raw Nash equilibrium actually has a famous version of the exact same blind spot.**

Here is the little thought experiment from the papers that finally made it click for me. Imagine you are thinking about parking a coffee van opposite an established café. The café owner leans out the door and promises: *"If you open that van, I will give away free espressos until both of us go bankrupt."*

If you stay home, they keep a tidy `+5` and you get `0`. If you open the van and they stay sensible, you split the street for `+2` each. If they follow through on the free-espresso suicide war, you both suffer `-2`.

Weirdly, **(Stay Home, Launch Suicide Price War)** is a completely valid **Nash equilibrium**. Given their lunatic threat, your best move is to stay home (`0` beats `-2`). And because you stay home, the branch where they would have to bankrupt themselves is never visited, so they keep their cosy `+5` and have no mathematical reason to change their strategy. Plain Nash equilibrium checks the numbers and stamps it *"Valid."*

Back in 1975, Reinhard Selten (who later shared the 1994 Nobel Prize alongside Nash) pointed out how absurd that was and proposed a fix called **Trembling-Hand Perfection**. Reading it felt like pure Mr Hopwood magic. Instead of writing thirty pages debating the psychology of "credible threats," Selten just gave every player a tiny twitch:

> *"Assume every player has a tiny probability <math xmlns="http://www.w3.org/1998/Math/MathML"><mi>ϵ</mi></math> of accidentally pressing the wrong button."*

That one jitter unravels the whole bluff. If there is even a `0.01%` chance that your hand slips on the steering wheel and you accidentally open the coffee van anyway, the café owner's threat gets dragged into the daylight. Faced with real `-2` ruin versus `+2` profit, they drop the suicide pact, you realise the threat was empty, and only **(Open the Van, Share the Street)** survives.

Reading Selten right after debugging Entry 01 felt oddly personal. Exploration noise, counterfactual tree updates, and opponent pools are not just messy RL plumbing. They are how we try to give neural networks a **trembling hand** so their off-path knowledge never turns into a ghost town.

<h2 id="minimax">3. The day the minimax blanket gets yanked away</h2>

Everything in Entry 01 lived inside the safest padded playpen in game theory: **two-player zero-sum games**.

Back in 1928, John von Neumann's Minimax Theorem wrapped two-player zero-sum games in a remarkable security blanket. Even when there are infinitely many Nash equilibria (like Kuhn Poker's continuum of Jack bluff rates <math xmlns="http://www.w3.org/1998/Math/MathML"><mi>α</mi><mo>∈</mo><mo stretchy="false">[</mo><mn>0</mn><mo>,</mo><mn>1</mn><mo stretchy="false">/</mo><mn>3</mn><mo stretchy="false">]</mo></math>), every single one gives the exact same game value (`-1/18` chips per hand for Player 1), and they are **interchangeable**. You can pluck Player 1 out of one equilibrium, pair them with Player 2 from a completely different one, and the pair is still in equilibrium. Neither player has to guess *which* equilibrium the other had in mind.

What caught me off guard while poking around the literature, and my usual back and forth with ChatGPT, is how ruthlessly that security blanket vanishes the moment you step outside that playpen (add a third player, or allow agents to win together):

1. **Equilibria stop being interchangeable.** If two RL teams train cooperative agents in separate rooms on a game with two equally good conventions (say, driving on the left versus driving on the right), both teams can converge to completely valid Nash equilibria. Put one agent from each room on the same road and they crash head-on. Being mathematically "optimal" does not help if you never agreed on which convention to pick.
2. **Stability stops meaning "good."** Once games stop being strictly zero-sum, rational self-interest can trap everyone in an equilibrium they actively despise. The example in the literature that genuinely broke my brain is **Braess's Paradox**: build a brand-new, zero-minute express road connecting two congested commuter routes, let every selfish driver switch to their fastest path, and *every single commuter's journey gets slower*. Demolishing the new road makes traffic faster for everyone.
3. **Finding Nash stops being feasible.** Nash's 1950 proof guaranteed an equilibrium always exists without telling you how to compute one. Fifty-odd years later, Constantinos Daskalakis, Paul Goldberg, and Christos Papadimitriou proved that finding a general Nash equilibrium is **PPAD-complete**, widely believed to be intractable in the worst case. Computer scientist Kamal Jain summed up that blow better than I ever could: *"If your laptop cannot find it, neither can the market."*

Reading those three results back to back left me scratching my head. If general multiplayer Nash equilibria are non-interchangeable, often socially awful, and computationally cursed, what on earth are our learning algorithms actually doing once we wander past two-player poker?

<h2 id="traffic-light">4. The traffic light analogy (and the equilibrium nobody puts in movies)</h2>

That question led me down a rabbit hole to an object nobody has ever put on a movie poster: the **Coarse Correlated Equilibrium (CCE)**, the slightly wider cousin of Robert Aumann's 1974 **Correlated Equilibrium**.

I had blindly assumed that if you ran a no-regret algorithm like **CFR** in a three-player or general-sum game, it would either blow up or somehow hunt down a Nash equilibrium. Reading the actual theorems corrected me fast. In *any* finite game, if every player runs a no-regret learner, their joint empirical history converges in polynomial time not to Nash, but to a **Coarse Correlated Equilibrium**.

The formal definition looked forbidding on paper until I stumbled across the classic everyday analogy game theorists use to explain Aumann's idea: **a traffic light**.

Two drivers arrive at a narrow crossroad. Both want to get through; neither wants a trip to A&E. If they are forced to decide *independently* with no shared signal (pure Nash territory), the only symmetric equilibrium has both drivers flipping mental coins. Sometimes they both go and smash into each other; sometimes they both brake and wave awkwardly through their windscreens.

Now hang a cheap metal box over the junction that flips *one shared coin* and flashes **Green** to one driver and **Red** to the other.

Notice what the traffic light does *not* have. It has no steel bollards. It cannot physically stop you from flooring it on Red. Yet neither driver wants to disobey it, because the instant you see **Red**, you know the other driver is looking at **Green** and coming straight through the middle at 40 mph.

A dumb, shared random signal unlocks a self-enforcing equilibrium that **beats every symmetric independent Nash equilibrium in total payoff**, requires **zero altruism**, and sidesteps the whole PPAD computational wall.

That was the real penny-drop moment of this whole detour. Once you leave isolated two-player games behind and start putting multiple learners in a room with shared observations or signals, independent coin-flipping stops being the ceiling. Shared signals let completely self-interested agents lock into coordinated rhythms that isolated policies can never reach (and, if you have a slightly darker imagination, probably create the exact shared trust a clever deceiver might one day try to hijack).

---

<h2 id="scratchpad">Scratchpad notes for the monitor</h2>

So I am taking the dinner jacket back off and heading back to the spare room. No grand unified theory of everything here, just four rough notes I am taping to the edge of my monitor before I start breaking PyTorch again:

* **Indifference is paranoia:** Zero-sum Nash buys safety against sharks by giving up the right to crush predictable fish.
* **Trembling hands matter:** Without occasional slips or counterfactual updates, unvisited branches of a game tree rot into nonsense.
* **Multiplayer breaks minimax:** Outside two-player zero-sum, equilibria stop being interchangeable, stop being socially sensible, and stop being easy to compute.
* **Correlation beats isolation:** No-regret learners naturally converge to correlated equilibria, where a humble shared signal outperforms independent play.

With my illusions about Nash neatly punctured, it feels like time to get my hands dirty again. Tabular CFR+ made 12-state Kuhn Poker look effortless, yet the real puzzle is waiting just outside the lookup table: what happens when the game gets too big to write down in a dictionary, and we have to cram all of this back into a neural network?
