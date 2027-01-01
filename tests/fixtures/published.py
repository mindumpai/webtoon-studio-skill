"""Turn a copy of the reference episode into a PUBLISHED test fixture.

The shipped reference episode is honestly marked story-locked (nobody
has audited or approved the v1.5.0 rebuild). The publish-gate tests
still need a published episode to break on purpose, so they copy the
reference episode and lay these fixture files over the copy. The roles
in them are fictional and labelled as test data."""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent


def make_published(dst):
    dst = Path(dst)
    (dst / "metadata.json").write_text(
        (HERE / "published-metadata.json").read_text())
    (dst / "webtoon" / "blind-audit.md").write_text(
        (HERE / "published-blind-audit.md").read_text())
    for name in ("segment-plan.json", "episode-plan.json"):
        path = dst / name
        if path.is_file():
            text = path.read_text()
            text = re.sub(r'"([a-z0-9-]+) \(simulated\)"',
                          r'"\1 (test fixture role)"', text)
            path.write_text(text)
    return dst
