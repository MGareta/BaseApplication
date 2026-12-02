#!/usr/bin/env python3
"""PreToolUse guard for orchestrated feature runs (docs/orchestrator/reference/proposal.md section 10.4).

Active only while `.claude/orchestrator-active` exists (it holds the OpenSpec change id). Reads the hook JSON on stdin.
Exit 0 allows the tool call; exit 2 blocks it and shows stderr to the agent. Any internal error blocks (fail closed).

Three layers, all deterministic:
  1. Read-only zones: nobody edits core, the wiki, specs, root build files, the kit itself or the repository instruction files.
  2. Role ownership: hook input carries `agent_type` inside a subagent, so each builder may edit only the paths it owns
     (proposal section 6.1), and the evaluators may write only their verdict files.
  3. Bash: the obvious writes into read-only zones, destructive git commands, `git push`, an unapproved `openspec archive`;
     evaluators may run only read-only and gate commands.
Arbitrary interpreters (python -c, node -e) cannot be parsed reliably; the RO-1 gate in eval-mechanical (content hashes of
the read-only zones) is the backstop for those.

READONLY_ZONES and READONLY_EXEMPT are the single source for the guard and for eval-mechanical's RO-1 gate.
"""
import json
import os
import re
import shlex
import sys

READONLY_ZONES = (
    "core/", "openwiki/", "openspec/specs/", "gradle/", ".claude/", "docs/orchestrator/", "scripts/", ".github/",
    "openspec/config.yaml", "build.gradle.kts", "gradle.properties", ".openwikiignore", "AGENTS.md", "CLAUDE.md",
    "common/navigation/build.gradle.kts", "common/navigation/src/main/AndroidManifest.xml",
)
READONLY_EXEMPT = (".claude/orchestrator-active", ".DS_Store")
MARKER = ".claude/orchestrator-active"
EXTRA_BLOCKED = ()  # paths blocked in addition to the read-only zones

BUILDER_COMMON = (
    "openspec/changes/{id}/tasks.md",
    "openspec/changes/{id}/.orchestrator/requests/**",
)
ROLE_PATHS = {
    "feature-module": BUILDER_COMMON + (
        "{f}/data/build.gradle.kts", "{f}/presentation/build.gradle.kts",
        "{f}/data/src/main/AndroidManifest.xml", "{f}/presentation/src/main/AndroidManifest.xml",
        "{f}/data/.gitignore", "{f}/presentation/.gitignore",
        "{f}/data/consumer-rules.pro", "{f}/data/proguard-rules.pro",
        "{f}/presentation/consumer-rules.pro", "{f}/presentation/proguard-rules.pro",
        "settings.gradle.kts", "app/build.gradle.kts",
    ),
    "feature-data": BUILDER_COMMON + tuple(f"{{f}}/data/src/main/java/com/{{f}}/data/{d}/**" for d in ("api", "model", "manager", "repository", "di")),
    "feature-data-test": BUILDER_COMMON + ("{f}/data/src/test/**",),
    "feature-presentation-viewmodel": BUILDER_COMMON + tuple(f"{{f}}/presentation/src/main/java/com/{{f}}/presentation/{d}/**" for d in ("viewModel", "model/ui", "analytics")),
    "feature-presentation-view": BUILDER_COMMON + tuple(f"{{f}}/presentation/src/main/java/com/{{f}}/presentation/{d}/**" for d in ("view", "navigation", "di")) + (
        "common/navigation/src/main/java/com/common/navigation/destination/{f}/**",
    ),
    "feature-testing": BUILDER_COMMON + ("{f}/presentation/src/test/**", "{f}/data/src/test/java/com/{f}/data/fake/**"),
    "feature-data-eval": ("openspec/changes/{id}/.orchestrator/verdicts/**", "openspec/changes/{id}/.orchestrator/handoff/**"),
    "feature-module-eval": ("openspec/changes/{id}/.orchestrator/verdicts/**",),
    "feature-presentation-eval": ("openspec/changes/{id}/.orchestrator/verdicts/**",),
    "feature-coordinator": ("openspec/changes/{id}/**",),
}
EVAL_ROLES = {"feature-data-eval", "feature-module-eval", "feature-presentation-eval"}

