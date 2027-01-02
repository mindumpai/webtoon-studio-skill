#!/usr/bin/env python3
"""Real-webtoon reference finder: which published episodes to study, and how.

  python3 scripts/refs.py list
  python3 scripts/refs.py pick --genre horror [--n 3]
  python3 scripts/refs.py show sweet-home-ep01
  python3 scripts/refs.py check

The skill's real references are published WEBTOON Originals studied by
eye in a browser (references/real-webtoon-studies/). They are stored as
numbers and our own notes only, because the art, characters and words
belong to their creators. This script is the map an agent uses to find
them:

  pick   ranks the studies for a genre (controls.py genre names) and
         prints, for each: the link to read the real episode, what to
         watch for, the measured numbers and the rules to adapt.
  show   prints one study in full: adapt, do_not_copy, typography.
  check  fails if the index and the study folders disagree, a study
         fails re_extract.py check, a genre is unknown or a link is not
         an https webtoons.com viewer page.

To study an episode that is not in the list: open it in a browser and
read it (reading is allowed; automated downloading or scraping of
WEBTOON is not, per its Terms of Use 6(b)(iii)). If the owner has saved
pages where the site's terms allow, run
  python3 scripts/re_extract.py extract SAVED_FOLDER --rights study-only --out refs/NAME/
which measures panel bands, gaps and balloons (size, lines, glyph
height), then fill the manual fields by eye (references/reverse-engineering.md).
Standard library only.
"""
import json
import sys
sys.dont_write_bytecode = True
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
STUDIES = ROOT / "references" / "real-webtoon-studies"
INDEX = STUDIES / "index.json"
sys.path.insert(0, str(HERE))


def load_index():
    return json.loads(INDEX.read_text(encoding="utf-8"))["studies"]


def load_study(sid):
    return json.loads((STUDIES / sid / "extraction.json").read_text(
        encoding="utf-8"))


def genres_known():
    import controls
    return set(controls.PRESETS)


# nearest genres, used when too few studies carry the exact genre
RELATED = {"horror": ["thriller", "mystery", "drama"],
           "thriller": ["horror", "mystery", "action"],
           "mystery": ["thriller", "fantasy", "horror"],
           "romance": ["drama", "comedy", "slice"],
           "comedy": ["slice", "romance", "action"],
           "slice": ["comedy", "romance", "drama"],
           "drama": ["romance", "slice", "thriller"],
           "action": ["fantasy", "thriller", "comedy"],
           "fantasy": ["action", "mystery", "sci-fi"],
           "sci-fi": ["fantasy", "action", "thriller"],
           "anime": ["action", "fantasy", "romance"],
           "animation": ["comedy", "fantasy", "action"]}


def score(entry, genre):
    g = entry["genres"]
    if genre in g:
        return 100 - g.index(genre)     # exact genre, first-listed highest
    for rank, near in enumerate(RELATED.get(genre, [])):
        if near in g:
            return 50 - 10 * rank - g.index(near)
    return 0


def _numbers(doc):
    m = doc.get("manual") or {}
    tn = m.get("typography_numbers") or m.get("font_roles_sizes") or ""
    if isinstance(tn, list):
        tn = tn[:3]
    return tn


def brief(entry, doc, full=False):
    out = ["== %s (%s)" % (entry["title"], ", ".join(entry["genres"])),
           "   read it: %s" % entry["url"],
           "   watch for: %s" % entry["watch_for"]]
    if entry.get("content_note"):
        out.append("   content note: %s" % entry["content_note"])
    s = doc.get("summary") or {}
    if s:
        out.append("   measured: %s" % ", ".join(
            "%s %s" % (k, v) for k, v in s.items()
            if isinstance(v, (int, float, str)))[:300])
    adapt = doc.get("adapt") or []
    for a in (adapt if full else adapt[:4]):
        out.append("   adapt: %s" % a)
    if full:
        for d in doc.get("do_not_copy") or []:
            out.append("   do not copy: %s" % d)
        tn = _numbers(doc)
        if tn:
            out.append("   typography: %s" % json.dumps(tn, ensure_ascii=False)[:1200])
    out.append("   study file: references/real-webtoon-studies/%s/extraction.json"
               % entry["id"])
    return "\n".join(out)


