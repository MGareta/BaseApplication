#!/usr/bin/env python3
"""Lint the orchestrator kit: agents, kit skills (recipes, wiki-context, ...) and docs.

Usage:
  lint-kit.py [--strict] [--root DIR]
  lint-kit.py --hook-commit REV | --hook-range A..B     git-hook mode: print one line only when that change touched a recipe's source

Checks (ERROR fails the run; WARN is reported, and fails only with --strict):
  RULE-1   ERROR  a rule ID cited in an agent, kit skill, doc or eval-mechanical.py is not defined in rubric.md
  RULE-2   WARN   a retired rule (defined as unused in rubric.md) is cited
  SKILL-1  ERROR  a kit skill has a missing/mismatched name, no description, a description > 1024 chars or a body > 500 lines
  SKILL-2  ERROR  an agent preloads a skill (`skills:`) that doesn't exist
  RECIPE-1 ERROR  a recipe file lacks one of: Use when, Steps, Snippet, Rules, Reference
  RECIPE-2 ERROR  a recipes-* index doesn't link a topic file, or a topic file is not linked from its index
  LINK-1   ERROR  a path or file name in an agent or kit skill doesn't resolve
  LINK-2   ERROR  a reference "`page.md` -> *Heading*" names a heading the wiki page doesn't have
  RECIPE-3 ERROR  a recipe has no entry in docs/orchestrator/config/recipes-deps.yaml, or an entry points at a missing file
  WF-1     ERROR  the workflow names an agentType that has no file in .claude/agents/
  STRUCT-1 ERROR  the top-level directories of the presentation tree in recipes-presentation/SKILL.md differ from the ones eval-mechanical.py enforces (S-1)
  STALE-REC WARN  a source file a recipe depends on changed since the recipe was stamped (see stamp-recipes.py)
  SYM-1    ERROR  a core-looking symbol named in an agent or kit skill doesn't exist in core/ or common/
  DUP-1    WARN   the same code block appears in more than one kit file
  DUP-2    WARN   the same long line appears in more than one kit file
  DUP-3    WARN   the text of a rubric rule is restated outside rubric.md

Standard library only. Run with `python3 -I`.
"""
import argparse
import glob
import hashlib
import os
import re
import subprocess
import sys

FENCE = re.compile(r"^\s*```")
ID_RE = r"(?:REQ-\d+|RO-\d+|VIS-\d+|VM-\d+|CN-\d+|AN-\d+|TR-\d+|D-T\d+|D-\d+|M-\d+|S-\d+|L-\d+|V-[NK]\d+|V-[FI]\d+|V-\d+)"
ID_TOKEN = re.compile(r"(?<![A-Za-z0-9-])(" + ID_RE + r")(?![A-Za-z0-9])")
# `A…B` where B is a full ID or just a number/letter+number tail (e.g. V-K1…V-K5, V-K1…K5, D-1…D-10)
RANGE = re.compile(r"(?<![A-Za-z0-9-])(" + ID_RE + r")…([A-Z]{0,2}-?[A-Z]?\d+)")
# Names that are core API but don't follow a naming family
EXTRA_CORE_SYMBOLS = {
    "ApiResult", "UiResult", "RetrofitFactory", "CoroutinesUseCaseRunner", "Validators", "FormState",
    "TextFieldState", "AnalyticsFramework", "CacheScope", "SessionCommand",
}
CORE_FAMILIES = re.compile(r"^(?:I[A-Z][A-Za-z0-9]+|Base[A-Z][A-Za-z0-9]*|Local[A-Z][A-Za-z0-9]*|[A-Z][A-Za-z0-9]*Component|[A-Z][A-Za-z0-9]*Cta)$")
# Files that exist only inside a change folder at run time (openspec/changes/<id>/...), never in the repo
RUNTIME_FILES = {"proposal.md", "design.md", "tasks.md", "run.json", ".openspec.yaml", "spec.md", "decisions.md", "README.md"}
RECIPE_SECTIONS = ["Use when", "Steps", "Snippet", "Rules", "Reference"]


def repo_root():
    here = os.path.dirname(os.path.abspath(__file__))
    out = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=here, capture_output=True, text=True)
    return out.stdout.strip() or os.path.abspath(os.path.join(here, "..", "..", ".."))


