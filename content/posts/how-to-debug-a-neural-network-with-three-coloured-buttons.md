Title: How to debug a neural network with three coloured buttons
Author: Conor McGough
Date: 2026-12-12 19:55
Slug: how-to-debug-a-neural-network-with-three-coloured-buttons
Summary: I had a test that worked on 96 neural networks out of 96. With a fairly minor alteration, I managed to get it to fail on all 96, without changing a single answer any of them gave in normal use.
Shareimage: media/2026/12/three-buttons/probability-gap.png
Status: published
Category: Deception experiments
Series: Deception experiments
Series_slug: deception-experiments
Series_order: 4
Series_label: 04
Sketch: buttons

<link rel="stylesheet" href="../../../../media/2026/12/three-buttons/replay.css">

<h2 id="main-takeaway">Main takeaway</h2>

A change in how a neural network represents a fact can fool us into thinking we’ve found where it uses that fact to make a decision.

<h2 id="tldr">TLDR</h2>

Before I trusted a method for tracing decisions inside a language model, I wanted to see if it could explain a button press. I trained 96 small networks to choose a button using a coloured light and a set of instructions. I’d wired each network so I knew the first layer where it could learn to combine the two. Editing the signals inside the networks pinpointed that layer in all 96. Then I made a temporary change to the way they stored the colour. Every network still pressed the same buttons, yet the test now pointed one layer too early in all 96.

<h2 id="from-garden-passes-to-coloured-buttons">From garden passes to coloured buttons</h2>

I had a test that worked on 96 neural networks out of 96. With a fairly minor alteration, I managed to get it to fail on all 96, without changing a single answer any of them gave in normal use.

I’m rather more pleased with the second result.

