# Install

Requirements: Python 3.10+ and Pillow built with raqm (needed for
Bangla shaping; the engine stops rather than break conjuncts without
it). Check with:

    python3 -c "from PIL import features; print(features.check('raqm'))"

Install the skill folder where your agent loads skills, for example:

    cp -r webtoon-studio-skill ~/.claude/skills/webtoon-studio

Run the tests from the skill folder:

    python3 -m pytest -q tests

Quick check that the engine works on the shipped template:

    python3 scripts/letter.py place templates/lettering-layout.json --out /tmp/t.placed.json

The fonts are bundled under SIL OFL 1.1 (assets/fonts, licence beside
each). Nothing is downloaded at run time.

To apply this branch to your repo without GitHub access from this
session:

    git fetch /path/to/webtoon-studio-v1.5.0.bundle fix/v1.5.0-readability-story-proof:fix/v1.5.0-readability-story-proof
    # or
    git am webtoon-studio-v1.5.0.patch