class Lint:
    def __init__(self, root):
        self.root = root
        self.findings = []

    def add(self, level, rule, path, line, msg):
        rel = os.path.relpath(path, self.root) if os.path.isabs(path) else path
        self.findings.append((level, rule, rel, line, msg))

    def read(self, rel):
        with open(os.path.join(self.root, rel), encoding="utf-8") as f:
            return f.read()

    def files(self, *patterns):
        out = []
        for p in patterns:
            out += glob.glob(os.path.join(self.root, p), recursive=True)
        return sorted(set(out))


def expand_range(a, b):
    prefix = re.match(r"^(.*?)(\d+)$", a)
    tail = re.search(r"(\d+)$", b)
    if not prefix or not tail:
        return []
    lo, hi = int(prefix.group(2)), int(tail.group(1))
    return [f"{prefix.group(1)}{n}" for n in range(lo, hi + 1)]


def parse_rubric(lint):
    text = lint.read("docs/orchestrator/reference/rubric.md")
    defined, texts = set(), {}
    for line in text.split("\n"):
        m = re.match(r"^- (" + ID_RE + r") · (.*)$", line)
        if m:
            defined.add(m.group(1))
            parts = m.group(2).split(" · ", 1)
            texts[m.group(1)] = parts[1] if len(parts) == 2 else parts[0]
    retired = set(re.findall(r"(" + ID_RE + r") is intentionally unused", text))
    return defined, retired, texts


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    return (m.group(1), text[m.end():]) if m else (None, text)


def fm_value(fm, key):
    m = re.search(r"^" + key + r": (.*)$", fm or "", re.M)
    return m.group(1).strip() if m else None


def check_rule_ids(lint, defined, retired, scope):
    for path in scope:
        if path.endswith("rubric.md"):
            continue
        in_fence_free = open(path, encoding="utf-8").read().split("\n")
        for n, line in enumerate(in_fence_free, 1):
            cited = set(ID_TOKEN.findall(line))
            for a, b in RANGE.findall(line):
                cited |= set(expand_range(a, b))
            for cid in cited:
                if cid in retired:
                    lint.add("WARN", "RULE-2", path, n, f"{cid} is retired in rubric.md")
                elif cid not in defined:
                    lint.add("ERROR", "RULE-1", path, n, f"{cid} is not defined in rubric.md")


def check_skills(lint, kit_skill_dirs, agent_files):
    existing = {os.path.basename(d) for d in glob.glob(os.path.join(lint.root, ".claude/skills/*"))}
    for d in kit_skill_dirs:
        name = os.path.basename(d)
        skill = os.path.join(d, "SKILL.md")
        if not os.path.exists(skill):
            lint.add("ERROR", "SKILL-1", d, 0, "no SKILL.md")
            continue
        fm, body = frontmatter(open(skill, encoding="utf-8").read())
        if fm is None or fm_value(fm, "name") != name:
            lint.add("ERROR", "SKILL-1", skill, 1, f"frontmatter name must equal the directory name '{name}'")
        desc = fm_value(fm, "description")
        if not desc:
            lint.add("ERROR", "SKILL-1", skill, 1, "missing description")
        elif len(desc) > 1024:
            lint.add("ERROR", "SKILL-1", skill, 1, f"description is {len(desc)} chars (max 1024)")
        if len(body.split("\n")) > 500:
            lint.add("ERROR", "SKILL-1", skill, 0, "body exceeds 500 lines")
    for path in agent_files:
        fm, _ = frontmatter(open(path, encoding="utf-8").read())
        m = re.search(r"^skills: \[(.*?)\]", fm or "", re.M)
        for s in [x.strip() for x in m.group(1).split(",")] if m else []:
            if s not in existing:
                lint.add("ERROR", "SKILL-2", path, 1, f"preloads unknown skill '{s}'")


