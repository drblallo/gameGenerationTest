"""Prints what the installed Rulebook library has, so that you never have to guess the name of a function.

    python scripts/stdlib.py                       every module, with what it is for
    python scripts/stdlib.py collections.vector    the functions of one module
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def find_rlc():
    for folder in (Path.cwd(), *Path(__file__).resolve().parents):
        if (folder / ".venv/bin/rlc").exists():
            return folder / ".venv/bin/rlc"
    found = shutil.which("rlc")
    return Path(found) if found else sys.exit("rlc isn't installed. Activate the environment that has it.")


def page(rlc, source):
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder) / "page.md"
        run = subprocess.run([rlc.with_name("rlc-doc"), source, "-o", out], capture_output=True, text=True)
        if run.returncode or not out.exists():
            sys.exit(run.stderr or f"rlc-doc can't read {source}")
        return out.read_text()


def summary(text):
    """The first sentence under the title."""
    for part in text.split("\n\n")[1:]:
        if not part.startswith(("#", "```", "**", "It also")):
            return " ".join(part.split()).split(". ")[0].rstrip(".")
    return ""


def main(module=""):
    rlc = find_rlc()
    library = rlc.parent.parent / "lib/rlc/stdlib"
    if module:
        source = library / (module.replace(".", "/") + ".rl")
        if not source.exists():
            sys.exit(f"There is no module {module}. Run this without a name to list them.")
        print(page(rlc, source))
        return
    lines = []
    for source in sorted(library.rglob("*.rl")):
        name = ".".join(source.relative_to(library).with_suffix("").parts)
        lines.append(f"{name:32}{summary(page(rlc, source))}".rstrip())
    print("\n".join(lines))


if __name__ == "__main__":
    main(*sys.argv[1:2])
