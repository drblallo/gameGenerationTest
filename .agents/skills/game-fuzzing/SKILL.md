---
name: game-fuzzing
description: Find bugs in the rules of a Rulebook game with random games, or explain and fix a crash-* file. Use after the rules pass their tests, after every change to them, when writing check() in tests/invariants.rl, when a fuzzer stops or finds little, and when libclang_rt.fuzzer is missing. For fuzz-ui, which clicks on the screen, use game-interface.
---

# Fuzz the rules

A fuzzer plays thousands of random games and stops at the first that breaks. It finds what nobody thought of testing, so run it
before you draw anything. Rulebook brings the fuzzers and CMake builds them. Don't write your own.

## 1. Say what is always true

`check` in `tests/invariants.rl` runs at the start and after every move:

```rl
import action
import bounded_arg

@classes
act play() -> Game:
    frm deck = 5
    frm hands : Int[2]
    frm player : BInt<0, 2>
    while deck > 0:
        act draw_cards(BInt<1, 3> amount) { amount.value <= deck }
        deck = deck - amount.value
        hands[player.value] = hands[player.value] + amount.value
        player.value = 1 - player.value

fun check(Game g):
    assert(g.deck + g.hands[0] + g.hands[1] == 5, "a card is lost or doubled")
    assert(g.deck >= 0, "fewer cards than none")
    assert(g.is_done() == (g.deck == 0), "the end")

fun main() -> Int:
    let g = play()
    check(g)
    let two : BInt<1, 3>
    two.value = 2
    g.draw_cards(two)
    check(g)
    return 0
```

Good ones: cards and coins add up, each piece is in one place, numbers are inside of their limits, each index fits its list, and
the game is over exactly when the brief says so. Give each a message that you understand without the code.

It sees **one position at a time**. It can't notice that the turn went to the wrong player, because that position looks fine.
Test what a move changes in `tests/rules.rl`, with known moves.

## 2. Run

Look first if the library of the fuzzers is there. If this prints nothing, see [When it doesn't build](#when-it-doesnt-build):

```bash
ls "$(clang --print-runtime-dir)" | grep fuzzer
```

```bash
cmake --build build --target fuzz
```

| Target | What it does | What it finds |
| --- | --- | --- |
| `fuzz-legal` | Always plays a legal move | Games that get stuck, and mistakes deep in a game |
| `fuzz-bytes` | Tries any move, and skips those that aren't legal | Conditions that crash, such as one that reads outside of a list. The only one that works if a move has an `Int` |
| `fuzz` | Both | Run this normally |
| `fuzz-setup` | `fuzz-legal`, from the position of `after_setup()` in `tests/invariants.rl` | Mistakes after a long setup, such as dealing cards |

A pass ends with `Done 10000 runs` and exit code 0. For more, or for longer games:

```bash
cmake -S . -B build -DFUZZ_RUNS=100000 -DFUZZ_SEED=7 -DFUZZ_MAX_LEN=4096
```

The length is in bytes, and a move needs one or more. CMake remembers these numbers until you set them again.

`fuzz` runs one mode after the other, which takes minutes for a large game. While you work, build both and run them side by side with
few inputs:

```bash
cmake --build build --target build-fuzz-legal build-fuzz-bytes
```

```bash
(cd build
for mode in legal bytes; do
  stdbuf -o0 ./fuzz-$mode-fuzzer -runs=500 -seed=42 -max_len=1024 -len_control=0 > fuzz-$mode.log 2>&1 &
done
for job in $(jobs -p); do wait $job || echo "a fuzzer stopped"; done
tail -n 1 fuzz-legal.log fuzz-bytes.log)
```

At the end, run all 10,000 inputs of `fuzz`, or the same commands with `-runs=10000`. If a tool of yours stops commands after some
minutes, run them in the background.

## 3. When it stops

It prints an error with a file and a line, and saves the game as `build/crash-HASH`. **Don't touch the rules yet.**

1. Print the moves that led there. Use the program of the mode that failed: `legal`, `bytes` or `setup`.

   ```bash
   stdbuf -o0 build/trace/legal -detect_leaks=0 build/crash-HASH 2>&1 | sed '/ERROR: libFuzzer/,$d'
   ```

   Then come the moves, one in each line, and the error. The `sed` leaves out a long stack trace of libFuzzer that says nothing.
2. Play the moves by hand against the brief. Which is wrong: the rule, the check, or the brief? Ask the designer if the
   brief doesn't say.
3. Turn the moves into a test in `tests/rules.rl`, and see it fail.
4. Fix the cause. Don't remove or weaken a `check` to pass, unless the check itself was wrong. Then say so.
5. Run `check`, the saved file, and `fuzz` again.

A saved file is a list of choices by number, so it can mean another game after the rules change. That is why the test in step 3 has the
moves themselves.

| It says | Meaning |
| --- | --- |
| Your message, in `invariants.rl` | That is no longer true |
| `no action is legal, but the game is not over` | The game is stuck. A phase lacks a way on, or the end isn't noticed |
| `out of bound vector access`, or an error about an array | Often a condition that checks the index too late |
| `called without respecting precondition` | Your code makes a move or calls a function that isn't allowed there |
| `timeout` or `out-of-memory` | A loop without an end, or a list that only grows |

## 4. Did it get far enough?

Passing means little if all games were short:

```bash
cmake --build build --target fuzz-report
```

It says for each mode how many moves the kept games had, how many were finished, how often each move was made, and how
many acted in each phase. Look for a move with no entry, and a low number finished. For a quick count without the report, see
[Play whole games](../rulebook-language/references/patterns.md#play-whole-games-and-replay-them). Then allow longer inputs, or
start later with `after_setup()`. The numbers are about the games that the fuzzer kept, and not about all of them, so don't read
them as balance.

**Done when** `fuzz` passes, the report has every move and phase, and each crash became a test. Go on with `game-interface`.

## When it doesn't build

`could not find libclang_rt.fuzzer.a` means that a part of Clang is missing. Install the one of the version that the message names. On
Ubuntu 24.04:

```bash
sudo apt-get install -y clang-18 libclang-rt-18-dev llvm-18
```

To use another Clang, run `cmake -S . -B build -DRLC_CLANG=/path/to/clang`. The report shows files only if it finds
`llvm-symbolizer`: set `ASAN_SYMBOLIZER_PATH=/usr/bin/llvm-symbolizer-18` if it says that source coverage is unavailable.
