---
name: publish-skill-github
description: >-
  Publishes an agent skill folder (one with a SKILL.md) as a public GitHub
  repository, end to end: copies it to a clean local folder, scrubs local paths,
  network shares, user names and e-mails, commits with the GitHub noreply
  e-mail, creates the repo with gh, writes an English README and an MIT license,
  sets the description and SEO topics, attaches a .skill package to a release
  and lists the skill on skills.sh. Use when the user asks to publish, share or
  open-source a skill on GitHub or skills.sh, or to release a new version of a
  skill already published this way. Also for Portuguese requests such as
  publicar skill no GitHub, subir skill, repositório público da skill, colocar
  no skills.sh or nova versão da skill.
license: MIT
metadata:
  author: Duh-Freire
  version: "1.1.1"
---

# Publish a skill on GitHub

> Turns a skill folder into a public GitHub repo listed on skills.sh, in one command, without leaking your local paths, network shares or e-mail. Like moving house with a crew that also checks every box for personal documents before it leaves.
>
> **Example:** `/publish-skill-github ~/skills/my-skill` → scrubbed copy, repo with README, MIT and topics, a `.skill` release, and a skills.sh page.

Takes a skill folder from anywhere (local, network share) to a public repo listed on skills.sh. The user gives the source path; everything else comes from this file and from `gh`.

Scripts live next to this file (`scripts/`, stdlib Python; on Windows `python`):

- `scan_sensitive.py <folder>` lists every line (and every file inside `.skill`/`.zip` packages) that looks private: UNC paths, private IPs, drive-letter or home paths, e-mails, and the machine's own user name, git name and git e-mail. Exit 1 when anything is found.
- `pack_skill.py <repo> <out.skill>` builds the `.skill` package (zip with `<name>/` prefix) from the files tracked by git, without README and `.gitignore`.

## Defaults (change only if the user says so)

- Local copy: `~/Documents/GitHub/<skill-name>` (Windows: `%USERPROFILE%\Documents\GitHub\<skill-name>`).
- Repository name: the skill's own `name` from SKILL.md. Never add prefixes like `claude-`: the user wants the original name.
- Author everywhere (SKILL.md `metadata.author`, LICENSE): the GitHub login, not the person's real name.
- Commit identity, set per repository only: `<login>` and `<id>+<login>@users.noreply.github.com` (`gh api user --jq .id`).
- Version: SKILL.md `metadata.version`; the release tag is `v<version>`.
- License: MIT. If a LICENSE file already exists, keep it and only fix the copyright holder.

## Steps

Keep a task list; each step ends with a check.

1. **Read the source.** List the files; never edit the source folder. Note `name`, `description` and `metadata.version` in SKILL.md.
2. **Copy and scrub.** Copy to the local folder; move any `*.skill` package out of it (it is rebuilt later). Run `scan_sensitive.py`. Fix each finding in the copy: author → login, local paths → relative or generic (`~/.claude/skills/...`), drop internal hostnames and e-mails. Rerun until it exits 0. Read every hit; when unsure whether something is private, ask.
3. **Authenticate.** `gh auth status`. When logged out, run `gh auth login --web --hostname github.com --git-protocol https` in the background with its output redirected to a file, read the one-time code from that file, and give the user the code and `https://github.com/login/device`. Never type the code yourself. Wait for the command to finish.
4. **Pitch at the top of SKILL.md.** skills.sh renders the SKILL.md body (without frontmatter) as the skill's page. Without a pitch, the page opens straight into agent instructions, which tells a visitor nothing. Right under the `# Title`, add a blockquote of at most 90 words:
   1. one sentence on what the skill does for the user, in plain words;
   2. one everyday analogy for the problem it solves (e.g. "using a cannon to shoot a sparrow");
   3. one concrete example in the form input → what the skill shows or does, taken from the skill's own references.

   Show the user a draft in their own language, together with the English version that will be published, and wait for approval. The pitch costs tokens on every run, so keep it short. Apply the approved pitch to the source folder as well, because the next version will be copied from there. Reuse the same pitch as the README opening.
