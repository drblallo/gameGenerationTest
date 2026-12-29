# Implementation status

The active game is a replaceable demonstration. No designer brief has been implemented yet.

| Last Lantern rule | Implementation | Evidence |
| --- | --- | --- |
| Start with seven lights and player 0 | `src/game.rl` | `tests/rules.rl` checks the opening |
| Take one or two without overspending | `Count` and the `take` condition | Rules and click tests reject two at one |
| Alternate players until zero | `play` | Both possible winners tested |
| Bots only make legal moves, and `expert` wins when it starts | `src/bot.rl` | `tests/bots.rl` plays 384 games |
| Experiments count the right things | `src/experiments.rl` | `tests/experiments.rl` checks one known game |
| Every legal move has a button | `src/ui.rl` | `fuzz-ui`, and `tests/clicks.py` in a browser |
| Winner keeps the turn at zero | `src/training.rl` reads `player` | `tests/scoring.rl` verifies rewards for each winner |

When the brief changes, replace the rows with the new rule, its code and a test. Record incomplete cases, the last verification commands, observed failures and any checkpoint’s rules revision. Put unresolved design questions in [decisions.md](decisions.md).
