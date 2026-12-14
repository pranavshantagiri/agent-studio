# Playbook: tool / CLI / library

Environment: `core` (no extra MCP). Stack default: the language the user names, else Python stdlib or Node with no heavy dependencies.

## Departments and owned folders
| Department | Owns | Notes |
|---|---|---|
| core | `src/` or package dir | the logic, pure functions first, I/O at the edges |
| cli | `cli.*`, `bin/` | argument parsing, help text, exit codes, output formats |
| docs | `README.md`, `docs/`, `examples/` | install, usage with real examples |
| qa | `tests/`, `.studio/qa/` | unit tests, golden-output tests, error-path tests |

## Phases (gate in brackets)
1. **Spec**: inputs, outputs, commands, error behavior, non-goals. [approved]
2. **Skeleton**: package layout, entry point, one command end to end, test runner. [tests run green]
3. **Core**: all commands/features. [each has a test]
4. **Hardening**: bad input, missing files, large input, Windows paths. [error tests pass; no tracebacks for user errors]
5. **Docs and ship**: README with real examples, install step verified from a clean folder. [fresh-clone run works]

## Typical acceptance criteria
- `--help` is accurate; non-zero exit on failure; errors go to stderr.
- Works on Windows and POSIX paths.
- Machine-readable output option (`--json`) where output is data.
- Test suite passes from a clean checkout with one command.

## Pitfalls
- Hidden global state or network use without a flag.
- Writing outside the target folder; always confirm destructive actions.
- Output that changes shape between runs; keep it stable and sorted.
