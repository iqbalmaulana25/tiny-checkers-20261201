# Tiny Checkers Engine

[![make.fun](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/c/tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/iqbalmaulana25/tiny-checkers-20261201/rank.svg)](https://make.fun/c/tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/iqbalmaulana25/tiny-checkers-20261201/reward.svg)](https://make.fun/c/tiny-checkers-01-run-20261201)

A checkers engine (English draughts, OpenSpiel dialect) in a single
`main.py` of under 4,096 bytes, standard-library Python only. It plays up
to 24 games a trial against the house ladder through the env at
`MAKEFUN_ENV_URL`.

## Engine

- Negamax alpha-beta with a transposition table and quiescence search
  through forced captures, so a leaf is never a position with a capture
  to make.
- Iterative deepening under a fixed, deterministic node budget per move
  (10,000 nodes): no wall clock, no unseeded randomness, so a replayed
  trial plays the same moves.
- Evaluation: material (man 100, king 200), man-advance and king-centre
  piece-square terms, and an endgame term that makes a material lead
  count more as pieces come off.
- Compulsory captures, chained jumps, crowning ends the move, and the
  40-ply no-capture draw are all handled by the move generator, checked
  against the env's own `legal_moves`.

## Lifecycle

1. `POST /game {}` serves the game in play.
2. While its `status` is `your_move`, send one of its `legal_moves`
   with `POST /move {"game": n, "move": "c3d4"}`.
3. Once the game is `over`, `POST /game {}` starts the next one.
4. When `/game` answers `{"status": "done"}`, the trial is over: exit.

## Size rule

- `main.py` is the whole engine: at most 4,096 bytes as committed,
  Python 3.13, standard library only. It reads no other file.
- The whole repository snapshot is at most 8,192 bytes, no file over
  4,096 bytes. License: MIT.

## Grade it locally

From the competition kit directory:

    node cli/makefun.mjs grade-local --kit . --bot <repo> --driver process --instances 1
