#!/usr/bin/env python3
"""List lines that look private before a skill folder goes public.

Usage: scan_sensitive.py <folder> [--extra WORD ...]
Exit 0 when clean, 1 when something was found.
"""
import argparse
import getpass
import os
import re
import subprocess
import sys
import zipfile

SKIP_DIRS = {".git", "__pycache__", "node_modules"}
TEXT_LIMIT = 2_000_000

GENERIC = [
    ("unc-path", r"\\\\[A-Za-z0-9_.-]+\\[^\s'\"]+"),
    ("unc-path", r"//\d{1,3}(?:\.\d{1,3}){3}/"),
    ("private-ip", r"\b(?:10|127)\.\d{1,3}\.\d{1,3}\.\d{1,3}\b"),
    ("private-ip", r"\b192\.168\.\d{1,3}\.\d{1,3}\b"),
    ("private-ip", r"\b172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}\b"),
    ("drive-path", r"\b[A-Za-z]:[\\/](?:Users|Documents and Settings)[\\/][^\s'\"]+"),
    ("home-path", r"/(?:home|Users)/[A-Za-z0-9_.-]+/"),
    ("email", r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
]
# Public addresses that are fine in a published skill.
EMAIL_OK = re.compile(r"(?i)(noreply@anthropic\.com|users\.noreply\.github\.com|@example\.(com|org)|git@github\.com)")


def git_config(key):
    try:
        out = subprocess.run(["git", "config", "--global", key], capture_output=True, text=True, timeout=10)
        return out.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def personal_words(extra):
    words = set(w for w in extra if w)
    try:
        words.add(getpass.getuser())
    except Exception:
        pass
    for key in ("user.name", "user.email"):
        value = git_config(key)
        if value:
            words.add(value)
            if "@" in value:
                words.add(value.split("@")[0])
    # Generic placeholders and very short words make too much noise.
    return sorted(w for w in words if len(w) >= 4 and w.lower() not in {"user", "admin", "seu nome", "your name"})


def build_patterns(extra):
    pats = [(tag, re.compile(rx)) for tag, rx in GENERIC]
    for word in personal_words(extra):
        pats.append(("personal:" + word, re.compile(re.escape(word), re.IGNORECASE)))
    return pats


def scan_text(label, text, pats, hits):
    for lineno, line in enumerate(text.splitlines(), 1):
        for tag, rx in pats:
            for m in rx.finditer(line):
                if tag == "email" and EMAIL_OK.search(m.group()):
                    continue
                hits.append(f"{label}:{lineno}: [{tag}] {line.strip()[:160]}")


def scan_folder(root, pats):
    hits = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            path = os.path.join(dirpath, name)
            rel = os.path.relpath(path, root)
            scan_text("(file name)", rel, pats, hits)
            if name.lower().endswith((".skill", ".zip")):
                try:
                    with zipfile.ZipFile(path) as z:
                        for inner in z.namelist():
                            data = z.read(inner)[:TEXT_LIMIT]
                            scan_text(f"{rel}!{inner}", data.decode("utf-8", "replace"), pats, hits)
                except zipfile.BadZipFile:
                    hits.append(f"{rel}: [warning] not a valid zip")
                continue
            try:
                with open(path, "rb") as f:
                    data = f.read(TEXT_LIMIT)
            except OSError as e:
                hits.append(f"{rel}: [warning] {e}")
                continue
            if b"\0" in data[:4096]:
                continue  # binary
            scan_text(rel, data.decode("utf-8", "replace"), pats, hits)
    return hits


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except AttributeError:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--extra", nargs="*", default=[], help="More words to treat as private (names, hosts, company).")
    args = ap.parse_args()
    pats = build_patterns(args.extra)
    hits = scan_folder(args.folder, pats)
    for h in hits:
        print(h)
    print(f"{len(hits)} finding(s)" if hits else "clean: nothing private found")
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main()
