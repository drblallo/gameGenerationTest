"""Measure retained examples separately from libFuzzer's whole-binary feedback."""
from collections import Counter
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from rlc import compile
from rlc.pygame_ui import as_text


def measure(program, corpus, mode):
    module = program.module
    phases, actions = Counter(), Counter()
    depths = []
    finished = 0
    for path in corpus.iterdir():
        data = module.VectorTint8_tT()
        for byte in path.read_bytes():
            data.append(byte if byte < 128 else byte - 256)
        trace = module.replay(data, mode == "raw", mode == "audit")
        finished += trace.finished
        depths.append(trace.moves._size)
        phases.update({trace.phases._data[i] for i in range(trace.moves._size)})
        for i in range(trace.moves._size):
            move = as_text(module.to_string(trace.moves._data[i]))
            actions[move.split("{", 1)[0].strip()] += 1
    n = len(depths)
    if not n:
        print(mode, "no retained inputs")
        return
    print(f"{mode}: {n} retained inputs, mean {sum(depths)/n:.2f} moves, "
          f"max {max(depths)}, {finished/n:.1%} completed")
    print("  actions", dict(actions))
    print("  inputs acting in each phase", {p: f"{v/n:.1%}" for p, v in phases.items()})


def main():
    directory, runs, seed, length, clang = sys.argv[1:]
    out = Path(directory)
    env = os.environ.copy()
    symbolizer = shutil.which("llvm-symbolizer")
    if symbolizer:
        env.setdefault("ASAN_SYMBOLIZER_PATH", symbolizer)
    with compile(["tests/report.rl"], rlc_includes=["src", "tests"]) as program:
        for mode, name in [("raw", "fuzz"), ("legal", "fuzz_legal"), ("audit", "fuzz_audit")]:
            binary = out / f"report-{mode}"
            corpus = out / "corpus" / mode
            corpus.mkdir(parents=True, exist_ok=True)
            subprocess.run(["rlc", f"tests/{name}.rl", "-i", "src", "-i", "tests",
                            "-g", "--fuzzer", "-o", binary,
                            *(["--clang", clang] if clang else [])], check=True)
            log = out / f"coverage-{mode}.log"
            with log.open("w") as stream:
                subprocess.run([binary, corpus, f"-runs={runs}", f"-seed={seed}",
                                f"-max_len={length}", "-len_control=0", "-print_coverage=1"],
                               env=env, cwd=out, check=True, stdout=stream, stderr=subprocess.STDOUT)
            measure(program, corpus, mode)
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


if __name__ == "__main__":
    main()
