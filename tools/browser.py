"""Opens a page of build/ in a browser, for a person or for a test.

    python tools/browser.py open build/web "?bot=expert"         play it, until Ctrl+C
    python tools/browser.py picture build/web build/preview.png  the opening screen, without a display
"""
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
import sys
import threading
import webbrowser


class Files(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".mjs": "text/javascript", ".wasm": "application/wasm"}

    def end_headers(self):
        # otherwise a browser may show the build from before the last change
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, *_):
        pass


def server(folder, port=0):
    return ThreadingHTTPServer(("127.0.0.1", port), partial(Files, directory=str(folder)))


@contextmanager
def game_page(folder, query=""):
    """The page of a game in Chromium, once the game is loaded. Fails if anything in it throws an error."""
    from playwright.sync_api import sync_playwright

    files = server(folder)
    threading.Thread(target=files.serve_forever, daemon=True).start()
    with sync_playwright() as playwright:
        # BROWSER_PATH is for a Chromium or Chrome that you have already
        browser = playwright.chromium.launch(executable_path=os.environ.get("BROWSER_PATH"))
        try:
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(f"http://127.0.0.1:{files.server_port}/{query}")
            page.wait_for_function("window.table || document.querySelector('#status')?.textContent !== 'Loading game…'")
            # The pictures arrive after the game.
            page.wait_for_load_state("load")
            page.wait_for_timeout(300)
            assert page.evaluate("!!window.table"), page.inner_text("body")
            # A person scrolls to what doesn't fit. The mouse of a test can't reach it.
            page.set_viewport_size(page.evaluate("""() => ({
              width: Math.max(innerWidth, document.documentElement.scrollWidth),
              height: Math.max(innerHeight, document.documentElement.scrollHeight),
            })"""))
            yield page
            assert not errors, "\n".join(errors)
        finally:
            browser.close()
            files.shutdown()


# Where the things are on the page that can be clicked now or could be later, in the order they are drawn.
SPOTS = """() => {
  const {view} = table;
  const box = view.canvas.getBoundingClientRect();
  const scale = box.width / (view.canvas.width / (window.devicePixelRatio || 1));
  return view.targets.map(({rect}) => [box.left + (rect.x + rect.w / 2) * scale, box.top + (rect.y + rect.h / 2) * scale]);
}"""


def click(page, which, button="left"):
    """Clicks the middle of a spot with the mouse, as a person does."""
    page.mouse.click(*page.evaluate(SPOTS)[which], button=button)


if __name__ == "__main__":
    what, folder, *rest = sys.argv[1:]
    if what == "picture":
        with game_page(folder) as page:
            page.locator("canvas").screenshot(path=rest[0])
    else:
        try:
            files = server(folder, 8000)
        except OSError:
            files = server(folder)
        address = f"http://127.0.0.1:{files.server_port}/{''.join(rest)}"
        print(f"The game is on {address} until you press Ctrl+C.", flush=True)
        webbrowser.open(address)
        try:
            files.serve_forever()
        except KeyboardInterrupt:
            pass
