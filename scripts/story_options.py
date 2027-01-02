#!/usr/bin/env python3
"""Five story options from five story methods, ranked, owner picks or mixes.

Built in, no external skill needed (v1.5.0). The five methods are the
pairing in references/story-methods.md (research note 4.10): making each
option use a *different structure* is what keeps the five genuinely
different, instead of five variations of one premise.

Usage:
  python3 scripts/story_options.py template --seed "one-line idea" --out story-options.json
  python3 scripts/story_options.py check story-options.json [--allow-pending]
  python3 scripts/story_options.py rank  story-options.json

What `check` proves (machine): five options, five different methods, every
field filled with real text (no TODO / placeholder / copy of another
option), loglines genuinely different, a cause chain joined by "but" /
"therefore" (never "and then"), a hook inside panels 1-3, five stages,
an honest cliffhanger note, seven scores per option from a scorer who is
not the writer, a ranking that matches the scores, and an owner choice
(one option, or a mix of two or more with what is taken from each).

What it cannot prove (honest limit): that a story is good. Scores are a
human or separate-agent judgement; the checker only refuses missing,
fake or inconsistent records.
Standard library only.
"""
import json
import re
import sys
sys.dont_write_bytecode = True   # keep the skill folder clean
from pathlib import Path

METHODS = {
    "save-the-cat": "Save the Cat beats: opening image, catalyst, debate, "
                    "break into two, fun and games, midpoint, bad guys "
                    "close in, all is lost, finale (Snyder).",
    "kishotenketsu": "Ki-seung-jeon-gyeol: introduce, develop, twist with "
                     "a new element, reconcile. Conflict optional; the "
                     "twist re-reads what came before.",
    "story-circle": "Harmon's circle: comfort, want, unfamiliar situation, "
                    "adapt, get it, pay a heavy price, return, changed.",
    "seven-point": "Wells's seven points: hook, plot turn 1, pinch 1, "
                   "midpoint, pinch 2, plot turn 2, resolution; design "
                   "the resolution first, the hook is its opposite.",
    "pulp-dent": "Dent's pulp quarters: hero in trouble plus a twist each "
                 "quarter, menace escalates, twists surprising but never "
                 "arbitrary.",
}
CRITERIA = ("hook", "clarity", "character", "causality", "cliffhanger",
            "local_truth", "ending")
STAGES = ("hook", "want_price", "reversal", "climax_choice", "aftermath")
TEXT_FIELDS = ("title", "logline", "lead", "want", "price",
               "hook_panels_1_3", "episode1_cliffhanger", "age10_retell",
               "why_readers_keep_scrolling")
PLACEHOLDER = re.compile(r"^\s*$|\btodo\b|\btbd\b|lorem|placeholder|"
                         r"^\.\.\.$|^x+$|fill (this|me)|<[^>]+>", re.I)
MIN_WORDS = {"logline": 12, "age10_retell": 10, "hook_panels_1_3": 8,
             "why_readers_keep_scrolling": 8, "episode1_cliffhanger": 8}


def _words(text):
    return re.findall(r"[\w'\u0980-\u09ff]+", str(text).lower())


def _jaccard(a, b):
    a, b = set(_words(a)), set(_words(b))
    return len(a & b) / max(1, len(a | b))


def template(seed):
    opts = []
    for i, (method, how) in enumerate(METHODS.items(), 1):
        opts.append({
            "id": "O%d" % i, "method": method, "method_note": how,
            "title": "TODO", "logline": "TODO", "lead": "TODO",
            "want": "TODO", "price": "TODO",
            "hook_panels_1_3": "TODO: what the reader sees in panels 1-3 "
                               "and the question it raises",
            "stages": {s: "TODO" for s in STAGES},
            "cause_chain": ["TODO", "but TODO", "therefore TODO"],
            "open_loops": [{"question": "TODO", "closes_in": "TODO"}],
            "payoffs_every_few_panels": ["TODO"],
            "episode1_cliffhanger": "TODO",
            "cliffhanger_honesty": "TODO: which established fact makes "
                                   "it fair (no fake danger, no hidden "
                                   "who/where)",
            "age10_retell": "TODO",
            "why_readers_keep_scrolling": "TODO",
            "risks": ["TODO"],
            "written_by": "TODO", "scored_by": "TODO",
            "scores": {c: 0 for c in CRITERIA},
        })
    return {"seed": seed, "genre": "TODO", "audience": "TODO",
            "options": opts, "ranking": [],
            "owner_choice": {"status": "pending", "pick": None,
                             "mix_of": [], "mix_note": "", "why": ""}}


