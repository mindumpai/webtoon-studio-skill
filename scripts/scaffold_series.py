#!/usr/bin/env python3
"""Create webtoon episode folders and libraries from this repo's templates.

Usage:
    # one standalone episode folder
    python3 scripts/scaffold_series.py path/to/episode-01 --title "My Series"

    # a library: one page listing webtoons and their episodes
    python3 scripts/scaffold_series.py path/to/my-library --library \
        --title "My Library"

    # add an episode to a library (creates the webtoon entry if new,
    # updates library.json and the library page links, in order)
    python3 scripts/scaffold_series.py path/to/my-library --add-episode 2 \
        --webtoon "My Series" --episode-title "The Long Night"

A library looks like this; validate.py checks the whole tree:

    my-library/
      library.json                 webtoons -> episodes, in order
      index.html                   library page: webtoon -> episodes -> reader
      my-series/episode-01/        episode folder (reader/index.html inside)
      my-series/episode-02/

Character sheets + main-character reference packs (front/side/back/
three-quarter, close face, full body, expressions, poses/actions,
scale vs others, outfit variants, signature details, do/don't drift)
and place reference sheets (places/registry.json + places/sheets/)
are created in the shared workspace: in a library, one characters/
and one places/ per webtoon, reused and pinned by every episode,
never copied per episode. Every panel/image/video shot names
place_id, a registered situation, visible background elements tracing
to the place registry with relevance, place_state, angle/camera, and a
minimal sufficient reference_selection: only in-frame characters at
the needed angle/expression/outfit, the one place view shown, and
relevant props, each with a specific why. Never dump-all.

Nothing is overwritten. Creation is atomic: files are built in a
temporary folder beside the target and moved into place only when
complete, so a failure (disk full, permission) leaves no half-made
folder behind. Adding an episode rolls back the new folder and the
library files if anything fails midway. Fill the templates in, then
run validate.py; it fails on purpose until TODOs are replaced, the
continuity checklist is honestly ticked, and real segment files are
linked in the reader.
"""
import argparse
import html
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TEMPLATES = REPO / "templates"

# template file -> where it lands in an episode folder
LAYOUT = {
    "intake.md": "intake.md",
    "story-bible.md": "world/story-bible.md",
    "series-lock.md": "world/series-lock.md",
    "character-sheet.md": "characters/sheets/EXAMPLE-character.md",
    "character-registry.json": "characters/registry.json",
    "background-plate.md": "backgrounds/EXAMPLE-plate.md",
    "episode-plan.json": "episode-plan.json",
    "segment-plan.json": "segment-plan.json",
    "source-ledger.md": "script/source-ledger.md",
    "world-rules.md": "world/world-rules.md",
    "resource-ledger.md": "world/resource-ledger.md",
    "director-breakdown.md": "script/director-breakdown.md",
    "dialogue-script.md": "script/dialogue-script.md",
    "task-packet.md": "script/task-packet.md",
    "continuity-ledger.md": "script/continuity-ledger.md",
    "reader-criteria.md": "script/reader-criteria.md",
    "blind-audit.md": "webtoon/blind-audit.md",
    "metadata.json": "metadata.json",
    "asset-manifest.json": "asset-manifest.json",
    "video-clip-plan.md": "video/clip-plan.md",
    "beat-sheet.md": "world/beat-sheet.md",
    "thread-ledger.md": "world/thread-ledger.md",
    "retell-audit.md": "world/retell-audit.md",
    "production-state.json": "production-state.json",
}

READER_HTML = """<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>body{{margin:0;background:#fff}}img{{display:block;width:100%;
max-width:800px;margin:0 auto}}</style></head>
<body>
<!-- Link the cover first, then every segment in reading order.
     Example: <img src="../webtoon/cover.svg" alt="Cover"> -->
</body>
</html>
"""


