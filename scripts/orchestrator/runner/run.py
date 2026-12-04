#!/usr/bin/env python3
"""Launch an orchestrated feature run unattended, with a run-scoped permission profile and a cost cap.

Usage:
  run.py --feature orders --stage plan --request "natural-language feature request"
  run.py --feature orders --stage implement --base-ref <git sha before implement>
  run.py --feature orders --stage archive [--archive-choices '{"specs":"sync"}']
  options: --budget-usd N (default 20)  --model NAME  --dry-run  --no-profile  --archive-choices JSON

Why a launcher: permission rules passed with `--settings` apply to this launch only, so the read-only zones are enforced by
declarative deny rules for the run without blocking your own sessions (deny rules are evaluated before hooks and hold in every
permission mode, subagents included). For archive stage only, the broad `openspec/specs/**` deny is omitted so the archive skill
can sync; the PreToolUse guard still restricts that exception to the approved delta targets and sync marker. `--permission-mode
dontAsk` makes everything not explicitly allowed fail instead of prompting, and `--max-budget-usd` caps the spend.

Deny rules cover the editing tools and the common shell commands; they do not cover an arbitrary script that writes a file, so
the guard hook (scripts/orchestrator/guard/guard.py) and the RO-1 content-hash gate stay as the second and third layer.

The `claude -p --output-format json` result (cost, tokens per model, turns, permission denials) is saved as
`.orchestrator/run-result-<stage>.json` under the active change; after a successful archive move, the archive-stage result is saved under the moved archive directory so the runner never recreates an active change folder. `scripts/benchmark/collect.py` reads these files.
Standard library only. Run with `python3 -I`.
"""
import argparse
import glob
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))

spec = importlib.util.spec_from_file_location("guard", os.path.join(HERE, "..", "guard", "guard.py"))
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)

# Allowed on top of the file tools; anything else is denied under dontAsk. Extend from permission_denials in a run result.
ALLOWED_BASH = [
    "python3 -I scripts/orchestrator/gates/*", "python3 -I scripts/orchestrator/guard/*",
    "python3 -I scripts/orchestrator/maintenance/*", "python3 -I scripts/orchestrator/runner/*", "./gradlew *", "openspec *",
    "git diff *", "git status*", "git log *", "git show *", "git ls-files*", "git rev-parse *", "git add *", "git commit *",
    "ls *", "cat *", "grep *", "find *", "jq *", "head *", "tail *", "wc *", "echo *", "mkdir *", "rm *", "cd *", "sed -n *", "touch *",
]
# The part of .claude/ that is read-only; .claude/orchestrator-active must stay writable (the coordinator creates and removes it).
CLAUDE_READONLY = ["agents", "skills", "workflows", "commands"]


def profile(root=ROOT, archive_stage=False):
    root = root.rstrip("/").lstrip("/")  # the rules anchor absolute paths as //<path>, without the leading slash
    deny = []
    for zone in guard.READONLY_ZONES:
        # The archive skill may sync main specs only in archive stage. The PreToolUse hook
        # still limits writes to the approved change's delta targets and human sync marker.
        if archive_stage and zone == "openspec/specs/":
            continue
        if zone == ".claude/":
            deny += [f"Edit(//{root}/.claude/{d}/**)" for d in CLAUDE_READONLY]
            deny += [f"Edit(//{root}/.claude/settings.json)", f"Edit(//{root}/.claude/settings.local.json)"]
        elif zone.endswith("/"):
            deny.append(f"Edit(//{root}/{zone}**)")
        else:
            deny.append(f"Edit(//{root}/{zone})")
    deny += [f"Edit(//{root}/{z}**)" for z in guard.EXTRA_BLOCKED]
    deny += ["Bash(openspec archive *)", "Bash(openspec archive)", "Bash(git push *)", "Bash(git push)",
             "Bash(git reset *)", "Bash(git clean *)", "Bash(git checkout *)", "Bash(git restore *)"]
    allowed_bash = ALLOWED_BASH + (["mv *"] if archive_stage else [])
    allow = ["Read", "Glob", "Grep", "Edit", "Write", "Skill", "Agent", "Workflow(openspec-feature)"] + [f"Bash({c})" for c in allowed_bash]
    return {"permissions": {"allow": allow, "deny": deny}}


def archive_dirs(root, change):
    archive_root = os.path.join(root, "openspec/changes/archive")
    if not os.path.isdir(archive_root):
        return set()
    return {
        path for path in glob.glob(os.path.join(archive_root, "*"))
        if os.path.isdir(path) and (os.path.basename(path) == change or os.path.basename(path).endswith("-" + change))
    }


