"""Puts the game on the Rulebook website, and gets it back. Needs only Python.

    python tools/site.py zip                      build/game.zip, to upload by hand
    python tools/site.py upload "Shorter games"   add a version, wait until it is built, and print the result
    python tools/site.py status                   the newest version, with the error if it failed
    python tools/site.py download                 build/latest.zip, the newest version on the website
    python tools/site.py set                      which version is live, and the settings of the game
    python tools/site.py set live=3 share_code=on  change them, if the designer allows agents to, and asks for it

All but zip need the key of the game, which its designer makes on the game's Settings:

    export RULEBOOK_KEY=rulebook_...
    export RULEBOOK_GAME=https://<website>/api/<you>/<game>
"""
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# What the website keeps. It ignores everything else, so the zip leaves it out.
WANTED = re.compile(r"(src|tests)/([\w-]+/)*[\w-]+\.rl|rules/([\w-]+/)*[\w-]+\.md|rules/([\w -]+/)*[\w -]+\.pdf"
                    r"|images/([\w-]+/)*[\w-]+\.(png|jpe?g|webp|ttf|otf|woff2?)", re.ASCII)
WAIT = 600


def make_zip():
    out = ROOT / "build" / "game.zip"
    out.parent.mkdir(exist_ok=True)
    paths = sorted(p.relative_to(ROOT).as_posix() for d in ("src", "tests", "rules", "images") for p in (ROOT / d).rglob("*") if p.is_file())
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in paths:
            if WANTED.fullmatch(path):
                archive.write(ROOT / path, path)
            elif not path.endswith((".py", ".DS_Store")):
                print("Left out:", path, file=sys.stderr)
    return out


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """The key must not follow a redirect to another address."""

    def redirect_request(self, *_):
        return None


def ask(path, data=None, kind="application/zip"):
    key, game = os.environ.get("RULEBOOK_KEY"), os.environ.get("RULEBOOK_GAME")
    if not key or not game:
        sys.exit("Set RULEBOOK_KEY and RULEBOOK_GAME first. The designer gets both in the game's Settings.")
    request = urllib.request.Request(game.rstrip("/") + path, data, {"Authorization": f"Bearer {key}", "Content-Type": kind})
    try:
        with urllib.request.build_opener(NoRedirect).open(request, timeout=60) as answer:
            return answer.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"The website answered {e.code}: {e.read().decode(errors='replace')[:6000].strip()}")
    except OSError as e:
        sys.exit(f"The website can't be reached: {e}")


def main(command="", *words):
    title = words[0] if words else ""
    if command == "zip":
        print(make_zip())
    elif command == "upload":
        answer = ask("/versions?" + urllib.parse.urlencode({"title": title}), make_zip().read_bytes()).decode()
        number = re.search(r"^version: (\d+)$", answer, re.M)[1]
        until = time.monotonic() + WAIT
        while re.match(r"state: (waiting|building)\n", answer) and time.monotonic() < until:
            time.sleep(3)
            answer = ask(f"/versions/{number}").decode()
        print(answer, end="")
        sys.exit(not answer.startswith("state: ready\n"))
    elif command == "status":
        print(ask("/versions/latest").decode(), end="")
    elif command == "download":
        out = ROOT / "build" / "latest.zip"
        data = ask("/versions/latest.zip")
        out.parent.mkdir(exist_ok=True)
        out.write_bytes(data)
        print(out)
    elif command == "set" and all("=" in word for word in words):
        data = urllib.parse.urlencode(dict(word.split("=", 1) for word in words)).encode()
        print(ask("/settings", data or None, "application/x-www-form-urlencoded").decode(), end="")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
