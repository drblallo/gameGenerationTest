# From game rules to a playable prototype

Write the rules in your own words. Open this folder with a coding agent such as Codex and ask it to build the game. The agent uses Rulebook to implement and test the rules before drawing the first screen. You can play the result, ask for changes and train computer players to try it out.

The result is also ready for the Rulebook website, where people play it online, bots play it and experiments measure it. This repository has the layout that the website reads.

This is a workspace for **one game**. You supply the coding agent. Saving a document here does not send it to a model or start a background job.

## Start with your idea

1. Replace the prompts in [docs/brief.md](docs/brief.md) with your game description. You can put your rulebook as a PDF in `rules/` and link it from the brief. A sample turn helps more than a long list of terms.
2. Open the repository root in your coding agent. Give it the prompt below. If it doesn't automatically read `AGENTS.md`, attach [the instructions](AGENTS.md).
3. Answer questions about decisions that change gameplay. Ask for a playable version before investing time in training.

> Read AGENTS.md and docs/brief.md. Set up the local tools. Explain one turn back to me and ask about any missing rules. Replace the starter with my game. Implement and test the simulation, fuzz it, then build a playable interface. Add a bot and experiments for the website. Show me how to play and what you checked.

For a revision, try “Let players spend their last two coins to move again. Update the rules and tests, try to find an infinite turn, and show me what changes on screen.”

## Try the starter

**Last Lantern** is a two-player game you can run before writing a brief. Start with seven lights. Take one or two on each turn. Whoever takes the last light wins. Both players use the same screen. Reload the page for a rematch.

![Last Lantern with seven hanging lights and buttons for taking one or two](docs/last-lantern.png)

### Install once

These commands target Linux x86-64 with Python 3.12 and Bash. You need Python's venv support, a system linker, Clang and its compiler-rt libraries for fuzzing. On Ubuntu, install `python3-venv build-essential clang libclang-rt-dev` if missing. The wheel supplies Rulebook and its CMake package. No compiler checkout or Godot installation is needed for this project.

On Ubuntu 24.04 with Clang 18, the matching packages are `clang-18` and `libclang-rt-18-dev`. For source coverage, also install `llvm-18` and set `ASAN_SYMBOLIZER_PATH=/usr/bin/llvm-symbolizer-18` in your environment.

