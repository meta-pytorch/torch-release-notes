import contextlib
import io
import unittest

with contextlib.redirect_stdout(io.StringIO()):
    from merge import cap_pr_links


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


if __name__ == "__main__":
    unittest.main()
