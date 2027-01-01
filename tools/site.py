"""Puts the game on the Rulebook website, and gets it back. Needs only Python.

    python tools/site.py zip                      build/game.zip, to upload by hand
    python tools/site.py compare                  which files are different on the website. Its files go to build/website
    python tools/site.py send src/ui.rl           put only these files in the draft, wait until it is built, and print the result
    python tools/site.py upload "Shorter games"   put all files in the draft, wait, and print the result
    python tools/site.py status                   the draft, or the newest version, with the error if it failed
    python tools/site.py download                 build/latest.zip, the files of the same
    python tools/site.py set                      which version is live, and the settings of the game
    python tools/site.py set live=draft           release the draft, if the designer allows agents to, and asks for it

With --rebuild, send and upload tell a match that the designer has open to wait for the whole game, and not only to draw it again.

All but zip need the key of the game, which its designer makes on the game's Settings:

    export RULEBOOK_KEY=rulebook_...
    export RULEBOOK_GAME=https://<website>/api/<you>/<game>
"""
import io
import os
import re
import shutil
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


def our_files():
    return sorted(p.relative_to(ROOT).as_posix() for d in ("src", "tests", "rules", "images") for p in (ROOT / d).rglob("*") if p.is_file())


def make_zip():
    out = ROOT / "build" / "game.zip"
    out.parent.mkdir(exist_ok=True)
    paths = our_files()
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


def wait(answer):
    """Prints how the build that an answer is about ended."""
    # "draft", or a number if only the experiments of a released version changed
    version = re.search(r"^version: (\w+)$", answer, re.M)[1]
    until = time.monotonic() + WAIT
    while re.match(r"state: (waiting|building)\n", answer) and time.monotonic() < until:
        time.sleep(3)
        answer = ask(f"/versions/{version}").decode()
    print(answer, end="")
    sys.exit(not answer.startswith("state: ready\n"))


def same(one, other):
    """Whether two files have the same content, whatever ends their lines."""
    return other.is_file() and one.read_bytes().replace(b"\r\n", b"\n") == other.read_bytes().replace(b"\r\n", b"\n")


def fetch():
    """The files of the website, in build/website"""
    theirs = ROOT / "build" / "website"
    shutil.rmtree(theirs, ignore_errors=True)
    with zipfile.ZipFile(io.BytesIO(ask("/versions/latest.zip"))) as archive:
        for entry in archive.infolist():
            # They are in a folder with the name of the game.
            entry.filename = entry.filename.partition("/")[2]
            if WANTED.fullmatch(entry.filename):
                archive.extract(entry, theirs)
    return theirs


def send(paths, query):
    """One file after the other. Each one starts with what the last one left, so this doesn't wait between them."""
    found = []
    for path in paths:
        file = Path(path).resolve()
        name = file.relative_to(ROOT).as_posix() if file.is_relative_to(ROOT) else path
        if not WANTED.fullmatch(name) or not file.is_file():
            sys.exit(f"{path} isn't a file that the website takes. To delete one there, use upload.")
        found.append((name, file))
    theirs = fetch()
    found = [(name, file) for name, file in found if not same(file, theirs / name)]
    if not found:
        sys.exit("The website has exactly these files already.")
    for name, file in found:
        answer = ask(f"/versions/latest/files/{urllib.parse.quote(name)}{query}", file.read_bytes(), "application/octet-stream").decode()
        print("Sent", name, flush=True)
    wait(answer)


def compare():
    theirs = fetch()
    there = {p.relative_to(theirs).as_posix() for p in theirs.rglob("*") if p.is_file()}
    here = {path for path in our_files() if WANTED.fullmatch(path)}
    found = False
    for path in sorted(here | there):
        if path not in there:
            print("only here:", path)
        elif path not in here:
            print("only on the website:", path)
        elif not same(ROOT / path, theirs / path):
            print("different:", path)
        else:
            continue
        found = True
    if not found:
        print("The website has the same files.")


def main(command="", *words):
    query = "?rebuild=1" if "--rebuild" in words else ""
    words = [word for word in words if word != "--rebuild"]
    title = words[0] if words else ""
    if command == "zip":
        print(make_zip())
    elif command == "upload":
        query = f"{query or '?'}{'&' if query else ''}{urllib.parse.urlencode({'title': title})}"
        wait(ask(f"/versions{query}", make_zip().read_bytes()).decode())
    elif command == "send" and words:
        send(words, query)
    elif command == "compare":
        compare()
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
