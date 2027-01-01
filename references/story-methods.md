# Five story methods for five story options

A new story gets five options, each built with a different method, so
the five are five different stories and not five versions of one
premise (research note 4.10, inference from 4.1-4.6). Built in; no
external skill is needed. `scripts/story_options.py` makes the record
and refuses a fake one.

| id | Method | Use it for | Shape in one episode (about 40-60 panels) |
|---|---|---|---|
| save-the-cat | Save the Cat (Snyder, note 4.1) | a lead with a clear want and a wrong belief | panels 1-3 opening image + disturbance; catalyst by ~10%; midpoint reversal ~50%; all is lost ~75%; finale choice; final image mirrors the first |
| kishotenketsu | Ki-seung-jeon-gyeol (note 4.2, 4.3) | slice of life, comedy, quiet drama, mystery with no villain | introduce (ki) 25%; develop (sho) 25%; a new element that re-reads everything (ten) after the middle; reconcile (ketsu) |
| story-circle | Harmon's circle (note 4.4) | a lead pulled out of comfort and changed | comfort, want, unfamiliar place, adapt, get it, pay a heavy price, return, changed |
| seven-point | Wells's seven points (note 4.5) | thriller, action, anything with a planned ending | write the resolution first; the hook is its opposite; plot turn 1, pinch 1, midpoint, pinch 2, plot turn 2, resolution |
| pulp-dent | Dent's pulp quarters (note 4.6, 3.10) | action, adventure, horror with a growing menace | four quarters, each ends in a twist that follows from known facts; menace escalates; lead wins by their own skill |

Diagnostic tools for every option (not a sixth method): but/therefore
joins (note 4.7), MICE threads close in reverse order (note 4.8),
try-fail with "yes, but / no, and" escalation (note 4.9).

## Procedure

1. `python3 scripts/story_options.py template --seed "<the owner's idea>" --out story/options.json`
2. Write all five options. Each names its title, logline (12+ words),
   lead, want, price, what panels 1-3 show and the question they
   raise, the five stages (hook, want/price, reversal, climax choice,
   aftermath), a cause chain of 4+ beats joined by but / therefore,
   the open loops and where each closes (3 at most at once), the
   episode-1 cliffhanger and which established fact makes it fair, an
   age-10 retell, and why readers keep scrolling. Writers may be
   five separate workers (best) or one agent writing one method at a
   time without looking back at the others.
3. Someone who did not write an option scores it 1-10 on hook,
   clarity, character, causality, cliffhanger, local truth, ending.
4. `python3 scripts/story_options.py rank story/options.json`
5. Show the owner all five (title, logline, hook, cliffhanger) and
   the ranking with one line on why the top one leads.
6. Record the owner's choice: `picked` with the id, or `mixed` with
   2+ ids and what comes from each, plus why in the owner's words.
7. `python3 scripts/story_options.py check story/options.json` must
   PASS before sheets or art. Then the chosen story goes through the
   story lock (`story-first.md`).

Optional: the five external story skills in
`story-skill-tournament.md` can replace the writers in step 2 when
they are installed safely. They are never required.

Honest limit: the checker refuses empty, fake, self-scored or
inconsistent records. It cannot tell a good story from a dull one;
the scorer and the owner do that.