def _bad(text):
    return PLACEHOLDER.search(str(text) if text is not None else "")


_WHO_NOISE = {"the", "a", "an", "agent", "session", "claude", "model",
              "writer", "scorer", "neutral", "auditor", "self", "by"}


def _same_who(a, b):
    """Same writer and scorer after dressing is removed ("builder agent"
    vs "Builder (self-score)"). v1.5.1: a plain string compare let a
    reworded self-score pass."""
    def toks(x):
        return {t for t in re.findall(r"[a-z0-9]+", str(x or "").lower())
                if t not in _WHO_NOISE and t != "score"}
    ta, tb = toks(a), toks(b)
    if not ta or not tb:
        return str(a or "").strip().lower() == str(b or "").strip().lower()
    return ta <= tb or tb <= ta


def check(doc, allow_pending=False):
    f = []
    opts = doc.get("options") or []
    if len(opts) != 5:
        f.append("OPTIONS-COUNT: need exactly 5 options, found %d"
                 % len(opts))
    methods = [o.get("method") for o in opts]
    for m in methods:
        if m not in METHODS:
            f.append("METHOD-UNKNOWN: %r is not one of %s"
                     % (m, ", ".join(METHODS)))
    if len(set(methods)) != len(methods):
        f.append("METHOD-REPEATED: each option must use a different "
                 "method (%s)" % ", ".join(map(str, methods)))
    ids = [o.get("id") for o in opts]
    for o in opts:
        oid = o.get("id", "?")
        for k in TEXT_FIELDS:
            v = o.get(k)
            if _bad(v):
                f.append("EMPTY-FIELD [%s]: %s is empty or a placeholder"
                         % (oid, k))
            elif k in MIN_WORDS and len(_words(v)) < MIN_WORDS[k]:
                f.append("THIN-FIELD [%s]: %s has %d words, needs %d+"
                         % (oid, k, len(_words(v)), MIN_WORDS[k]))
        stages = o.get("stages") or {}
        for s in STAGES:
            if _bad(stages.get(s)):
                f.append("STAGE-MISSING [%s]: stage %s is empty" % (oid, s))
        chain = o.get("cause_chain") or []
        if len(chain) < 4:
            f.append("CAUSE-CHAIN-SHORT [%s]: need 4+ linked beats, got %d"
                     % (oid, len(chain)))
        joins = [str(b).strip().lower() for b in chain[1:]]
        if any(j.startswith("and then") for j in joins):
            f.append("AND-THEN [%s]: a beat joined by 'and then' is not "
                     "caused by the last; rewrite with but/therefore" % oid)
        good = sum(1 for j in joins if re.match(r"(but|therefore|so|"
                                                r"because)\b", j))
        if joins and good < len(joins):
            f.append("CAUSE-JOIN [%s]: every beat after the first must start "
                     "with but / therefore / so / because (%d of %d do)"
                     % (oid, good, len(joins)))
        for b in chain:
            if _bad(b):
                f.append("CAUSE-CHAIN-PLACEHOLDER [%s]: %r" % (oid, b))
        loops = o.get("open_loops") or []
        if not loops or any(_bad(l.get("question")) or _bad(l.get("closes_in"))
                            for l in loops):
            f.append("OPEN-LOOPS [%s]: every open question needs the "
                     "episode/panel where it closes" % oid)
        if len(loops) > 3:
            f.append("TOO-MANY-LOOPS [%s]: %d open questions at once; keep "
                     "2-3 so the reader is curious, not lost" % (oid, len(loops)))
        if _bad(o.get("cliffhanger_honesty")):
            f.append("CLIFFHANGER-UNEARNED [%s]: say which established fact "
                     "makes the ending fair" % oid)
        if o.get("written_by") and _same_who(o.get("written_by"),
                                             o.get("scored_by")):
            f.append("SELF-SCORED [%s]: the scorer must not be the writer "
                     "(names compared after dropping titles and "
                     "punctuation)" % oid)
        for who in ("written_by", "scored_by"):
            if _bad(o.get(who)):
                f.append("WHO-MISSING [%s]: %s" % (oid, who))
        sc = o.get("scores") or {}
        if str(o.get("scores_status") or "").lower() == "pending" and \
                allow_pending:
            continue            # honest: no neutral scorer yet
        for c in CRITERIA:
            v = sc.get(c)
            if not isinstance(v, (int, float)) or not 1 <= v <= 10:
                f.append("SCORE [%s]: %s must be a number 1-10" % (oid, c))
    for i in range(len(opts)):
        for j in range(i + 1, len(opts)):
            a, b = opts[i], opts[j]
            if _jaccard(a.get("logline"), b.get("logline")) > 0.6:
                f.append("NOT-DISTINCT [%s/%s]: loglines share most words; "
                         "five options must be five different stories"
                         % (a.get("id"), b.get("id")))
            if str(a.get("title", "")).strip().lower() == \
                    str(b.get("title", "")).strip().lower():
                f.append("SAME-TITLE [%s/%s]" % (a.get("id"), b.get("id")))
    # ranking must follow the mean score
    means = {}
    for o in opts:
        sc = o.get("scores") or {}
        vals = [sc.get(c) for c in CRITERIA]
        if all(isinstance(v, (int, float)) for v in vals):
            means[o.get("id")] = sum(vals) / len(vals)
    rank = doc.get("ranking") or []
    if sorted(rank) != sorted(ids):
        f.append("RANKING: list every option id once (got %s)" % rank)
    elif means and len(means) == len(ids):
        for a, b in zip(rank, rank[1:]):
            if means[a] + 1e-9 < means[b]:
                f.append("RANKING-ORDER: %s (%.2f) is ranked above %s "
                         "(%.2f); run `story_options.py rank`"
                         % (a, means[a], b, means[b]))
    oc = doc.get("owner_choice") or {}
    st = oc.get("status")
    if st == "pending":
        if not allow_pending:
            f.append("OWNER-PENDING: the owner has not chosen; show all five "
                     "and the ranking, then record the pick or mix. Until "
                     "then, drafts only (SKILL.md 'When you are the only "
                     "agent'): nothing is locked, sampled or published.")
    elif st == "picked":
        if oc.get("pick") not in ids:
            f.append("OWNER-PICK: pick must be one option id")
    elif st == "mixed":
        mix = oc.get("mix_of") or []
        if len(set(mix)) < 2 or any(m not in ids for m in mix):
            f.append("OWNER-MIX: mix_of needs 2+ real option ids")
        if _bad(oc.get("mix_note")) or len(_words(oc.get("mix_note"))) < 8:
            f.append("OWNER-MIX: mix_note must say what comes from each")
    else:
        f.append("OWNER-CHOICE: status must be pending, picked or mixed")
    if st in ("picked", "mixed") and _bad(oc.get("why")):
        f.append("OWNER-WHY: record why the owner chose it, in their words")
    return f


