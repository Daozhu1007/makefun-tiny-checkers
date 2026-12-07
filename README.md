# makefun-tiny-checkers

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/Daozhu1007/makefun-tiny-checkers/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/Daozhu1007/makefun-tiny-checkers/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

An 8x8 English draughts engine in **3,985 bytes of Python** (the gate is 4,096).

Bitboard over the 32 dark squares; compulsory capture with a free choice among captures, chains that must run
on with the same piece, crowning that ends the move. Iterative-deepening negamax alpha-beta over a **fixed node
count** — never a clock, because a trial's replay must make the same moves on a slower machine. Evaluation is
material (man 100, king 165) plus a piece-square table: a man is worth more the further it has advanced, a man
on its back row a little more because it blocks, a king most near the centre.

Measured with `makefun grade-local` on the kit's practice instance: **Elo 673** (3 wins, 15 draws, 6 losses over
24 games), deterministic on replay (`state.json` byte for byte), in 116 s of its 360 s clock. A 30,000-node
version scored 645 and used 269 s, so the smaller budget is what ships.

## Run it

```sh
MAKEFUN_ENV_URL=<the trial env> python3.13 main.py
```
