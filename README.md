![badge](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)
![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/ovokai/tiny-checkers-4kb/rank.svg)
![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/ovokai/tiny-checkers-4kb/reward.svg)
[Bounty](https://make.fun/bounty/tiny-checkers-01-run-20261201)

# Tiny Checkers 4KB

A 4 KB English draughts engine in pure Python 3.13 standard library: alpha-beta search with iterative deepening, a transposition table, principal-variation search, capture-only quiescence and a fixed node budget, so it is deterministic and never reads a clock. It talks to the make.fun env at MAKEFUN_ENV_URL and plays up to 24 games a trial against the house ladder.

Run it with:

```
python3 main.py
```
