"""Shows how far the fuzzers get. Runs each mode with a corpus of its own, and plays the inputs that it kept again.

    python tools/fuzz_report.py build RUNS SEED MAX_LEN

CMake builds the programs in build/coverage first. They print the moves of an input, and Python replays those here.
"""
from collections import Counter
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from rlc import compile


def replay(program, trace, inputs):
    """The game after each input, and the phases and moves in it."""
    for start in range(0, len(inputs), 500):  # a command can't have any number of arguments
        # libFuzzer names each input before the moves. Without a buffer, its lines and those of the game stay in order.
        # Looking for leaks would play an input twice.
        log = subprocess.run(["stdbuf", "-o0", trace, "-detect_leaks=0", *inputs[start:start + 500]], check=True, text=True,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout
        # The first part is what libFuzzer says before it runs anything. It also tries the empty input there.
        for part in re.split(r"^Running: .*\n", log, flags=re.M)[1:]:
            state, phases, moves = program.start(), [], []
            for line in re.split(r"^Executed ", part, flags=re.M)[0].splitlines():
                phases.append(state.state.resume_index)
                move = program.parse_action(line)
                assert move is not None, f"Not a move: {line}"
                state.step(move)
                moves.append(line.split("{", 1)[0].strip())
            yield state, phases, moves


def measure(program, trace, corpus, mode):
    games = list(replay(program, trace, sorted(corpus.iterdir())))
    n = len(games)
    if not n:
        print(mode, "no retained inputs")
        return
    depths = [len(moves) for _, _, moves in games]
    phases = Counter(phase for _, seen, _ in games for phase in set(seen))
    print(f"{mode}: {n} retained inputs, mean {sum(depths)/n:.2f} moves, max {max(depths)}, "
          f"{sum(state.is_done() for state, _, _ in games)/n:.1%} completed")
    print("  actions", dict(Counter(move for _, _, moves in games for move in moves)))
    print("  inputs acting in each phase", {p: f"{v/n:.1%}" for p, v in phases.items()})


def source_coverage(log):
    files = {}
    for line in log.read_text(errors="replace").splitlines():
        match = re.search(r"_FUNC: .*edges: (\d+)/(\d+) .*?(src/.*\.rl):\d+$", line)
        if match:
            hits, total, file = match.groups()
            counts = files.setdefault(file, [0, 0])
            counts[0] += int(hits)
            counts[1] += int(total)
    for file, (hits, total) in files.items():
        print(f"  {file} {hits}/{total} instrumented edges")
    if not files:
        print("  Source coverage unavailable. Check llvm-symbolizer and", log)


def main():
    directory, runs, seed, length = sys.argv[1:]
    out = Path(directory)
    env = os.environ.copy()
    symbolizer = shutil.which("llvm-symbolizer")
    if symbolizer:
        env.setdefault("ASAN_SYMBOLIZER_PATH", symbolizer)
    with compile(["src/game.rl"], rlc_includes=["src"]) as program:
        for mode in ("legal", "bytes"):
            corpus = out / "corpus" / mode
            corpus.mkdir(parents=True, exist_ok=True)
            # what the game prints is left out, because these are the moves of all inputs
            log = out / f"coverage-{mode}.log"
            trace = out / "coverage" / mode
            with log.open("w") as stream:
                subprocess.run([trace, corpus, f"-runs={runs}", f"-seed={seed}", f"-max_len={length}",
                                "-len_control=0", "-print_coverage=1"],
                               env=env, cwd=out, check=True, stdout=subprocess.DEVNULL, stderr=stream)
            measure(program, trace, corpus, mode)
            source_coverage(log)


if __name__ == "__main__":
    main()
