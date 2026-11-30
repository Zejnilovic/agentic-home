"""Checks on the files in kit/ that tools read before an agent does."""

import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def frontmatter_problems(text):
    """Values YAML would misread: an unquoted value can't hold ": " or " #", or start with an indicator."""
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        return ["no frontmatter"]
    problems = []
    for line in match.group(1).splitlines():
        key, sep, value = line.partition(": ")
        value = value.strip()
        if not sep or line.startswith(" ") or not value or value[0] in "\"'|>":
            continue
        if ": " in value or value.endswith(":"):
            problems.append(f"{key}: a colon and a space in an unquoted value")
        if " #" in value:
            problems.append(f"{key}: ' #' starts a comment in an unquoted value")
        if value[0] in "[]{},&*!%@`#":
            problems.append(f"{key}: starts with '{value[0]}'")
    return problems


class FrontmatterTest(unittest.TestCase):
    def test_rules_catch_what_yaml_rejects(self):
        self.assertEqual(frontmatter_problems("---\nname: a\ndescription: Do it. Use when asked.\n---\n"), [])
        self.assertEqual(frontmatter_problems('---\ndescription: "Quoted: fine"\n---\n'), [])
        self.assertTrue(frontmatter_problems('---\ndescription: titles like "x"): check\n---\n'))
        self.assertTrue(frontmatter_problems("---\ndescription: Do it # now\n---\n"))
        self.assertTrue(frontmatter_problems("---\ndescription: [x] Do it\n---\n"))

    def test_kit_files_have_valid_frontmatter(self):
        files = sorted((REPO / "kit").rglob("*.md"))
        self.assertTrue(files)
        for path in files:
            with self.subTest(path=str(path.relative_to(REPO))):
                self.assertEqual(frontmatter_problems(path.read_text(encoding="utf-8")), [])


if __name__ == "__main__":
    unittest.main()
