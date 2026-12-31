#!/usr/bin/env python3
"""Build a static vertical-scroll reader from an episode folder.

Usage: python3 scripts/reader_build.py episode-folder [--out FILE]

Reads metadata.json for the title when present, takes segment
images from webtoon/ (cover first, then reading order), and writes
reader/index.html: one column, max 800px, responsive, alt text on
every image, lazy loading after the first. Deterministic: the same
folder builds the same reader. Plain words, standard library.
"""
import html
import json
import sys
from pathlib import Path

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".svg", ".gif"}


def build(episode, out=None):
    episode = Path(episode)
    if not episode.is_dir():
        return None, ("STOP: %s is not a folder; give an episode "
                      "folder with webtoon/ segment images."
                      % episode)
    webtoon = episode / "webtoon"
    images = []
    if webtoon.is_dir():
        images = [p for p in sorted(webtoon.iterdir())
                  if p.suffix.lower() in IMAGE_SUFFIXES]
    if not images:
        return None, ("STOP: %s has no segment images in webtoon/; "
                      "generate or copy segments there first."
                      % episode)
    images.sort(key=lambda p: (0 if "cover" in p.stem.lower()
                               else 1, p.name))
    title = episode.name
    meta_path = episode / "metadata.json"
    if meta_path.is_file():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            if isinstance(meta, dict) and meta.get("title"):
                title = str(meta["title"])
        except (ValueError, UnicodeDecodeError):
            return None, ("STOP: %s is not readable JSON; fix "
                          "metadata.json and re-run." % meta_path)
    out = Path(out) if out else episode / "reader" / "index.html"
    figures = []
    for index, image in enumerate(images):
        rel = "../webtoon/" + image.name if out.parent.name == \
            "reader" else image.name
        alt = "%s segment %s" % (title, image.stem)
        loading = "" if index == 0 else ' loading="lazy"'
        figures.append(
            '<figure><img src="%s" alt="%s"%s></figure>'
            % (html.escape(rel, quote=True),
               html.escape(alt, quote=True), loading))
    page = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<style>
body{margin:0;background:#fff;color:#111;font-family:sans-serif}
main{max-width:800px;margin:0 auto}
figure{margin:0}
img{display:block;width:100%%;height:auto}
h1{font-size:1.25rem;padding:16px;margin:0}
</style>
</head>
<body>
<main>
<h1>%s</h1>
%s
</main>
</body>
</html>
""" % (html.escape(title), html.escape(title), "\n".join(figures))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    return out, None


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    out = None
    if "--out" in argv:
        index = argv.index("--out")
        if index + 1 >= len(argv):
            print("STOP: --out needs a file path.")
            return 2
        out = argv[index + 1]
        del argv[index:index + 2]
    if len(argv) != 1:
        print("usage: python3 scripts/reader_build.py "
              "episode-folder [--out FILE]")
        return 2
    built, error = build(argv[0], out)
    if error:
        print(error)
        return 1
    print("PASS: reader written to %s" % built)
    return 0


if __name__ == "__main__":
    sys.exit(main())
