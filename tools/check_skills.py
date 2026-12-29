"""Checks the skills for coding agents in .agents/skills, and their copy in .claude/skills.

    python tools/check_skills.py          check them
    python tools/check_skills.py --copy   make the copy again first, after a change in .agents/skills

Every block of code marked `rl` has to be a whole program whose `main` returns 0. Mark anything else without a language.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import filecmp
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents/skills"
COPY = ROOT / ".claude/skills"
# A skill that is used stays in the context of the agent, so its main file has to be short.
LARGEST = 9000


def files(folder):
    return {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts}


def copy_problems():
    ours, theirs = files(SKILLS), files(COPY)
    different = {f for f in ours & theirs if not filecmp.cmp(SKILLS / f, COPY / f, shallow=False)}
    return [f".claude/skills/{f} isn't the same as in .agents/skills. Run this with --copy" for f in sorted((ours ^ theirs) | different)]


def head_problems(skill):
    text = (skill / "SKILL.md").read_text()
    head = re.match(r"---\nname: (.+)\ndescription: (.+)\n---\n", text)
    if not head:
        return [f"{skill.name}: SKILL.md has to start with only a name and a description, on one line each"]
    problems = []
    if head[1] != skill.name:
        problems.append(f"{skill.name}: the name in SKILL.md is {head[1]}")
    if len(head[2]) > 1024:
        problems.append(f"{skill.name}: the description has more than 1024 characters")
    # Other agents read it as YAML, where these need quotes.
    if ": " in head[2] or " #" in head[2]:
        problems.append(f"{skill.name}: the description can't have ': ' or ' #' in it")
    if len(text.encode()) > LARGEST:
        problems.append(f"{skill.name}: SKILL.md has {len(text.encode())} bytes, more than {LARGEST}")
    return problems


def anchors(page):
    text = re.sub(r"```.*?```", "", page.read_text(), flags=re.S)
    return {re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-") for title in re.findall(r"^#+ (.+)$", text, re.M)}


def link_problems(page):
    problems = []
    for link in re.findall(r"\]\(([^)]+)\)", page.read_text()):
        if link.startswith("http"):
            continue
        path, _, anchor = link.partition("#")
        target = page.parent / path if path else page
        if not target.exists() or anchor and anchor not in anchors(target):
            problems.append(f"{page.relative_to(ROOT)}: the link {link} goes nowhere")
    return problems


def programs(page):
    text = page.read_text()
    for block in re.finditer(r"^( *)```rl\n(.*?)^\1```$", text, re.M | re.S):
        yield page, text[:block.start()].count("\n") + 1, block[2]


def run(program):
    page, line, code = program
    name = f"{page.relative_to(ROOT)}:{line}"
    if "fun main() -> Int:" not in code:
        return f"{name}: this isn't a whole program. Leave out `rl` after ```"
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "example.rl"
        source.write_text(code)
        done = subprocess.run([RLC, source, "--interpret"], capture_output=True, text=True, timeout=60)
    if done.returncode:
        return f"{name}: ended with {done.returncode}\n{done.stdout}{done.stderr}"


if __name__ == "__main__":
    RLC = shutil.which("rlc", path=f"{ROOT / '.venv/bin'}{os.pathsep}{os.environ['PATH']}")
    if not RLC:
        sys.exit("rlc isn't installed. See the README.")
    if "--copy" in sys.argv:
        shutil.rmtree(COPY, ignore_errors=True)
        shutil.copytree(SKILLS, COPY, ignore=shutil.ignore_patterns("__pycache__"))
    skills = sorted(p.parent for p in SKILLS.glob("*/SKILL.md"))
    pages = sorted(SKILLS.rglob("*.md"))
    found = [program for page in pages for program in programs(page)]
    problems = copy_problems()
    for skill in skills:
        problems += head_problems(skill)
    for page in pages:
        problems += link_problems(page)
    with ThreadPoolExecutor(4) as pool:
        problems += filter(None, pool.map(run, found))
    if not skills or problems:
        sys.exit("\n".join(problems or ["There are no skills"]))
    print(f"{len(skills)} skills are fine, and {len(found)} programs in them ran.")