def check_recipes(lint, recipe_dirs):
    for d in recipe_dirs:
        siblings = sorted(f for f in glob.glob(os.path.join(d, "*.md")) if not f.endswith("SKILL.md"))
        skill = os.path.join(d, "SKILL.md")
        targets = siblings if siblings else [skill]
        for t in targets:
            headings = set(re.findall(r"^## (.+?)\s*$", open(t, encoding="utf-8").read(), re.M))
            for sec in RECIPE_SECTIONS:
                if sec not in headings:
                    lint.add("ERROR", "RECIPE-1", t, 0, f"missing section '## {sec}'")
        if siblings:
            idx = open(skill, encoding="utf-8").read()
            # topic files are linked by bare name, relative to the skill directory, so the skill also works outside this repo (for example under `claude plugin eval`)
            linked = {os.path.relpath(os.path.join(d, n), lint.root) for n in re.findall(r"^\| `([a-z0-9-]+\.md)`", idx, re.M)}
            for s in siblings:
                rel = os.path.relpath(s, lint.root)
                if rel not in linked:
                    lint.add("ERROR", "RECIPE-2", skill, 0, f"topic file {rel} is not linked from the index")
            for l in linked:
                if not os.path.exists(os.path.join(lint.root, l)):
                    lint.add("ERROR", "RECIPE-2", skill, 0, f"index links missing file {l}")


def wiki_pages(root):
    return {os.path.basename(p) for p in glob.glob(os.path.join(root, "openwiki/**/*.md"), recursive=True)}, \
           {os.path.relpath(p, os.path.join(root, "openwiki")) for p in glob.glob(os.path.join(root, "openwiki/**/*.md"), recursive=True)}


def check_links(lint, scope, preloaded_by_file):
    names, rels = wiki_pages(lint.root)
    doc_names = {os.path.basename(p) for p in glob.glob(os.path.join(lint.root, "docs/orchestrator/**/*.md"), recursive=True)}
    skill_files = {}
    for p in glob.glob(os.path.join(lint.root, ".claude/skills/**/*.md"), recursive=True):
        skill_files.setdefault(os.path.basename(p), set()).add(os.path.relpath(p, lint.root))
    for path in scope:
        text = open(path, encoding="utf-8").read()
        for n, line in enumerate(text.split("\n"), 1):
            for tok in re.findall(r"`([^`\n]+?)`", line):
                tok = tok.strip()
                if any(c in tok for c in "<>*{}$()") or " " in tok or not re.search(r"\.(md|py|sh|js|yaml|json)$", tok):
                    continue
                if tok in RUNTIME_FILES or tok.startswith(".orchestrator/") or tok.startswith("specs/"):
                    continue
                if re.match(r"^(\.claude|docs|scripts|openwiki|openspec|core|common|config)/", tok):
                    if not os.path.exists(os.path.join(lint.root, tok)):
                        lint.add("ERROR", "LINK-1", path, n, f"path does not exist: {tok}")
                elif "/" in tok:
                    if tok not in rels and not any(r.endswith("/" + tok) or r == tok for r in rels):
                        lint.add("ERROR", "LINK-1", path, n, f"wiki page does not exist: {tok}")
                else:
                    ok = tok in names or tok in doc_names
                    if not ok:
                        for sd in preloaded_by_file.get(path, []):
                            if os.path.exists(os.path.join(lint.root, ".claude/skills", sd, tok)):
                                ok = True
                    if not ok and path.startswith(os.path.join(lint.root, ".claude/skills")):
                        ok = tok in skill_files  # a sibling topic file named bare inside a recipe
                    if not ok:
                        lint.add("ERROR", "LINK-1", path, n, f"file name does not resolve: {tok}")


def core_symbols(root):
    symbols = set()
    for sub in ("core", "common"):
        for p in glob.glob(os.path.join(root, sub, "**/*.kt"), recursive=True):
            if f"{os.sep}build{os.sep}" in p:
                continue
            try:
                symbols |= set(re.findall(r"\b[A-Z][A-Za-z0-9]+\b", open(p, encoding="utf-8", errors="ignore").read()))
            except OSError:
                pass
    return symbols


def check_symbols(lint, scope):
    known = core_symbols(lint.root)
    for path in scope:
        in_fence = False
        for n, line in enumerate(open(path, encoding="utf-8").read().split("\n"), 1):
            if FENCE.match(line):
                in_fence = not in_fence
                continue
            if in_fence:
                region = line
            else:
                region = " ".join(re.findall(r"`([^`\n]+)`", line))
            region = re.sub(r"<[^<>]*>", " ", region)  # drop <placeholders>
            for m in re.finditer(r"\b[A-Z][A-Za-z0-9]+\b", region):
                tok = m.group(0)
                if region[m.end():m.end() + 1] == "*":
                    continue  # a wildcard such as BaseFirebaseTrack*
                if tok in EXTRA_CORE_SYMBOLS or CORE_FAMILIES.match(tok):
                    if tok not in known:
                        lint.add("ERROR", "SYM-1", path, n, f"symbol '{tok}' not found in core/ or common/")


