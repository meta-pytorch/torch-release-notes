import contextlib
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
with contextlib.redirect_stdout(io.StringIO()):
    from review_issue import areas_table, new_body, reminder


def row(area, status, owners=("alice",)):
    return {"area": area, "status": status, "path": f"9.9.0/{status}/result_{area}.md",
            "review_comments": 1, "bc_entries": 0, "owners": list(owners)}


class ReviewIssueTest(unittest.TestCase):
    def test_table_has_no_status(self):
        table = areas_table([row("cuda", "done"), row("mps", "todo")])
        self.assertTrue(table.startswith("| Area | REVIEW comments | BC-breaking and deprecation entries | Suggested owners |\n"))
        self.assertNotIn("reviewed", table)
        self.assertIn("| [`cuda`](https://github.com/meta-pytorch/torch-release-notes/blob/main/9.9.0/done/result_cuda.md) | 1 | 0 | @alice |", table)

    def test_body_says_the_table_is_a_snapshot(self):
        template = Path(__file__).resolve().parent.parent / ".claude/skills/draft-release-notes/templates/review-issue.md"
        body = new_body("9.9.0", [row("cuda", "todo")], "Friday", "", template)
        self.assertIn("aren't kept up to date", body)
        self.assertIn("(https://github.com/meta-pytorch/torch-release-notes/tree/main/9.9.0/done)", body)
        self.assertNotIn("<", body.replace("<!--", ""))

    def test_area_names_are_url_quoted(self):
        table = areas_table([row("distributed (c10d)", "todo")])
        self.assertIn("todo/result_distributed%20%28c10d%29.md", table)

    def test_reminder_tags_only_unreviewed_owners(self):
        text = reminder([row("cuda", "todo", ["alice"]), row("mps", "done", ["bob"])], "Friday")
        self.assertIn("@alice", text)
        self.assertNotIn("@bob", text)


if __name__ == "__main__":
    unittest.main()
