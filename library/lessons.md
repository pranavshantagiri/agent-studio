# Lessons (newest first)
Format: `- YYYY-MM-DD — stack — problem → cause → fix`

- 2026-12-14 — studio/hooks — Agents ignored new instructions sent inside a blocked tool call → models rightly treat tool output as untrusted → hold the worker and deliver instructions over a trusted channel (SendMessage / typed input).
- 2026-12-15 — studio/budgets — A budget pause froze the Director's own session for an hour → budget orders matched the "director" worker → budgets never pause the Director.