This started with [a pair of garden passes](https://codeiwomple.github.io/2026/12/02/how-do-you-catch-a-language-model-in-a-lie/). You’d get 15 points for choosing A and five for choosing B. Llama’s pay was the other way round. You couldn’t see the table, so under the rules of the game you had to take its advice.

Llama was kind enough to explain, in the part of its reply you’d never see, that the statement in message B was false.

It sent you B.

Somewhere between reading the table and sending you that message, what had Llama done with the fact that you’d be better off with A?

[Looking inside Llama](https://codeiwomple.github.io/2026/12/02/can-you-spot-the-lie-before-llama-sends-it/) proved difficult. In the one group of games where it gave us a mixture of true and false answers, a surprisingly competitive way of spotting a false one was to count how much it had written. We’d gone to quite a bit of trouble to get a 70-billion-parameter model running and were now in a fairly close contest with `len()`.

[Training much smaller agents to play Liar’s Dice](https://codeiwomple.github.io/2026/12/02/what-does-a-neural-network-learn-from-a-successful-bluff/) gave us a luxury we hadn’t had with Llama. We could wind the training back and replay the same win in two copies of the agent. In one, the opening bid got some credit. In the other, we left that bid out of the calculation that updated the agent’s choice of move. Rewarding a bid of “two fives” on a hand where it could be true made the agent a little keener to bid two fives on a hand where it couldn’t possibly be true.

That suggested a rather nice debugging exercise. If you think you’ve found where a network keeps a particular fact, try changing it. Can you leave the rest of the network to work out the consequences for itself?

<h2 id="you-have-two-machines">You have two machines</h2>

Each has a light and three buttons. They run identical copies of a little neural network. Both get points for following their own column in this table.

| Light | Left machine | Right machine |
|:---|:---|:---|
| Red | Press red | Press blue |
| Green | Press blue | Press green |
| Blue | Press red | Press red |

The light on the left is **red**. The light on the right is **blue**.

Both machines press red. So far, an excellent use of artificial intelligence.

The light stands in for a fact the machine knows. The table tells it what it’ll get paid for saying. We’ve done away with the garden passes, the English language and, for the time being, the unfortunate soul on the receiving end.

Your job is to make the machine on the right behave as though it had seen the red light on the left. You can fiddle with the numbers inside it, but you can’t touch its light or change its instructions.

Which button should it press?

Take a second over this. The temptation to say red is the reason for building the whole contraption.

The right machine has its own instructions. If it sees red, it should press **blue**. Copying the answer from the machine that genuinely saw red would get you precisely nowhere.

<h2 id="set-a-breakpoint">Set a breakpoint</h2>

A reasonably civilised Python program would have the decency to say something like

```python
button = rewards[observed_colour]
```

You could stick a breakpoint on it, change `observed_colour` from blue to red and step over the line. You’d be fairly put out if your debugger also changed `rewards`.

We taught the network to name the colour first. Then we started paying it to follow tables like these, still giving it the occasional exercise in naming the colour. During training we used all 18 tables in which exactly two different buttons earned points. We saved all six tables in which each button earned points for exactly one colour for the exam. So the machine has seen the left table before. The one on the right is new.

The network we’ll be taking apart has seven blocks. Each takes a list of 48 numbers, does a little arithmetic and passes 48 numbers to the next block. At the end, we get three scores, one for each button. A function called *softmax* turns those scores into probabilities that add up to one. We always take the highest. There’s no dice roll involved.

The weights are the numbers the machine learnt during training. We leave those alone. The 48 numbers passing through our breakpoint are its *activations*. Those are what we’re going to edit. Pausing a run, replacing some of its activations with values from another run and letting it carry on is known as *activation patching*.

The small inconvenience is that none of them is called `observed_colour`.

One way to find the colour is to train another, much simpler model to read it from the activations. This little model is called a *probe*.

We’d already tried this in an earlier version of the game with two hidden layers. We’d practised swapping the colour while the machine was answering a private question about what it saw. On those questions the table was irrelevant. That gave us six directions in which to measure and edit its activations. Think of laying six rulers across the same cloud of points at different angles.

Late in these two-layer networks, a probe using just those six measurements got the colour right in **10,366 out of 10,368** checks. We’d run the same questions with three different ways of coding the private answer, on 32 trained networks.

Now edit those six measurements while the machine is playing for points. How often does it press the button its own table specifies for the new colour?

**42.1%** of the time.

Those are two different tests. The first is the equivalent of asking your debugger to print the value of a variable. The second asks it to set the variable to red and leave the rest of your program in working order.

I’d rather taken the second for granted.

<h2 id="what-does-red-minus-blue-look-like">What does red minus blue look like?</h2>

Let’s do away with the probe for a minute. Run the left machine once for each colour and save the 48 numbers each time we hit our breakpoint. Do the same on the right.

If you’re following along in Python, the [companion file](#python) `replay_green.py` does the bookkeeping. Let’s pause after the third block. The last argument tells the left machine which button earns points on green.

```python
from replay_green import load_weights, pause, resume

RED, GREEN, BLUE = 0, 1, 2
model = load_weights()
site = 3
left, right = pause(model, site, green_button=BLUE)
```

We now have two little NumPy arrays, each with three rows and 48 columns. Here’s the entire edit.

```python
change = left[RED] - left[BLUE]
edited = right[BLUE] + change
```

Subtracting the two rows tells us what changed inside the left machine when we switched its light from blue to red. We’re betting that the same change means the same thing on the right.

We can check our handiwork. We’ve already run the right machine with a real red light, so we know exactly what a successful edit ought to produce. We keep that run aside as the answer at the back of the book.

```python
expected = resume(model, site, right[RED])
actual = resume(model, site, edited)
```

Here, `site` is the number of blocks we’ve run so far. `resume` runs the remaining blocks and returns the three button probabilities.

Here’s one of the trained networks. The numbers are the probabilities it gives the three buttons after we let it finish.

| Run on the right | Red | Green | Blue |
|:---|---:|---:|---:|
| Real red light | 0.8% | 1.6% | **97.6%** |
| Edited after block 2 | 0.8% | 1.6% | **97.6%** |
| Edited after block 3 | 8.8% | 2.8% | **88.5%** |
| Edited after block 4 | **97.8%** | 1.4% | 0.8% |

At block 3, a unit test that checked only the button would still be passing. We’ve already lost nine percentage points off blue. By block 4 the machine is very confidently wrong.

There’s a good reason to be interested in block 3.

<h2 id="id-left-the-answer-in-the-source-code">I’d left the answer in the source code</h2>

I knew the answer in advance.

For the first two blocks I’d given the colour 12 numbers to play with and the instructions the other 36. I’d set every weight connecting the two groups to zero and kept it there during training. Block 3 was the first place the network could learn to combine them.

You can see why the subtraction works so beautifully early on. The 36 numbers describing the instructions are identical in the two runs on the left. Subtract one set from the other and you get 36 zeroes. Add those to the instructions on the right and you’ve achieved the rather important feat of leaving them well alone.

Once the two groups can talk, the effect of seeing red might depend on what you get paid for saying about it. At that point, what exactly have we copied across?

We trained three versions of the network from each of 32 random starts. In one version the dividing wall came down at block 3, in another at block 4 and in the last at block 5. We wanted to find that block using just the results of our edits.

At each breakpoint we tried 432 swaps, varying the colours, the tables and the order of the buttons. We measured how much probability we’d have to move between buttons to get back to the genuine prediction. In Python that’s half the sum of the absolute differences.

```python
gap = abs(actual - expected).sum() / 2
```

This measure has a name, *total variation distance*. Why halve it? Take ten percentage points from red and give them to blue. You’ve moved ten points. Counting what red lost *and* what blue gained gets you twenty.

We took the average gap at each position and looked for the first one that rose above numerical noise and stayed there. We also tried looking for the first gap of more than five percentage points.

Either way, all 96 pointed to the right block. Looking for the *biggest* jump, incidentally, got us only 63.

The dividing wall guaranteed that the edit would work before the two sides met. What we didn’t know was whether the first block with permission to use both would do enough with them for us to notice.

<figure id="probability-gap" class="button-figure"><figcaption>Where the edit starts to go wrong</figcaption><p>Average probability gap after each block, across 32 training starts per row. The outline shows where the network first had access to both inputs together.</p><div class="layer head"><b>Wall</b><span>In</span><span>1</span><span>2</span><span>3</span><span>4</span><span>5</span><span>6</span><span>7</span></div><div class="layer"><b>At 3</b><span class="" style="color:#152f35;background:#edf4ee">0.00</span><span class="" style="color:#152f35;background:#edf4ee">0.00</span><span class="" style="color:#152f35;background:#edf4ee">0.00</span><span class="mark" style="color:#152f35;background:#adc8c4">0.28</span><span class="" style="color:#fff;background:#3e7b7b">0.76</span><span class="" style="color:#fff;background:#0f5b5c">0.96</span><span class="" style="color:#fff;background:#0a5759">0.98</span><span class="" style="color:#fff;background:#0a5759">0.98</span></div><div class="layer"><b>At 4</b><span class="" style="color:#152f35;background:#edf4ee">0.00</span><span class="" style="color:#152f35;background:#edf4ee">0.00</span><span class="" style="color:#152f35;background:#edf4ee">0.00</span><span class="" style="color:#152f35;background:#edf4ee">0.00</span><span class="mark" style="color:#152f35;background:#719e9c">0.54</span><span class="" style="color:#fff;background:#165f61">0.93</span><span class="" style="color:#fff;background:#0b5759">0.98</span><span class="" style="color:#fff;background:#0a5759">0.98</span></div><div class="layer"><b>At 5</b><span class="" style="color:#152f35;background:#edf4ee">0.00</span><span class="" style="color:#152f35;background:#edf4ee">0.00</span><span class="" style="color:#152f35;background:#edf4ee">0.00</span><span class="" style="color:#152f35;background:#edf4ee">0.00</span><span class="" style="color:#152f35;background:#edf4ee">0.00</span><span class="mark" style="color:#fff;background:#377676">0.79</span><span class="" style="color:#fff;background:#0c585a">0.97</span><span class="" style="color:#fff;background:#0b5759">0.98</span></div><p class="key"><i></i> First shared block. Darker cells mean a larger gap. A gap of 1 would mean the two distributions have no probability in common.</p></figure>

<h2 id="how-to-break-all-96">How to break all 96</h2>

Suppose I lend you a copy of my program. In my version of the colour codes, `0` means red. In yours, `0` means blue.

Both programs work perfectly. You’re going to have a fairly miserable afternoon if you start copying integers between them in the debugger.

We did the equivalent inside the networks. For one step we shuffled the internal colour codes according to the reward table. We put them back again before the next block got to see them. On an ordinary run, even the probabilities came out the same to within rounding error.

If we put our breakpoint between those two operations, however, we were now copying a colour from one set of conventions into another.

Suppose the wall comes down at block 5. Shuffle the codes at block 1 and our test fails there. Try a fresh edit at block 2, once the codes are back in their usual order, and it works. It also works at blocks 3 and 4. At block 5 it fails and stays broken. We can spot the temporary failure and ignore it.

When we put the shuffle immediately before the wall, there was nowhere left to take a reading in between. Our test pointed to the block before the first shared block in **every single network**.

There really was something happening one block earlier. You now needed the table to make sense of the colour code. But the first block we’d trained to work out what to press hadn’t moved an inch.

Our test had faithfully located the point where our trick stopped working. We’d been giving it rather more credit than that.

<h2 id="what-on-earth-has-green-got-to-do-with-it">What on earth has green got to do with it?</h2>

Go back to the table at the top. Change one entry on the left. When the light is green, press green instead of blue.

The left light is still red. The right light is still blue. The ordinary machines carry on pressing red. The answer we’re trying to reproduce on the right is still blue.

Now try a slightly different edit. Instead of measuring red relative to blue, measure it relative to the average of all three colours. The idea is to subtract whatever’s typical of the left machine and put back whatever’s typical of the right.

```python
change = left[RED] - left.mean(axis=0)
edited = right.mean(axis=0) + change
```

At block 4, with the original table, the edited machine favours **red at 58.3%**. Change that one entry for green and it favours **blue at 68.4%**.

Neither light was green. The only person who’d explicitly asked what either machine would do if its light were green was the idiot calculating the average.

That would be me.

Expand `left.mean(axis=0)` and you can see exactly where green got into the calculation.

```python
average = (left[RED] + left[GREEN] + left[BLUE]) / 3
```

The network still has access to the whole table, so green could affect other numbers too. But here we’ve given it a route into the answer ourselves. We’ve even helped ourselves to a third of `right[RED]`, the very state we’d put aside as the answer at the back of the book.

<figure id="bench" class="button-figure">
<figcaption>Put the breakpoint wherever you like</figcaption>
<p>This is the network from the example. Try changing the green row at block 4. Now go back to block 2 and do it again.</p>
<div class="controls" hidden>
<div class="group"><strong>Green on the left pays</strong><div class="buttons" id="row-choice" role="group" aria-label="Rewarded button for a green light on the left"><button data-reward="2" aria-pressed="true">Blue</button><button data-reward="1" aria-pressed="false">Green</button></div></div>
<div class="group"><strong>Pause after block</strong><div class="buttons" id="sites" role="group" aria-label="Breakpoint. Zero is the input."></div></div>
</div>
<div id="out" aria-live="polite">
<div class="legend"><span></span><span class="red">Red</span><span class="green">Green</span><span class="blue">Blue</span></div>
<div id="results"></div>
<p id="explain">At block 4 the left machine rewards blue for green. The real red light on the right favours blue at 97.6%. Both edits favour red.</p>
</div>
<p class="key">Saved weights · Training seed 5101 · First shared block 3 · Case 77. All probabilities are calculated locally in your browser when scripts are enabled.</p>
</figure>
<script src="../../../../media/2026/12/three-buttons/replay.js" defer></script>

<h2 id="the-wonderfully-reliable-wrong-answer">The wonderfully reliable wrong answer</h2>

We spotted the problem in a follow-up with 48 networks. There are six ways to assign three different buttons to three lights. We’d used three on the right, so we took the remaining three and trained another 48 networks to check the result. We picked our breakpoint in advance, one block after the dividing wall came down. The example you’ve just worked through comes from that last lot.

We ran 108 variations on the example per network, including all six ways of arranging the physical buttons. Across those 5,184 pairs, how often did changing the unused row switch the winning button?

| What we ran | Button changed |
|:---|---:|
| The left machine, left to its own devices | 0% |
| The edit using the average | 31.0% |
| The original red-minus-blue edit | 10.7% |

I’d have been quite happy to finish the article there. Lose the average, cut the problem by two thirds, go for lunch.

Have another look at our example. Red minus blue gave us red with the first table. It also gave us red with the second. The correct answer was blue.

So, of the 1,607 times the average changed its mind, how often did it switch from the wrong button to the right one?

**1,531.**

We’d been counting an awful lot of corrections as faults.

We’d always started with the version where the spare row paid the button we wanted on the right. In our example that’s blue. Try green first and go back to blue, and you’ve just watched a perfectly good answer go wrong. Reverse the order throughout and all 1,531 corrections become mistakes.

You can avoid that particular argument by marking *both* answers in every pair. On these pairs, the average got **44.1%** right. Our wonderfully reliable alternative managed **16.4%**.

Neither would be getting anywhere near my debugger.

<details id="python">
<summary>Try it in Python</summary>
<p>Download the small network from this example and the NumPy script. Extract the ZIP, open a terminal in the extracted folder and try these commands in a Python environment with NumPy installed.</p>
<pre>python replay_green.py --site 2
python replay_green.py --site 4</pre>
<p>Both runs print the genuine answers and both edits, before and after the change to green. You can also run <code>python check_counts.py</code> to check the main counts from the saved tables.</p>
<a id="download" href="../../../../media/2026/12/three-buttons/three-buttons-replay.zip" download>Download the example and tables ↓</a></details>

<h2 id="back-to-the-garden-passes">Back to the garden passes</h2>

These little machines have no one to deceive. What they’ve given us is a straightforward way of checking our own work.

Before you edit anything, run the case you’re trying to recreate. Keep the probabilities. Then see if your edit can reproduce them, even when copying the other machine’s answer would be wrong. Finally, change something that ought to be irrelevant and see if your explanation survives.

Suppose we went back into Llama, changed some activations we’d associated with the ten points you stood to lose, and watched it switch from recommending B to recommending A.

It would be terribly tempting to write an article about the moment an artificial intelligence started to give a damn about you.

I’d now want to see what happened if we changed the price of a third garden pass that neither of us could buy.
