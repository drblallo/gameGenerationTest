# Passing a private screen

Run `cmake --build build --target hotseat` from the project root. Player 0
clicks **Ready**, reads their card and clicks **Pass turn**. Pass the
covered screen to player 1. Both cards turn face down at the end.

[cards.rl](cards.rl) uses fixed cards to make the test repeatable.
[index.html](index.html) keeps the seat that has the turn separate from the
viewer who confirmed. The cover always has the same size and hides the whole
table, which is drawn again for the next viewer before anybody sees it.
[check.py](check.py) tests it in a browser.
Run `cmake --build build --target check-privacy` to compare pixels for
the owner, another player, the handoff and the end screen. This guards
against accidental disclosure to a person watching the screen. Anyone
with access to the local game process can inspect its memory.
