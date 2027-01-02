# What is still lacking, ranked

1. **No real image-model art was tested.** Every proof uses code-drawn
   stand-in art, so the image-prompting path (`prompt_builder.py`, the
   sample-first check) is exercised as text only. Next fix: run one
   sample segment through a free image model, then `art_check.py baked`
   and `diff`, then a neutral first read.
2. **The reference episode is not audited or approved by a person.**
   The E7 agent reading passed, but the rule says the auditor is not
   the builder's helper, and recording it as the verdict was refused.
   Next fix: you (or a reader you pick) read `proofs/phone.png` once and
   fill the First-read table.
3. **Fresh-agent genre proofs did not reach a first-read PASS.** The
   sci-fi segment (A2) was a narrow FAIL on one unclear silent panel.
   The Bangla segment (B2, B3) improved to clear speakers and then
   failed on stand-in art consistency, which is fixed but not
   re-audited. Next fix: a third fresh-agent run in a new genre on the
   final skill, with its own neutral audit.
4. **Dialect check.** The Bangla segment's old-Dhaka dialect has not
   been checked by a native speaker.
5. **Neutral judges in a one-agent run.** The skill now says how to
   mark these as PENDING, but a single agent still cannot close them.
   This is by design.
6. **Approver names are text.** The validator refuses placeholder words,
   but it cannot tell a real owner from an invented name.
7. **Example plans predate `--pull`.** The dry-test plans pass form
   checks but fail `story_check.py --pull` (about 14 failures each). The
   README now says so. Next fix: add pull marks to each.
8. **Subtle story logic is checked only by eye.** "Payoff rests on a
   shown fact" and "a key fact is only spoken" have no machine gate.
   The first-read audit is the check.
9. **Prompt builder reference views.** It takes one sheet per character,
   not the plan's per-panel view choice (iteration-2 finding). Next
   fix: a per-panel `refs` override.
10. **Some valid plan values are documented only in validator errors**
    (bubble_space.zone values, caption kinds, revision_log for a new
    draft). Next fix: a generated field-values reference.
11. **Tilted panels (type E `tilt_deg`) are never drawn tilted** by
    blocking or render.
12. **No push access.** The branch exists locally, with a bundle and a
    patch. It is not on GitHub, and no pull request is open (see
    SUMMARY).
