#!/usr/bin/env python3
"""Check the image reference plates index.

Usage: python3 scripts/image_index_check.py [references/images]

Every plate link in README.md must resolve to a real file, carry
alt text, sit inside a sane size band, and plates 01-20 must be
contiguous with no unindexed plate files. Plain words, no
traceback. Standard library only.
"""
import re
import sys
from pathlib import Path

MIN_BYTES = 5_000
MAX_BYTES = 2_000_000
LINK_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)|\[([^\]]+)\]\(([^)]+\.png)\)")


def check(folder):
    failures = []
    folder = Path(folder)
    index = folder / "README.md"
    if not index.is_file():
        return ["STOP: %s has no README.md index; give the "
                "references/images folder." % folder]
    text = index.read_text(encoding="utf-8", errors="replace")
    linked = {}
    for match in LINK_RE.finditer(text):
        alt = match.group(1) if match.group(1) is not None \
            else match.group(3)
        target = match.group(2) or match.group(4)
        name = Path(target.split("#")[0]).name
        if not name.endswith(".png"):
            continue
        linked[name] = alt
        if not alt or len(alt.strip()) < 8:
            failures.append("%s link has no useful alt text; say "
                            "what the plate teaches" % name)
        plate = folder / name
        if not plate.is_file():
            failures.append("%s is linked in the index but the "
                            "file does not exist" % name)
        elif not MIN_BYTES <= plate.stat().st_size <= MAX_BYTES:
            failures.append("%s is %d bytes, outside the %d-%d "
                            "plate band; re-export it"
                            % (name, plate.stat().st_size,
                               MIN_BYTES, MAX_BYTES))
    # Licence/provenance: every plate section must state origin
    # with a provenance word; unprovenanced plates do not ship.
    prov = ("code-rendered", "owner's own", "own work", "licence",
            "license", "cc0", "ofl", "public domain")
    sections = re.split(r"^## ", text, flags=re.M)[1:]
    for name in linked:
        section = next((s for s in sections if name in s), "")
        origin = re.search(r"\*\*Origin:\*\*(.+)", section)
        if not origin or not any(p in origin.group(1).lower()
                                 for p in prov):
            failures.append("%s has no licence/provenance Origin "
                            "line; state code-rendered, owner's "
                            "own work, or the licence" % name)
    numbers = sorted(int(name[:2]) for name in linked
                     if name[:2].isdigit())
    if numbers != list(range(1, len(numbers) + 1)):
        failures.append("plate numbers %s are not contiguous "
                        "from 01" % numbers)
    for plate in sorted(folder.glob("*.png")):
        if plate.name not in linked:
            failures.append("%s exists but is not in the index; "
                            "index it or remove it" % plate.name)
    return failures


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    folder = argv[0] if argv else str(
        Path(__file__).resolve().parent.parent
        / "references" / "images")
    failures = check(folder)
    for failure in failures:
        print("FAIL: " + failure)
    if failures:
        print("RESULT: FAIL (%d failed)" % len(failures))
        return 1
    print("PASS: image plates index links, alt text, sizes, "
          "contiguous numbering")
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
