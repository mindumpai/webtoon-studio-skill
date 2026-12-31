#!/usr/bin/env python3
"""Check every instruction markdown has a practical bundle:
script/tool, reference image(s), template, example, test.
Reads references/bundle-index.json; FAILS by name on missing files
or unmapped markdown. Usage: python3 scripts/bundle_check.py"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
def main():
    index = json.loads((ROOT/"references"/"bundle-index.json").read_text())
    fails = []
    mds = sorted(str(p.relative_to(ROOT)) for p in
                 list((ROOT/"references").glob("*.md")) + [ROOT/"SKILL.md"]
                 if p.name != "bundle-index.md")
    for md in mds:
        entry = index.get(md)
        if not entry:
            fails.append("%s: no bundle entry" % md); continue
        for kind in ("tools", "images", "templates", "examples", "tests"):
            if not entry.get(kind):
                fails.append("%s: bundle missing %s" % (md, kind))
            for rel in entry.get(kind, []):
                if not (ROOT/rel).exists():
                    fails.append("%s: %s file missing: %s" % (md, kind, rel))
    if fails:
        print("FAIL bundle check:\n" + "\n".join(fails)); return 1
    print("PASS bundle check: %d instruction files, every one mapped "
          "to tool + image + template + example + test" % len(mds))
    return 0
if __name__ == "__main__":
    sys.exit(main())
