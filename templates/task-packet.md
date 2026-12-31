# Task packet: TODO short task name

One packet per handoff. Team communication runs through written
task packets, not chat memory. The doer is never the reviewer;
the owner is the only approver. Copy this file per task (for
example `script/task-packets/<date>-<slug>.md`) and keep the
filled packet with the episode record.

- Episode / series: TODO
- Status transition this task serves: TODO one step of
  draft -> story-locked -> sample -> generated -> audited ->
  approved -> published (never a jump)
- Owner (doer): TODO name + stable id
- Reviewer (different person/agent): TODO name + stable id
- Approver: TODO owner name (matches metadata `owner_approver`
  when approval is the step)

## Exact inputs

- TODO file paths + versions/pins (LOCK sheet version, registry
  versions, plan file, script file). Inputs are read-only unless
  listed under Outputs.

## Steps

1. TODO numbered steps, in order, each with its gate.

## Tools allowed / forbidden

- Allowed: TODO scripts, references, plates to attach (minimal
  selection; name the 1-3 plates for this step).
- Forbidden: TODO (for example: no paid tools, no lock change,
  no publish, no companion claimed unless it ran and is logged
  in metadata `companions_used[]`).

## Acceptance checklist

- [ ] TODO observable check, one per line; unticked means not done
- [ ] Validator run recorded: command + RESULT line pasted below
- [ ] Evidence files exist at the paths named under Outputs

## Outputs / evidence format

- TODO exact file paths this task produces or updates.
- Validator RESULT: TODO paste the RESULT line.
- Render proof / audit file / gate artifact: TODO path, or
  "not this step" with the step that owns it.

## Failure path

- If a gate fails: TODO who fixes, what is archived, where the
  must-fix is recorded. Fixes are defined minor fixes or
  regenerate the broken panel in the lock; reaudit from
  segment 1 after audit fixes. Never patch a lock mid-episode.

## Handoff record

- From status: TODO. To status: TODO (one step).
- Revision log entry added to metadata: TODO date, by, note
  naming the evidence.
- Next packet owner: TODO.
