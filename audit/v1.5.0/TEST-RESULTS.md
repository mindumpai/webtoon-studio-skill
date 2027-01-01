# Test results (exact numbers)

| Run | Result |
|---|---|
| v1.4.1 as received, its own tests | 276 passed, 125 subtests passed |
| v1.4.1 code with the v1.5.0 test suite (red run) | 21 failed, 272 passed, 2 test modules could not import (the engine did not exist: 44 + 39 tests), 125 subtests passed |
| v1.5.0 branch, full suite | **376 passed, 125 subtests passed, 0 failed** |

The 21 red failures: 15 bypass tests (B01-B15), 3 reference-episode
tests, 1 lettering-gate test and 2 version/tournament tests. The two
modules that could not import (`test_v150_engine_tools.py`,
`test_v150_staging_gates.py`) test the engine and the staging gates,
which v1.4.1 did not have.

Command, from the skill folder:

    python3 -m pytest -q tests

Other checks run on the branch:

- `python3 scripts/validate.py examples/reference-episode`: RESULT PASS
  (19 passed, 0 failed, 6 pending neutral judgements). The pending ones
  are the plan's simulated retells, shown as PENDING and never counted.
- `python3 scripts/image_index_check.py`: RESULT PASS (25 plates).
- `python3 references/images/make_plates.py --out references/images`:
  all 25 plates built, and every DO example passes its own gates.
- `python3 scripts/letter.py place templates/lettering-layout.json`:
  PASS.