# Place reference sheets + main-character reference pack, created in
# the shared workspace beside characters/ (see validate.py gates).
PLACE_REGISTRY = {
    "registry_version": 1,
    "library_complete": False,
    "planned_places": ["TODO-place"],
    "places": [{
        "place_id": "TODO-place",
        "name": "TODO place name",
        "sheet": "places/sheets/EXAMPLE-place.md",
        "status": "proposed",
        "version": 1,
        "fixed_elements": ["TODO fixed background element"],
        "detail_elements": ["TODO registered detail element"],
        "situations": ["TODO registered situation in this place"],
        "planned_variants": ["TODO day or night variant the story uses"],
        "state": {"time": "TODO", "weather": "TODO", "damage": "TODO",
                  "props": ["TODO"], "crowd": "TODO",
                  "layout": "TODO"},
        "library": {
            "top_view_map": "places/library/EXAMPLE-place-library.md#top-view-map",
            "close_ups": ["places/library/EXAMPLE-place-library.md#close-ups"],
            "angle_views": [
                "places/library/EXAMPLE-place-library.md#angle-views",
                "places/library/EXAMPLE-place-library.md#angle-views-reverse"],
            "interior": "places/library/EXAMPLE-place-library.md#interior",
            "exterior": "places/library/EXAMPLE-place-library.md#exterior",
            "day_variant": "places/library/EXAMPLE-place-library.md#day-variant",
            "night_variant": "places/library/EXAMPLE-place-library.md#night-variant",
        },
    }],
    "note": "PLACE LIBRARY FIRST: every background/room for the "
            "entire story in planned_places, with top-view map, "
            "close-ups, angle views, interior/exterior and day/night "
            "variants in shared places/, library_complete true before "
            "episode production. Reuse across episodes, pin versions. "
            "Every panel/image/video shot names place_id, a "
            "registered situation, visible background elements "
            "tracing to fixed_elements/detail_elements with relevance "
            "(nothing irrelevant), place_state, angle/camera, and a "
            "minimal sufficient reference_selection (only in-frame "
            "characters at the needed angle/expression/outfit, the "
            "one place view shown, relevant props, specific why "
            "each; never dump-all or off-frame refs); movement "
            "follows map routes/landmarks, never teleport. Shared "
            "registries win: plans must not embed registry copies "
            "that shadow places/ or characters/.",
}

PLACE_SHEET = """# Place reference sheet: TODO-place

Status: proposed. Version: 1. Place_id: TODO-place.

## Map and layout
TODO map position, neighbours, fixed layout, entrances and exits
(which side, who uses them), screen-direction locks.

## Light, palette, scale
TODO light direction per time of day, palette with exact values,
scale anchors vs characters, fixed props and where they sit.

## Fixed background elements
TODO the elements that define this place. Panels list only visible
elements with a relevance reason; nothing irrelevant or random is
added in generation.

## State
TODO default time, weather, damage, props, crowd, layout. A panel
changes state only with a story_beat/change_reason.

## Do / don't drift
TODO what must never move, appear, or disappear without a beat.

## Version history
- v1: TODO lock before any panel. Panels select only the minimal
  place view they show from this sheet/library. Change = new version
  + registry bump.
"""

PLACE_LIBRARY_MD = """# Place library: TODO-place

Status: proposed. Version: 1. Complete for the entire story before
episode production; reference images live in shared places/.

- Top-view map: TODO rooms, routes, landmarks, entrances/exits.
- Close-ups: TODO fixed props and details panels will show.
- Angle views: TODO each camera angle the story uses, plus reverse.
- Interior: TODO interior view, or not-applicable with reason.
- Exterior: TODO exterior view, or not-applicable with reason.
- Day variant: TODO day light/palette reference.
- Night variant: TODO night light/palette reference.
"""

CHARACTER_PACK_MD = """# Character reference pack: EXAMPLE Name

Status: proposed. Version: 1. Shared workspace pack for the main
character; the character registry tracks which references exist.
Select from this pack only the minimal sufficient reference per
panel/shot: the angle/expression/outfit actually shown (a second
ref only for focal face/signature/scale, with why). Never select
the whole pack.

- Front angle: TODO
- Side angle: TODO
- Back angle: TODO
- Three-quarter angle: TODO
- Close face: TODO
- Full body: TODO
- Expressions (at least 6 for a main character): TODO neutral, joy, anger, grief, shock, fear
- Poses/actions (at least 3): TODO idle, signature action, weakened
- Scale vs others: TODO height/mass vs the rest of the cast lineup
- Outfit variants: TODO locked outfit and each variant
- Signature details: TODO details that must never drift
- Do drift rules: TODO allowed variation
- Don't drift rules: TODO forbidden drift
"""

_PACK_BASE = "characters/references/EXAMPLE-character/reference-pack.md"
CHARACTER_REFERENCE_PACK = {
    "front": _PACK_BASE + "#front",
    "side": _PACK_BASE + "#side",
    "back": _PACK_BASE + "#back",
    "three_quarter": _PACK_BASE + "#three-quarter",
    "close_face": _PACK_BASE + "#close-face",
    "full_body": _PACK_BASE + "#full-body",
    "expressions": ["TODO neutral", "TODO joy", "TODO anger",
                    "TODO grief", "TODO shock", "TODO fear"],
    "poses_actions": ["TODO idle", "TODO signature action",
                      "TODO weakened"],
    "scale_vs_others": "TODO scale vs the rest of the cast",
    "outfit_variants": ["TODO locked outfit"],
    "signature_details": ["TODO signature detail"],
    "do_drift": ["TODO allowed variation"],
    "dont_drift": ["TODO forbidden drift"],
}