# First word of each command segment an evaluator may run (it reviews; it never builds or edits).
EVAL_BASH_ALLOWED = {
    "python3", "./gradlew", "gradlew", "git", "openspec", "grep", "egrep", "rg", "cat", "ls", "head", "tail", "wc", "jq", "awk",
    "sort", "uniq", "cut", "tr", "find", "echo", "printf", "test", "[", "cd", "pwd", "true", "false", "which", "diff", "comm",
    "basename", "dirname", "sed", "stat", "file", "date",
}
EVAL_GIT_ALLOWED = {"diff", "log", "show", "status", "ls-files", "rev-parse", "blame", "grep", "cat-file", "name-rev", "describe"}
DESTRUCTIVE_GIT = {"checkout", "restore", "reset", "clean", "stash", "rm", "mv", "apply", "revert", "rebase", "merge", "cherry-pick", "am", "switch"}
OPERATORS = {"&&", "||", ";", "|", "&", "(", ")", "\n"}


def glob_match(pattern, path):
    rx = ""
    i = 0
    while i < len(pattern):
        if pattern.startswith("**", i):
            rx += ".*"
            i += 2
        elif pattern[i] == "*":
            rx += "[^/]*"
            i += 1
        else:
            rx += re.escape(pattern[i])
            i += 1
    return re.fullmatch(rx, path) is not None


def in_zone(rel):
    if rel in READONLY_EXEMPT or rel.endswith(".DS_Store"):
        return False
    return any(rel.startswith(z) if z.endswith("/") else rel == z for z in READONLY_ZONES + EXTRA_BLOCKED)


def relpath(root, cwd, p):
    """Repository-relative, with '..', './', '//' and symlinks resolved. A path outside the project returns '../...'."""
    base = os.path.realpath(root)
    if not os.path.isabs(p):
        p = os.path.join(cwd or base, p)
    return os.path.relpath(os.path.realpath(p), base).replace(os.sep, "/")


def feature_of(root, change_id):
    run = os.path.join(root, "openspec/changes", change_id, ".orchestrator", "run.json")
    try:
        with open(run, encoding="utf-8") as f:
            feature = json.load(f).get("feature")
        if feature:
            return feature
    except (OSError, ValueError):
        pass
    m = re.match(r"^add-(.+)-feature$", change_id)
    return m.group(1) if m else None


def segments(cmd):
    """Split a shell command into segments of tokens, on && || ; | and friends."""
    lex = shlex.shlex(cmd, posix=True, punctuation_chars=True)
    lex.whitespace_split = True
    out, cur = [], []
    for tok in lex:
        if tok in OPERATORS:
            if cur:
                out.append(cur)
            cur = []
        else:
            cur.append(tok)
    if cur:
        out.append(cur)
    return out


def redirect_targets(tokens):
    targets = []
    for i, t in enumerate(tokens):
        if re.fullmatch(r"\d*>>?", t) and i + 1 < len(tokens):
            targets.append(tokens[i + 1])
        else:
            m = re.fullmatch(r"\d*>>?(.+)", t)
            if m and not m.group(1).startswith("&"):
                targets.append(m.group(1))
    return [x for x in targets if x not in ("/dev/null",) and not x.startswith("&")]


def write_targets(seg):
    """Paths a command segment would write: redirect targets, plus the destinations of the commands that modify files."""
    name = os.path.basename(seg[0]) if seg[0] != "./gradlew" else seg[0]
    args = [t for t in seg[1:] if not t.startswith("-")]
    targets = list(redirect_targets(seg))
    if name in ("cp", "ln", "install", "rsync"):
        if args:
            targets.append(args[-1])  # the destination; the sources are only read
        for i, t in enumerate(seg[1:], 1):
            if t in ("-t", "--target-directory") and i + 1 < len(seg):
                targets.append(seg[i + 1])
    elif name in ("mv", "rm", "touch", "tee", "truncate", "dd", "chmod", "chown", "mkdir", "rmdir", "unlink", "patch"):
        targets += args  # mv and rm also remove their sources
    elif name in ("sed", "perl") and any(t.startswith("-i") or t == "-pi" for t in seg[1:]):
        targets += args
    return targets


