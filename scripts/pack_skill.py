#!/usr/bin/env python3
"""Build a .skill package (zip with a <name>/ prefix) from the files git tracks.

Usage: pack_skill.py <repo> <out.skill> [--name NAME]
NAME defaults to the `name:` in SKILL.md. README.md, PUBLISHING.md and .gitignore are left out.
"""
import argparse
import os
import re
import subprocess
import sys
import zipfile

EXCLUDE = {"README.md", "PUBLISHING.md", ".gitignore", ".gitattributes"}


def skill_name(repo):
    with open(os.path.join(repo, "SKILL.md"), encoding="utf-8") as f:
        m = re.search(r"^name:\s*([\w.-]+)\s*$", f.read(), re.MULTILINE)
    if not m:
        sys.exit("SKILL.md has no name: field")
    return m.group(1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    ap.add_argument("out")
    ap.add_argument("--name")
    args = ap.parse_args()
    name = args.name or skill_name(args.repo)
    files = subprocess.run(["git", "-C", args.repo, "ls-files"], capture_output=True, text=True, check=True).stdout.split("\n")
    files = [f for f in files if f and os.path.basename(f) not in EXCLUDE and not f.startswith(".github/")]
    with zipfile.ZipFile(args.out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(os.path.join(args.repo, f), f"{name}/{f}")
    print(f"{args.out}: {len(files)} files under {name}/")


if __name__ == "__main__":
    main()