def slugify(title):
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return slug or "untitled"


def _build_episode(target, title, episode_number=1):
    """Build an episode folder at target (must not exist). Returns paths."""
    created = []
    for template_name, rel in LAYOUT.items():
        dest = target / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(TEMPLATES / template_name, dest)
        created.append(str(dest))
    for folder in ("characters/sheets", "characters/references",
                   "places/sheets", "backgrounds", "webtoon",
                   "reader", "video"):
        (target / folder).mkdir(parents=True, exist_ok=True)
    # Shared-workspace reference structure: place registry + sheet,
    # main-character reference pack, tracked in the registries.
    place_registry = target / "places" / "registry.json"
    place_registry.write_text(
        json.dumps(PLACE_REGISTRY, indent=2) + "\n", encoding="utf-8")
    place_sheet = target / "places" / "sheets" / "EXAMPLE-place.md"
    place_sheet.write_text(PLACE_SHEET, encoding="utf-8")
    (target / "places" / "library").mkdir(parents=True, exist_ok=True)
    place_library = (target / "places" / "library"
                     / "EXAMPLE-place-library.md")
    place_library.write_text(PLACE_LIBRARY_MD, encoding="utf-8")
    pack_dir = target / "characters" / "references" / "EXAMPLE-character"
    pack_dir.mkdir(parents=True, exist_ok=True)
    pack_md = pack_dir / "reference-pack.md"
    pack_md.write_text(CHARACTER_PACK_MD, encoding="utf-8")
    created += [str(place_registry), str(place_sheet),
                str(place_library), str(pack_md)]
    char_registry = target / "characters" / "registry.json"
    registry = json.loads(char_registry.read_text(encoding="utf-8"))
    for entry in registry.get("characters") or []:
        if isinstance(entry, dict):
            entry["main"] = True
            entry["reference_pack"] = CHARACTER_REFERENCE_PACK
    char_registry.write_text(json.dumps(registry, indent=2) + "\n",
                             encoding="utf-8")
    # Shared registries win inside an episode folder: the segment
    # plan must not carry embedded registry copies that shadow them.
    seg_path = target / "segment-plan.json"
    seg_plan = json.loads(seg_path.read_text(encoding="utf-8"))
    seg_plan.pop("places", None)
    seg_plan.pop("characters", None)
    seg_path.write_text(json.dumps(seg_plan, indent=1) + "\n",
                        encoding="utf-8")
    reader = target / "reader" / "index.html"
    reader.write_text(READER_HTML.format(title=html.escape(title)),
                      encoding="utf-8")
    created.append(str(reader))
    meta_path = target / "metadata.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    meta["title"] = title
    meta["episode_number"] = episode_number
    meta["place_registry"] = "places/registry.json"
    meta["place_registry_version"] = 1
    meta["place_versions"] = {"TODO-place": 1}
    meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return created


def _atomic_create(target, build):
    """Run build(tmp_dir), then move tmp_dir to target in one rename.

    On any failure the temporary folder is removed and target is left
    exactly as it was (absent, or the empty folder it already was).
    """
    target = Path(target)
    if target.exists() and any(target.iterdir()):
        raise FileExistsError(
            "%s already has files; refusing to overwrite" % target)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=".scaffold-", dir=str(target.parent)))
    try:
        created = build(tmp)
        if target.exists():
            target.rmdir()
        os.rename(tmp, target)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    return [str(target / Path(p).relative_to(tmp)) for p in created]


def scaffold(target, title="Untitled Series", episode_number=1):
    """Create one standalone episode folder, atomically."""
    return _atomic_create(
        target, lambda tmp: _build_episode(tmp, title, episode_number))


