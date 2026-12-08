import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from suggest_owners import LabelGroup, parse_ownership, Rule, glob_to_regex, suggest  # noqa: E402

WORKSHEET = """# Release notes worksheet rocm

## ROCm
### bug fixes
- Fix a ROCm GEMM ([#1](https://github.com/pytorch/pytorch/pull/1))
- Fix a ROCm reduction ([#2](https://github.com/pytorch/pytorch/pull/2))
### not user facing
- CI change ([#3](https://github.com/pytorch/pytorch/pull/3))
"""


def commit(files, approver):
    return {"files_changed": files, "accepter_1": approver, "accepter_2": "None", "accepter_3": "None"}


class SuggestOwnersTest(unittest.TestCase):
    def test_label_owners_beat_owners_of_shared_files(self):
        with tempfile.TemporaryDirectory() as d:
            version = Path(d) / "9.9.0"
            (version / "todo").mkdir(parents=True)
            (version / "todo/result_rocm.md").write_text(WORKSHEET)
            rules = [Rule(glob_to_regex("/aten/src/ATen/native/cuda/"), ("cudaowner",)),
                     Rule(glob_to_regex("/.ci/"), ("cieowner",))]
            commits = {
                "1": commit("aten/src/ATen/native/cuda/Blas.cpp", "rocmlead"),
                "2": commit("aten/src/ATen/native/cuda/Reduce.cu", "rocmlead"),
                "3": commit(".ci/docker/build.sh", "someone"),
            }
            labels = {"1": {"module: rocm"}, "2": {"module: rocm"}, "3": {"module: ci"}}
            groups = [LabelGroup(frozenset({"module: rocm"}), ("rocmlead", "rocmowner"))]
            [result] = suggest(version, rules, commits, 3, labels, groups)
        self.assertEqual(result["prs"], 2)  # the not-user-facing PR doesn't count
        self.assertEqual([o["handle"] for o in result["owners"]], ["rocmlead", "rocmowner", "cudaowner"])

    def test_parse_ownership_keeps_groups_with_owners(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "OWNERSHIP.yaml"
            path.write_text(
                'label_parents:\n  "module: hipify": "module: rocm"\nownership:\n'
                '  - name: rocm\n    labels: ["module: rocm"]\n    owners: [jeffdaily, jithunnair-amd]\n'
                '    paths:\n      - /aten/src/ATen/hip/\n'
                '  - name: compiled_autograd\n    labels: ["module: compiled autograd"]\n    owners: []\n'
            )
            groups = parse_ownership(path)
        self.assertEqual(groups, [LabelGroup(frozenset({"module: rocm"}), ("jeffdaily", "jithunnair-amd"))])


if __name__ == "__main__":
    unittest.main()
