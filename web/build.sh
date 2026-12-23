#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
out=$1
stdlib=.venv/lib/rlc/stdlib
mkdir -p "$out"
.venv/bin/rlc src/ui.rl "$stdlib/ui/canvas_entry.rl" -i src --interpret=emit_ui -o "$out/panel.mjs"
.venv/bin/rlc src/ui.rl "$stdlib/learn.rl" -i src --javascript -o "$out/wrapper.mjs"
.venv/bin/rlc src/ui.rl "$stdlib/learn.rl" -i src --target=wasm32-unknown-emscripten --compile -O2 -o "$out/game.o"
emcc "$out/game.o" web/runtime/Runtime.c -Iweb/runtime --no-entry -o "$out/module.mjs" \
  -sMODULARIZE -sEXPORT_ES6 -sALLOW_MEMORY_GROWTH -sEXPORT_ALL -Wl,--export-all \
  -sEXPORTED_FUNCTIONS=_malloc,_free -sEXPORTED_RUNTIME_METHODS=HEAPU8
cp "$stdlib/ui/canvas/base.mjs" web/index.html "$out/"
if [ -d images ]; then cp -r images/. "$out/"; fi
