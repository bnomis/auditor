# TODO

Open work only, in implementation order, nearest first. Finished items move to
`DONE.md` unchanged. See the shared `todo-add` and `todo-review` skills for
the shape of an item.

## No check enforces the argparse rule, so argparse calls are written with their arguments on one line

<!-- doc-counts: accept-start found on 2026-12-28 - a dated record, not a claim about the present -->
Found on 2026-12-28 in another project, by review: 21 argparse calls
(`add_argument`, `ArgumentParser`) had all their arguments on one line, some
in code written that day, while every auditme hook and ruff passed. The shared
rule `python/argparse.md` asks for a trailing comma after the last argument so
that each argument sits on its own line.
<!-- doc-counts: accept-end -->

Cause: no rule in `src/auditor/catalogue/rules/` checks argparse calls, and
ruff cannot stand in for one: `ruff format` splits a call over lines only when
it already ends in a magic trailing comma, so a call that fits the line length
stays on one line, and ruff's `COM812` asks for a trailing comma only in a
call already spread over lines.

Fix direction: add a `check` rule, say `argparse-call-layout`, with its
`rule.toml`, `rule.md`, `check.py` and tests as the other rules have, and list
it in a pack in `src/auditor/catalogue/packs.toml`. Through the AST, flag a
call to `ArgumentParser`, `add_argument`, `add_parser`, `add_subparsers`,
`add_argument_group` or `add_mutually_exclusive_group` that has arguments and
no trailing comma before its closing parenthesis. The fix it names is to add
the comma and run `ruff format`.
