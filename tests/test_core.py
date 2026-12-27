import tempfile
import unittest
from pathlib import Path
from cpstudy import core


class CoreTests(unittest.TestCase):
    def test_filter(self):
        items = [{"name": "Water Graph", "contestId": 123, "index": "A", "tags": ["graphs"]},
                 {"name": "Sum", "contestId": 456, "index": "B", "tags": ["math"]}]
        self.assertEqual(core.filter_problems(items, "123", "graph"), items[:1])
        self.assertEqual(core.filter_problems(items, "sum", "graph"), [])
        self.assertEqual(core.cf_url(items[0]), "https://codeforces.com/problemset/problem/123/A")

    def test_python(self):
        result = core.run_program("a,b=map(int,input().split()); print(a+b)", "Python", "2 3\n")
        self.assertIn("Exit code: 0", result)
        self.assertTrue(result.rstrip().endswith("5"))

    def test_progress(self):
        with tempfile.TemporaryDirectory() as folder:
            progress = core.Progress(Path(folder) / "test.db")
            progress.save("Sum", "Math", "Solved", "Notes")
            self.assertEqual(progress.rows()[0][:3], ("Sum", "Math", "Solved"))

    def test_reject_unsupported_link(self):
        with self.assertRaises(ValueError):
            core.read_link("https://example.com/problem")

    def test_language(self):
        with self.assertRaises(ValueError):
            core.run_program("", "unknown")


if __name__ == "__main__":
    unittest.main()
