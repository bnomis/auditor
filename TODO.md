# TODO

Open work only, in implementation order, nearest first. Finished items move to
`DONE.md` unchanged. See the shared `todo-add` and `todo-review` skills for
the shape of an item.

## No check enforces the code-layout rule, so comments are written at the end of code lines

<!-- doc-counts: accept-start found on 2026-12-28 - a dated record, not a claim about the present -->
Found on 2026-12-28 in another project, by review: 162 comments sat at the
end of code lines in its package, on constants, dataclass fields and
statements, while every auditme hook and ruff passed. The shared rule
`python/code-layout.md` (added 2026-12-28) asks for every comment on its own
line above the code it describes, except tool pragmas that only work at the
end of their line.
<!-- doc-counts: accept-end -->

Cause: no rule in `src/auditor/catalogue/rules/` looks at comment placement,
and ruff's comment rules (`E261`, `E262`) check only the spacing of an inline
comment, not that it exists.

Fix direction: add a `check` rule, say `end-of-line-comment`, laid out as
`argparse-call-layout` is and listed in a pack in
`src/auditor/catalogue/packs.toml`. Through `tokenize`, flag a `COMMENT`
token that follows code on its line, except one that starts with `# noqa`,
`# type:` or `# pragma:`. A trailing `# auditme: accept[...]` is flagged too,
since the checker honours the marker on the line above.
