# end-of-line-comment

Flag a comment that follows code on its line. The shared
`python/code-layout.md` rule asks for every comment on its own line, above the
code it describes, constants and dataclass fields included; ruff does not ask
for it, because `E261` and `E262` check only the spacing of an inline comment,
not that it is there.

A tool pragma that works only at the end of its line is not flagged: a comment
that starts with `noqa`, `type:`, `pragma:`, `fmt:` or `pyright:`. A trailing
`# auditme: accept[...]` marker is flagged, since the checker honours the
marker on the line above as well.

The variant is `accept-marker` for an accept marker and `comment` for any
other comment. The fix is to move the comment onto its own line above the
code, at the code's indentation.
