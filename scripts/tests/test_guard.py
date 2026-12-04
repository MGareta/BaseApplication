"""Unit tests for scripts/orchestrator/guard/guard.py and its shell wrapper. Run: python3 -I scripts/tests/test_guard.py"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "orchestrator")
spec = importlib.util.spec_from_file_location("guard", os.path.join(SCRIPTS, "guard", "guard.py"))
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)

CHANGE = "add-orders-feature"


def make_project(active=True, run_json=True):
    root = tempfile.mkdtemp()
    for d in ("core/data", "orders/data", "orders/presentation", "login/data", ".claude",
              f"openspec/changes/{CHANGE}/.orchestrator", f"openspec/changes/{CHANGE}/specs/orders",
              "openspec/specs/orders", "scripts/orchestrator"):
        os.makedirs(os.path.join(root, d), exist_ok=True)
    if active:
        with open(os.path.join(root, ".claude/orchestrator-active"), "w") as f:
            f.write(CHANGE + "\n")
    if run_json:
        with open(os.path.join(root, f"openspec/changes/{CHANGE}/.orchestrator/run.json"), "w") as f:
            json.dump({"change": CHANGE, "feature": "orders"}, f)
    with open(os.path.join(root, f"openspec/changes/{CHANGE}/specs/orders/spec.md"), "w") as f:
        f.write("## ADDED Requirements\n")
    os.symlink(os.path.join(root, "core"), os.path.join(root, "orders", "linkcore"))
    return root


def write_call(root, path, role=None, tool="Write"):
    d = {"tool_name": tool, "tool_input": {"file_path": path if os.path.isabs(path) else path}, "cwd": root}
    if role:
        d["agent_type"] = role
    return d


def bash_call(root, cmd, role=None):
    d = {"tool_name": "Bash", "tool_input": {"command": cmd}, "cwd": root}
    if role:
        d["agent_type"] = role
    return d


PRES = "orders/presentation/src/main/java/com/orders/presentation"
DATA = "orders/data/src/main/java/com/orders/data"


class GuardTests(unittest.TestCase):
    def setUp(self):
        self.root = make_project()

    def blocked(self, data):
        self.assertIsNotNone(guard.decide(data, self.root), f"expected BLOCK for {data}")

    def allowed(self, data):
        self.assertIsNone(guard.decide(data, self.root), f"expected ALLOW for {data}: {guard.decide(data, self.root)}")

    # ---- inert without a run
    def test_inert_without_marker(self):
        root = make_project(active=False)
        self.assertIsNone(guard.decide(write_call(root, "core/data/X.kt"), root))

    # ---- read-only zones, whoever asks
    def test_zones_blocked_for_everyone(self):
        for p in ("core/data/X.kt", "openwiki/index.md", ".claude/agents/a.md", "scripts/orchestrator/guard/guard.py", "scripts/benchmark/collect.py",
                  ".openwikiignore", "AGENTS.md", ".github/workflows/x.yml", "docs/orchestrator/reference/rubric.md", "build.gradle.kts",
                  "openspec/config.yaml", "openspec/specs", "openspec/specs/x/spec.md", "gradle/wrapper/x"):
            for role in (None, "feature-data", "feature-coordinator", "general-purpose"):
                self.blocked(write_call(self.root, p, role))

    def test_path_tricks_are_normalised(self):
        for p in ("orders/../core/data/X.kt", "./core/data/X.kt", "core//data/X.kt", "orders/../.claude/agents/a.md", "orders/linkcore/data/X.kt"):
            self.blocked(write_call(self.root, p))
            self.blocked(write_call(self.root, os.path.join(self.root, p)))

    def test_paths_outside_the_project_are_not_our_business(self):
        self.allowed(write_call(self.root, "/tmp/guard-test-outside.txt"))

    # ---- role ownership
    def test_viewmodel_owns_its_directories_only(self):
        r = "feature-presentation-viewmodel"
        self.allowed(write_call(self.root, f"{PRES}/viewModel/OrdersViewModel.kt", r))
        self.allowed(write_call(self.root, f"{PRES}/model/ui/OrderUiModel.kt", r))
        self.allowed(write_call(self.root, f"{PRES}/analytics/OrdersAnalytics.kt", r))
        self.blocked(write_call(self.root, f"{PRES}/view/OrderScreen.kt", r))
        self.blocked(write_call(self.root, f"{DATA}/manager/IOrdersManager.kt", r))
        self.blocked(write_call(self.root, "login/data/X.kt", r))

    def test_view_owns_view_navigation_di_and_its_destinations(self):
        r = "feature-presentation-view"
        for p in (f"{PRES}/view/OrderScreen.kt", f"{PRES}/navigation/OrderEntry.kt", f"{PRES}/di/OrdersNavigationModule.kt",
                  "common/navigation/src/main/java/com/common/navigation/destination/orders/OrderScreenNavDestination.kt"):
            self.allowed(write_call(self.root, p, r))
        self.blocked(write_call(self.root, f"{PRES}/viewModel/OrdersViewModel.kt", r))
        self.blocked(write_call(self.root, "common/navigation/src/main/java/com/common/navigation/destination/login/X.kt", r))

    def test_data_and_data_test_and_testing(self):
        self.allowed(write_call(self.root, f"{DATA}/api/OrdersApiService.kt", "feature-data"))
        self.allowed(write_call(self.root, f"{DATA}/model/dto/OrderDto.kt", "feature-data"))
        self.blocked(write_call(self.root, "orders/data/src/test/java/com/orders/data/T.kt", "feature-data"))
        self.allowed(write_call(self.root, "orders/data/src/test/java/com/orders/data/T.kt", "feature-data-test"))
        self.blocked(write_call(self.root, f"{DATA}/api/OrdersApiService.kt", "feature-data-test"))
        self.allowed(write_call(self.root, "orders/presentation/src/test/java/com/orders/presentation/OrderFeatureTest.kt", "feature-testing"))
        self.allowed(write_call(self.root, "orders/data/src/test/java/com/orders/data/fake/F.kt", "feature-testing"))
        self.blocked(write_call(self.root, "orders/data/src/test/java/com/orders/data/T.kt", "feature-testing"))

    def test_module_agent_owns_build_files_and_the_two_append_only_files(self):
        r = "feature-module"
        for p in ("orders/data/build.gradle.kts", "orders/presentation/src/main/AndroidManifest.xml", "settings.gradle.kts", "app/build.gradle.kts"):
            self.allowed(write_call(self.root, p, r))
        self.blocked(write_call(self.root, f"{DATA}/api/OrdersApiService.kt", r))

    def test_builders_can_tick_tasks_and_file_requests(self):
        for r in ("feature-data", "feature-presentation-view", "feature-testing"):
            self.allowed(write_call(self.root, f"openspec/changes/{CHANGE}/tasks.md", r))
            self.allowed(write_call(self.root, f"openspec/changes/{CHANGE}/.orchestrator/requests/spec-change-1.md", r))
            self.blocked(write_call(self.root, f"openspec/changes/{CHANGE}/proposal.md", r))

    def test_evaluators_write_only_verdicts(self):
        for r in ("feature-data-eval", "feature-module-eval", "feature-presentation-eval"):
            self.allowed(write_call(self.root, f"openspec/changes/{CHANGE}/.orchestrator/verdicts/x-1.json", r))
            self.blocked(write_call(self.root, f"{DATA}/api/OrdersApiService.kt", r))
            self.blocked(write_call(self.root, f"openspec/changes/{CHANGE}/tasks.md", r))
        self.allowed(write_call(self.root, f"openspec/changes/{CHANGE}/.orchestrator/handoff/data-api-surface.json", "feature-data-eval"))
        self.blocked(write_call(self.root, f"openspec/changes/{CHANGE}/.orchestrator/handoff/data-api-surface.json", "feature-presentation-eval"))

    def test_coordinator_owns_the_change_folder_not_specs(self):
        self.allowed(write_call(self.root, f"openspec/changes/{CHANGE}/design.md", "feature-coordinator"))
        self.blocked(write_call(self.root, "openspec/specs/x/spec.md", "feature-coordinator"))
        self.blocked(write_call(self.root, f"{DATA}/api/OrdersApiService.kt", "feature-coordinator"))

    def test_unknown_agents_and_main_thread_get_only_the_global_zones(self):
        self.allowed(write_call(self.root, f"{DATA}/api/OrdersApiService.kt", "general-purpose"))
        self.allowed(write_call(self.root, f"{DATA}/api/OrdersApiService.kt"))

    def test_marker_may_be_rewritten_only_by_the_coordinator_or_main_thread(self):
        self.allowed(write_call(self.root, ".claude/orchestrator-active", "feature-coordinator"))
        self.allowed(write_call(self.root, ".claude/orchestrator-active"))
        self.blocked(write_call(self.root, ".claude/orchestrator-active", "feature-data"))

    def test_feature_comes_from_the_change_id_when_run_json_is_missing(self):
        root = make_project(run_json=False)
        self.assertIsNone(guard.decide(write_call(root, f"{DATA}/api/A.kt", "feature-data"), root))
        self.assertIsNotNone(guard.decide(write_call(root, f"{PRES}/view/A.kt", "feature-data"), root))

    # ---- Bash
    def test_bash_global_rules(self):
        for cmd in ("git push origin main", "git checkout -- core/data", "git restore core", "git reset --hard", "git clean -fd",
                    "cp /tmp/x core/data/Y.kt", "mv core/data/A.kt /tmp/a", "rm -rf core/data", "sed -i 's/a/b/' core/data/A.kt",
                    "echo x > core/data/A.kt", "echo x >> scripts/orchestrator/guard/guard.py", "tee .openwikiignore < /tmp/x",
                    "cd orders && cp /tmp/x ../core/data/A.kt", "openspec archive add-orders-feature --yes"):
            self.blocked(bash_call(self.root, cmd))

    def test_bash_reading_a_zone_is_fine(self):
        for cmd in ("cp core/data/A.kt /tmp/a", "cat core/data/A.kt", "grep -r foo core", "git diff -- core", "ls openwiki",
                    "echo x > /dev/null", "./gradlew :orders:data:test 2>&1", "git status", "python3 -I scripts/orchestrator/maintenance/lint-kit.py"):
            self.allowed(bash_call(self.root, cmd))

    def test_archive_approval_markers_are_human_only(self):
        for name in ("archive-approved", "archive-sync-approved"):
            path = f"openspec/changes/{CHANGE}/.orchestrator/{name}"
            self.blocked(write_call(self.root, path, "feature-coordinator"))
            self.allowed(write_call(self.root, path))
            self.blocked(bash_call(self.root, f"touch {path}", "feature-coordinator"))
            self.allowed(bash_call(self.root, f"touch {path}"))

    def test_direct_archive_cli_is_disabled_even_with_approval(self):
        with open(os.path.join(self.root, f"openspec/changes/{CHANGE}/.orchestrator/archive-approved"), "w") as f:
            f.write("ok")
        self.blocked(bash_call(self.root, f"openspec archive {CHANGE} --yes", "feature-coordinator"))
        self.blocked(bash_call(self.root, f"/usr/local/bin/openspec archive {CHANGE} --yes", "feature-coordinator"))

    def test_archive_skill_move_requires_approval_and_canonical_target(self):
        destination = f"openspec/changes/archive/2026-03-01-{CHANGE}"
        command = f"mv openspec/changes/{CHANGE} {destination}"
        self.blocked(bash_call(self.root, command, "feature-coordinator"))
        self.blocked(bash_call(self.root, "mkdir -p openspec/changes/archive", "feature-coordinator"))
        with open(os.path.join(self.root, f"openspec/changes/{CHANGE}/.orchestrator/archive-approved"), "w") as f:
            f.write("ok")
        self.allowed(bash_call(self.root, "mkdir -p openspec/changes/archive", "feature-coordinator"))
        self.allowed(bash_call(self.root, command, "feature-coordinator"))
        self.blocked(bash_call(self.root, command, "feature-data"))
        self.blocked(bash_call(self.root, f"mv openspec/changes/{CHANGE} openspec/changes/archive/not-the-change", "feature-coordinator"))
        self.blocked(bash_call(self.root, f"rm -rf openspec/changes/{CHANGE}", "feature-coordinator"))
        os.makedirs(os.path.join(self.root, destination))
        self.blocked(bash_call(self.root, command, "feature-coordinator"))

    def test_archive_sync_is_limited_to_human_approved_delta_targets(self):
        target = "openspec/specs/orders/spec.md"
        self.blocked(write_call(self.root, target, "feature-coordinator"))
        with open(os.path.join(self.root, f"openspec/changes/{CHANGE}/.orchestrator/archive-approved"), "w") as f:
            f.write("ok")
        self.blocked(write_call(self.root, target, "feature-coordinator"))
        sync_marker = os.path.join(self.root, f"openspec/changes/{CHANGE}/.orchestrator/archive-sync-approved")
        with open(sync_marker, "w") as f:
            f.write("not sync\n")
        self.blocked(write_call(self.root, target, "feature-coordinator"))
        with open(sync_marker, "w") as f:
            f.write("sync\n")
        self.allowed(write_call(self.root, target, "feature-coordinator"))
        self.blocked(write_call(self.root, "openspec/specs/login/spec.md", "feature-coordinator"))
        self.blocked(write_call(self.root, target, "feature-data"))
        self.blocked(write_call(self.root, f"openspec/changes/{CHANGE}/.orchestrator/archive-sync-approved", "feature-coordinator"))
        self.allowed(bash_call(self.root, "mkdir -p openspec/specs/orders", "feature-coordinator"))
        self.blocked(bash_call(self.root, "mkdir -p openspec/specs/login", "feature-coordinator"))
        self.allowed(bash_call(self.root, "rm openspec/specs/orders/spec.md", "feature-coordinator"))
        self.blocked(bash_call(self.root, "mv openspec/specs/orders/spec.md /tmp/spec.md", "feature-coordinator"))

    def test_evaluators_get_a_read_only_bash(self):
        r = "feature-presentation-eval"
        for cmd in ("python3 -I scripts/orchestrator/gates/eval-mechanical.py --change x --feature orders --gate G2 --gradle",
                    "./gradlew :orders:presentation:compileDebugKotlin", "git diff --name-status HEAD -- orders", "git diff HEAD | grep -c foo",
                    "grep -rnE 'class' orders/presentation", "openspec show add-orders-feature --json", "cat a | jq .x", "ls orders && cd orders && pwd"):
            self.allowed(bash_call(self.root, cmd, r))
        for cmd in ("rm orders/data/A.kt", "cp a b", "sed -i s/a/b/ orders/A.kt", "echo hi > orders/A.kt", "git commit -am x", "git add -A",
                    "python3 -c 'print(1)'", "touch orders/x", "find . -delete", "curl http://x", "npm install", "mkdir orders/x"):
            self.blocked(bash_call(self.root, cmd, r))

    def test_builders_keep_a_normal_bash(self):
        for cmd in ("./gradlew :orders:data:compileDebugKotlin", "mkdir -p orders/data/src/main", "cp /tmp/t orders/data/src/main/A.kt", "git add -A", "git commit -m x"):
            self.allowed(bash_call(self.root, cmd, "feature-data"))

    def test_unparseable_commands_are_blocked(self):
        self.blocked(bash_call(self.root, "echo 'unterminated"))


class WrapperTests(unittest.TestCase):
    def run_wrapper(self, root, stdin, env_extra=None):
        env = dict(os.environ, CLAUDE_PROJECT_DIR=root)
        env.update(env_extra or {})
        return subprocess.run(["bash", os.path.join(SCRIPTS, "guard", "guard-paths.sh")], input=stdin, capture_output=True, text=True, env=env)

    def test_exit_codes(self):
        root = make_project()
        ok = self.run_wrapper(root, json.dumps(write_call(root, "orders/data/src/main/java/com/orders/data/api/A.kt", "feature-data")))
        self.assertEqual(ok.returncode, 0, ok.stderr)
        no = self.run_wrapper(root, json.dumps(write_call(root, "core/data/X.kt")))
        self.assertEqual(no.returncode, 2)
        self.assertIn("orchestrator guard", no.stderr)

    def test_fail_closed_on_garbage_input(self):
        root = make_project()
        self.assertEqual(self.run_wrapper(root, "this is not json").returncode, 2)
        self.assertEqual(self.run_wrapper(root, "").returncode, 2)

    def test_inert_without_a_run(self):
        root = make_project(active=False)
        self.assertEqual(self.run_wrapper(root, "garbage").returncode, 0)

    def test_fail_closed_without_python(self):
        root = make_project()
        bindir = tempfile.mkdtemp()
        os.symlink(subprocess.run(["which", "bash"], capture_output=True, text=True).stdout.strip(), os.path.join(bindir, "bash"))
        r = subprocess.run([os.path.join(bindir, "bash"), os.path.join(SCRIPTS, "guard", "guard-paths.sh")], input="{}", capture_output=True, text=True,
                           env={"PATH": bindir, "CLAUDE_PROJECT_DIR": root})
        self.assertEqual(r.returncode, 2)
        self.assertIn("python3 is required", r.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=1)
