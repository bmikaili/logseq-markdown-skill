"""Run: python3 -m unittest discover tests"""
import os
import re
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "logseq-markdown")
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(SKILL, "scripts"))
import check_refs  # noqa: E402

A = "6a1f0c2e-0000-4000-8000-00000000000a"
B = "6a1f0c2e-0000-4000-8000-00000000000b"


def check(*files):
    with tempfile.TemporaryDirectory() as root:
        for number, text in enumerate(files):
            with open(os.path.join(root, "page%d.md" % number), "w") as handle:
                handle.write(text)
        return check_refs.check_graph(root)


class Errors(unittest.TestCase):
    def assertError(self, part, *files):
        report = check(*files)
        self.assertEqual(len(report.errors), 1, report.errors)
        self.assertIn(part, report.errors[0])

    def assertClean(self, *files):
        report = check(*files)
        self.assertEqual(report.errors + report.warnings, [])

    def test_example_graph_is_clean(self):
        report = check_refs.check_graph(os.path.join(ROOT, "example-graph"))
        self.assertEqual(report.errors + report.warnings, [])
        self.assertEqual(len(report.refs), 5)

    def test_reference_across_files(self):
        self.assertClean("- a\n  id:: " + A, "- ((%s)) and [x](((%s)))" % (A, A.upper()))

    def test_broken_reference(self):
        for ref in ("((%s))", "[x](((%s)))", "{{embed ((%s))}}"):
            self.assertError("broken reference", "- " + ref % A)

    def test_shortened_reference(self):
        self.assertError("not a valid", "- ((6a1f0c2e-0000-4000-8000))")

    def test_duplicate_id(self):
        self.assertError("duplicate id", "- a\n  id:: %s\n- b\n  id:: %s" % (A, A))

    def test_id_is_not_a_uuid(self):
        self.assertError("not a UUID", "- a\n  id:: seeds")

    def test_id_that_logseq_ignores(self):
        for block in ("- a\n  id: %s", "- a id:: %s", "- a\n  k:: v\n  text\n  id:: %s",
                      "- a\n  k:: v\n  SCHEDULED: <2027-01-09 Sat>\n  id:: %s",
                      "- a\n  * item\n  id:: %s"):
            self.assertError("broken reference", block % A + "\n- ((%s))" % A)

    def test_code_is_ignored(self):
        self.assertClean("- `((%s))`\n- ```\n  ((%s))\n  id:: x\n  ```\n- ```\n  - x\n  ```" % (A, B))

    def test_id_in_code_does_not_count(self):
        self.assertError("broken reference", "- a\n  ```\n  id:: %s\n  ```\n- ((%s))" % (A, A))


class Warnings(unittest.TestCase):
    def assertWarning(self, part, text):
        report = check(text)
        self.assertEqual(report.errors, [])
        self.assertEqual(len(report.warnings), 1, report.warnings)
        self.assertIn(part, report.warnings[0])

    def test_mixed_indentation(self):
        self.assertWarning("tab and space", "- a\n\t- b\n  - c")

    def test_dates(self):
        self.assertWarning("ignores this", "- TODO a\n  SCHEDULED: <2027-01-09>")
        self.assertWarning("is a Sat", "- TODO a\n  DEADLINE: <2027-01-09 Mon>")
        self.assertWarning("does not exist", "- TODO a\n  DEADLINE: <2027-02-30 Tue>")
        self.assertWarning("below body text", "- TODO a\n  text\n  SCHEDULED: <2027-01-09 Sat>")


class Docs(unittest.TestCase):
    def test_skill_and_agents_have_the_same_rules(self):
        def rules(*path):
            with open(os.path.join(ROOT, *path)) as handle:
                return re.search(r"Logseq \"file graphs\".*(?=## Check your work)",
                                 handle.read(), re.S).group(0)
        self.assertEqual(rules("AGENTS.md"),
                         rules("skills", "logseq-markdown", "SKILL.md"))


if __name__ == "__main__":
    unittest.main()
