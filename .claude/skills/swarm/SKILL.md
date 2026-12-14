---
name: swarm
description: "Swarm it" — split one job into independent pieces and run them as parallel subagents right now, without the full studio pipeline. Use when the user types /swarm <job>, says "swarm it", or wants a quick parallel fan-out on the current project.
argument-hint: "<job>" [--n 2-6]
---

# Swarm it

Job: `$ARGUMENTS`

1. **Scope (fast)**: look at the relevant files just enough to split the job. Work in the current project
   (inside `projects/<slug>/` if you're in the studio).
2. **Split** into 2–6 pieces (default up to 4, `--n` overrides, never more than 6) that:
   - each have exclusive files to edit (no overlap between pieces),
   - need nothing from each other to finish,
   - each have 1–3 checkable acceptance criteria.
   If the job can't be split without overlap, say so and run it as one `builder` task.
3. **Launch all pieces in one message** as parallel Agent calls. Pick `subagent_type` per piece:
   `builder` (code), `designer` (UI/visual), `researcher` (facts), `tester` (verification),
   `debugger` (a known failure). Each prompt: absolute folder, the piece, its owned files, its acceptance
   criteria, "edit only your owned files", the reply format of that agent.
4. **Merge**: read the replies, resolve any `NEEDS:` lines yourself or with one more small wave.
5. **Verify**: one `tester` on all acceptance criteria together. Fix failures with `debugger` (max 2 rounds).
6. **Report** in 3–5 lines: pieces, what changed, verification result. If inside a studio project, append
   to `.studio/log.md` and `channel_post` a summary from `swarm`.