def wiki_page_path(root, tok):
    """Resolve a wiki page named as 'openwiki/core-data/cache.md', 'core-data/cache.md' or 'cache.md'."""
    tok = tok.strip()
    cands = [os.path.join(root, tok), os.path.join(root, "openwiki", tok)]
    for c in cands:
        if os.path.isfile(c) and "openwiki" in c:
            return c
    base = os.path.basename(tok)
    hits = glob.glob(os.path.join(root, "openwiki", "**", base), recursive=True)
    return hits[0] if len(hits) == 1 else None


def check_anchors(lint, scope):
    """LINK-2: `page.md` -> *Heading* must name a heading of that wiki page."""
    ref = re.compile(r"`([^`\n]+\.md)`\s*(?:→|->)\s*\*([^*\n]+)\*")
    cache = {}
    for path in scope:
        for n, line in enumerate(open(path, encoding="utf-8").read().split("\n"), 1):
            for page, heading in ref.findall(line):
                page_path = wiki_page_path(lint.root, page)
                if not page_path:
                    continue  # LINK-1 reports a page that does not exist
                if page_path not in cache:
                    text = open(page_path, encoding="utf-8").read()
                    cache[page_path] = [re.sub(r"[`*]", "", h).strip().lower() for h in re.findall(r"^#+\s+(.+?)\s*$", text, re.M)]
                want = re.sub(r"[`*]", "", heading).strip().lower()
                if not any(want in h or h in want for h in cache[page_path]):
                    lint.add("ERROR", "LINK-2", path, n, f"{os.path.basename(page_path)} has no heading matching '{heading}'")


MANIFEST = "docs/orchestrator/config/recipes-deps.yaml"


def parse_manifest(lint):
    path = os.path.join(lint.root, MANIFEST)
    if not os.path.exists(path):
        return None
    deps, recipe = {}, None
    for line in open(path, encoding="utf-8").read().split("\n"):
        m = re.match(r"^([A-Za-z0-9_./-]+\.md):\s*$", line)
        if m:
            recipe = m.group(1)
            deps[recipe] = {}
            continue
        d = re.match(r"^\s+([^\s:][^:]*?):\s*(\S+)\s*$", line)
        if recipe and d:
            deps[recipe][d.group(1)] = d.group(2)
    return deps


def file_hash(root, rel):
    path = os.path.join(root, rel)
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:12] if os.path.isfile(path) else None


def recipe_files(lint, recipe_dirs):
    """Recipe files that must be in the manifest: every topic file, or the SKILL.md of a recipe skill without topics."""
    out = []
    for d in recipe_dirs:
        topics = sorted(f for f in glob.glob(os.path.join(d, "*.md")) if not f.endswith("SKILL.md"))
        out += topics if topics else [os.path.join(d, "SKILL.md")]
    return [os.path.relpath(f, os.path.join(lint.root, ".claude/skills")) for f in out]


def check_recipe_deps(lint, recipe_dirs):
    deps = parse_manifest(lint)
    if deps is None:
        lint.add("ERROR", "RECIPE-3", MANIFEST, 0, "manifest missing")
        return
    for recipe in recipe_files(lint, recipe_dirs):
        if recipe not in deps:
            lint.add("ERROR", "RECIPE-3", MANIFEST, 0, f"{recipe} has no entry")
    for recipe, files in deps.items():
        if not os.path.isfile(os.path.join(lint.root, ".claude/skills", recipe)):
            lint.add("ERROR", "RECIPE-3", MANIFEST, 0, f"{recipe} does not exist")
        changed = []
        for rel, stamped in files.items():
            now = file_hash(lint.root, rel)
            if now is None:
                lint.add("ERROR", "RECIPE-3", MANIFEST, 0, f"{recipe} depends on {rel}, which does not exist")
            elif stamped == "unstamped":
                changed.append(os.path.basename(rel) + " (unstamped)")
            elif stamped != now:
                changed.append(os.path.basename(rel))
        if changed:
            lint.add("WARN", "STALE-REC", ".claude/skills/" + recipe, 0,
                     f"source changed since the recipe was stamped: {', '.join(changed[:4])}{' …' if len(changed) > 4 else ''}; review it, then run stamp-recipes.py")


