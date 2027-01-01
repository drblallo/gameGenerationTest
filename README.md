# From game rules to a playable prototype

Write the rules in your own words. Open this folder with a coding agent such as Codex and ask it to build the game. The agent uses Rulebook to implement and test the rules before drawing the first screen. You can play the result, ask for changes and train computer players to try it out.

The result is also ready for the Rulebook website, where people play it online, bots play it and experiments measure it. This repository has the layout that the website reads.

This is a workspace for **one game**. You supply the coding agent. Saving a document here does not send it to a model or start a background job.

## Start with your idea

1. Replace the prompts in [docs/brief.md](docs/brief.md) with your game description. You can put your rulebook as a PDF in `rules/` and link it from the brief. A sample turn helps more than a long list of terms.
2. Open the repository root in your coding agent. Give it the prompt below. If it doesn't automatically read `AGENTS.md`, attach [the instructions](AGENTS.md). They are short, and point to [skills](.agents/skills) that the agent opens when it needs them.
3. Answer questions about decisions that change gameplay. Ask for a playable version before investing time in training.

> Read AGENTS.md and docs/brief.md. Set up the local tools. Explain one turn back to me and ask about any missing rules. Replace the starter with my game. Implement and test the simulation, fuzz it, then build a playable interface. Add a bot and experiments for the website. Show me how to play and what you checked.

For a change to how it looks, say what you see and what you want: “Make the lights larger, and put the buttons above them.” Your agent changes only that, as [its skill for changes](.agents/skills/game-update/SKILL.md) says.

