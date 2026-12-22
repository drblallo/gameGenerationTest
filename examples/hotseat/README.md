# Passing a private screen

Run `cmake --build build --target hotseat` from the project root. Player 0
clicks **Ready**, reads their card and clicks **Pass turn**. Pass the
covered screen to player 1. Both cards turn face down at the end.

[cards.rl](cards.rl) uses fixed cards to make the test repeatable.
[handoff.py](handoff.py) keeps the acting seat separate from the confirmed
viewer. The handoff has a fixed size, clears all targets and draws only
the cover. [play.py](play.py) demonstrates how to use it with 0.5.1.
Run `cmake --build build --target check-privacy` to compare pixels for
the owner, another player, the handoff and the end screen. This guards
against accidental disclosure to a person watching the screen. Anyone
with access to the local game process can inspect its memory.
