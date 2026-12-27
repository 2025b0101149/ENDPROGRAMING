import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from cpstudy import core


class CoreTests(unittest.TestCase):
    def test_local_tutor(self):
        with patch.dict("os.environ", {"CPSTUDY_PROVIDER": "ollama", "CPSTUDY_LOCAL_MODEL": "test:3b"}), \
             patch.object(core, "local_models", return_value=["test:3b"]), \
             patch.object(core, "ollama_request", return_value={"message": {"content": "A hint"}}) as request:
            self.assertEqual(core.tutor("Sum", "Hint 1"), "A hint")
            self.assertEqual(request.call_args.args[0], "/api/chat")

    def test_missing_local_model(self):
        with patch.dict("os.environ", {"CPSTUDY_PROVIDER": "ollama", "CPSTUDY_LOCAL_MODEL": "missing"}), \
             patch.object(core, "local_models", return_value=[]):
            with self.assertRaises(ValueError):
                core.tutor("Sum", "Hint 1")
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
