# From game rules to a playable prototype

Write the rules in your own words. Open this folder with a coding agent such as Codex and ask it to build the game. The agent uses Rulebook to implement and test the rules before drawing the first screen. You can play the result, ask for changes and train computer players to try it out.

This is a workspace for **one game**. You supply the coding agent. Saving a document here does not send it to a model or start a background job.

## Start with your idea

1. Replace the prompts in [rules/game.md](rules/game.md) with your game description. You can put supporting text and diagrams in `rules/` and link them from the brief. A sample turn helps more than a long list of terms.
2. Open the repository root in your coding agent. Give it the prompt below. If it doesn't automatically read `AGENTS.md`, attach [the instructions](AGENTS.md).
3. Answer questions about decisions that change gameplay. Ask for a playable version before investing time in training.

> Read AGENTS.md and rules/game.md. Set up the local tools. Explain one turn back to me and ask about any missing rules. Replace the starter with my game. Implement and test the simulation, fuzz it, then build a playable interface. Show me how to play and what you checked.

For a revision, try “Let players spend their last two coins to move again. Update the rules and tests, try to find an infinite turn, and show me what changes on screen.”

## Try the starter

**Last Lantern** is a two-player game you can run before writing a brief. Start with seven lights. Take one or two on each turn. Whoever takes the last light wins. Both players use the same screen. The player number at zero is the winner. Close the window and run again for a rematch.

![Last Lantern with seven lights and two legal moves](docs/last-lantern.png)

### Install once

These commands target Linux x86-64 with Python 3.12 and Bash. You need Python's venv support, a system linker, Clang and its compiler-rt libraries for fuzzing. On Ubuntu, install `python3-venv build-essential clang libclang-rt-dev` if missing. The wheel supplies Rulebook and its CMake package. No compiler checkout or Godot installation is needed for this project.

On Ubuntu 24.04 with Clang 18, the matching packages are `clang-18` and `libclang-rt-18-dev`. For source coverage, also install `llvm-18` and set `ASAN_SYMBOLIZER_PATH=/usr/bin/llvm-symbolizer-18` in your environment.