def render_library_page(library):
    """Library page HTML from library.json data (templates/library.html)."""
    template = (TEMPLATES / "library.html").read_text(encoding="utf-8")
    sections = []
    for webtoon in library.get("webtoons") or []:
        items = []
        for episode in webtoon.get("episodes") or []:
            path = episode["path"]
            cover = episode.get("cover") or "webtoon/cover.webp"
            label = "Episode %s" % episode["episode_number"]
            if episode.get("title"):
                label += ": " + episode["title"]
            items.append(
                '    <li><a href="%s/reader/index.html">'
                '<img src="%s/%s" alt="">%s</a></li>'
                % (html.escape(path, quote=True),
                   html.escape(path, quote=True),
                   html.escape(cover, quote=True),
                   html.escape(label)))
        sections.append("  <section>\n    <h2>%s</h2>\n    <ol>\n%s\n"
                        "    </ol>\n  </section>"
                        % (html.escape(webtoon.get("title", "")),
                           "\n".join(items)))
    return template.replace("__TITLE__",
                            html.escape(library.get("title", ""))) \
                   .replace("__ENTRIES__", "\n".join(sections))


def scaffold_library(target, title="Untitled Library"):
    """Create an empty library folder (library.json + index.html)."""
    def build(tmp):
        data = json.loads((TEMPLATES / "library.json")
                          .read_text(encoding="utf-8"))
        data["title"] = title
        data["slug"] = slugify(title)
        data["webtoons"] = []
        (tmp / "library.json").write_text(
            json.dumps(data, indent=2) + "\n", encoding="utf-8")
        (tmp / "index.html").write_text(render_library_page(data),
                                        encoding="utf-8")
        return [str(tmp / "library.json"), str(tmp / "index.html")]
    return _atomic_create(target, build)


