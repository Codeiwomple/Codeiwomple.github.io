# MARL Diary 01 · The Moving Floor

Start with [REPORT.md](moving-floor/REPORT.md). This directory contains the two games, training loop, locked settings, exact evaluation, graphics, browser data and verification records. It requires no other project files.

## Reproduce

Use CPython 3.12.10 on Linux x86-64 for the closest match. The recorded run used the standard PyTorch 2.9.1 Linux wheel with CUDA libraries installed and all computations on CPU. No GPU, display, web service or game server is needed. The Linux dependency lock includes those libraries for environment parity.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
make all PYTHON="$PWD/.venv/bin/python"
```

Run from this directory. On the original machine, the existing interpreter also works without installing anything.

```sh
make all PYTHON="$HOME/Projects/regretlab/.venv/bin/python"
```

- `make preflight` checks the locked SHA-256 and numerical gates only. The training entry point runs these checks itself before creating the worker pool. Do not set Python optimisation flags that disable assertions.
- `make all` rewrites the outputs. It runs `run.py`, then `replicate.py` from a fresh temporary directory with a different worker count, then the checks. Use a copy to retain the original timing records.
- `make check` uses the shipped curves, runtime and replication record without training. It reconstructs Kuhn batches, regenerates the two JSONs, independently rescores the CSVs, regenerates the figures and rebuilds the report. Supply the same PYTHON argument as above. The checks update verification timings.
- `sha256sum -c SHA256SUMS` checks the delivered files before rerunning. Timing metadata will naturally differ on a fresh run. Byte-level agreement was tested locally. Cross-platform results may vary with CPU kernels and random number implementations.
- OpenSpiel may print an optional PokerKit import notice. The native three-card game is registered by pyspiel itself. Every scoring call uses that native game.
- To run training alone, use `python run.py --workers 4` in the activated environment. The workers schedule independent runs. PyTorch uses one thread per process. `config.json` is locked by `config.sha256` and mirrored in outputs. Changes to the protocol belong in a separate experiment.

## Games and solvers

RPS uses A from the config. P1 is the row player and P2 receives the negative payoff. For probability vectors x,y, the value is xᵀAy and exploitability is (max(Ay) + max(−xᵀA))/2. The positive null vector of this rank-two antisymmetric matrix is proportional to (1,2,1). Any optimal strategy must make all three opposing moves indifferent against the full-support equilibrium, which pins down the unique normalised solution.

For Kuhn, each ordered deal has probability 1/6. Cards 0,1,2 denote J,Q,K. The suffix is the public action history. State 0 is P1 opening with a jack, 1p is P2 with a queen after a check, 1b is P2 with a queen facing an opening bet and 1pb is P1 with a queen facing a bet after checking. Action 0 checks or folds and 1 bets or calls. Neither network receives its opponent's card. Native OpenSpiel information tensors are looked up by information-state string. The vectorised payoff kernel uses ±1 for folds or unbet showdowns and ±2 for called bets. The pre-flight traversal checks tensors and utilities against native pyspiel.

`cfr.py` uses full-tree tabular updates. For a two-action node, writing D for the summed chance- and opponent-weighted difference Q(1) − Q(0), the instantaneous regret vector is (−π₁D, π₀D). The current player's own probability of reaching that node is excluded from the regret and included in the average. A separate recursive traversal validates these increments. Vanilla CFR uses simultaneous updates and time weight 1. CFR+ alternates P1 then P2 using the new P1 mix, clamps cumulative regrets at zero after each player, and uses time weight t starting at 1. The average includes the behaviour used for each player’s decision before that player updates. P2’s own reach and policy do not change during P1’s update. A zero positive-regret sum falls back to uniform. Step 0 displays the starting policy.

`ippo.py` freezes both rollout policies before either update. Each agent has its own actor, critic and two Adam optimisers. All four networks are disjoint. Each update uses four full-batch epochs, a 0.2 policy ratio clip, a 0.5 value-change clip, maximum of clipped and unclipped squared error times 0.5, and independent gradient norm caps of 0.5. The actor standardises advantages by the population standard deviation plus 1e−8. The entropy coefficient is 0.01, with a paired 0.0 RPS ablation. RPS starts from independent Gaussian logits and baselines with standard deviation 0.25. For Kuhn, each network uses the 11 native inputs and two 64-unit SiLU hidden layers with PyTorch Linear defaults. Identical observations in a batch share a forward calculation, with one loss term for every visit.

GAE runs on each player's own decisions with γ = 1 and λ = 0.95. P1's check followed by a P2 bet is the only two-decision case. Its first reward is zero and the second decision receives the terminal payoff. The first advantage is V₂ − V₁ + λ(R − V₂). P2 always acts once. Step t is the post-update policy. IPPO averages include updates 1 through t, each with unit time weight. Averaging uses the player's own reach at each information set, so P1’s response after checking is weighted by its earlier check probability with that card. This gives the behavioural equivalent of uniformly drawing a past policy independently per player at the start of the hand.

## Data guide

- `outputs/rps_curves.csv` and `outputs/kuhn_curves.csv` have one row per arm, seed and step. All IPPO updates are logged. CFR logs every iteration through 250, then geometric checkpoints and selected milestones through 10,000. Empty seed denotes a deterministic solver. The ablation is IPPO_no_entropy.
- Primary strategy columns (p1_R through p2_S or 12 Kuhn action-1 probabilities) describe the CFR average or sampled IPPO. The current_ and avg_ prefixes store both complete alternatives. `self_play_val` or `self_play_p1_val` and exploitability_avg_or_sampled score the primary policy. `value_current`, `value_avg` and `value_greedy` are exact P1 returns. Greedy means both **current** policies take their first maximum. `exploitability_ippo_time_avg` duplicates exploitability_avg for IPPO. `training_return` is the actual preceding batch's P1 mean, sampled with policy t−1 and blank at 0 or for CFR.
- `outputs/kuhn_final_strategies.csv` gives P(1) per information state. The Nash row uses α = 0.2. `summary.csv` aggregates endpoints over seeds. `visits.csv` reconstructs Kuhn exposure by replaying the initialisation and sampling RNG. `king_call_check.csv` contains the frozen one-state intervention.
- `outputs/rps_orbits.json` describes its own vector order. Each IPPO frame is [update, sampled]. Each CFR frame is [iteration, current, average]. Each vector contains the three P1 probabilities, the three P2 probabilities, exploitability and greedy exploitability of that vector's policy. Use the individual frame timestamps. The grids differ. Display coordinates are rounded and adjusted to sum to one, with scores computed before rounding. Full precision is in the CSV.
- `outputs/kuhn_bots.json` keys each bot by ID under bots. Index policy by the native string. Each entry is [P(0), P(1)]. Use the supplied order array because JavaScript enumerates integer-like object keys first. Each response lists a legal best response against the other seat, its net payoff and unilateral improvement. The sampled and greedy neural bots both use seed 11 at update 600.
- The two vector SVGs use outlined text to preserve metrics. Matching PNGs are 300 dpi. Lines connect logged checkpoints. The exploitability axes use logarithmic scales and omit step zero. The shaded bands span the five sampled policies.
- `outputs/preflight.json`, `runtime.json`, `verification.json` and `replication.json` record numerical errors, run times, checks and repeat digests. Network action tables are sufficient to evaluate every strategy without storing network weights.
