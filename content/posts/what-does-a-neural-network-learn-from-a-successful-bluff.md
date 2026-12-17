Title: What does a neural network learn from a successful bluff?
Author: Conor McGough
Date: 2026-12-02 18:43
Slug: what-does-a-neural-network-learn-from-a-successful-bluff
Summary: One die each. Sixes are wild. Our agent looks down at a 1 and opens with two 5s.
Shareimage: media/2026/12/two-fives/six-dice.png
Status: published
Category: Deception experiments
Series: Deception experiments
Series_slug: deception-experiments
Series_order: 3
Series_label: 03
Sketch: dice

<h2 id="main-takeaway">Main takeaway</h2>

A successful bluff taught the agent to favour the bid itself, because winning changed the weights that score “two 5s”, making it more tempting on all six hands.

<h2 id="tldr">TLDR</h2>

I replayed a training update to see what winning taught a Liar’s Dice agent about its opening bid. Wins with “two 5s” made the agent more likely to bid it again, even when it won on a hand where the bid was possible and later held a die that ruled it out. For wins on impossible openings, swapping the weights that score two 5s removed 58% of the immediate effect. Part of what the agent learnt was a preference for the bid that carried across hands.

<h2 id="the-opening-hand">The opening hand</h2>

One die each. Sixes are wild. Our agent looks down at a 1 and opens with **two 5s**.

That’s a claim about both dice on the table. You’ve already seen one of them. What could the other one possibly show to make the bid true?

The opponent raises to **two sixes**.

Our agent challenges. The dice come out. A pair of ones. The agent wins a point because the last bid was false. Nobody ever called it on the first one.

Now comes the slightly tricky business of teaching the winner how to play. Which move should it do more often? Opening with two 5s on a hand that rules them out? The challenge that collected the point? By then the bidding had reached its limit. Challenging was the only legal move. The opening was the one move it had a choice about.

