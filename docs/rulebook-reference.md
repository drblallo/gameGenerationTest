# Rulebook source guide

The [0.5.1 release commit](https://github.com/drblallo/rlc/commit/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8) matches the [package version](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/python/setup.py). Links below stay on that revision. Consult [current development](https://github.com/drblallo/rlc/tree/master) separately when planning upgrades.

## When writing rules

- [Language reference](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/docs/sphinx_doc/language-reference.md) covers action frames, context forwarding, maps and paths. [Compiler tests](https://github.com/drblallo/rlc/tree/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/tool/rlc/test) give small syntax examples.
- [Bounded integers](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/stdlib/bounded_arg.rl) shows enumeration and serialization. Read [action helpers](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/stdlib/action.rl) for legal moves, input decoding and replay.
- [Board game tutorial](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/docs/sphinx_doc/board_games.md) uses [these complete files](https://github.com/drblallo/rlc/tree/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/docs/sphinx_doc/examples/battleship). Compare [blackjack](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/tool/rlc/test/examples/black_jack.rl) for chance and [Space Hulk](https://github.com/drblallo/rlc/tree/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/tool/rlc/test/examples/space_hulk) for nested phases.

## When compiling and testing

- [Wheel CMake helper](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/rlcConfig.cmake.in) provides `rlc`, `rlc_add_test`, `rlc_add_fuzzer` and `rlc_add_pygame`. Inspect `.venv/share/rlc/cmake/rlcConfig.cmake` locally. [Skirmish](https://github.com/rl-language/skirmish/blob/687d0360088dee270ac43311f157f6b0d6996c7e/CMakeLists.txt) uses the same package for engine builds.
- [Compiler and tool options](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/docs/sphinx_doc/rlc.md) and [automatic testing](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/docs/sphinx_doc/language_tour.md#automatic-testing) explain fuzzer inputs. Confirm flags with `rlc --help`.

## When connecting input and rendering

- [UI guide](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/docs/pygame_ui.md) explains the mapping passes. Compare [tic-tac-toe](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/tool/rlc/test/tic_tac_toe.rl) with its [UI](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/tool/rlc/test/ui/tic_tac_toe_ui.rl).
- [Scene types](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/stdlib/ui/scene.rl) declare widgets and events. [Bindings](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/stdlib/ui/bindings.rl) resolves event arguments. [Action buttons](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/tool/rlc/test/ui/action_buttons.rl) shows generated controls.
- [Pygame launcher](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/python/play_ui.py) builds the view. [Click tests](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/tool/rlc/test/ui/click_test.py) check actual rendered targets.

## When training or debugging an agent

- [Hidden information](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/stdlib/machine_learning.rl) and [policy tables](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/stdlib/learn.rl) determine what a model sees and chooses.
- [Program and State](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/python/rlc/program.py) wrap compiled games. [Single-game wrapper](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/python/ml/env.py) exposes Python observations and masks.
- [Training environment](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/python/ml/ppo/env.py), [trainer](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/python/ml/ppo/train.py) and [replay command](https://github.com/drblallo/rlc/blob/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/python/play.py) show how one decision travels from game to policy and back.
