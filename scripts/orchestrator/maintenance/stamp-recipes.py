#!/usr/bin/env python3
"""Record the content hash of every source file a recipe depends on, after a human reviewed the recipe.

Usage:
  stamp-recipes.py [recipe ...]     stamp the named recipes (e.g. recipes-data/feature-data.md), or all when none is given
  stamp-recipes.py --status         list recipes whose dependencies changed since they were stamped

Reads and rewrites docs/orchestrator/config/recipes-deps.yaml (see its header). Only the hashes change; comments, order
and the dependency lists are kept. Stamp a recipe only after reading it against the changed source: a stamp
asserts that the recipe still matches. Standard library only. Run with `python3 -I`.
"""
import hashlib
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=HERE, capture_output=True, text=True).stdout.strip()
MANIFEST = os.path.join(ROOT, "docs/orchestrator/config/recipes-deps.yaml")


def file_hash(rel):
    path = os.path.join(ROOT, rel)
    if not os.path.exists(path):
        return None
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:12]


def main():
    args = sys.argv[1:]
    status = "--status" in args
    names = [a for a in args if not a.startswith("--")]
    lines = open(MANIFEST, encoding="utf-8").read().split("\n")
    out, recipe, stamped, stale = [], None, set(), []
    for line in lines:
        m = re.match(r"^([A-Za-z0-9_./-]+\.md):\s*$", line)
        if m:
            recipe = m.group(1)
            out.append(line)
            continue
        d = re.match(r"^(\s+)([^\s:][^:]*?):\s*(\S+)\s*$", line)
        if recipe and d:
            indent, path, old = d.groups()
            new = file_hash(path)
            if new is None:
                sys.exit(f"stamp: {path} (dependency of {recipe}) does not exist")
            if old != new and old != "unstamped":
                stale.append((recipe, path))
            if not status and (not names or recipe in names):
                line = f"{indent}{path}: {new}"
                stamped.add(recipe)
        out.append(line)
    if status:
        if not stale:
            print("recipes: all dependencies unchanged since they were stamped")
        for r, p in stale:
            print(f"STALE {r}: {p}")
        return
    unknown = [n for n in names if n not in stamped]
    if unknown:
        sys.exit(f"stamp: not in the manifest: {', '.join(unknown)}")
    open(MANIFEST, "w", encoding="utf-8").write("\n".join(out))
    print(f"stamped {len(stamped)} recipe(s)")


if __name__ == "__main__":
    main()
