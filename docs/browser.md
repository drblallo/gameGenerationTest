# Play in a browser

Complete the [normal setup](../README.md#install-once). Install
[Emscripten](https://emscripten.org/docs/getting_started/downloads.html)
and activate its environment in the shell that runs the build. Check
`emcc --version`. Then, from the project root, run

```bash
cmake --build build --target serve
```

Open [the local game](http://127.0.0.1:8000/). Click **Take 2** and
verify the light count drops from seven to five. Reload to restart.
Press Ctrl+C in the terminal to stop the server. It listens only on
your computer. Use `cmake --build build --target web` to rebuild without
starting a server. Load the output over HTTP so the browser can fetch
modules and WebAssembly. A static host must serve .wasm as
`application/wasm`.

[build.sh](../web/build.sh) generates the canvas panel from `src/ui.rl`
and `ui/canvas_entry.rl`. It compiles the same game with `learn.rl` to a
JavaScript wrapper and a WebAssembly object. Emscripten links that object
with [Rulebook's runtime](../web/runtime/Runtime.c) and supplies memory,
allocation, standard C functions and startup. The script also copies the
canvas library, and the pictures in `images/`. Keep these outputs together.

This is a page for yourself. The Rulebook website makes its own from the
same files, and doesn't need Emscripten. See
[Put it on the website](../README.md#put-it-on-the-website).

[index.html](../web/index.html) awaits `rl.load(factory)` before calling
`rl.play()`. The Emscripten factory runs the module constructors. Skipping
that step in a custom loader can leave constant tables zeroed. A bare
WebAssembly loader must provide all module imports and run
`__wasm_call_ctors` once before using the game. Do not call it again after
Emscripten startup.

The runtime C file and header are snapshots of
[Rulebook 0.5.1](https://github.com/drblallo/rlc/tree/53ce8b2b41798d4a3a50b01ba1cd65529154d4b8/lib/runtime)
under [Apache 2.0](../examples/LICENSE.TXT). Refresh both on upgrades.
