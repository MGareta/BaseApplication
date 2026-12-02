#!/usr/bin/env bash
# PreToolUse guard for orchestrated feature runs (docs/orchestrator/reference/proposal.md section 10.4).
# Thin wrapper: the logic lives in guard.py (role-aware, unit-tested). Active only while .claude/orchestrator-active exists.
# Exit 2 blocks the tool call; any other non-zero exit would NOT block, so every failure path here exits 2 (fail closed).
set -u
root="${CLAUDE_PROJECT_DIR:-$(pwd)}"
[ -f "$root/.claude/orchestrator-active" ] || exit 0
if ! command -v python3 >/dev/null 2>&1; then
  echo "orchestrator guard: python3 is required while a run is active; blocking every tool call until it is installed or .claude/orchestrator-active is removed" >&2
  exit 2
fi
CLAUDE_PROJECT_DIR="$root" python3 -I "$(dirname "$0")/guard.py"
rc=$?
case "$rc" in
  0|2) exit "$rc" ;;
  *) echo "orchestrator guard crashed (exit $rc); blocking. If no run is active, delete .claude/orchestrator-active" >&2; exit 2 ;;
esac
