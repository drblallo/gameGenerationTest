# The game in a browser

People play the game in a browser, here and on the website. After the [normal setup](../README.md#install-once), run

```bash
cmake --build build --target play
```

It builds the page, opens it, and serves it only to your own computer until you press Ctrl+C. Click **Take 2** and the lights
drop from seven to five. Reload to restart. `web` builds without opening, and `play-bot` gives a seat to a bot.

## How it is built

[build.sh](../web/build.sh) runs `rlc` three times: with `--interpret=canvas` for the JavaScript that draws `src/ui.rl`, with `--entry=learn` for the JavaScript that calls the
game, and for the game as a WebAssembly object. The linker from the `ziglang` package turns that object and Rulebook's small
runtime, both from pip, into `game.wasm`. [load.mjs](../web/load.mjs) starts it. The website works in the same way, and neither
needs Emscripten or Node.

Never edit the files in `build/web`. Change `src/` and build again. [index.html](../web/index.html) is only for you: the website
has its own page around the game, and doesn't take HTML, CSS or JavaScript from you.

The address takes options, such as `?bot=expert&seat=1`:

| Option | Effect |
| --- | --- |
| `bot=NAME`, `seat=N` | `bot_NAME` plays seat N, or 1 |
| `viewer=N` | Shows only what player N may see |
| `actions` | Lists the legal moves. The A key does too |
| `chance=mouse` | You choose what chance does |

## How to test it

[tests/clicks.py](../tests/clicks.py) opens the page in Chromium with Playwright. Python only steers the browser there. It draws
nothing. `click(page, 1)` clicks the second thing that can be clicked, in the order they are drawn, and `page.evaluate` reads the
game:

```python
with game_page("build/web") as page:
    click(page, 1)
    assert page.evaluate("table.state.game.lights.value") == 5
    page.screenshot(path="build/after.png")
```

`table.state.game` is the game, `table.state.is_done()` says whether it is over, and `table.rl` has its functions. An error in the
page fails the test. Look at the pictures yourself: clicks can pass on a screen where things overlap.

For a quick look without a browser, [print the screen as text](../README.md#look-at-the-interface-as-text).

## Other pages

Any interface can become a page, such as an example:

```bash
bash web/build.sh build/tic-tac-toe examples/tic_tac_toe/tic_tac_toe_ui.rl
```

```bash
python tools/browser.py open build/tic-tac-toe
```

## When something is missing

- **`No module named ziglang`:** run `python -m pip install -r requirements.txt` inside `.venv`.
- **`Executable doesn't exist`:** run `playwright install --with-deps chromium`, or set `BROWSER_PATH` to a Chromium that you have.
- **The page says that the game stopped:** the console of the browser has the file and line in `src/`.
- **Opening `index.html` as a file:** browsers refuse that. Use `tools/browser.py`.