def check():
    import re_extract
    f = []
    try:
        idx = load_index()
    except (OSError, ValueError, KeyError) as e:
        return ["INDEX-UNREADABLE: %s" % e]
    known = genres_known()
    ids = [e.get("id") for e in idx]
    folders = sorted(p.name for p in STUDIES.iterdir() if p.is_dir())
    for d in folders:
        if d not in ids:
            f.append("INDEX-MISSING: study folder %s is not in index.json" % d)
    for e in idx:
        sid = e.get("id", "?")
        if sid not in folders:
            f.append("INDEX-NO-FOLDER: %s has no study folder" % sid)
            continue
        for k in ("title", "genres", "url", "watch_for"):
            if not e.get(k):
                f.append("INDEX-FIELD: %s lacks %s" % (sid, k))
        for g in e.get("genres") or []:
            if g not in known:
                f.append("INDEX-GENRE: %s names unknown genre %r (use %s)"
                         % (sid, g, ", ".join(sorted(known))))
        url = str(e.get("url", ""))
        if not (url.startswith("https://www.webtoons.com/") and
                "/viewer?" in url):
            f.append("INDEX-URL: %s link is not a webtoons.com viewer page" % sid)
        for p in re_extract.check(STUDIES / sid / "extraction.json"):
            f.append("STUDY-FAILS: %s: %s" % (sid, p))
        doc = load_study(sid)
        if doc.get("rights_basis") != "study-only":
            f.append("STUDY-RIGHTS: %s is not study-only" % sid)
    covered = {g for e in idx for g in e.get("genres") or []}
    for g in sorted(known - covered - {"animation", "anime"}):
        f.append("GENRE-UNCOVERED: no real study for genre %s" % g)
    return f


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd = argv[0]
    idx = load_index()
    if cmd == "list":
        for e in idx:
            print("%-30s %-34s %s" % (e["id"], ", ".join(e["genres"]), e["url"]))
        return 0
    if cmd == "pick":
        genre, n = None, 3
        a = argv[1:]
        while a:
            k = a.pop(0)
            if k == "--genre" and a:
                genre = a.pop(0)
            elif k == "--n" and a:
                n = int(a.pop(0))
        known = genres_known()
        if genre not in known:
            print("STOP: --genre must be one of %s" % ", ".join(sorted(known)))
            return 2
        ranked = sorted((e for e in idx if score(e, genre)),
                        key=lambda e: -score(e, genre))[:n]
        if not ranked:
            print("No real study is near %s; pick by the story genre "
                  "(romance, action, ...) instead." % genre)
            return 1
        print("Read these real episodes for %s, in this order. Open each "
              "link and read the whole episode at phone width before you "
              "plan; then follow the adapt rules. No browser: run "
              "refs.py show <id> and work from the study, saying you did "
              "not see the pages. Never copy art, characters, words or "
              "exact layouts.\n" % genre)
        for e in ranked:
            if genre not in e["genres"]:
                print("(nearest genre: %s is not tagged %s)"
                      % (e["title"], genre))
            print(brief(e, load_study(e["id"])))
            print()
        return 0
    if cmd == "show" and len(argv) > 1:
        for e in idx:
            if e["id"] == argv[1]:
                print(brief(e, load_study(e["id"]), full=True))
                return 0
        print("STOP: no study %s (run: refs.py list)" % argv[1])
        return 2
    if cmd == "check":
        f = check()
        for x in f:
            print("FAIL " + x)
        print("PASS: %d real studies, index consistent" % len(idx)
              if not f else "FAIL: %d problem(s)" % len(f))
        return 1 if f else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
