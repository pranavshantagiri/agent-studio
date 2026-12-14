# Tool / CLI quality bar

**Pass = every criterion scores ≥ 4 and every automatic gate is green.** The critic installs the tool in a
clean environment and uses it from the README alone. Evidence goes to `.studio/evidence/`.

## Rubric (0–5 each)
| Criterion | 2 looks like | 5 looks like |
|---|---|---|
| **First run** | Install steps missing or wrong; first command fails | Install in one command; the README's first example works copy-pasted in under 2 minutes |
| **Interface design** | Inconsistent flags; required positional soup; surprising defaults | Verb-noun commands, conventional flags (`-h`, `--version`, `-o`, `--dry-run`), safe defaults, stdout for data and stderr for messages |
| **Error messages** | Stack traces; "Error: invalid input" | Says what went wrong, with the value, and what to do next; non-zero exit codes that differ by failure kind |
| **Correctness and tests** | Happy path only; no tests | Tests cover the main commands, edge cases (empty, huge, unicode, missing files) and errors; all pass |
| **Safety** | Overwrites or deletes without asking; secrets printed | Destructive actions need `--force` or confirm; `--dry-run` where it changes things; no secrets in logs |
| **Docs and output** | README is a stub; output is unparseable noise | README with install, 3 real examples and options; `--help` matches; quiet by default, `--json` or plain parseable output where useful |
| **Brief fit** | Solves a different problem; extra features | Every acceptance criterion works as written; nothing from Won't |

## Automatic gates
- Test suite passes (`pytest`, `npm test`, `cargo test`, ...), 0 failures; linter clean if configured.
- `<tool> --help` and `<tool> <subcommand> --help` exit 0 and list every option; `--version` prints a version.
- Clean install from the repo in a fresh venv/temp dir succeeds; the README's examples run as written (scripted).
- Bad input test: missing file, wrong type, empty input, unknown flag each give a one-line message and a non-zero exit, no stack trace.
- Works on the user's OS (Windows path and shell quirks checked when the user is on Windows).
- Transcript of the README examples and the bad-input runs saved to `.studio/evidence/`.

## Brief fit: how the critic checks
1. Run each acceptance criterion in `.studio/brief.md` as a command; any fail caps Brief fit at 2.
2. From `.studio/person.md`: who runs it and how (terminal comfort, OS, scripted or by hand). A tool for a non-developer with no friendly errors caps Error messages at 2.
3. Command and flag names use the user's words for their domain.
4. Report each score with one line of evidence and one fix for anything < 4.
