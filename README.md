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

In each new terminal, run `source .venv/bin/activate` first. On a machine without a display use `preview` in place of `play` and open `build/preview.png`.

## What you can ask the agent to do

Run these commands yourself or ask the agent to run them in order. Each target reads the files in this checkout.

| Command | What to look for |
| --- | --- |
| `cmake --build build --target game` | Compile the simulation alone into `build/libgame.so`. |
| `cmake --build build --target check` | Play scripted turns and check the results with CTest. |
| `cmake --build build --target fuzz` | Try 10,000 inputs. Save any failing input before changing the rules. |
| `cmake --build build --target preview` | Render the opening screen without a desktop. |
| `cmake --build build --target clicks` | Click generated controls and check the actual game state. |
| `cmake --build build --target play` | Open the game for human players. |
| `cmake --build build --target check-scores` | Check player IDs and rewards for both winners before training. |
| `cmake --build build --target train` | Train a player for 8,192 decisions. This replaces `build/agent.pt`. |
| `cmake --build build --target evaluate` | Use that checkpoint for five games and inspect moves and scores in `build/games.log`. |
| `cmake --build build --target examples-check` | Type-check five independent reference entry points. |

Five games can reveal a strange move. They cannot establish balance. For a useful comparison, keep a fixed opponent, alternate seats, count draws and record the number of games. To change the budgets, run `cmake -S . -B build -DFUZZ_RUNS=100000 -DTRAIN_STEPS=32768` and rerun the relevant targets.

## Where things live

- [Designer brief](rules/game.md) · [Decisions](docs/decisions.md) · [Implementation status](docs/implementation.md)
- [Rules](src/game.rl) · [Tests](tests/rules.rl) · [Fuzzer](tests/fuzz.rl) · [Interface](src/ui.rl) · [Training](src/training.rl)
- [Local examples including Skirmish](examples/README.md) · [Rulebook 0.5.0 source guide](docs/rulebook-reference.md)

Keep original art in `assets/`. The local environment, build products, crash inputs and checkpoints are ignored by Git. Copy valuable replays to `tests/` and describe what they demonstrate before cleaning a build.
