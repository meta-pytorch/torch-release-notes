import contextlib
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
with contextlib.redirect_stdout(io.StringIO()):
    from review_issue import areas_table, reminder, updated_body


def row(area, status, owners=("alice",)):
    return {"area": area, "status": status, "path": f"9.9.0/{status}/result_{area}.md",
            "review_comments": 1, "bc_entries": 0, "owners": list(owners)}


class ReviewIssueTest(unittest.TestCase):
    def test_update_replaces_only_the_areas_section(self):
        live = "Intro\n\n## Areas\n\nold table\n\n## Audit items\n\n- [x] @bob: done\n"
        body = updated_body(live, [row("cuda", "done")])
        self.assertTrue(body.startswith("Intro\n\n## Areas\n"))
        self.assertNotIn("old table", body)
        self.assertIn("| reviewed |", body)
        self.assertTrue(body.endswith("## Audit items\n\n- [x] @bob: done\n"))

    def test_area_names_are_url_quoted(self):
        table = areas_table([row("distributed (c10d)", "todo")])
        self.assertIn("todo/result_distributed%20%28c10d%29.md", table)
        self.assertIn("0 of 1 areas reviewed.", table)

    def test_reminder_tags_only_unreviewed_owners(self):
        text = reminder([row("cuda", "todo", ["alice"]), row("mps", "done", ["bob"])], "Friday")
        self.assertIn("@alice", text)
        self.assertNotIn("@bob", text)


if __name__ == "__main__":
    unittest.main()