Run these commands from the repository root. The PyTorch command selects the smaller CPU build. Skip it if you already installed a suitable PyTorch in this environment.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install torch==2.9.1+cpu --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
python -m pip check
cmake -S . -B build -G Ninja
cmake --build build
cmake --build build --target play
```

If the PyTorch CPU index is blocked, replace the torch installation command with `python -m pip install torch` from PyPI. That build can be much larger. Another developer reported success with Python 3.13 and PyPI torch. The tested configuration here uses Python 3.12.

In each new terminal, run `source .venv/bin/activate` first. On a machine without a display use `preview` in place of `play` and open `build/preview.png`.

When upgrading an existing checkout, rerun `python -m pip install -r requirements.txt` and `cmake -S . -B build` inside the activated environment.

## What you can ask the agent to do

Run these commands yourself or ask the agent to run them in order. Each target reads the files in this checkout.

| Command | What to look for |
| --- | --- |
| `cmake --build build --target game` | Compile the simulation alone into `build/libgame.so`. |
| `cmake --build build --target check` | Play scripted turns and check the results with CTest. |
| `cmake --build build --target fuzz` | Run three complementary checks with 10,000 inputs each. See [Fuzz the rules](#fuzz-the-rules). |
| `cmake --build build --target fuzz-report` | Measure the depth and coverage of saved inputs by mode. |
| `cmake --build build --target serve` | [Play in a browser](docs/browser.md) with Emscripten. |
| `cmake --build build --target hotseat` | Try the [private turns example](examples/hotseat/README.md). |
| `cmake --build build --target preview` | Render the opening screen without a desktop. |
| `cmake --build build --target clicks` | Click generated controls and check the actual game state. |
| `cmake --build build --target play` | Open the game for human players. |
| `cmake --build build --target check-scores` | Check player IDs and rewards for both winners before training. |
| `cmake --build build --target train` | Train a player for 8,192 decisions. This replaces `build/agent.pt`. |
| `cmake --build build --target evaluate` | Use that checkpoint for five games and inspect moves and scores in `build/games.log`. |
| `cmake --build build --target examples-check` | Type-check five reference entry points and test private handoffs. |

Look in `build/train.log` for `eval/vs_random_win_rate`. The starter runs 8 environments × 64 steps per update. At 8,192 decisions that gives 16 updates and one evaluation at update 10 against random opponents over 64 games. In the `train` command, `--eval-interval` and `--eval-games` control that measurement. `--random-opponent-ratio` controls how often a random opponent participates during training. Compare with a random baseline in the same seats. Draws and first-move advantages can shift that baseline away from 50%.

The separate `evaluate` target shows checkpoint self-play. Five games can reveal a strange move. They cannot establish balance. For a useful comparison, keep a fixed opponent, alternate seats, count draws and record the number of games. To change the budgets, run `cmake -S . -B build -DFUZZ_RUNS=100000 -DTRAIN_STEPS=32768` and rerun the relevant targets.

## Fuzz the rules

A fuzzer tries many short sequences and changes them to find new paths through your game. Run `cmake --build build --target fuzz` before building the interface. It first runs [small examples with known outcomes](tests/drivers.rl) to check that the tests can actually play the game. It then runs all three modes. Each can also run separately.

| Target | What it tries | What it can catch |
| --- | --- | --- |
| [`fuzz-raw`](tests/raw.rl) | Decode bytes as game actions. Skip illegal moves. | Broken input handling, including truncated moves |
| [`fuzz-legal`](tests/guided.rl) | Use the bytes to choose among moves allowed now. | Stuck turns and errors that need several valid choices in a row |
| `fuzz-audit` | Compare that list against every action filtered by the rules. | A missing or extra choice in a particular phase |

All modes share [the game checks](tests/invariants.rl). Last Lantern checks that a move removes one or two lights and that a winner keeps the turn. When replacing the starter, write down what must stay true in your own game. For a card game, that might mean every card is always in exactly one place.

The default budget is **30,000 inputs** across the modes. An input may cover only part of a game. Use `cmake -S . -B build -DFUZZ_RUNS=2000 -DFUZZ_SEED=7 -DFUZZ_MAX_LEN=512` to change the per-mode budget, seed and maximum bytes per input. Full enumeration can be expensive in large games. Run `fuzz-legal` for quick iterations, then the whole suite before accepting the change.

### How far did the fuzzer get?

The default input limit is 1,024 bytes. Raw actions need at least eight bytes each, so even a perfect input can fit at most 128. For long setups, increase `FUZZ_MAX_LEN` or implement `after_setup()` in [invariants.rl](tests/invariants.rl) and run `cmake --build build --target fuzz-setup`. The starter takes one light before decoding the input. Keep the normal starting position covered too.

Find `cov:` on each libFuzzer `DONE` line. It counts coverage across the entire binary, including the driver. Compare runs of the same binary. A higher audit number alone cannot establish that it went deeper.

Run `cmake --build build --target fuzz-report` for a separate instrumented campaign. It keeps inputs under `build/corpus/<mode>` and writes `build/coverage-<mode>.log`. The report replays retained examples to show average and maximum moves, completion rate, action counts and the fraction that took a move in each phase. These percentages describe the saved corpus, which is selected for coverage. Phase IDs are internal and can change on recompilation. With LLVM symbolization, the report also groups instrumented edges by source file under `src/`. Keep corpora separate when changing game rules or action ordering.

### Replay a failure

Keep the `crash-…` file printed by the failing command and note the mode and game revision. For example, if `fuzz-legal` failed, replay it from the project root using the actual filename.

```bash
build/fuzz-legal-fuzzer build/crash-HASH
```

Use `build/fuzz-raw-fuzzer` or `build/fuzz-audit-fuzzer` for the other modes. Raw inputs encode actions. Guided inputs select positions in the legal list, so a change to the order can change a replay. Ask the agent to turn the failing sequence into a permanent test before editing the rules.

Rulebook 0.5.1 uses the Clang on your PATH to locate sanitizer libraries. If they are missing, install matching Clang and compiler-rt packages. To select a specific compiler, run `cmake -S . -B build -DRLC_CLANG=/absolute/path/to/clang`.

## Useful Rulebook techniques

With this project's **pinned 0.5.1** you can already press **A** in pygame to inspect legal moves, use `ActionButtons<GameTake>` to generate the starter's choices, and display a bounded counter directly with `Field<"lights", Label<Text{prefix: "Lights remaining: "}>>`. See [the starter UI](src/ui.rl). For shared-screen privacy, try `cmake --build build --target hotseat`.

### Newer features on RLC master

The following examples require a separate [RLC master build](https://github.com/drblallo/rlc/tree/e3507520916d876ff424097a735eb0c038bd4e45). Keep the project's virtual environment pinned for the CMake workflow. Start with the [round table example](https://github.com/drblallo/rlc/blob/e3507520916d876ff424097a735eb0c038bd4e45/tool/rlc/test/ui/table/table_ui.rl) to see these features together.

- **Fit a hand or action bar on screen.** `Wrap<320, LegalButtons<GameTake>>` moves individual buttons to the next row after 320 pixels. It also wraps list items. Use `Style<Sizes{font: 24, face: "fonts/map.ttf", weight: bold}, kind>` to style a widget with a font from the assets directory.
- **Rotate the table for each player.** `PlacedAt<seat_at, kind>` and `ActionSpotsAt<GameTake, token_at, kind>` use one function returning a class with `x` and `y` fields of type `Int` or `BInt`. Add a final `Int viewer` argument to positioning, `When` or `Computed` functions. A public viewer is `-1` and an all-seeing viewer is `-2`. Check visibility before returning private text. Use `--hotseat` with `get_current_player(Game)` for a handoff screen.
- **Show a computed list.** `Computed<marks, List<Field<"number", Label<Text{}>>>>` reads each number from the returned collection. Bind clicks to the UI widgets. For pieces sharing a pixel, `Placed<x, y, StackAtPoint, kind>` draws later pieces on top.
- **Reuse a bot on desktop and web.** Define `fun choose(Game game, Int player, Int random) -> AnyGameAction` in the UI or an imported file. Return a legal action. Try moves on the supplied game copy, which includes every player's secrets. Restrict the bot to information its seat can know. Run `rlc-pygame game_ui.rl --player 1=rl:choose --seed 42` or pass `{players: {1: "rl:choose"}}` as the fourth argument to canvas `run`. See the [UI guide](https://github.com/drblallo/rlc/blob/e3507520916d876ff424097a735eb0c038bd4e45/docs/pygame_ui.md).
- **Replay a position from Python.** Save `data = state.as_byte_vector()`, create `other = program.start()`, then check `other.load_byte_vector(data)` before continuing. A failed load leaves the state unchanged. The [save and restore test](https://github.com/drblallo/rlc/blob/e3507520916d876ff424097a735eb0c038bd4e45/tool/rlc/test/wrappers/python_save_restore.rl) also covers files and text.

**Arithmetic compatibility.** Write `(24 / 6) / 2` for 2 on both versions. Unparenthesized chains of `*`, `/` and `%` group from the right in 0.5.1 and from the left on master. Check board indexing and random choices before replaying old games.

## Where things live

- [Designer brief](rules/game.md) · [Decisions](docs/decisions.md) · [Implementation status](docs/implementation.md)
- [Rules](src/game.rl) · [Tests](tests/rules.rl) · [Fuzzer](tests/fuzz.rl) · [Interface](src/ui.rl) · [Training](src/training.rl)
- [Local examples including Skirmish](examples/README.md) · [Rulebook 0.5.1 source guide](docs/rulebook-reference.md)

Keep original art in `assets/`. The local environment, build products, crash inputs and checkpoints are ignored by Git. Copy valuable replays to `tests/` and describe what they demonstrate before cleaning a build.