def hook_mode(lint, files):
    deps = parse_manifest(lint) or {}
    hit = sorted(r for r, fs in deps.items() if any(f in fs for f in files))
    if hit:
        shown = ", ".join(hit[:4]) + (" …" if len(hit) > 4 else "")
        print(f"recipes: {len(hit)} recipe(s) depend on source this change touched ({shown}). Review them, then run scripts/orchestrator/maintenance/stamp-recipes.py")


def check_structure_sync(lint):
    """STRUCT-1: the presentation tree documented in the recipe index and the directories S-1 enforces must agree."""
    skill = os.path.join(lint.root, ".claude/skills/recipes-presentation/SKILL.md")
    script = os.path.join(lint.root, "scripts/orchestrator/gates/eval-mechanical.py")
    if not (os.path.isfile(skill) and os.path.isfile(script)):
        return
    text = open(skill, encoding="utf-8").read()
    m = re.search(r"## Structure\n.*?```\n(.*?)```", text, re.S)
    if not m:
        lint.add("ERROR", "STRUCT-1", skill, 0, "no '## Structure' section with a tree")
        return
    tree = m.group(1).split("\n")
    start = next((i for i, l in enumerate(tree) if "/presentation/src/main/" in l), None)
    if start is None:
        lint.add("ERROR", "STRUCT-1", skill, 0, "the tree has no '<f>/presentation/src/main/...' root")
        return
    documented = set()
    for l in tree[start + 1:]:
        if re.match(r"^[^\s├└│]", l):
            break  # next root line (a path, not a tree branch)
        d = re.match(r"^[├└]── ([A-Za-z]+)/", l)
        if d:
            documented.add(d.group(1))
    src = open(script, encoding="utf-8").read()
    o = re.search(r"def check_presentation_structure.*?owners = \{([^}]*)\}", src, re.S)
    if not o:
        lint.add("ERROR", "STRUCT-1", script, 0, "could not find the 'owners' directories in check_presentation_structure")
        return
    enforced = set(re.findall(r'"([A-Za-z]+)":', o.group(1)))
    for d in sorted(documented - enforced):
        lint.add("ERROR", "STRUCT-1", skill, 0, f"directory '{d}/' is documented but eval-mechanical.py (S-1) does not allow it")
    for d in sorted(enforced - documented):
        lint.add("ERROR", "STRUCT-1", script, 0, f"S-1 allows directory '{d}/' but the Structure in recipes-presentation does not document it")