For a revision of the rules, try “Let players spend their last two coins to move again. Update the rules and tests, try to find an infinite turn, and show me what changes on screen.”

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
| `cmake --build build --target fuzz` | Run two complementary checks with 10,000 inputs each. See [Fuzz the rules](#fuzz-the-rules). |
| `cmake --build build --target trace` | Print one random game, screen by screen. See [Print a game](#print-a-game). |
| `cmake --build build --target layout` | Print the opening screen as text, without compiling. See [Look at the interface as text](#look-at-the-interface-as-text). |
| `cmake --build build --target play-text` | Play in the terminal, with that text and commands such as `click 0`. |
| `cmake --build build --target fuzz-ui` | Click at random, and stop at a legal move that nothing on the screen plays. |
| `cmake --build build --target fuzz-report` | Measure the depth and coverage of saved inputs by mode. |
| `cmake --build build --target web` | Build [the page of the game](docs/browser.md) in `build/web`. |
| `cmake --build build --target hotseat` | Try the [private turns example](examples/hotseat/README.md). |
| `cmake --build build --target preview` | Take a picture of the opening screen, also without a display. |
| `cmake --build build --target clicks` | Play the page with the mouse in a real browser, and check the game after each click. |
| `cmake --build build --target play` | Open the game for human players. |
| `cmake --build build --target play-live` | Open the game in a window that draws it again each time `src/ui.rl` is saved. Hold Ctrl and click a widget to open its code. |
| `cmake --build build --target play-bot` | Play against the expert bot. |
| `cmake --build build --target zip` | Pack the game for the website into `build/game.zip`. |
| `cmake --build build --target check-scores` | Check player IDs and rewards for both winners before training. |
| `cmake --build build --target train` | Train a player for 8,192 decisions. This replaces `build/agent.pt`. |
| `cmake --build build --target evaluate` | Use that checkpoint for five games and inspect moves and scores in `build/games.log`. |
| `cmake --build build --target examples-check` | Check six reference entry points and test private handoffs. |
| `cmake --build build --target check-skills` | Run every example in the [skills for coding agents](.agents/skills), and compare them with their copy in `.claude/skills`. Edit only `.agents/skills`, then run `python tools/check_skills.py --copy`. |

Look in `build/train.log` for `eval/vs_random_win_rate`. The starter runs 8 environments × 64 steps per update. At 8,192 decisions that gives 16 updates and one evaluation at update 10 against random opponents over 64 games. In the `train` command, `--eval-interval` and `--eval-games` control that measurement. `--random-opponent-ratio` controls how often a random opponent participates during training. Compare with a random baseline in the same seats. Draws and first-move advantages can shift that baseline away from 50%.

The separate `evaluate` target shows checkpoint self-play. Five games can reveal a strange move. They cannot establish balance. For a useful comparison, keep a fixed opponent, alternate seats, count draws and record the number of games. To change the budgets, run `cmake -S . -B build -DFUZZ_RUNS=100000 -DTRAIN_STEPS=32768` and rerun the relevant targets.

## Fuzz the rules

A fuzzer tries many short sequences and changes them to find new paths through your game. Run `cmake --build build --target fuzz` before building the interface. It runs two modes, which can also run separately. They come with Rulebook, and CMake builds them from your game.

| Target | What it tries | What it can catch |
| --- | --- | --- |
| `fuzz-legal` | Use the bytes to choose among moves allowed now. | Stuck turns and errors that need several valid choices in a row |
| `fuzz-bytes` | Decode bytes as game moves. Skip illegal ones. | Broken input handling, and moves with arguments that can't be listed |
| `fuzz-ui` | Click on what the interface shows. Not part of `fuzz`, because it needs `src/ui.rl`. | A legal move without a button, buttons that are covered or outside of the window, and an interface that changes the game or stops |

All modes call `check` in [invariants.rl](tests/invariants.rl) at the start and after each move. They see one position at a time, so they miss a turn that passes to the wrong player: the position after it can look fine by itself. Test such changes with known moves in [rules.rl](tests/rules.rl). When replacing the starter, write down what must stay true in your own game. For a card game, that might mean every card is always in exactly one place.

The default budget is **10,000 inputs** for each mode. An input may cover only part of a game. Use `cmake -S . -B build -DFUZZ_RUNS=2000 -DFUZZ_SEED=7 -DFUZZ_MAX_LEN=512` to change the budget, the seed and the maximum bytes per input.

`fuzz-setup` is a mode of this project: `fuzz-legal` from another position. [Its file](tests/entry/fuzz_setup.rl) adds it, and you can add your own `fuzz_NAME.rl` in the same way.

### Print a game

`cmake --build build --target trace` plays one random game and prints each screen as text, with what was clicked. It stays in `build/random-game` until the next one.

The fuzzers are built with `-O2 -g`, and with the checks of preconditions and bounds. Next to each one, CMake builds the same one with printing, in `build/trace/`. `legal`, `bytes` and `setup` print the moves, and `ui` prints the screens. Give it a saved input.

### Replay a failure

Keep the `crash-…` file printed by the failing command and note the mode and game revision. For example, if `fuzz-legal` failed, this prints the moves that led there and then the error. Use the actual filename, and the program of the mode that failed.

```bash
stdbuf -o0 build/trace/legal -detect_leaks=0 build/crash-HASH 2>&1 | sed '/ERROR: libFuzzer/,$d'
```

`stdbuf` keeps the last lines when the output goes to a file or to an agent, and `sed` leaves out the stack trace of libFuzzer. Without `-detect_leaks=0`, libFuzzer may play an input that doesn't fail twice, and print it twice. The inputs of `legal`, `setup` and `ui` are positions in a list, so a change to the order can change a replay. The printed moves don't have that problem. Ask the agent to turn them into a permanent test before editing the rules.

### How far did the fuzzer get?

The default input limit is 1,024 bytes. In `fuzz-bytes`, a move takes one byte for its kind, and more for its arguments. For long setups, increase `FUZZ_MAX_LEN` or implement `after_setup()` in [invariants.rl](tests/invariants.rl) and run `cmake --build build --target fuzz-setup`. The starter takes one light before decoding the input. Keep the normal starting position covered too.

Find `cov:` on each libFuzzer `DONE` line. It counts coverage across the entire binary, including the driver. Compare runs of the same binary.

Run `cmake --build build --target fuzz-report` for a separate instrumented campaign. It keeps inputs under `build/corpus/<mode>` and writes `build/coverage-<mode>.log`. The report replays retained examples to show average and maximum moves, completion rate, action counts and the fraction that took a move in each phase. These percentages describe the saved corpus, which is selected for coverage. Phase IDs are internal and can change on recompilation. With LLVM symbolization, the report also groups instrumented edges by source file under `src/`. Keep corpora separate when changing game rules or action ordering.

Rulebook uses the Clang on your PATH to locate sanitizer libraries. If they are missing, install matching Clang and compiler-rt packages. To select a specific compiler, run `cmake -S . -B build -DRLC_CLANG=/absolute/path/to/clang`.

## Look at the interface as text

The interpreter shows the interface without compiling the game or opening a window, in well under a second:

```bash
cmake --build build --target layout
```

```text
Game: Column  8,8 459x176    (ui.rl:36:11)
  Computed<status> > Label "Player 1, take one or two of the 7 lights"  8,8 459x19
  ...
  ActionButtons  8,149 172x35
    amount: Button 8,149 83x35 > Label "Take 1"  16,157 67x19  target 0: GameTake {amount: 1}
```

Each line is a widget with its place and size in pixels, the rule that drew it, and what a click does. Legal moves that nothing on the screen plays are listed below. `play-text` in place of `layout` lets you play: `click 0` clicks target 0, `move 2` plays a listed move, `player 1` shows what player 1 sees, and `quit` stops. For a later screen, send it commands:

```bash
printf 'click 1\nclick 0\n' | .venv/bin/rlc src/ui.rl src/training.rl -i src --interpret=play_ui
```

Letters are only about as wide as in a browser, and pictures aren't drawn. Look at `preview` before you call it done.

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
| `images/` | PNG, JPEG and WebP pictures for `ui.rl`, and fonts | The string and the lights |
| `images/cover.png` | The picture in lists of games, 4:3 and at most 1 MB | A lit string |
| Other `.rl` files in `src/` and `tests/` | Modules and tests. Kept with the code | |

There are three ways to add it. Create the game under **Build** on the website first.

1. **By hand.** Run `cmake --build build --target zip` and upload `build/game.zip`.
2. **From GitHub.** Paste the address of your public copy of this repository. Import again after a push.
3. **By your agent.** Make a key on the Build page and give your agent the prompt it shows. With the two lines from it in the terminal, this puts all files in the draft, waits, and prints the result or the build error:

```bash
python tools/site.py upload "Shorter games"
```

Only you see the draft, and it can change as often as you like. Players get it when it is released.

After a small change, `python tools/site.py send src/ui.rl` sends only that file. If you have opened "Change how it looks" in a match on the website, the board there follows within seconds, so you can watch your agent work. `python tools/site.py compare` lists the files that you changed on the website and not here.

`python tools/site.py status` shows the draft again, or the newest version if there is none, and `python tools/site.py download` gets its files as `build/latest.zip`. Keep the key out of Git. It can't play or delete anything: you do that on the website, where you also run the experiments.

`python tools/site.py set` shows which version players get, and the settings of the game. `python tools/site.py set live=draft` releases the draft, and `share_code=on` lets everybody download its code. That only works if you allow agents to publish, when you create the game or in its Settings on the website, and your agent only does it when you ask it to.

### Check the zip before you upload it

The website has Rulebook 0.7.0, like this repository. Its checker compiles the zip and plays test games on your computer:

```bash
curl -o build/rulebook_check.pyz https://rulebookhub.org/rulebook_check.pyz
```

Then, after each `zip`:

```bash
PATH="$PWD/.venv/bin:$PATH" python build/rulebook_check.pyz build/game.zip
```

It warns that `tests/entry/fuzz_setup.rl` doesn't compile. The website doesn't use that file. The last line has to start with `result: ok`.

The types that experiments return are in [tools/site/experiment_types.rl](tools/site/experiment_types.rl), so that `check` can test them here. The website brings its own copy, so they aren't part of the zip. `/agents.md` on the website describes all of this for agents.

## Useful Rulebook techniques

Press **A** in the browser to inspect legal moves, and use `ActionButtons<GameTake>` to generate the starter's choices. `Computed<status, Label<Text{}>>` shows text made by a function, and `PictureOf<"light_{}.png", 50, 60>` chooses a picture by the name of an enum value. See [the starter UI](src/ui.rl). For shared-screen privacy, try `cmake --build build --target hotseat`.

### More things the interface can do

The [round table example](https://github.com/drblallo/rlc/blob/e3507520916d876ff424097a735eb0c038bd4e45/tool/rlc/test/ui/table/table_ui.rl) shows these together. Read `.venv/lib/rlc/stdlib/ui/drawable.rl` for all of them.

- **Fit a hand or action bar on screen.** `Wrap<320, LegalButtons<GameTake>>` moves buttons to the next row after 320 pixels, and wraps list items too. `WithSizes<Sizes{font: 24, weight: bold}, kind>` styles a widget.
- **Rotate the table for each player.** `PlacedAt<seat_at, kind>` and `ActionSpotsAt<GameTake, token_at, kind>` use one function that returns a class with `x` and `y`. Add a final `Int viewer` argument to positioning, `When` or `Computed` functions. A public viewer is `-1` and an all-seeing viewer is `-2`. Check visibility before returning private text.
- **Show a computed list.** `Computed<marks, List<Label<Text{}>>>` shows each number from the returned collection. For pieces sharing a pixel, `Stacked<Placed<x, y, kind>>` draws later pieces on top.
- **Play against a bot.** `cmake --build build --target play-bot` uses the same `src/bot.rl` as the website. Choose another one with `cmake -S . -B build -DBOT=easy`.
- **Replay a position from Python.** Save `data = state.as_byte_vector()`, create `other = program.start()`, then check `other.load_byte_vector(data)` before continuing. A failed load leaves the state unchanged.

## Where things live

- [Designer brief](docs/brief.md) · [Rules for players](rules/game.md) · [Decisions](docs/decisions.md) · [Implementation status](docs/implementation.md)
- [Rules](src/game.rl) · [Tests](tests/rules.rl) · [Fuzzer checks](tests/invariants.rl) · [Interface](src/ui.rl) · [Bots](src/bot.rl) · [Experiments](src/experiments.rl) · [Turns and scores](src/training.rl)
- [Local examples including Skirmish](examples/README.md) · [Rulebook source guide](docs/rulebook-reference.md)

Keep pictures in `images/`. The local environment, build products, crash inputs and checkpoints are ignored by Git. Copy valuable replays to `tests/` and describe what they demonstrate before cleaning a build.
