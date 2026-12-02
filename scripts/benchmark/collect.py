#!/usr/bin/env python3
"""Collect benchmark metrics from the artifacts of one orchestrated feature run.

Feature-agnostic: it only reads `<change-dir>/.orchestrator/` and knows no feature names.

Usage:
  collect.py collect <change-dir> [--fixture ID] [--label TEXT] [--kit-ref REF] [--append results.jsonl]
  collect.py report  <results.jsonl>

`collect` prints one JSON record (and appends it to a JSONL file with --append). `report` prints a
Markdown table of every record. Records are only comparable when they share the same --fixture.

Kit state: by default `kit` describes the repository NOW (collect right after a run). To record a run
retroactively, pass --kit-ref with the commit the run was produced with; the record then marks the
dirty flag and the wiki stamp as unknown, because they can't be recovered from the artifacts.
Standard library only. Run with `python3 -I`.

What the artifacts can and cannot tell:
  * rounds, first-try pass, findings by rule/severity/owner, spec/core change requests and task
    completion are read exactly from the files;
  * cost, tokens per model, turns, wall time and permission denials come from the `claude -p --output-format json`
    results that scripts/orchestrator/runner/run.py saves as `.orchestrator/run-result-<stage>.json`; without them (a run that was
    not started by run.py) those fields are null and `verdict_span_seconds` is only the span between the oldest and newest
    verdict file modification times, an approximation.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

SCHEMA = 1
EXPECTED_GATES = ["G0c", "G1", "G2", "G3"]
VERDICT_FILE = re.compile(r"^(?P<role>.+)-(?P<n>\d+)\.json$")


def repo_root():
    here = os.path.dirname(os.path.abspath(__file__))
    out = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=here, capture_output=True, text=True)
    return out.stdout.strip() or os.path.abspath(os.path.join(here, "..", ".."))


def git(root, *args):
    out = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    return out.stdout.strip() if out.returncode == 0 else None


def read_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def count_findings(findings):
    by_severity, by_rule, by_owner = {}, {}, {}
    for f in findings:
        for bucket, key in ((by_severity, f.get("severity", "UNKNOWN")),
                            (by_rule, f.get("rule", "UNKNOWN")),
                            (by_owner, f.get("owner", "unowned"))):
            bucket[key] = bucket.get(key, 0) + 1
    return {"total": len(findings), "by_severity": by_severity, "by_rule": by_rule, "by_owner": by_owner}


def load_verdicts(verdict_dir):
    """Verdict files in order of the sequence number in their file name (not the iteration field,
    which a re-run can repeat)."""
    items = []
    if not os.path.isdir(verdict_dir):
        return items
    for name in os.listdir(verdict_dir):
        m = VERDICT_FILE.match(name)
        if not m:
            continue
        data = read_json(os.path.join(verdict_dir, name))
        if not isinstance(data, dict):
            continue
        items.append({"file": name, "n": int(m.group("n")), "mtime": os.path.getmtime(os.path.join(verdict_dir, name)), "data": data})
    return sorted(items, key=lambda i: (i["data"].get("gate", ""), i["n"], i["file"]))


def summarize_gates(verdicts, notes):
    by_gate = {}
    for item in verdicts:
        gate = item["data"].get("gate")
        if not gate:
            notes.append(f"{item['file']}: no 'gate' field, ignored")
            continue
        by_gate.setdefault(gate, []).append(item)
    gates = {}
    for gate, items in by_gate.items():
        results = [i["data"].get("verdict") for i in items]
        first_pass = results.index("PASS") + 1 if "PASS" in results else None
        findings = [f for i in items for f in (i["data"].get("findings") or [])]
        gates[gate] = {
            "attempts": len(items),
            "first_try": results[0],
            "rounds_to_pass": first_pass,
            "final": results[-1],
            "findings": count_findings(findings),
        }
    return gates


def count_requests(orch_dir):
    req_dir = os.path.join(orch_dir, "requests")
    counts = {"spec_change": 0, "core_change": 0}
    if os.path.isdir(req_dir):
        for name in os.listdir(req_dir):
            if name.startswith("spec-change-"):
                counts["spec_change"] += 1
            elif name.startswith("core-change-"):
                counts["core_change"] += 1
    return counts


def count_tasks(change_dir):
    path = os.path.join(change_dir, "tasks.md")
    try:
        text = open(path, encoding="utf-8").read()
    except OSError:
        return None
    return {"checked": len(re.findall(r"^\s*- \[[xX]\]", text, re.M)), "open": len(re.findall(r"^\s*- \[ \]", text, re.M))}


def load_run_results(orch_dir, notes):
    """Aggregate the saved `claude -p --output-format json` results of every stage of the run."""
    files = sorted(f for f in os.listdir(orch_dir) if re.fullmatch(r"run-result-[a-z]+\.json", f)) if os.path.isdir(orch_dir) else []
    if not files:
        notes.append("no run-result-*.json: cost and token use were not recorded (start the run with scripts/orchestrator/runner/run.py)")
        return None
    total = {"cost_usd": 0.0, "duration_ms": 0, "duration_api_ms": 0, "turns": 0, "errors": 0}
    models, denials, stages, by_type = {}, [], {}, {}
    for name in files:
        d = read_json(os.path.join(orch_dir, name))
        if not isinstance(d, dict):
            notes.append(f"{name}: not valid JSON, ignored")
            continue
        stage = name[len("run-result-"):-len(".json")]
        stages[stage] = {"cost_usd": round(d.get("total_cost_usd") or 0, 4), "turns": d.get("num_turns"),
                         "duration_ms": d.get("duration_ms"), "subtype": d.get("subtype"), "is_error": d.get("is_error")}
        total["cost_usd"] += d.get("total_cost_usd") or 0
        total["duration_ms"] += d.get("duration_ms") or 0
        total["duration_api_ms"] += d.get("duration_api_ms") or 0
        total["turns"] += d.get("num_turns") or 0
        total["errors"] += 1 if d.get("is_error") else 0
        for model, u in (d.get("modelUsage") or {}).items():
            m = models.setdefault(model, {"input_tokens": 0, "output_tokens": 0, "cache_read_tokens": 0, "cache_creation_tokens": 0, "cost_usd": 0.0})
            m["input_tokens"] += u.get("inputTokens", 0)
            m["output_tokens"] += u.get("outputTokens", 0)
            m["cache_read_tokens"] += u.get("cacheReadInputTokens", 0)
            m["cache_creation_tokens"] += u.get("cacheCreationInputTokens", 0)
            m["cost_usd"] = round(m["cost_usd"] + u.get("costUSD", 0), 4)
        for x in d.get("permission_denials") or []:
            ti = x.get("tool_input") or {}
            denials.append(f"{x.get('tool_name')}: {str(ti.get('file_path') or ti.get('command') or '')[:80]}")
        for t, n in ((d.get("subagent_stats") or {}).get("by_type") or {}).items():
            by_type[t] = by_type.get(t, 0) + n
    total["cost_usd"] = round(total["cost_usd"], 4)
    return {**total, "models": models, "stages": stages, "subagent_calls": by_type,
            "permission_denials": {"count": len(denials), "examples": denials[:10]}}


def collect(args):
    change_dir = os.path.abspath(args.change_dir)
    orch_dir = os.path.join(change_dir, ".orchestrator")
    if not os.path.isdir(orch_dir):
        sys.exit(f"collect: {orch_dir} not found (is this an orchestrated change directory?)")
    root = repo_root()
    notes = []
    verdicts = load_verdicts(os.path.join(orch_dir, "verdicts"))
    gates = summarize_gates(verdicts, notes)
    missing = [g for g in EXPECTED_GATES if g not in gates]
    if missing:
        notes.append(f"no verdicts recorded for {', '.join(missing)}")
    run = read_json(os.path.join(orch_dir, "run.json")) or {}
    wiki = read_json(os.path.join(root, "openwiki", ".last-update.json")) or {}
    mtimes = [v["mtime"] for v in verdicts]
    iso = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc).isoformat(timespec="seconds")
    if args.kit_ref:
        head = git(root, "rev-parse", "--verify", args.kit_ref + "^{commit}")
        if not head:
            sys.exit(f"collect: --kit-ref {args.kit_ref} is not a commit in this repository")
        kit = {"source": "provided", "git_head": head, "dirty": None, "wiki_git_head": None, "wiki_updated_at": None}
        notes.append("kit recorded retroactively via --kit-ref; dirty state and wiki stamp unknown")
    else:
        kit = {"source": "working-tree", "git_head": git(root, "rev-parse", "HEAD"),
               "dirty": bool(git(root, "status", "--porcelain", "--untracked-files=no")),
               "wiki_git_head": wiki.get("gitHead"), "wiki_updated_at": wiki.get("updatedAt")}
    first_try = [g for g in gates.values() if g["first_try"] == "PASS"]
    record = {
        "schema": SCHEMA,
        "fixture": args.fixture or os.path.basename(change_dir),
        "change": os.path.basename(change_dir),
        "label": args.label,
        "collected_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "kit": kit,
        "run_window": {"first_verdict": iso(min(mtimes)), "last_verdict": iso(max(mtimes))} if mtimes else None,
        "stage": run.get("stage"),
        "approvals": {
            "plan": os.path.exists(os.path.join(orch_dir, "plan-approved")),
            "archive": os.path.exists(os.path.join(orch_dir, "archive-approved")),
        },
        "gates": gates,
        "missing_gates": missing,
        "gates_passed_first_try": f"{len(first_try)}/{len(gates)}" if gates else "0/0",
        "total_rounds": sum(g["attempts"] for g in gates.values()),
        "requests": count_requests(orch_dir),
        "tasks": count_tasks(change_dir),
        "run": load_run_results(orch_dir, notes),
        "verdict_span_seconds": round(max(mtimes) - min(mtimes)) if len(mtimes) > 1 else None,
        "notes": notes,
    }
    text = json.dumps(record, indent=2, sort_keys=False)
    print(text)
    if args.append:
        with open(args.append, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, sort_keys=False) + "\n")


def report(args):
    records = []
    with open(args.results, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    if not records:
        sys.exit("report: no records")
    print("| Fixture | Label | Kit | First-try gates | Rounds | Findings | Spec req | Core req | Cost | Denials | Missing gates |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for r in records:
        dirty = r["kit"].get("dirty")
        kit = (r["kit"].get("git_head") or "?")[:7] + ("*" if dirty else "?" if dirty is None else "")
        total = sum(g["findings"]["total"] for g in r["gates"].values())
        run = r.get("run")
        cost = f"${run['cost_usd']:.2f}" if run else "-"
        denied = run["permission_denials"]["count"] if run else "-"
        print(f"| {r['fixture']} | {r.get('label') or ''} | {kit} | {r['gates_passed_first_try']} | {r['total_rounds']} | {total} "
              f"| {r['requests']['spec_change']} | {r['requests']['core_change']} | {cost} | {denied} | {', '.join(r['missing_gates']) or '-'} |")
    print("\n`*` = kit working tree had uncommitted changes, `?` = unknown (recorded retroactively). Compare rows only within the same fixture.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("collect")
    c.add_argument("change_dir")
    c.add_argument("--fixture", help="benchmark fixture ID; defaults to the change directory name")
    c.add_argument("--label", default="", help="free text, e.g. which kit state this run measures")
    c.add_argument("--kit-ref", help="commit the run was produced with, for a retroactive record")
    c.add_argument("--append", help="JSONL file to append the record to")
    c.set_defaults(func=collect)
    r = sub.add_parser("report")
    r.add_argument("results")
    r.set_defaults(func=report)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
