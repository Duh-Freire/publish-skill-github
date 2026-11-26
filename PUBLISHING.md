# Publishing log

Maintainer notes: what was published and how to release the next version.

## Links

- Repository: https://github.com/Duh-Freire/publish-skill-github
- skills.sh: https://skills.sh/Duh-Freire/publish-skill-github
- Releases: https://github.com/Duh-Freire/publish-skill-github/releases

## Releases

| Date | Version | Notes |
| --- | --- | --- |
| 2026-11-26 | v1.1.0 | First public release, published with the skill itself. The pitch was on top of `SKILL.md` before the first `npx skills add` install, so skills.sh's first snapshot already has it. |
| 2026-11-26 | v1.1.1 | GitHub username renamed from `duphl-wq` to `Duh-Freire`: author, license, README links and badge updated. GitHub redirects the old URLs. No behavior change. |

## How the first release was prepared

- **Scrub:** `scan_sensitive.py` found nothing private, with extra words for the author's name and the company network. `metadata.author: Duh-Freire` was added to `SKILL.md` and copied back to the source folder.
- **Commits:** authored with the GitHub noreply address, set only in this repository.
- **SEO:** a short description, 20 topics, a homepage link to the README, and a skills.sh install badge in the README.

## Next release

Run `/publish-skill-github <source folder>` and ask for a new version. The skill's "New version of a published skill" section lists the steps.
