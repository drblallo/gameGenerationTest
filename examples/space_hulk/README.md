# Space Hulk — tactical decisions

Read [main.rl](main.rl) for the action sequence and fuzz entry point, [move.rl](move.rl) for movement and [ui.rl](ui.rl) for selection. Follow one order from the selected unit to its action arguments. Compare [classes_ui.rl](classes_ui.rl) and [canvas_ui.rl](canvas_ui.rl) only if you need backend details.

```bash
bash web/build.sh build/space-hulk examples/space_hulk/ui.rl
python tools/browser.py open build/space-hulk
```

When adapting this pattern, test what happens to a selection after a unit moves, disappears or changes allegiance.
