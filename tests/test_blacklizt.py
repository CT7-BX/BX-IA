import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import blacklizt_local as agent


class PathSafetyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.patch = patch.object(agent, "ROOT", self.root)
        self.patch.start()

    def tearDown(self):
        self.patch.stop()
        self.tmp.cleanup()

    def test_blocks_parent_traversal(self):
        with self.assertRaises(ValueError):
            agent.safe_path("../outside.txt")

    def test_blocks_git_and_env_paths(self):
        for name in (".git/config", ".env", ".env.local"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                agent.safe_path(name)

    def test_write_file_blocks_github_and_memory(self):
        with self.assertRaises(ValueError):
            agent.write_file(".github/workflows/x.yml", "x", True)
        with self.assertRaises(ValueError):
            agent.write_file("memory.md", "x", True)

    def test_read_file_limit(self):
        p = self.root / "large.txt"
        p.write_bytes(b"x" * (agent.MAX_READ + 1))
        with self.assertRaises(ValueError):
            agent.read_file("large.txt")

    def test_remember_deduplicates(self):
        agent.remember("Prefer respostas diretas", True)
        agent.remember("Prefer respostas diretas", True)
        content = (self.root / "memory.md").read_text(encoding="utf-8")
        self.assertEqual(content.count("Prefer respostas diretas"), 1)

    def test_remember_enforces_limit(self):
        with self.assertRaises(ValueError):
            agent.remember("x" * agent.MAX_MEMORY, True)

    def test_list_files_hides_git_and_env(self):
        (self.root / ".git").mkdir()
        (self.root / ".git" / "secret").write_text("x")
        (self.root / ".env.local").write_text("x")
        (self.root / "ok.txt").write_text("ok")
        result = agent.list_files()
        self.assertEqual(result, ["ok.txt"])


if __name__ == "__main__":
    unittest.main()