def check_workflow(lint, agent_files):
    """WF-1: every agentType the workflow starts must exist."""
    wf = os.path.join(lint.root, ".claude/workflows/openspec-feature.js")
    if not os.path.isfile(wf):
        return
    names = {os.path.basename(a)[:-3] for a in agent_files}
    text = open(wf, encoding="utf-8").read()
    used = set(re.findall(r"agentType: '([^']+)'", text)) | set(re.findall(r"'(feature-[a-z-]+)'", text))
    for n in sorted(used - names):
        lint.add("ERROR", "WF-1", wf, 0, f"names agentType '{n}', but .claude/agents/{n}.md does not exist")


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def check_duplicates(lint, scope, rubric_texts):
    blocks, lines = {}, {}
    for path in scope:
        if path.endswith("rubric.md"):
            continue
        text = open(path, encoding="utf-8").read().split("\n")
        i = 0
        while i < len(text):
            if FENCE.match(text[i]):
                j = i + 1
                while j < len(text) and not FENCE.match(text[j]):
                    j += 1
                body = [norm(l) for l in text[i + 1:j] if l.strip()]
                if len(body) >= 3:
                    h = hashlib.sha1("\n".join(body).encode()).hexdigest()
                    blocks.setdefault(h, []).append((path, i + 1, body[0][:50]))
                i = j
            else:
                s = norm(text[i])
                if len(s) >= 140 and not s.startswith("|"):
                    lines.setdefault(s, []).append((path, i + 1))
            i += 1
    for occ in blocks.values():
        if len({p for p, _, _ in occ}) > 1:
            first = occ[0]
            others = ", ".join(f"{os.path.relpath(p, lint.root)}:{n}" for p, n, _ in occ[1:])
            lint.add("WARN", "DUP-1", first[0], first[1], f"code block '{first[2]}…' also in {others}")
    for s, occ in lines.items():
        if len({p for p, _ in occ}) > 1:
            others = ", ".join(f"{os.path.relpath(p, lint.root)}:{n}" for p, n in occ[1:])
            lint.add("WARN", "DUP-2", occ[0][0], occ[0][1], f"line '{s[:50]}…' also in {others}")
    for rid, txt in rubric_texts.items():
        snippet = norm(txt)[:80]
        if len(snippet) < 60:
            continue
        for path in scope:
            if path.endswith("rubric.md"):
                continue
            body = norm(open(path, encoding="utf-8").read())
            if snippet in body:
                lint.add("WARN", "DUP-3", path, 0, f"text of rule {rid} restated; cite the ID instead")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--strict", action="store_true", help="fail on warnings too")
    ap.add_argument("--root", default=None)
    ap.add_argument("--hook-commit", help="git-hook mode: commit to inspect")
    ap.add_argument("--hook-range", help="git-hook mode: revision range A..B")
    args = ap.parse_args()
    root = os.path.abspath(args.root) if args.root else repo_root()
    lint = Lint(root)
    if args.hook_commit or args.hook_range:
        out = subprocess.run(["git", "diff-tree", "--no-commit-id", "--name-only", "-r", "--root", args.hook_commit] if args.hook_commit
                             else ["git", "diff", "--name-only", args.hook_range], cwd=root, capture_output=True, text=True).stdout
        hook_mode(lint, {p for p in out.split("\n") if p})
        return

    agent_files = lint.files(".claude/agents/*.md")
    kit_skill_dirs = [d for d in lint.files(".claude/skills/*")
                      if os.path.basename(d) in ("wiki-context", "eval-mechanical", "allowlist-derive") or os.path.basename(d).startswith("recipes-")]
    recipe_dirs = [d for d in kit_skill_dirs if os.path.basename(d).startswith("recipes-")]
    skill_md = [f for d in kit_skill_dirs for f in glob.glob(os.path.join(d, "**/*.md"), recursive=True)]
    docs = lint.files("docs/orchestrator/**/*.md")
    scripts = lint.files("scripts/orchestrator/gates/eval-mechanical.py")
    kit_scope = agent_files + sorted(skill_md) + docs
    machine_scope = agent_files + sorted(skill_md)  # read by agents: stricter checks

    defined, retired, rubric_texts = parse_rubric(lint)
    check_rule_ids(lint, defined, retired, kit_scope + scripts)
    check_skills(lint, kit_skill_dirs, agent_files)
    check_recipes(lint, recipe_dirs)

    preloaded = {}
    for path in agent_files:
        fm, _ = frontmatter(open(path, encoding="utf-8").read())
        m = re.search(r"^skills: \[(.*?)\]", fm or "", re.M)
        preloaded[path] = [x.strip() for x in m.group(1).split(",")] if m else []
    for path in sorted(skill_md):
        preloaded[path] = [os.path.basename(os.path.dirname(path))]
    check_links(lint, machine_scope, preloaded)
    check_symbols(lint, machine_scope)
    check_anchors(lint, machine_scope)
    check_recipe_deps(lint, recipe_dirs)
    check_structure_sync(lint)
    check_workflow(lint, agent_files)
    check_duplicates(lint, kit_scope, rubric_texts)

    errors = [f for f in lint.findings if f[0] == "ERROR"]
    warns = [f for f in lint.findings if f[0] == "WARN"]
    for level, rule, rel, line, msg in sorted(lint.findings, key=lambda f: (f[0] != "ERROR", f[2], f[3])):
        loc = f"{rel}:{line}" if line else rel
        print(f"{level:5} {rule:8} {loc}  {msg}")
    print(f"\nlint-kit: {len(errors)} error(s), {len(warns)} warning(s); "
          f"{len(agent_files)} agents, {len(kit_skill_dirs)} kit skills, {len(docs)} docs, {len(defined)} rubric rules")
    sys.exit(1 if errors or (args.strict and warns) else 0)


if __name__ == "__main__":
    main()
