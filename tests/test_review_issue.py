import contextlib
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
with contextlib.redirect_stdout(io.StringIO()):
    from review_issue import areas_table


def row(area, status, owners=("alice",)):
    return {"area": area, "status": status, "path": f"9.9.0/{status}/result_{area}.md",
            "review_comments": 1, "bc_entries": 0, "owners": list(owners)}


class ReviewIssueTest(unittest.TestCase):
    def test_area_names_are_url_quoted(self):
        table = areas_table([row("distributed (c10d)", "todo")])
        self.assertIn("todo/result_distributed%20%28c10d%29.md", table)


if __name__ == "__main__":
    unittest.main()
