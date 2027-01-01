#!/usr/bin/env python3
"""Divide a story into long scroll episodes and generated segments.

The math, in plain words:

- An episode is a long vertical scroll made of panels.
- Panels are produced in segments (one generated image holds a few
  panels). 3-4 panels per segment is the working range; 1-2 for a big
  reveal, 5 at most. 6 or more must be split, so this script refuses it.
- Segment count = ceil(total_panels / panels_per_segment). The panels
  are then spread as evenly as possible across those segments, so no
  segment is much bigger than another and the last segment is never a
  leftover stub. Example: 57 panels at 4 per segment -> 15 segments:
  twelve of 4 and three of 3 (57 = 12*4 + 3*3), not fourteen of 4 plus
  a lonely 1.
- Episodes work the same way one level up: episode count =
  ceil(total_panels / panels_per_episode), panels spread evenly, so a
  story never ends with a tiny final episode.
- Story length can be given in panels, or in beats (one beat = one
  turn of the story) with panels_per_beat. Beats * panels_per_beat =
  total panels.

Length guide (pick at intake, then hold it; see
references/episodes-division.md): indie episode 20-40 panels, standard
serial episode 40-60, full story in one episode about 56 panels
(14 segments x 4), long drama up to about 66-76.

Usage:
    python3 scripts/divide_episodes.py --panels 112 --per-episode 56
    python3 scripts/divide_episodes.py --panels 76 --length-class long-drama
    python3 scripts/divide_episodes.py --beats 28 --panels-per-beat 2

A long single episode is never split silently: over 56 panels you must
either name the intake length class (long-drama keeps up to 76 in one
episode) or pass --per-episode explicitly to split.

Length classes are ceiling-only: the class ceiling bounds every
episode (indie 76 panels splits at the 40 ceiling, never one 76-panel
episode), and a shorter episode under the floor is fine. An explicit
--per-episode over the class ceiling, or over 76 at all, needs a
structured length waiver (--length-waiver-reason over 25 characters,
--length-waiver-compensation, --length-waiver-approved-by), matching
the validator. A class never only widens.
"""
import argparse
import json
import math

MAX_PANELS_PER_SEGMENT = 5
MAX_EPISODE_PANELS = 76
LENGTH_CLASSES = {"short": (8, 20), "indie": (20, 40), "standard": (40, 60),
                  "full-story": (48, 64), "long-drama": (60, 76)}


def _spread(total, parts):
    """Split total into `parts` whole numbers differing by at most 1."""
    base, extra = divmod(total, parts)
    return [base + 1] * extra + [base] * (parts - extra)


def divide_panels(total_panels, panels_per_segment=4):
    """Panels per segment for one episode, as a list of ints.

    >>> divide_panels(56)
    [4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4]
    """
    if total_panels < 1:
        raise ValueError("total_panels must be at least 1")
    if not 1 <= panels_per_segment <= MAX_PANELS_PER_SEGMENT:
        raise ValueError(
            "panels_per_segment must be 1-%d; 6+ panels in one segment "
            "must be split at a natural break" % MAX_PANELS_PER_SEGMENT)
    segments = math.ceil(total_panels / panels_per_segment)
    return _spread(total_panels, segments)


def _valid_length_waiver(waiver):
    return isinstance(waiver, dict) \
        and len(str(waiver.get("reason") or "")) > 25 \
        and bool(waiver.get("compensation")) \
        and bool(waiver.get("approved_by"))


