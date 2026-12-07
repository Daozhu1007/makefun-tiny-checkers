# tiny-checkers-engine

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/Daozhu1007/makefun-tiny-checkers/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/Daozhu1007/makefun-tiny-checkers/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)


An 8x8 English draughts engine in **3,985 bytes of Python** (the gate is 4,096), playing through the env at
`MAKEFUN_ENV_URL`. Entered in make.fun's `tiny-checkers-01`.

## The engine

A bitboard over the 32 dark squares, with a legal-move generator that handles compulsory capture, the
choice among captures, capture chains that must run on with the same piece, and crowning that ends the move.
The search is iterative-deepening negamax alpha-beta over a **fixed node count** — never a clock, because a
trial's replay must make the same moves on a slower machine and a search stopped by the clock stops somewhere
else. The evaluation is material (a man 100, a king 165) plus a piece-square table in the classical checkers
shape: a man is worth more the further it has advanced, a man on its own back row is worth a little more again
because it blocks, and a king is worth the most near the centre.

Measured on the kit's practice instance with `makefun grade-local`: **Elo 673-681** (3 wins, 15 draws, 6 losses on the
final run; 1 win 16 draws 7 losses on an earlier one), deterministic on replay (`state.json` matched byte for byte), in 115 s of its 360 s clock.

## What the measurements said

Two numbers in this file came from measurement rather than judgement:

- **The node budget.** A first version searched to whatever depth it could inside a 120,000-node budget and lost
  six games *on time* after seven good ones: the clock is 360 s for the whole trial, and a 24-game trial makes
  roughly a thousand moves, so ~0.35 s a move is all there is. Sized from that, 12,000 nodes used 115 s.
- **Which budget is better.** 30,000 nodes scored **645**, lower than 12,000's 681, and used 269 s. More search
  was not better here; the evaluation is the binding constraint, so the smaller budget is what ships.

## The size rule

`main.py` is the whole engine at 3,985 bytes: no compression, no payload, readable code. The rest of the
repository is the MIT license and this README.

## Run it

```sh
MAKEFUN_ENV_URL=<the trial env> python3.13 main.py
```
