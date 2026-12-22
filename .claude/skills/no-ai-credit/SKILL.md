---
name: no-ai-credit
description: Keep AI credit (Co-Authored-By lines, "Generated with ..." footers) out of a project's commits and pull requests. Typed at the start, none are ever added; typed at the end, existing ones are removed. Use when the user types /no-ai-credit, or asks to remove AI attribution, co-authors or collaborators.
argument-hint: "[<idea or project>] | status | undo"
---

# /no-ai-credit

The user typed: `$ARGUMENTS`

The user is choosing how their own commits are signed. `bridge/credit.py` in the studio folder does the work; run it with
`--repo <project folder>`. The project is the one named, else the one being worked on, else the current repository.

1. **Always**: `python bridge/credit.py off --repo <repo>`. New commits are cleaned by a git hook, whichever tool or agent
   writes them. From now on add no credit lines yourself to commits, pull requests or READMEs for this project, and
   put "no AI credit lines" in every worker's task. In a new studio run do this right after `git init`, before the first commit.
2. **If commits already exist**: `python bridge/credit.py strip --repo <repo>`. It changes messages only, on commits that
   aren't online yet, and keeps a backup branch. Say how many it cleaned and name the backup.
3. **If status shows commits already pushed**: explain that removing those rewrites public history: links to old commits
   break, and anyone with a copy must re-download. Ask. Only on a yes: `strip --pushed`, then
   `git push --force-with-lease`. GitHub's contributor list can take a while to catch up.
4. If text after the command is an idea, do step 1 for it and carry on with `/studio <idea>`.

`status` → `credit.py status`. `undo` → `credit.py on`; the backup branch still holds the old messages.

This covers commit and pull request credit only. Leave licences and credits for other people's work alone, and if somebody
asks whether AI was used, don't deny it.
