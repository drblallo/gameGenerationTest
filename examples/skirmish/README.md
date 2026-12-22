# Skirmish — a project spanning several languages

Start with [full_game.rl](src/full_game.rl). Two army selections and a battle share one board. Follow `subaction*(board)` into [rules.rl](src/rules.rl), then inspect [board.rl](src/board.rl), [units.rl](src/units.rl) and [weapons.rl](src/weapons.rl). Keep the top-level sequence short even when individual phases grow.

Compare [Skirmish CMake](CMakeLists.txt) with the [starter build](../../CMakeLists.txt). Both use the `rlc` package. Skirmish also generates native bindings for [Godot](src/gdexample.cpp) and has a [Python consumer](examples/use_rules_from_python.py). The starter only needs the pip tools.

```bash
rlc examples/skirmish/src/full_game.rl -i examples/skirmish/src --type-checked -o build/skirmish.mlir
```

This [MIT](LICENSE) snapshot contains `src/`, `scripts/`, `scenes/`, Python and Rulebook examples, `project.godot` and `CMakeLists.txt`. For the complete engine project, artwork, artifacts and build prerequisites use the [upstream checkout](https://github.com/rl-language/skirmish/tree/687d0360088dee270ac43311f157f6b0d6996c7e). Run engine builds separately. The top-level tests cover the Rulebook entry point only.