def _write_atomic(path, text):
    fd, tmp_name = tempfile.mkstemp(prefix=".scaffold-",
                                    dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
        os.replace(tmp_name, path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def add_episode(library_dir, webtoon_title, episode_number,
                episode_title=None):
    """Add an episode folder to a library and relink the library page.

    Creates the webtoon entry if the library does not have it yet.
    Episodes stay in ascending episode_number order in library.json
    and on the page. Rolls everything back on failure.
    """
    library_dir = Path(library_dir)
    library_path = library_dir / "library.json"
    if not library_path.is_file():
        raise FileNotFoundError(
            "%s is not a library (no library.json); create one with "
            "--library first" % library_dir)
    if not isinstance(episode_number, int) or episode_number < 1:
        raise ValueError("episode number must be a whole number of 1 or more")
    library = json.loads(library_path.read_text(encoding="utf-8"))
    slug = slugify(webtoon_title)
    webtoon = next((w for w in library.get("webtoons") or []
                    if w.get("slug") == slug), None)
    if webtoon is None:
        webtoon = {"title": webtoon_title, "slug": slug, "episodes": []}
        library.setdefault("webtoons", []).append(webtoon)
    if any(e.get("episode_number") == episode_number
           for e in webtoon["episodes"]):
        raise FileExistsError(
            "%s already has episode %d in this library; refusing to "
            "overwrite" % (webtoon_title, episode_number))
    rel_path = "%s/episode-%02d" % (slug, episode_number)
    target = library_dir / rel_path
    if target.exists() and any(target.iterdir()):
        raise FileExistsError(
            "%s already has files; refusing to overwrite" % target)
    title = episode_title or webtoon_title
    entry = {"episode_number": episode_number, "title": title,
             "path": rel_path, "cover": "webtoon/cover.webp"}
    webtoon["episodes"].append(entry)
    webtoon["episodes"].sort(key=lambda e: e["episode_number"])

    old_library = library_path.read_text(encoding="utf-8")
    page_path = library_dir / "index.html"
    old_page = page_path.read_text(encoding="utf-8") \
        if page_path.is_file() else None
    created = scaffold(target, title=title, episode_number=episode_number)
    # Character + place sheets first, shared workspace: one
    # characters/ (sheets + reference packs) and one places/
    # (registry + place sheets) per webtoon, reused by every episode
    # (never copied per episode).
    shared_created = []
    try:
        for name in ("characters", "places"):
            shared = library_dir / slug / name
            if not shared.exists():
                shutil.move(str(target / name), str(shared))
                shared_created.append(shared)
            else:
                shutil.rmtree(target / name)
        meta_path = target / "metadata.json"
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        meta["character_registry"] = "../characters/registry.json"
        meta["place_registry"] = "../places/registry.json"
        meta_path.write_text(json.dumps(meta, indent=2) + "\n",
                             encoding="utf-8")
        created = [c for c in created
                   if "/characters/" not in c and "/places/" not in c]
        for shared in shared_created:
            if shared.name == "characters":
                created += [str(shared / "registry.json"),
                            str(shared / "sheets"
                                / "EXAMPLE-character.md"),
                            str(shared / "references"
                                / "EXAMPLE-character"
                                / "reference-pack.md")]
            else:
                created += [str(shared / "registry.json"),
                            str(shared / "sheets" / "EXAMPLE-place.md"),
                            str(shared / "library"
                                / "EXAMPLE-place-library.md")]
    except BaseException:
        shutil.rmtree(target, ignore_errors=True)
        for shared in shared_created:
            shutil.rmtree(shared, ignore_errors=True)
        raise
    try:
        _write_atomic(library_path,
                      json.dumps(library, indent=2) + "\n")
        _write_atomic(page_path, render_library_page(library))
    except BaseException:
        shutil.rmtree(target, ignore_errors=True)
        for shared in shared_created:
            shutil.rmtree(shared, ignore_errors=True)
        _write_atomic(library_path, old_library)
        if old_page is None:
            page_path.unlink(missing_ok=True)
        else:
            _write_atomic(page_path, old_page)
        raise
    return created + [str(library_path), str(page_path)]


def refresh_library(library_dir):
    """Regenerate library.json covers + index.html from episode metadata.

    Run after an episode's cover path or title changes, so the library
    page links stay real and in order.
    """
    library_dir = Path(library_dir)
    library_path = library_dir / "library.json"
    if not library_path.is_file():
        raise FileNotFoundError(
            "%s is not a library (no library.json)" % library_dir)
    library = json.loads(library_path.read_text(encoding="utf-8"))
    for webtoon in library.get("webtoons") or []:
        for episode in webtoon.get("episodes") or []:
            meta_path = library_dir / episode.get("path", "") \
                / "metadata.json"
            if meta_path.is_file():
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
                if isinstance(meta.get("cover"), str) and meta["cover"]:
                    episode["cover"] = meta["cover"]
        webtoon["episodes"].sort(key=lambda e: e["episode_number"])
    old_library = library_path.read_text(encoding="utf-8")
    page_path = library_dir / "index.html"
    old_page = page_path.read_text(encoding="utf-8") \
        if page_path.is_file() else None
    try:
        _write_atomic(library_path,
                      json.dumps(library, indent=2) + "\n")
        _write_atomic(page_path, render_library_page(library))
    except BaseException:
        _write_atomic(library_path, old_library)
        if old_page is None:
            page_path.unlink(missing_ok=True)
        else:
            _write_atomic(page_path, old_page)
        raise
    return [str(library_path), str(page_path)]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("target", help="episode or library folder")
    parser.add_argument("--title", default="Untitled Series",
                        help="episode title, or library title with --library")
    parser.add_argument("--library", action="store_true",
                        help="create a library folder instead of an episode")
    parser.add_argument("--add-episode", type=int, metavar="N",
                        help="add episode N to the library at target")
    parser.add_argument("--webtoon",
                        help="webtoon title for --add-episode")
    parser.add_argument("--episode-title",
                        help="episode title for --add-episode")
    parser.add_argument("--refresh", action="store_true",
                        help="regenerate the library page at target from "
                             "library.json and episode metadata")
    args = parser.parse_args(argv)
    try:
        if args.add_episode is not None:
            if not args.webtoon:
                parser.error("--add-episode needs --webtoon \"Title\"")
            created = add_episode(args.target, args.webtoon,
                                  args.add_episode,
                                  episode_title=args.episode_title)
            next_step = ("Next: CHARACTER + PLACE SHEETS FIRST - complete "
                         "detailed sheets and main-character reference "
                         "packs in the shared characters/ workspace and "
                         "locked place sheets in the shared places/ "
                         "workspace, lock + pin versions, then fill the "
                         "episode and run validate.py on the library.")
        elif args.refresh:
            created = refresh_library(args.target)
            next_step = "Next: run validate.py on the library."
        elif args.library:
            created = scaffold_library(args.target, title=args.title)
            next_step = ("Next: add episodes with --add-episode N "
                         "--webtoon \"Title\".")
        else:
            created = scaffold(args.target, title=args.title)
            next_step = ("Next: fill in intake.md, then follow SKILL.md "
                         "step by step.")
    except (FileExistsError, FileNotFoundError, ValueError) as exc:
        print("STOP: %s" % exc)
        return 1
    except OSError as exc:
        print("STOP: could not create the folder (%s). Nothing was left "
              "half-made; fix the problem and run the same command again."
              % exc)
        return 1
    for path in created:
        print("created " + path)
    print(next_step)
    return 0


if __name__ == "__main__":
    sys.exit(main())
