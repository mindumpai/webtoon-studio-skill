#!/usr/bin/env python3
"""Check a story lock without running the whole validator.

Usage: python3 scripts/story_check.py plan.json
       python3 scripts/story_check.py story.json   (bare story object)
       python3 scripts/story_check.py --pull plan.json   (story pull, v1.5.0)

--pull checks the panel-by-panel pull rules of references/story-pull.md
on a segment plan's panels_detail: every panel marks `tension` (up,
release or hold); a `hook` panel inside panels 1-3; a `payoff` (a short
text: reveal, laugh, choice, reversal) in every run of 6 panels; never 4
`up` panels in a row without a release; the last panel carries
`cliffhanger` plus `cliff_fact` (the established fact that makes it fair).

v1.5.1 fact ledger (closes GAPS.md item 8): a panel lists the story
facts its ART draws in `shows` and the facts only its TEXT states in
`tells` (short keys, e.g. "rule-no-crossing"). Every payoff panel and the
cliffhanger panel list the facts they rest on in `rests_on`. Each key
must be shown in an EARLIER panel's art: only spoken earlier is
KEY-FACT-ONLY-SPOKEN (a reader who skims a balloon misses it) unless
two earlier panels say it, never
set up earlier is SETUP-MISSING (the payoff comes from nowhere).

Checks premise, theme/feeling, lead want/need/flaw/price, episode
sentence, but/therefore cause chain, setup-payoff + subplot ledger
(B + max 2), blind retell ages 10/15/20 with auditor != author,
unresolved confusion, and mute / text-only / combined relay.
Plain words, never a traceback. No paid APIs, standard library.
"""
import json
import sys
sys.dont_write_bytecode = True   # keep the skill folder clean
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate import Result, _check_story  # noqa: E402


def pull_check(plan):
    """Story-pull rules over the ordered panels (references/story-pull.md)."""
    panels = [p for seg in plan.get("segments") or []
              for p in seg.get("panels_detail") or []]
    f = []
    if not panels:
        return ["PULL: no panels_detail to check"]
    for p in panels:
        if p.get("tension") not in ("up", "release", "hold"):
            f.append("TENSION [%s]: mark tension up, release or hold"
                     % p.get("id"))
    if not any(p.get("hook") for p in panels[:3]):
        f.append("HOOK-LATE: no panel in 1-3 is marked hook; the first "
                 "screen must raise a question or a disturbance")
    for i in range(0, max(1, len(panels) - 5)):
        win = panels[i:i + 6]
        if len(win) == 6 and not any(str(p.get("payoff", "")).strip()
                                     for p in win):
            f.append("NO-PAYOFF %s-%s: six panels with no reveal, laugh, "
                     "choice or reversal" % (win[0].get("id"),
                                             win[-1].get("id")))
            break
    run = 0
    for p in panels:
        run = run + 1 if p.get("tension") == "up" else 0
        if run == 4:
            f.append("NO-RELEASE at %s: four rising panels in a row; give "
                     "the reader a release panel" % p.get("id"))
            break
    # v1.6.0 (owner: "I want people hooked all the time, wanting to know
    # what's next"): every segment but the last ends on a forward pull.
    # A segment is one or two phone screens; its last panel must rise
    # (tension up), raise or sharpen a question (hook or pull_next), or
    # pay something off that opens the next step (payoff). A segment that
    # ends flat and settled is where readers stop scrolling.
    segs = [seg.get("panels_detail") or [] for seg in
            plan.get("segments") or []]
    for seg in segs[:-1]:
        if not seg:
            continue
        end = seg[-1]
        if not (end.get("tension") == "up" or end.get("hook") or
                str(end.get("pull_next", "")).strip() or
                str(end.get("payoff", "")).strip() or
                end.get("cliffhanger")):
            f.append("SEGMENT-NO-PULL [%s]: the segment ends flat; end it "
                     "rising (tension up), on a question (pull_next: what "
                     "the reader now wants to know), or on a payoff that "
                     "opens the next step" % end.get("id"))
    f += fact_ledger(panels)
    last = panels[-1]
    if not last.get("cliffhanger") or not str(last.get("cliff_fact",
                                                       "")).strip():
        f.append("CLIFF-UNEARNED [%s]: the last panel needs cliffhanger "
                 "and cliff_fact (the shown fact that makes it fair)"
                 % last.get("id"))
    return f


def _keys(value):
    if isinstance(value, str):
        value = [value]
    return [str(k).strip() for k in value or [] if str(k).strip()]


def fact_ledger(panels):
    """Payoffs and the cliffhanger rest on facts the art showed earlier."""
    f = []
    shown, told = {}, {}
    for p in panels:
        pid = p.get("id")
        needs = _keys(p.get("rests_on"))
        is_payoff = bool(str(p.get("payoff", "")).strip())
        if (is_payoff or p.get("cliffhanger")) and not needs:
            f.append("RESTS-ON-MISSING [%s]: a %s panel lists the earlier "
                     "shown facts it rests on in rests_on"
                     % (pid, "cliffhanger" if p.get("cliffhanger")
                        else "payoff"))
        for k in needs:
            if k in shown:
                continue
            if len(told.get(k, [])) >= 2:
                continue          # said twice before: a skimmer still has it
            if k in told:
                f.append("KEY-FACT-ONLY-SPOKEN [%s]: %r is only said in %s; "
                         "draw it in the art of an earlier panel (shows) so "
                         "a reader who skims the balloon still has it, or "
                         "say it in two earlier panels"
                         % (pid, k, told[k][0]))
            else:
                f.append("SETUP-MISSING [%s]: %r is not shown in any earlier "
                         "panel; set it up before it pays off" % (pid, k))
        for k in _keys(p.get("shows")):
            shown.setdefault(k, pid)
        for k in _keys(p.get("tells")):
            told.setdefault(k, []).append(pid)
    return f


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "--pull":
        if len(argv) != 2:
            print("usage: python3 scripts/story_check.py --pull plan.json")
            return 2
        try:
            plan = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            print("STOP: cannot read %s (%s)" % (argv[1], exc))
            return 1
        fails = pull_check(plan)
        for x in fails:
            print("FAIL " + x)
        print("RESULT: %s (%d story-pull failures)"
              % ("FAIL" if fails else "PASS", len(fails)))
        return 1 if fails else 0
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
