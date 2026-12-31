#!/usr/bin/env python3
"""One-command fresh-agent start: scaffold + validate + reader.

Usage: python3 scripts/quickstart.py <episode-folder> [--title "Title"]

Scaffolds the episode, runs the validator (a fresh scaffold is
expected to FAIL with the todo list of what to fill in), and
confirms the reader page exists. After segment images land in
webtoon/, rebuild the reader with scripts/reader_build.py.
Standard library only, no paid APIs.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(args):
    return subprocess.run([sys.executable] + args,
                          capture_output=True, text=True)


def main(argv):
    if len(argv) < 2 or argv[1].startswith("-"):
        print("STOP: give an episode folder, e.g. "
              "python3 scripts/quickstart.py my-episode --title \"My Title\"")
        return 2
    target = argv[1]
    extra = argv[2:]
    r = run([str(HERE / "scaffold_series.py"), target] + extra)
    print(r.stdout, end="")
    if r.returncode != 0:
        print(r.stderr, end="")
        return r.returncode
    v = run([str(HERE / "validate.py"), target])
    lines = [l for l in v.stdout.splitlines() if l.startswith("RESULT")]
    print("validate:", lines[-1] if lines else "no result line")
    print("(fresh scaffold FAIL is expected: the FAIL lines are "
          "your fill-in todo list, run validate.py for all of them)")
    reader = Path(target) / "reader" / "index.html"
    print("reader:", reader if reader.is_file() else "MISSING")
    print("next: fill intake.md + world/story-bible.md, lock story, "
          "sheets, places, plan; generate segments into webtoon/; "
          "then python3 scripts/reader_build.py " + target +
          " and python3 scripts/validate.py " + target)
    return 0 if reader.is_file() else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