def rank(doc):
    rows = []
    for o in doc.get("options", []):
        sc = o.get("scores") or {}
        vals = [sc.get(c, 0) or 0 for c in CRITERIA]
        rows.append((sum(vals) / len(vals), o.get("id"), o.get("method"),
                     o.get("title")))
    rows.sort(reverse=True)
    doc["ranking"] = [r[1] for r in rows]
    return rows


def main(argv):
    if len(argv) < 2 or argv[0] not in ("template", "check", "rank"):
        print(__doc__)
        return 2
    cmd = argv[0]
    if cmd == "template":
        seed = argv[argv.index("--seed") + 1] if "--seed" in argv else ""
        out = Path(argv[argv.index("--out") + 1]) if "--out" in argv \
            else Path("story-options.json")
        if out.exists():
            print("STOP: %s exists; nothing was overwritten." % out)
            return 1
        out.write_text(json.dumps(template(seed), indent=2,
                                  ensure_ascii=False) + "\n")
        print("Wrote %s: fill all five, have someone else score them, "
              "then rank and check." % out)
        return 0
    path = Path(argv[1])
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print("STOP: cannot read %s as JSON (%s)" % (path, e))
        return 1
    if cmd == "rank":
        for mean, oid, method, title in rank(doc):
            print("%.2f  %s  %-14s %s" % (mean, oid, method, title))
        path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
        print("Ranking written to %s" % path)
        return 0
    fails = check(doc, allow_pending="--allow-pending" in argv)
    for x in fails:
        print("FAIL " + x)
    print("RESULT: %s (%d failures)" % ("FAIL" if fails else "PASS",
                                          len(fails)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
