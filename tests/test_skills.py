# SPDX-License-Identifier: Apache-2.0
"""Checks that every skill folder is loadable by Claude Code (front-matter with name and description)."""
import pathlib
import re
import unittest

SKILLS = pathlib.Path(__file__).resolve().parent.parent / "skills"


def front_matter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    fields = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            fields[k.strip()] = v.strip()
    return fields


class SkillFiles(unittest.TestCase):
    def test_six_skills(self):
        self.assertEqual(len([d for d in SKILLS.iterdir() if d.is_dir()]), 6)

    def test_each_skill_has_valid_front_matter(self):
        for d in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
            with self.subTest(skill=d.name):
                f = d / "SKILL.md"
                self.assertTrue(f.is_file())
                fm = front_matter(f.read_text(encoding="utf-8"))
                self.assertIsNotNone(fm, "missing front-matter")
                self.assertEqual(fm.get("name"), d.name)
                self.assertTrue(fm.get("description"))


if __name__ == "__main__":
    unittest.main()
