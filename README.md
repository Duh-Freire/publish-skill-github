# Publish Skill GitHub — publish any agent skill to GitHub and skills.sh in one command

**Publish Skill GitHub** turns a skill folder into a public GitHub repo listed on skills.sh, in one command, without leaking your local paths, network shares or e-mail.

It is like moving house with a crew that also checks every box for personal documents before it leaves.

Under the hood, `publish-skill-github` is an [Agent Skill](https://code.claude.com/docs/en/skills) for Claude Code that runs the whole open-source release of a skill. It scrubs private data, creates the repository with `gh`, writes the README and license, picks the topics, attaches a `.skill` package to a release and gets the skill listed on [skills.sh](https://skills.sh). You get a preview and give the final yes before anything goes public.

[![skills.sh](https://skills.sh/b/Duh-Freire/publish-skill-github)](https://skills.sh/Duh-Freire/publish-skill-github)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE.txt)
![Claude Code](https://img.shields.io/badge/Claude_Code-skill-D97757)
![Python](https://img.shields.io/badge/python-3.8%2B-blue)
![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)

---

## Why

Publishing a skill by hand means a dozen small steps, and it is easy to forget the one that leaks your home folder, company server or personal e-mail into a public history. This skill does every step, in order, with a check after each one:

- **Privacy scrub** — scans every file, including the files inside `.skill` and `.zip` packages, for UNC paths, private IPs, home and drive paths, e-mails, and your own user name and git identity.
- **Clean history** — commits with your GitHub noreply address, set only in that repository, so your real e-mail never reaches GitHub.
- **Preview first** — shows you the pitch, README opening, description and topics, and waits for your yes before pushing.
- **A pitch for the skill page** — skills.sh shows `SKILL.md` as the skill's page, so the skill writes a short pitch (what the skill does, an everyday analogy, one example) at the top. Without it, the page opens straight into agent instructions.
- **SEO built in** — a keyword-rich description and up to 20 topics (`claude-code`, `claude-skills`, `agent-skills`, `ai-agents`, ...).
- **Release with a `.skill` package** — ready to upload to Claude.ai, built only from the files git tracks.
- **skills.sh listing** — installs the skill once through the official CLI, which is how skills.sh indexes a skill, and checks the page afterwards.
- **Versioning** — the same command releases a new version, refreshes the skills.sh snapshot and logs it in `PUBLISHING.md`.
- **Bilingual triggers** — understands English and Brazilian Portuguese requests.

## Installation

### Quick install (via [skills.sh](https://skills.sh))

```bash
npx skills add Duh-Freire/publish-skill-github
```

### Claude Code (manual)

Personal (available in every project):

```bash
git clone https://github.com/Duh-Freire/publish-skill-github.git ~/.claude/skills/publish-skill-github
```

On Windows (PowerShell):

```powershell
git clone https://github.com/Duh-Freire/publish-skill-github.git "$env:USERPROFILE\.claude\skills\publish-skill-github"
```

Restart Claude Code; the skill shows up as `/publish-skill-github`.

### Claude.ai / Claude desktop

Download `publish-skill-github.skill` from the [latest release](https://github.com/Duh-Freire/publish-skill-github/releases/latest) and upload it under **Settings → Capabilities → Skills**.

**Requirements:** [GitHub CLI](https://cli.github.com) (`gh`), Git, Python 3.8+ (standard library only) and Node.js for the `npx skills` step. The skill walks you through `gh auth login --web` if you are not logged in.

## Usage

Start a new conversation (outside any project, so nothing gets logged there) and pass the folder that holds the skill:

```text
/publish-skill-github ~/skills/my-skill
```

Or just ask: *"publish my skill in ~/skills/my-skill on GitHub"*, or in Portuguese *"publicar a skill no GitHub"*.

### Example: first release

```text
/publish-skill-github ~/skills/my-skill

✓ Copied to ~/Documents/GitHub/my-skill and scanned: 2 findings fixed (author name, a server path)
✓ Pitch drafted for the top of SKILL.md (waiting for your approval)
✓ Preview: README opening, description, 20 topics. Publish? Yes
✓ https://github.com/<you>/my-skill (public, MIT), release v1.0.0 with my-skill.skill
✓ Installed once via npx skills add; page: https://skills.sh/<you>/my-skill
```

### Example: new version

```text
New version of my-skill
→ copies the changed files, rescans, bumps metadata.version, shows the diff,
  pushes, creates release v1.1.0, reinstalls to refresh skills.sh, logs it in PUBLISHING.md
```

### Helper scripts

```bash
# List anything that looks private (exit 1 when something is found)
python scripts/scan_sensitive.py path/to/skill --extra CompanyName server01

# Build the .skill package from the files git tracks
python scripts/pack_skill.py path/to/repo my-skill.skill
```

## How it works

1. **Read the source** — never edits the original folder.
2. **Copy and scrub** — local copy, `scan_sensitive.py` until clean.
3. **Authenticate** — `gh auth status`, browser login if needed.
4. **Pitch** — a short pitch at the top of `SKILL.md`, approved by you.
5. **Repository files** — README, MIT license, `.gitignore`, smoke-tested scripts, then a preview.
6. **Create and push** — `gh repo create --public` with the noreply identity.
7. **Metadata and SEO** — homepage and topics.
8. **Release** — `pack_skill.py` and `gh release create`.
9. **skills.sh** — install once via `npx skills add`, then check the page.
10. **Record** — `PUBLISHING.md` in the published repo, never in your current project.

## Good to know about skills.sh

- There is no submission form: a skill is listed after its first install through `npx skills add`.
- The page shows a snapshot of `SKILL.md` taken at install time. A change only shows after a later install, and it can take hours, so the pitch goes in before the first install.
- Search and the install counter update separately and can lag by a few hours.

## Repository layout

```text
SKILL.md                    Skill entry point (frontmatter + steps)
scripts/scan_sensitive.py   Private-data scanner (folders and .skill/.zip packages)
scripts/pack_skill.py       .skill package builder
```

## Contributing

Issues and pull requests are welcome, especially new private-data patterns and support for more skill directories.

## License

[MIT](LICENSE.txt)
