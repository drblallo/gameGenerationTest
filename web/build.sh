#!/usr/bin/env bash
# Builds a page that plays a game: web/build.sh OUT SOURCE [PAGE [PICTURES]], from the root of the repository.
set -eu
cd "$(dirname "$0")/.."
out=$1
source=$2
page=${3:-web/index.html}
pictures=${4:-}
bin=.venv/bin
stdlib=.venv/lib/rlc/stdlib
runtime=.venv/include
mkdir -p "$out"

# What the page draws, how JavaScript calls the game, and the game.
rlc() { "$bin/rlc" "$source" "$@" -i "$(dirname "$source")" -i src; }
rlc "$stdlib/ui/canvas_entry.rl" --interpret=emit_ui -o "$out/ui.mjs"
rlc "$stdlib/learn.rl" --javascript -o "$out/game.mjs"
rlc "$stdlib/learn.rl" --target=wasm32-unknown-emscripten --compile -O2 --emit-bound-checks -o "$out/game.o"
"$bin/python" -m ziglang cc -target wasm32-wasi -mexec-model=reactor -O2 -s \
  "$out/game.o" "$runtime/rlc/runtime/Runtime.c" -I "$runtime" -o "$out/game.wasm" \
  -Wl,-z,stack-size=8388608 -Wl,--export-dynamic -Wl,--export=malloc -Wl,--export=free
rm "$out/game.o"

cp "$stdlib/ui/canvas/base.mjs" web/load.mjs "$out/"
cp "$page" "$out/index.html"
if [ -n "$pictures" ] && [ -d "$pictures" ]; then cp -r "$pictures/." "$out/"; fi
