# Tic-tac-toe — from square to action

Find `mark` in [the simulation](tic_tac_toe.rl). Compare its argument order with `Game.board.slots[Y][X]` in [the UI](tic_tac_toe_ui.rl). The path reads a row first. The click passes the column first.

```bash
bash web/build.sh build/tic-tac-toe examples/tic_tac_toe/tic_tac_toe_ui.rl
python tools/browser.py open build/tic-tac-toe
```

Click the upper right, then try the same square again. Check both the placement and rejection before adapting the pattern to a larger board.
