"""v1.4.0 five-skill story tournament gate (owner rule 2026-12-31)."""
import json
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

FIVE = [
    ("oh-story", "https://github.com/zenstory-ai/oh-story", "MIT"),
    ("webnovel-writer",
     "https://github.com/lingfengQAQ/webnovel-writer", "GPL-3.0"),
    ("shuohao-skills",
     "https://github.com/eternityspring/shuohao-skills", "Apache-2.0"),
    ("zenstory drama-skills",
     "https://github.com/zenstory-ai/drama-skills", "MIT"),
    ("screenwriting-skills",
     "https://github.com/jtydhr88/screenwriting-skills", "MIT"),
]


class StoryTournament(unittest.TestCase):
    def test_reference_registry_complete(self):
        ref = (REPO / "references" /
               "story-skill-tournament.md").read_text()
        for name, url, licence in FIVE:
            row = next(line for line in ref.splitlines()
                       if url in line)
            self.assertIn(name, row)
            self.assertIn(licence, row)
        for phrase in ("Always five different options",
                       "Same prompt for all five",
                       "blind to each other",
                       "method-only",
                       "Never fake",
                       "No paid generation",
                       "cliffhangers, local truth",
                       "chooses one"):
            self.assertIn(phrase, ref)

    def test_skill_gate_before_story_lock(self):
        skill = (REPO / "SKILL.md").read_text()
        self.assertIn("FIVE-OPTION STORY TOURNAMENT", skill)
        self.assertLess(skill.index("FIVE-OPTION STORY TOURNAMENT"),
                        skill.index("STORY LOCK BEFORE FORM"))
        self.assertIn("references/story-skill-tournament.md", skill)
        self.assertIn("version: 1.5.1", skill)

    def test_version_and_bundle(self):
        self.assertEqual((REPO / "VERSION").read_text().strip(),
                         "1.5.1")  # bumped in v1.5.1
        self.assertIn("## [1.4.0]",
                      (REPO / "CHANGELOG.md").read_text())
        bundle = json.loads(
            (REPO / "references" / "bundle-index.json").read_text())
        self.assertIn("references/story-skill-tournament.md", bundle)
        self.assertIn(
            "tests/test_v140_story_tournament.py",
            bundle["references/story-skill-tournament.md"]["tests"])
        self.assertIn("references/story-skill-tournament.md",
                      (REPO / "references" /
                       "bundle-index.md").read_text())



class TournamentEverywhere(unittest.TestCase):
    def test_pipeline_workflow_readme(self):
        skill = (REPO / "SKILL.md").read_text()
        self.assertIn("| 2 Story tournament", skill)
        self.assertIn("2. **Story tournament (new story idea).**",
                      skill)
        self.assertIn("provisional until the owner chooses", skill)
        readme = (REPO / "README.md").read_text()
        self.assertIn("story-skill-tournament.md", readme)
        self.assertIn("five-skill story tournament", readme)

    def test_record_template_and_skip_rule(self):
        template = (REPO / "templates" /
                    "story-tournament-record.md").read_text()
        for name, _url, _licence in FIVE:
            self.assertIn(name, template)
        ref = (REPO / "references" /
               "story-skill-tournament.md").read_text()
        self.assertIn("does not re-run the tournament", ref)
        self.assertIn("separate session/workspace", ref)
        self.assertIn("logged-in browser session", ref)


class TournamentSafetyOrder(unittest.TestCase):
    def test_safety_before_routes_no_global_default(self):
        ref = (REPO / "references" /
               "story-skill-tournament.md").read_text()
        self.assertLess(ref.index("Safety check BEFORE"),
                        ref.index("npx skills add"))
        self.assertNotIn("add zenstory-ai/oh-story -y -g", ref)
        self.assertNotIn("drama-skills\n  -y -g", ref)
        self.assertIn("owner accepts GPL terms", ref)
        self.assertIn("mean of the seven", ref)

    def test_template_fields_and_numbering(self):
        template = (REPO / "templates" /
                    "story-tournament-record.md").read_text()
        for field in ("Owner GPL acceptance", "Total (mean)",
                      "Hook", "Cliffhangers", "Local truth"):
            self.assertIn(field, template)
        skill = (REPO / "SKILL.md").read_text()
        self.assertIn("9. **REFERENCE SELECTION", skill)
        self.assertNotIn("selected set (gate 8)", skill)


if __name__ == "__main__":
    unittest.main()
