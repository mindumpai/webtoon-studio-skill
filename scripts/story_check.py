#!/usr/bin/env python3
"""Check a story lock without running the whole validator.

Usage: python3 scripts/story_check.py plan.json
       python3 scripts/story_check.py story.json   (bare story object)

Checks premise, theme/feeling, lead want/need/flaw/price, episode
sentence, but/therefore cause chain, setup-payoff + subplot ledger
(B + max 2), blind retell ages 10/15/20 with auditor != author,
unresolved confusion, and mute / text-only / combined relay.
Plain words, never a traceback. No paid APIs, standard library.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate import Result, _check_story  # noqa: E402


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print("usage: python3 scripts/story_check.py plan.json")
        return 2
    path = Path(argv[0])
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        print("STOP: %s does not exist; give a segment plan JSON "
              "or a bare story JSON file." % path)
        return 1
    except (ValueError, UnicodeDecodeError) as exc:
        print("STOP: %s is not readable JSON (%s); fix the file "
              "and re-run." % (path, exc))
        return 1
    if not isinstance(data, dict):
        print("STOP: %s must hold a JSON object." % path)
        return 1
    plan = data if "story" in data else {"story": data}
    result = Result()
    _check_story(plan, result, "story check")
    print(result.report())
    return 0 if result.passed else 1


if __name__ == "__main__":
    sys.exit(main())