5. **Repository files.**
   - `.gitignore`: `*.skill`, `__pycache__/`, `*.pyc`, `.DS_Store`, `Thumbs.db`, plus any state files the skill writes into projects.
   - `README.md` in English, written for search. Sections, in order:
     1. title with the skill name, then the approved pitch (what it does + analogy);
     2. badges: skills.sh (`[![skills.sh](https://skills.sh/b/<login>/<repo>)](https://skills.sh/<login>/<repo>)`), MIT, and runtime if there are scripts;
     3. **Why**, as feature bullets;
     4. **Installation**: `npx skills add <login>/<repo>` first; then manual git clone into `~/.claude/skills/<name>` (bash and PowerShell); then Claude.ai via the release's `.skill`; then other agents;
     5. **Usage**, with 2 or 3 real examples taken from the skill's own references;
     6. **How it works**, **Repository layout**, **Contributing**, **License**.
   - Smoke-test the scripts the README mentions before claiming they work.
   - Run `scan_sensitive.py` once more on the finished folder.
   - **Preview before anything goes public:** show the user the README opening, the pitch, the description and the topics, then wait for their yes. Do the same for every later change before pushing it.
6. **Create and push.**
   - `git init -b main`, set the commit identity locally and `git config core.autocrlf false`.
   - One commit, `Initial release: <name> skill v<version>`.
   - `gh repo create <name> --public --source=. --remote=origin --push --description "<≤350 chars: what it does + main keywords + hosts>"`.
   - Check `git log --format='%an <%ae>'` before pushing.
7. **Metadata and SEO.**
   - Homepage: `gh repo edit --homepage "https://github.com/<login>/<repo>#readme"`.
   - Up to 20 topics, lowercase with hyphens: `gh repo edit --add-topic a,b,c`. Always include `claude-code`, `claude-skills`, `agent-skills`, `ai-agents`, `anthropic`. Add `llm-orchestration` and `agentic-workflow` when they fit. Then add the skill's own domain words and the hosts it supports (`codex`, `cursor`, `github-copilot`, `opencode`).
8. **Release.** `pack_skill.py`, then `gh release create v<version> <file>.skill --title "v<version> — ..." --notes "<install lines>"`.
9. **skills.sh.** There is no submission form: a repo is listed after its first install through the official CLI.
   - skills.sh keeps a snapshot of SKILL.md taken at install time, and it refreshes the snapshot only on a later install, hours later. So install only after the pitch and the final SKILL.md are pushed: the first snapshot is the one people will see.
   - In an empty scratch folder, run `npx -y skills add <login>/<repo> --list`, then `npx -y skills add <login>/<repo> --skill <name>`.
   - If the permission system blocks `npx`, explain why it is needed and let the user allow it or run it.
   - Open `https://skills.sh/<login>/<repo>/<name>` and report what it shows. The counter and the text can take hours to update; offer to check again later.
   - Search is indexed separately: `https://www.skills.sh/?q=<name>` can take a few hours too.
10. **Record.** Write `PUBLISHING.md` in the repo: the date, what was published, the links, and how to release the next version. Commit and push it. Do not write this log into whatever project the session happens to be open in, unless the user asks.
11. **Report** to the user: the repo URL, the skills.sh URL, the release, anything left unverified, and what was changed while scrubbing.

## New version of a published skill

1. Copy the changed files from the source into the local repo. Never copy `.git`.
2. Run `scan_sensitive.py` and bump `metadata.version`.
3. Commit with a message that says what changed, then push.
4. `pack_skill.py`, then `gh release create v<new>`.
5. If SKILL.md changed, refresh skills.sh: run a new `npx -y skills add <login>/<repo> --skill <name>` in an empty scratch folder, then check the page a few hours later. If the page is still old after about a day, offer to open a re-index request in `vercel-labs/skills`. That request is public, so open it only with the user's yes.
6. Append the release to `PUBLISHING.md`.

## Rules

- Nothing goes public before the user has seen it: show the diff or a preview, then push.
- Any SKILL.md change made in the repo also goes back to the source folder, keeping the source's own author field. Otherwise the next version, copied from the source, undoes it.

- Rename the repo only with `gh repo rename`; then update the README links, the homepage and the local folder name.
- Ask before deleting a repository, force-pushing, or rewriting history. If private data already reached GitHub, stop and tell the user: a new commit does not remove it from history.