Run these commands from the repository root. The PyTorch command selects the smaller CPU build. Skip it if you already installed a suitable PyTorch in this environment.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install torch==2.9.1+cpu --index-url https://download.pytorch.org/whl/cpu
python -m pip install --upgrade -r requirements.txt
python -m pip check
playwright install --with-deps chromium
cmake -S . -B build -G Ninja
cmake --build build
cmake --build build --target play
```

If the PyTorch CPU index is blocked, replace the torch installation command with `python -m pip install torch` from PyPI. That build can be much larger. Another developer reported success with Python 3.13 and PyPI torch. The tested configuration here uses Python 3.12.

In each new terminal, run `source .venv/bin/activate` first. The game opens in your browser. On a machine without a display use `preview` in place of `play` and open `build/preview.png`. If you have Chromium or Chrome already, you can skip `playwright install` and set `BROWSER_PATH` to it.

When upgrading an existing checkout, rerun `python -m pip install --upgrade -r requirements.txt` and `cmake -S . -B build` inside the activated environment.

## What you can ask the agent to do

Run these commands yourself or ask the agent to run them in order. Each target reads the files in this checkout.

| Command | What to look for |
| --- | --- |
| `cmake --build build --target game` | Compile the simulation alone into `build/libgame.so`. |
| `cmake --build build --target check` | Play scripted turns, and test the bots and experiments, with CTest. |
| `cmake --build build --target fuzz` | Run three complementary checks with 10,000 inputs each. See [Fuzz the rules](#fuzz-the-rules). |
| `cmake --build build --target fuzz-report` | Measure the depth and coverage of saved inputs by mode. |
| `cmake --build build --target web` | Build [the page of the game](docs/browser.md) in `build/web`. |
| `cmake --build build --target hotseat` | Try the [private turns example](examples/hotseat/README.md). |
| `cmake --build build --target preview` | Take a picture of the opening screen, also without a display. |
| `cmake --build build --target clicks` | Play the page with the mouse in a real browser, and check the game after each click. |
| `cmake --build build --target play` | Open the game for human players. |
| `cmake --build build --target play-bot` | Play against the expert bot. |
| `cmake --build build --target zip` | Pack the game for the website into `build/game.zip`. |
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

The default input limit is 1,024 bytes. A raw action takes one byte for its kind, and more for its arguments. For long setups, increase `FUZZ_MAX_LEN` or implement `after_setup()` in [invariants.rl](tests/invariants.rl) and run `cmake --build build --target fuzz-setup`. The starter takes one light before decoding the input. Keep the normal starting position covered too.

Find `cov:` on each libFuzzer `DONE` line. It counts coverage across the entire binary, including the driver. Compare runs of the same binary. A higher audit number alone cannot establish that it went deeper.

Run `cmake --build build --target fuzz-report` for a separate instrumented campaign. It keeps inputs under `build/corpus/<mode>` and writes `build/coverage-<mode>.log`. The report replays retained examples to show average and maximum moves, completion rate, action counts and the fraction that took a move in each phase. These percentages describe the saved corpus, which is selected for coverage. Phase IDs are internal and can change on recompilation. With LLVM symbolization, the report also groups instrumented edges by source file under `src/`. Keep corpora separate when changing game rules or action ordering.

### Replay a failure

Keep the `crash-…` file printed by the failing command and note the mode and game revision. For example, if `fuzz-legal` failed, replay it from the project root using the actual filename.

```bash
build/fuzz-legal-fuzzer build/crash-HASH
```

Use `build/fuzz-raw-fuzzer` or `build/fuzz-audit-fuzzer` for the other modes. Raw inputs encode actions. Guided inputs select positions in the legal list, so a change to the order can change a replay. Ask the agent to turn the failing sequence into a permanent test before editing the rules.

Rulebook uses the Clang on your PATH to locate sanitizer libraries. If they are missing, install matching Clang and compiler-rt packages. To select a specific compiler, run `cmake -S . -B build -DRLC_CLANG=/absolute/path/to/clang`.

## Put it on the website

The website compiles the game, plays test games to find crashes and then lets people play it in their browser. It reads only these files, and ignores the rest of the repository:

| File | What it is for | In this starter |
| --- | --- | --- |
| [src/game.rl](src/game.rl) | The rules. Required | `@classes` and `act play() -> Game` |
| [src/training.rl](src/training.rl) | Whose turn it is and who won. Required | `get_num_players`, `get_current_player` and `score` |
| [src/ui.rl](src/ui.rl) | How it looks. Without it, players see plain fields and buttons | Pictures, a computed line of text and buttons |
| [src/bot.rl](src/bot.rl) | Computer players that people can choose for any seat | `bot_easy` and `bot_expert` |
| [src/experiments.rl](src/experiments.rl) | Questions that thousands of test games answer | One for each of the first four charts, and `configure_fewer_lights`, another start for test games |
| [rules/game.md](rules/game.md), and PDFs in `rules/` | “How to play”. The first paragraph introduces the game in lists | The rules of Last Lantern |
| `rules/about.md` | What the page of the game shows in place of “How to play”. Its first line is the title. During a match, players still read `rules/game.md` | Not there |
| `images/` | PNG, JPEG and WebP pictures for `ui.rl` | The string and the lights |
| `images/cover.png` | The picture in lists of games, 4:3 and at most 1 MB | A lit string |
| Other `.rl` files in `src/` and `tests/` | Modules and tests. Kept with the code | |

There are three ways to add it. Create the game under **Build** on the website first.

1. **By hand.** Run `cmake --build build --target zip` and upload `build/game.zip`.
2. **From GitHub.** Paste the address of your public copy of this repository. Import again after a push.
3. **By your agent.** Make a key on the Build page and give your agent the prompt it shows. With the two lines from it in the terminal, this adds a version, waits, and prints the result or the build error:

```bash
python tools/site.py upload "Shorter games"
```

`python tools/site.py status` shows the newest version again, and `python tools/site.py download` gets its files as `build/latest.zip`. Keep the key out of Git. It can't play or delete anything: you do that on the website, where you also run the experiments.

`python tools/site.py set` shows which version players get, and the settings of the game. `python tools/site.py set live=3` publishes version 3, and `share_code=on` lets everybody download its code. That only works if you allow agents to publish, when you create the game or in its Settings on the website, and your agent only does it when you ask it to.

The types that experiments return are in [tools/site/experiment_types.rl](tools/site/experiment_types.rl), so that `check` can test them here. The website brings its own copy, so they aren't part of the zip. `/agents.md` on the website describes all of this for agents.

## Useful Rulebook techniques

Press **A** in the browser to inspect legal moves, and use `ActionButtons<GameTake>` to generate the starter's choices. `Computed<status, Label<Text{}>>` shows text made by a function, and `PictureOf<"light_{}.png", 50, 60>` chooses a picture by a number. See [the starter UI](src/ui.rl). For shared-screen privacy, try `cmake --build build --target hotseat`.

### More things the interface can do

The [round table example](https://github.com/drblallo/rlc/blob/e3507520916d876ff424097a735eb0c038bd4e45/tool/rlc/test/ui/table/table_ui.rl) shows these together. Read `.venv/lib/rlc/stdlib/ui/drawable.rl` for all of them.

- **Fit a hand or action bar on screen.** `Wrap<320, LegalButtons<GameTake>>` moves buttons to the next row after 320 pixels, and wraps list items too. `WithSizes<Sizes{font: 24, weight: bold}, kind>` styles a widget.
- **Rotate the table for each player.** `PlacedAt<seat_at, kind>` and `ActionSpotsAt<GameTake, token_at, kind>` use one function that returns a class with `x` and `y`. Add a final `Int viewer` argument to positioning, `When` or `Computed` functions. A public viewer is `-1` and an all-seeing viewer is `-2`. Check visibility before returning private text.
- **Show a computed list.** `Computed<marks, List<Field<"number", Label<Text{}>>>>` reads each number from the returned collection. For pieces sharing a pixel, `Stacked<Placed<x, y, kind>>` draws later pieces on top.
- **Play against a bot.** `cmake --build build --target play-bot` uses the same `src/bot.rl` as the website. Choose another one with `cmake -S . -B build -DBOT=easy`.
- **Replay a position from Python.** Save `data = state.as_byte_vector()`, create `other = program.start()`, then check `other.load_byte_vector(data)` before continuing. A failed load leaves the state unchanged.

## Where things live

- [Designer brief](docs/brief.md) · [Rules for players](rules/game.md) · [Decisions](docs/decisions.md) · [Implementation status](docs/implementation.md)
- [Rules](src/game.rl) · [Tests](tests/rules.rl) · [Fuzzer](tests/fuzz.rl) · [Interface](src/ui.rl) · [Bots](src/bot.rl) · [Experiments](src/experiments.rl) · [Turns and scores](src/training.rl)
- [Local examples including Skirmish](examples/README.md) · [Rulebook source guide](docs/rulebook-reference.md)

Keep pictures in `images/`. The local environment, build products, crash inputs and checkpoints are ignored by Git. Copy valuable replays to `tests/` and describe what they demonstrate before cleaning a build.
