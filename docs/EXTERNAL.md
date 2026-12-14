# Existing Git projects

Use Python 3.11+, Git and authenticated Claude Code and Codex executables on PATH. On Windows use native executables. STUDIO_CODEX_EXE can select a specific trusted binary. Choose a checkout you trust with a branch and an initial commit. These commands use the checkout in place. No new repository or copy is created.

```powershell
$repo = "C:\work\example"
.\studio.ps1 -Repo $repo -Action pair -Provider claude "Implement the next item in HANDOFF.md"
.\studio.ps1 -Repo $repo -Action add -Provider codex -Review "Check the latest edits against the acceptance tests"
.\studio.ps1 -Repo $repo -Action status
.\studio.ps1 -Repo $repo -Action next
```

Use **run** for one task, **pair** for implementation followed by read-only review, and **add** to enqueue without starting. The default first provider is Codex. A pair starts review with the provider opposite the one that finished the implementation. A usage limit can cause the same provider to perform both roles. Check the worker history before counting the review as independent.

Each stage makes at most one automatic transfer on recognized usage or context exhaustion. Both agents may receive the task and inspect files. A provider change starts a fresh session with the task and existing edits. Leave instructions, acceptance checks and progress in project files. Neither provider gets the other agent's conversation. The terminal shows the actual report. Completed denotes a completed turn. Review findings, tests and the diff before committing.

## Recovery

Jobs are ordered by submission. Running behind a pending job adds the new task to the queue and reports the conflict. Check status before retrying. A failure, crash or stopped worker leaves the job at the front. Inspect the checkout and verify no writer survived a crash. Use one of the following commands.

```powershell
.\studio.ps1 -Repo $repo -Action resume -Provider claude
.\studio.ps1 -Repo $repo -Action skip
```

Resume keeps review restrictions. Skip drops the oldest pending stage and retains all files. Use one Studio writer per checkout. The lock cannot govern unrelated desktop sessions. Queues and Git snapshots live in the checkout's Git metadata under agent-studio. Task descriptions also appear in local Studio worker records. Use fictional examples and never include credentials.

## CDESK

Open F9. Each attempt appears under its provider and project folder name. Use distinct folder names for project-wide controls. Select a worker and press **p** to interrupt, **r** to launch a fresh attempt, **e** to replace its task and hold until resume, or **s** to stop. Leave the launcher running while paused. An interrupted write may be partial. Scope redirections carefully. Anyone with access to the control file can influence tasks.

These workers expose task and lifecycle events through the existing Studio protocol. Shell receipts, budget enforcement, full terminal mirroring and the slash-command Director's automatic planning are separate features of the original Claude workflow.

## SHERPA

Use the project's npm studio command for all stages. It selects the project-specific Node relay for the existing lock, checkpoints and candidate build settings. The equivalent PowerShell flag is -SherpaRelay. Enable that flag only in a trusted checkout with a compatible scripts/relay.mjs. Use the same backend on resume.
