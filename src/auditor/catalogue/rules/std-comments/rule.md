## Comments

Do not add comments that restate the code (`# increment i`).

Give each step that is not obvious a short comment above it, saying what the step does and why: the reason for a check, the case a branch handles, where a number comes from.
Such step comments are expected, not noise: do not report them for removal.

Put every comment on its own line above the code it describes, not at the end of the line; tool pragmas (`# noqa`, `# type: ignore`, `# pragma: no cover`) stay at the end of their line.

Function docstrings are not required for all functions but you may add them to describe the purpose and input/output of a function if it helps for understanding.
