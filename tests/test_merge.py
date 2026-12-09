import contextlib
import io
import os
import tempfile
import unittest

with contextlib.redirect_stdout(io.StringIO()):
    from merge import cap_pr_links, publish_text, write_output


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
