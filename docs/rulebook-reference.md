# Rulebook source guide

Links below show the source of 0.6.1. Run `python -m pip show rl_language` to check your installed release and consult the installed standard library for its current APIs.

## When writing rules

- [Language reference](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/docs/sphinx_doc/language-reference.md) covers action frames, context forwarding, maps and paths. [Compiler tests](https://github.com/drblallo/rlc/tree/b13ab59be73b4d57e79dad3f8661308250ce2a41/tool/rlc/test) give small syntax examples.
- [Bounded integers](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/stdlib/bounded_arg.rl) shows enumeration and serialization. Read [action helpers](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/stdlib/action.rl) for legal moves, input decoding and replay.
- [Board game tutorial](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/docs/sphinx_doc/board_games.md) uses [these complete files](https://github.com/drblallo/rlc/tree/b13ab59be73b4d57e79dad3f8661308250ce2a41/docs/sphinx_doc/examples/battleship). Compare [blackjack](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/tool/rlc/test/examples/black_jack.rl) for chance and [Space Hulk](https://github.com/drblallo/rlc/tree/b13ab59be73b4d57e79dad3f8661308250ce2a41/tool/rlc/test/examples/space_hulk) for nested phases.

## When compiling and testing

- [Wheel CMake helper](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/rlcConfig.cmake.in) provides `rlc`, `rlc_add_test` and `rlc_add_fuzzer`. Inspect `.venv/share/rlc/cmake/rlcConfig.cmake` locally. [Skirmish](https://github.com/rl-language/skirmish/blob/687d0360088dee270ac43311f157f6b0d6996c7e/CMakeLists.txt) uses the same package for engine builds.
- [Compiler and tool options](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/docs/sphinx_doc/rlc.md) and [automatic testing](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/docs/sphinx_doc/language_tour.md#automatic-testing) explain the fuzz modes and what they print. Confirm flags with `rlc --help`.

## When connecting input and rendering

- **Names changed in 0.5.5 and again in 0.6.** The [guide](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/docs/sphinx_doc/game-interfaces.md) shows the current ones, and the [release notes](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/RELEASE_NOTES.md) list what changed. The guide also explains the text screens under "Check it without a window". Compare [tic-tac-toe](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/tool/rlc/test/tic_tac_toe.rl) with its [UI](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/tool/rlc/test/ui/tic_tac_toe_ui.rl).
- [Scene types](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/stdlib/ui/scene.rl) declare widgets and events. [Events](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/stdlib/ui/event.rl) says what a click does. [Action buttons](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/tool/rlc/test/ui/action_buttons.rl) shows generated controls.
- [Browser guide](browser.md) says how the page of a game is built and tested. The library that draws it is `.venv/lib/rlc/stdlib/ui/canvas/base.mjs`.

## When training or debugging an agent

- [Hidden information](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/stdlib/hidden.rl) and [policy tables](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/stdlib/entry/learn.rl) determine what a model sees and chooses.
- [Program and State](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/python/rlc/program.py) wrap compiled games. [Single-game wrapper](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/python/ml/env.py) exposes Python observations and masks.
- [Training environment](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/python/ml/ppo/env.py), [trainer](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/python/ml/ppo/train.py) and [replay command](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/python/play.py) show how one decision travels from game to policy and back.
