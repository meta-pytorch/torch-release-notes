import contextlib
import io
import os
import tempfile
import unittest

with contextlib.redirect_stdout(io.StringIO()):
    from merge import area_sizes, cap_pr_links, count_refs, publish_limit_errors, publish_text, write_output


def link(n):
    return f"[#{n}](https://github.com/pytorch/pytorch/pull/{n})"


class CapPrLinksTest(unittest.TestCase):
    def test_keeps_the_first_links(self):
        entry = f"Add a feature ({link(1)}, {link(2)}, {link(3)}, {link(4)})"
        self.assertEqual(cap_pr_links(entry, 3), f"Add a feature ({link(1)}, {link(2)}, {link(3)})")

    def test_zero_removes_the_link_group(self):
        self.assertEqual(cap_pr_links(f"Fix a crash ({link(1)}, {link(2)})", 0), "Fix a crash")

    def test_bare_references(self):
        self.assertEqual(cap_pr_links("Fix a crash (#1, #2)", 1), "Fix a crash (#1)")

    def test_group_wrapped_across_lines(self):
        entry = f"Add a feature ({link(1)},\n  {link(2)})"
        self.assertEqual(cap_pr_links(entry, 0), "Add a feature")

    def test_leaves_the_explanation_alone(self):
        entry = f"Change a default ({link(1)}, {link(2)})\n\nThis reverts part of ({link(9)}).\n\n```python\nf(x)\n```"
        self.assertEqual(
            cap_pr_links(entry, 1),
            f"Change a default ({link(1)})\n\nThis reverts part of ({link(9)}).\n\n```python\nf(x)\n```",
        )

    def test_text_in_parentheses_is_not_a_link_group(self):
        entry = f"Fix `f(x)` for empty inputs (see the docs) ({link(1)})"
        self.assertEqual(cap_pr_links(entry, 0), "Fix `f(x)` for empty inputs (see the docs)")


class PublishTextTest(unittest.TestCase):
    def test_drops_reviewer_notes_and_shortens_links(self):
        text = (
            "# Highlights\n\n"
            "> **AI-generated proposal.** Drafted from this release's New Features entries.\n\n"
            f"- **Faster things** ({link(1)})\n\n"
            f"- Fix a crash ({link(2)}) <!-- REVIEW: inline note -->\n"
            "  <!-- REVIEW: a note on its own line -->\n"
            "- Fix another crash (#3)\n"
        )
        self.assertEqual(
            publish_text(text),
            "# Highlights\n\n- **Faster things** (#1)\n\n- Fix a crash (#2)\n- Fix another crash (#3)\n",
        )

    def test_a_note_never_swallows_the_text_after_it(self):
        text = "- A <!-- REVIEW: x --> kept\n- B\n  <!-- REVIEW: y -->\n- C\n"
        self.assertEqual(publish_text(text), "- A kept\n- B\n- C\n")


class PublishLimitsTest(unittest.TestCase):
    def test_under_the_limits(self):
        self.assertEqual(publish_limit_errors("- Fix a crash (#1)\n"), [])

    def test_over_the_character_limit(self):
        [error] = publish_limit_errors("x" * 125_001)
        self.assertIn("1 over GitHub's 125,000-character limit", error)

    def test_over_the_reference_limit(self):
        [error] = publish_limit_errors("".join(f"- Fix (#{n})\n" for n in range(501)))
        self.assertIn("501 PR references", error)

    def test_references_in_code_dont_count(self):
        self.assertEqual(count_refs("- Fix `#1` (#2)\n```\n#3\n```\n"), 1)

    def test_area_sizes(self):
        text = "# Bug Fixes\n\n## Dynamo\n\n- a\n\n## Inductor\n\n- bb\n\n# Performance\n\n## Dynamo\n\n- c\n"
        self.assertEqual(area_sizes(text), {"Dynamo": 16 + 15, "Inductor": 19})


class WriteOutputTest(unittest.TestCase):
    def render(self, per_category_commits):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "final.md")
            with contextlib.redirect_stdout(io.StringIO()):
                write_output(per_category_commits, path, version="9.9.0")
            with open(path) as f:
                return f.read()

    def test_docs_and_not_user_facing_are_not_published(self):
        text = self.render({
            "bug fixes": {"python_frontend": [f"Fix a crash ({link(1)})\n"]},
            "docs": {"python_frontend": [f"Fix a docstring ({link(2)})\n"]},
            "not user facing": {"python_frontend": [f"Refactor ({link(3)})\n"]},
        })
        self.assertIn("- Fix a crash", text)
        self.assertNotIn("Documentation", text)
        self.assertNotIn("docstring", text)
        self.assertNotIn("Refactor", text)


if __name__ == "__main__":
    unittest.main()