def check_bash(cmd, role, root, cwd, change_id):
    """Return a block reason, or None."""
    try:
        segs = segments(cmd)
    except ValueError:
        return "cannot parse this shell command; keep it simple"
    if re.search(r"(^|[;&|\s])openspec\s+archive(\s|$)", cmd):
        if not os.path.isfile(os.path.join(root, "openspec/changes", change_id, ".orchestrator/archive-approved")):
            return "openspec archive needs human approval (.orchestrator/archive-approved missing)"
    cwds = [cwd]  # every directory a later segment might run in: the start directory plus each `cd` target
    for seg in segs:
        name = os.path.basename(seg[0]) if seg[0] != "./gradlew" else seg[0]
        if name == "cd" and len(seg) > 1:
            for base in list(cwds):
                cwds.append(os.path.normpath(seg[1] if os.path.isabs(seg[1]) else os.path.join(base, seg[1])))
            continue
        if name == "git":
            sub = next((t for t in seg[1:] if not t.startswith("-")), "")
            if sub == "push":
                return "git push is not allowed during a run"
            if sub in DESTRUCTIVE_GIT:
                return f"git {sub} can rewrite files and is not allowed during a run"
        for target in write_targets(seg):
            if target.startswith("/dev/") or re.fullmatch(r"\d+", target):
                continue
            for base in cwds:
                rel = relpath(root, base, target)
                if in_zone(rel):
                    return f"shell writes to a read-only zone are not allowed ({rel})"
    if role in EVAL_ROLES:
        for seg in segs:
            name = seg[0] if seg[0] == "./gradlew" else os.path.basename(seg[0])
            if name not in EVAL_BASH_ALLOWED:
                return f"{role} may only run read-only and gate commands, not '{name}'"
            if name == "git":
                sub = next((t for t in seg[1:] if not t.startswith("-")), "")
                if sub not in EVAL_GIT_ALLOWED:
                    return f"{role} may only run read-only git commands, not 'git {sub}'"
            if name == "sed" and any(a.startswith("-i") for a in seg[1:]):
                return f"{role} may not edit files"
            if name == "find" and any(a in ("-delete", "-exec", "-execdir", "-ok") for a in seg[1:]):
                return f"{role} may not use find to modify files"
            if name == "python3" and not any(a.startswith("scripts/orchestrator/") for a in seg[1:]):
                return f"{role} may run python3 only for the scripts under scripts/orchestrator"
            if redirect_targets(seg):
                return f"{role} may not redirect output into files"
    return None


def decide(data, root, env=None):
    """Return None to allow, or the reason to block."""
    marker = os.path.join(root, MARKER)
    if not os.path.isfile(marker):
        return None
    with open(marker, encoding="utf-8") as f:
        change_id = f.read().strip()
    tool = data.get("tool_name", "")
    role = data.get("agent_type") or None
    cwd = data.get("cwd") or root
    ti = data.get("tool_input") or {}
    feature = feature_of(root, change_id)

    if tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        path = ti.get("file_path") or ti.get("notebook_path")
        if not path:
            return None
        rel = relpath(root, cwd, path)
        if rel.startswith("../"):
            return None  # outside the project
        if rel == MARKER and role in (None, "feature-coordinator"):
            return None
        if in_zone(rel):
            return f"{rel} is in a read-only zone for feature runs"
        if role in ROLE_PATHS and feature:
            allowed = [g.format(f=feature, id=change_id) for g in ROLE_PATHS[role]]
            if not any(glob_match(g, rel) for g in allowed):
                return f"{role} may not edit {rel}; it owns: {', '.join(allowed[:4])}{' …' if len(allowed) > 4 else ''}"
        elif role in ROLE_PATHS and not feature:
            return f"cannot tell which feature this run builds (no run.json and change id '{change_id}' is not add-<feature>-feature), so {role} cannot be checked"
        return None

    if tool == "Bash":
        return check_bash(ti.get("command", ""), role, root, cwd, change_id)
    return None


def main():
    root = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    if not os.path.isfile(os.path.join(root, MARKER)):
        return 0
    try:
        data = json.load(sys.stdin)
        reason = decide(data, root)
    except Exception as exc:  # fail closed
        reason = f"guard error ({type(exc).__name__}: {exc})"
    if reason:
        with open(os.path.join(root, MARKER), encoding="utf-8") as f:
            change = f.read().strip()
        print(f"orchestrator guard: {reason} (run: {change}). If this change is required, write "
              f"openspec/changes/{change}/.orchestrator/requests/core-change-<n>.md and stop. "
              "(If no run is active, delete .claude/orchestrator-active.)", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
