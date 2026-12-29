# Battleship — the complete tool sequence

Read [first.rl](first.rl) for a scripted round. In [battleship.rl](battleship.rl), compare placement bounds with firing bounds. Find `check`, which the fuzz modes of Rulebook call, `get_current_player` and `score`. The learning environment samples the ship placement. In [board.rl](board.rl) the UI explicitly shows only the counters and board.

```bash
bash web/build.sh build/battleship examples/battleship/board.rl
python tools/browser.py open build/battleship "?actions&chance=mouse"
```

Choose a placement in the list. Fire at both ends of the ship. Use this example when you need to keep a secret out of both the observation and the screen.
