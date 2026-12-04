"""Tests for the unattended workflow runner's archive profile and result placement."""
import importlib.util
import os
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
RUNNER_PATH = os.path.join(HERE, "..", "orchestrator", "runner", "run.py")
spec = importlib.util.spec_from_file_location("orchestrator_runner", RUNNER_PATH)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class RunnerTests(unittest.TestCase):
    def test_only_archive_stage_omits_the_specs_deny_and_allows_mv(self):
        normal = runner.profile("/tmp/base-app", archive_stage=False)["permissions"]
        archive = runner.profile("/tmp/base-app", archive_stage=True)["permissions"]
        specs_deny = lambda permissions: any("openspec/specs/**" in rule for rule in permissions["deny"])
        self.assertTrue(specs_deny(normal))
        self.assertFalse(specs_deny(archive))
        self.assertNotIn("Bash(mv *)", normal["allow"])
        self.assertIn("Bash(mv *)", archive["allow"])
        self.assertIn("Bash(openspec archive *)", archive["deny"])

    def test_archive_run_results_follow_the_moved_change(self):
        with tempfile.TemporaryDirectory() as root:
            change = "add-orders-feature"
            active = os.path.join(root, "openspec/changes", change)
            os.makedirs(os.path.join(active, ".orchestrator"))
            before = runner.archive_dirs(root, change)
            archived = os.path.join(root, "openspec/changes/archive", f"2026-03-01-{change}")
            os.makedirs(os.path.dirname(archived), exist_ok=True)
            os.rename(active, archived)
            self.assertEqual(archived, runner.result_change_dir(root, change, "archive", before))
            self.assertFalse(os.path.exists(active))

    def test_paused_archive_run_keeps_results_under_active_change(self):
        with tempfile.TemporaryDirectory() as root:
            change = "add-orders-feature"
            active = os.path.join(root, "openspec/changes", change)
            os.makedirs(active)
            before = runner.archive_dirs(root, change)
            self.assertEqual(active, runner.result_change_dir(root, change, "archive", before))
            self.assertTrue(os.path.isdir(active))

    def test_missing_active_and_new_archive_returns_no_repo_path(self):
        with tempfile.TemporaryDirectory() as root:
            self.assertIsNone(runner.result_change_dir(root, "add-orders-feature", "archive", set()))


if __name__ == "__main__":
    unittest.main(verbosity=2)