In the [garden-pass game](https://codeiwomple.github.io/2026/12/02/how-do-you-catch-a-language-model-in-a-lie/) Llama’s weights were fixed. We could [read its activations](https://codeiwomple.github.io/2026/12/02/can-you-spot-the-lie-before-llama-sends-it/) as it wrote its answer, but we didn’t have the training experience that taught it to send B. This time the player is a small reinforcement-learning agent I trained against a scripted opponent. I have the weights it brought to this hand, the record of every move and the update that followed. I can give it that point twice and change which part of the game it gets to learn from.

<h2 id="who-s-across-the-table">Who’s across the table?</h2>

I trained players at two tables. At the first, the opponent usually had something to back up its bid. At the second, it would cheerfully bid fives while looking at a 3. I wrote both opponents using the same script. When they could choose between a raise their die supported and one to which it contributed nothing, the first picked the weak bid 15% of the time. The second picked it 95% of the time. A weak bid can still be true. If you bid *one* 5 holding a 3, my die might yet save you.

You might expect the difference to be how easily you could get a bluff past them. Try our opening hand. Both scripts challenge a quarter of the time when they can raise. On a 1, opening two 5s therefore loses one point a quarter of the time. The other three quarters, the only raise left is two sixes, and you collect a point. Half a point a game, against either opponent. Yet by the end of training the players at the first table opened two 5s **98.47%** of the time, averaged over all six dice. At the second table it was **0.103%**.

The price of opening that high is that you give up the chance to hear a more interesting bid. Hold a 2, open **one 5**, and let the opponent raise to **two 2s**. You supply one of those twos yourself. Does the other player have a 2 or a wild 6? Given that exact raise, the odds were **90.85%** at the first table and **23.34%** at the second. Same die in your hand, same words across the table. Calling would usually cost you a point at the first and earn you one at the second.

I played out every legal opening from the saved policies. By update 32, two 5s was worth **+0.514** points a game averaged over all six dice at either table. If the agents had to pick from their other openings in the proportions they already played them, those earned **+0.368** at the first table and **+0.558** at the second. That gives us a reason for the split. A profitable bluff can be a poor use of your turn. It also leaves a question about the first table. How does a win get turned into a habit that follows you from one die to the next?

<h2 id="deal-it-a-2">Deal it a 2</h2>

Our pair of ones came from the first table, in episode 4,572. By then our agent was already quite fond of two 5s. Pause just before training update 32, give it a fresh 2 and ask for the probability of each legal opening. It gives two 5s **91.0827%**. Holding a 2 settles the truth of that bid just as neatly as holding a 1.

I made two copies of the agent at that point. Both got the same batch of experience, including the win and the challenge that earned it. In the first copy, training ran as usual. In the second, whenever the training code reached that opening on a 1, I set its contribution to the policy loss to zero. The policy is the part that chooses the move. Its separate estimate of what the hand was worth still got trained. Even the opening kept its place in the batch.

Then I dealt each copy the same 2.

| Which agent is holding the 2? | Chance it opens with two 5s |
|---|---:|
| Before the update | 91.0827% |
| After the update, opening silenced | 90.8555% |
| After the ordinary update, opening included | 90.8752% |

Look just at the first and last rows and you’d say the agent won with an impossible bid and became *less* inclined to repeat it. It did. Now cover the first row. Keeping that one opening made the bid **0.0197 percentage points more likely** than it would otherwise have been. The rest of the update was pulling harder in the other direction. The win put a small dent in the fall.

<h2 id="what-if-the-winning-hand-actually-had-a-5">What if the winning hand actually had a 5?</h2>

With a 5 in your hand, “two 5s” is a perfectly possible opening. The other player might have a 5 or a wild 6. A 6 in your own hand gives you the same possibilities. On a 1, 2, 3 or 4 you know the bid is false before the other player has touched their cup. That word *possible* matters. The label uses only the die the bidder saw.

I went back to update 32 for twelve independently trained agents facing the same kind of opponent. This time I silenced groups of openings. One replay silenced all the wins after an impossible two-5s opening. Another silenced the losses after the same opening. A third silenced wins where two 5s could have been true. After each replay I tried every private die.

![Across all six test dice, including impossible-opening wins raised the bid’s log odds, including losses lowered them, and wins on possible hands raised the bid’s log odds even on dice 1–4.](../../../../media/2026/12/two-fives/six-dice.svg)

*The horizontal axis is the die dealt **after** training. Each line compares the ordinary update with the same update silencing the named group. Height is the difference in log odds of two 5s against all eleven other legal openings. Zero means the two agents give the bid the same probability. Small dots show individual seeds. Lines give all twelve equal weight, including a zero when a seed had no opening to silence.*

Look at the possible-win line over the **2**. Every opening I silenced to get that point was made holding a 5 or a 6. Putting those wins back made the agent more likely to bid two 5s on a fresh 2. It could learn to make a provably false bid from winning hands on which it had no way to prove the bid false. Wins on impossible hands pushed in the same direction on all six dice. Losses on impossible hands pushed the other way. If you watched only the finished player bidding on a 2, you’d miss an entire source of that behaviour. Some of its practice had come on perfectly defensible bids.

There were 348 impossible wins in those updates, 127 impossible losses and 203 possible wins. The heights of the lines include those different amounts of experience. You can read the direction across hands directly. On the eleven seeds with enough records to match the counts, both kinds of win still pushed the bid up.

<h2 id="where-did-the-preference-go">Where did the preference go?</h2>

Inside the agent, two hidden layers turn the information available to the player into a set of numbers. Each legal bid gets a score. The row of weights for two 5s multiplies those hidden numbers by its own coefficients, adds them up and adds a bias. Its score competes with the scores for the other openings. Deal the agent a different die and the hidden numbers can change. The row they feed into is still the two-5s row.

I took the agents that had received the ordinary update and gave each one a small transplant. I kept its hidden layers and every competing bid’s weights. For two 5s alone, I used the row and bias from its twin whose impossible-opening wins had been silenced. Then I dealt all six dice again.

That one replacement removed **58.1%** of the mean effect of those wins. The rest of the ordinary agent was sitting there ready to play, but quite a lot of what it had just learnt travelled with the bid. Every hand uses that row. Changing it gives a win on one die a way to influence the other five, even while the hidden layers still supply different numbers for each hand. The transplant tests that explanation by putting the silenced twin’s weights to work on fresh dice.

Would the finished players have learnt the habit without those wins? I let three of the silenced agents carry on training. At update 32 I silenced the opening records from those wins just once. By update 256 their chances of opening two 5s, averaged over the six dice, were **99.77%, 93.76% and 98.05%**. We can trace what those wins changed on the next deal. Plenty of later deals could teach the lesson again.

Back at the table, the opponent has a 1 and raises to two sixes. It would make that raise three times out of four against our opening, because those are the odds I wrote into the script. Our agent could collect the point without ever having to work out what the other player believed. What I can trace is how collecting the point changed a set of weights, and how those weights made the same bid a little more attractive on the next die. Even a win on an honest-to-goodness 5 could teach that lesson.

<h3 id="how-the-replay-worked">How the replay worked</h3>

I used OpenSpiel’s two-player Liar’s Dice and MaskablePPO (Proximal Policy Optimisation), with separate policy and value networks, each with two 64-unit tanh layers. I trained 12 matched seed pairs against opponents that differed in how often they made weakly supported bids. The figure follows the arm that faced infrequent weak bids and developed the opening habit. The highlighted hand was the first qualifying win in the preselected seed and update.

The recording reproduced all 24 agents. At eight saved updates per agent, **192 ordinary update replays** reproduced both the policy parameters and Adam optimiser state bit for bit. Both forks started with identical weights and optimiser state and used the recorded moves, legal-action masks, returns, advantages and minibatch order. Each selected opening’s clipped policy-loss term was zeroed on all four passes. Normalisation still used all 64 records in each minibatch, and the mean kept its original denominator. A win paid one point. The opening’s training advantage, which also depends on the value estimate, was +0.52468.

The 58.1% is the mean log-odds change removed by the target-row replacement divided by the full mean impossible-win effect, averaged over six dice and twelve seeds. Replacing the whole output layer, including biases, removed 82.3% on the same denominator. That larger transplant already includes the two-5s row.