def plan_episodes(total_panels=None, total_beats=None, panels_per_beat=2,
                  panels_per_episode=56, panels_per_segment=4,
                  length_waiver=None):
    """Plan a whole story: list of episodes, each with its segments.

    Returns [{"episode": 1, "panels": 56, "segments": [4, 4, ...]}, ...]
    """
    if total_panels is None:
        if total_beats is None:
            raise ValueError("give total_panels or total_beats")
        if total_beats < 1 or panels_per_beat < 1:
            raise ValueError("total_beats and panels_per_beat must be >= 1")
        total_panels = total_beats * panels_per_beat
    if total_panels < 1:
        raise ValueError("total_panels must be at least 1")
    if panels_per_episode < 1:
        raise ValueError("panels_per_episode must be at least 1")
    if panels_per_episode > MAX_EPISODE_PANELS \
            and not _valid_length_waiver(length_waiver):
        raise ValueError(
            "panels_per_episode %d is over the %d-panel single-episode "
            "ceiling; split it or record a structured length waiver "
            "{reason over 25 characters, compensation, approved_by}"
            % (panels_per_episode, MAX_EPISODE_PANELS))
    count = math.ceil(total_panels / panels_per_episode)
    return [
        {"episode": i + 1, "panels": panels,
         "segments": divide_panels(panels, panels_per_segment)}
        for i, panels in enumerate(_spread(total_panels, count))
    ]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--panels", type=int, help="total story panels")
    parser.add_argument("--beats", type=int, help="total story beats")
    parser.add_argument("--panels-per-beat", type=int, default=2)
    parser.add_argument("--per-episode", type=int, default=None,
                        help="target panels per episode (explicit split)")
    parser.add_argument("--length-class", choices=sorted(LENGTH_CLASSES),
                        help="intake length class; its ceiling bounds "
                             "every episode (ceiling-only, no floor)")
    parser.add_argument("--length-waiver-reason",
                        help="structured length waiver: why one episode "
                             "must pass the ceiling (over 25 characters)")
    parser.add_argument("--length-waiver-compensation",
                        help="structured length waiver: what compensates")
    parser.add_argument("--length-waiver-approved-by",
                        help="structured length waiver: who approved it")
    parser.add_argument("--per-segment", type=int, default=4,
                        help="target panels per segment (default 4, max 5)")
    args = parser.parse_args(argv)
    total = args.panels
    if total is None and args.beats is not None:
        total = args.beats * args.panels_per_beat
    waiver = None
    if args.length_waiver_reason or args.length_waiver_compensation \
            or args.length_waiver_approved_by:
        waiver = {"reason": args.length_waiver_reason,
                  "compensation": args.length_waiver_compensation,
                  "approved_by": args.length_waiver_approved_by}
    ceiling = LENGTH_CLASSES[args.length_class][1] \
        if args.length_class else None
    if args.per_episode is None:
        if ceiling is not None:
            # The class ceiling bounds: split above it, never widen.
            args.per_episode = ceiling
        elif total is not None and total > 56:
            print("STOP: %d panels is over the 56-panel default. A "
                  "long single episode is never split silently: pass "
                  "--length-class long-drama to keep it one episode "
                  "(up to 76), or --per-episode N to split it on "
                  "purpose." % total)
            return 2
        else:
            args.per_episode = 56
    if ceiling is not None and args.per_episode > ceiling \
            and not _valid_length_waiver(waiver):
        print("STOP: --per-episode %d is over the %s length-class "
              "ceiling of %d panels. The class bounds every episode; "
              "split at the ceiling or record a structured length "
              "waiver (--length-waiver-reason, "
              "--length-waiver-compensation, "
              "--length-waiver-approved-by)."
              % (args.per_episode, args.length_class, ceiling))
        return 2
    if args.per_episode > MAX_EPISODE_PANELS \
            and not _valid_length_waiver(waiver):
        print("STOP: --per-episode %d is over the %d-panel "
              "single-episode ceiling. Split it or record a "
              "structured length waiver (--length-waiver-reason over "
              "25 characters, --length-waiver-compensation, "
              "--length-waiver-approved-by), matching the validator."
              % (args.per_episode, MAX_EPISODE_PANELS))
        return 2
    try:
        plan = plan_episodes(total_panels=args.panels,
                             total_beats=args.beats,
                             panels_per_beat=args.panels_per_beat,
                             panels_per_episode=args.per_episode,
                             panels_per_segment=args.per_segment,
                             length_waiver=waiver)
    except ValueError as exc:
        print("STOP: %s. Give --panels N or --beats N with numbers of "
              "1 or more, and --per-segment between 1 and %d."
              % (exc, MAX_PANELS_PER_SEGMENT))
        return 2
    for ep in plan:
        print("Episode %d: %d panels, %d segments %s"
              % (ep["episode"], ep["panels"], len(ep["segments"]),
                 ep["segments"]))
    print(json.dumps(plan))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
