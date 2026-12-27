import importlib.util
import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("blacklizt_local", ROOT / "blacklizt_local.py")
agent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(agent)

class PathSafetyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.old_root = agent.ROOT
        agent.ROOT = pathlib.Path(self.temp.name)

    def tearDown(self):
        agent.ROOT = self.old_root
        self.temp.cleanup()

    def test_allows_repo_file(self):
        self.assertEqual(agent.safe_path("notes.txt"), agent.ROOT / "notes.txt")

    def test_blocks_parent_traversal(self):
        with self.assertRaises(ValueError):
            agent.safe_path("../outside.txt")

    def test_blocks_git_and_env_reads(self):
        for path in (".git/config", ".env", "folder/.env.local"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                agent.safe_path(path)

    def test_blocks_github_workflow_writes(self):
        with self.assertRaises(ValueError):
            agent.safe_path(".github/workflows/blacklizt.yml", writing=True)

    def test_blocks_direct_memory_writes(self):
        with self.assertRaises(ValueError):
            agent.safe_path("memory.md", writing=True)

    def test_blocks_symlink_escape(self):
        outside = pathlib.Path(self.temp.name).parent / "blacklizt-outside-test"
        outside.write_text("blocked", encoding="utf-8")
        link = agent.ROOT / "escape"
        try:
            link.symlink_to(outside)
            with self.assertRaises(ValueError):
                agent.safe_path("escape")
        finally:
            outside.unlink(missing_ok=True)

if __name__ == "__main__":
    unittest.main()