def result_change_dir(root, change, stage, archives_before):
    active = os.path.join(root, "openspec/changes", change)
    if stage != "archive":
        return active
    new_archives = archive_dirs(root, change) - archives_before
    if not os.path.isdir(active) and len(new_archives) == 1:
        return next(iter(new_archives))
    if os.path.isdir(active):
        return active
    if len(new_archives) == 1:
        return next(iter(new_archives))
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--feature", required=True)
    ap.add_argument("--stage", required=True, choices=["plan", "implement", "archive"])
    ap.add_argument("--request", help="feature request text (stage plan)")
    ap.add_argument("--base-ref", help="git sha captured before implement")
    ap.add_argument("--budget-usd", type=float, default=20.0)
    ap.add_argument("--model", default=None)
    ap.add_argument("--dry-run", action="store_true", help="print the command and the profile, do not run")
    ap.add_argument("--no-profile", action="store_true", help="do not pass the run-scoped permission profile (not recommended)")
    ap.add_argument("--archive-choices", help="JSON object of explicit archive skill responses when stage is archive")
    a = ap.parse_args()

    if not re.fullmatch(r"[a-z][a-z0-9]*", a.feature):
        sys.exit("run: --feature must be lowercase letters and digits")
    if a.stage == "plan" and not a.request:
        sys.exit("run: --request is required for stage plan")
    change = f"add-{a.feature}-feature"
    archive_choices = None
    if a.archive_choices is not None:
        if a.stage != "archive":
            sys.exit("run: --archive-choices is only valid with --stage archive")
        try:
            archive_choices = json.loads(a.archive_choices)
        except ValueError as exc:
            sys.exit(f"run: --archive-choices must be valid JSON ({exc})")
        if not isinstance(archive_choices, dict):
            sys.exit("run: --archive-choices must be a JSON object")

    wf_args = {"feature": a.feature, "stage": a.stage}
    if a.request:
        wf_args["request"] = a.request
    if a.base_ref:
        wf_args["baseRef"] = a.base_ref
    if archive_choices is not None:
        wf_args["archiveChoices"] = archive_choices
    archives_before = archive_dirs(ROOT, change) if a.stage == "archive" else set()
    prompt = ("Run the Workflow named openspec-feature with exactly these args (a JSON object, not a string): "
              f"{json.dumps(wf_args)}. Do nothing else. When it finishes, report its returned status and reason.")

    prof = profile(archive_stage=a.stage == "archive")
    cmd = ["claude", "-p", "--permission-mode", "dontAsk", "--max-budget-usd", str(a.budget_usd), "--output-format", "json"]
    if not a.no_profile:
        cmd += ["--settings", json.dumps(prof)]
    if a.model:
        cmd += ["--model", a.model]
    cmd.append(prompt)
    env = dict(os.environ, CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS="0")  # a workflow outlives the default 10-minute idle wait; the budget caps it

    if a.dry_run:
        shown = [c if not c.startswith("{") else f"<profile: {len(prof['permissions']['allow'])} allow, {len(prof['permissions']['deny'])} deny rules>" for c in cmd]
        print("cwd:", ROOT)
        print("env: CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0")
        print("command:", " ".join(shlex_quote(c) for c in shown))
        print("\nargs:", json.dumps(wf_args))
        print("\ndeny rules:\n  " + "\n  ".join(prof["permissions"]["deny"]))
        return 0

    # Nothing may be written into the change folder before the run: `openspec new change` refuses an existing folder (stage plan).
    out = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    result_dir = result_change_dir(ROOT, change, a.stage, archives_before)
    if result_dir:
        orch = os.path.join(result_dir, ".orchestrator")
    else:
        orch = os.path.join(tempfile.gettempdir(), "openspec-orchestrator-results", change, ".orchestrator")
    os.makedirs(orch, exist_ok=True)
    with open(os.path.join(orch, "run.settings.json"), "w", encoding="utf-8") as f:
        json.dump(prof, f, indent=1)  # an audit copy of what this run was allowed to do
    result_path = os.path.join(orch, f"run-result-{a.stage}.json")
    with open(result_path, "w", encoding="utf-8") as f:
        f.write(out.stdout)
    try:
        d = json.loads(out.stdout)
    except ValueError:
        sys.stderr.write(out.stderr[-1500:] or out.stdout[-1500:])
        sys.exit(f"run: claude did not return JSON (exit {out.returncode}); raw output saved to {result_path}")
    denials = d.get("permission_denials", [])
    print(f"stage {a.stage}: {d.get('subtype')} | turns {d.get('num_turns')} | cost ${d.get('total_cost_usd', 0):.2f} | "
          f"{round((d.get('duration_ms') or 0) / 1000)}s | permission denials {len(denials)}")
    for x in denials[:10]:
        print("  denied:", x.get("tool_name"), json.dumps(x.get("tool_input"))[:120])
    print("result:", str(d.get("result"))[:600])
    print("saved:", os.path.relpath(result_path, ROOT))
    return 1 if d.get("is_error") else 0


def shlex_quote(s):
    import shlex
    return shlex.quote(s)


if __name__ == "__main__":
    sys.exit(main())
