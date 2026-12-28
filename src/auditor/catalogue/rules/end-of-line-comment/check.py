import io
import re
import tokenize
import typing

import auditor.api

if typing.TYPE_CHECKING:
    import pathlib


# Pragmas that work only at the end of the line they apply to, so they stay there.
PRAGMA_PREFIXES = ('fmt:', 'noqa', 'pragma:', 'pyright:', 'type:')

# An auditme accept marker, the start of the checker's own pattern for one.
ACCEPT_MARKER = re.compile(r'#\s*auditme:\s*accept\b')

# Tokens that are not code: a comment after only these sits on its own line.
NON_CODE_TOKENS = frozenset(
    {
        tokenize.COMMENT,
        tokenize.DEDENT,
        tokenize.ENCODING,
        tokenize.ENDMARKER,
        tokenize.INDENT,
        tokenize.NEWLINE,
        tokenize.NL,
    },
)


def end_of_line_comments(lines: list[str]) -> list[tuple[int, str]]:
    """Return the line number and text of each comment that follows code on its line, pragmas excepted."""
    source = ''.join(f'{line}\n' for line in lines)
    code_lines: set[int] = set()
    found: list[tuple[int, str]] = []
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type not in NON_CODE_TOKENS:
            # A multi-line token (a string) puts code on every line it spans.
            code_lines.update(range(token.start[0], token.end[0] + 1))
            continue
        if token.type != tokenize.COMMENT or token.start[0] not in code_lines:
            continue
        if token.string.lstrip('#').strip().lower().startswith(PRAGMA_PREFIXES):
            continue
        found.append((token.start[0], token.string))
    return found


def check(scope: pathlib.Path, src_root: pathlib.Path) -> None:
    """Flag a comment written at the end of a code line rather than on its own line above it."""
    for path in auditor.api.all_py_files(src_root):
        rel = auditor.api.relpath(path, scope)
        lines = auditor.api.source_lines(path)

        # A file that does not parse is reported by the parse check, and would not tokenize either.
        if auditor.api.read_and_parse(path) is None:
            continue
        for lineno, comment in end_of_line_comments(lines):
            accept = auditor.api.accept_reason(lines, lineno, rule='end-of-line-comment')
            auditor.api.emit(
                rule='end-of-line-comment',
                variant='accept-marker' if ACCEPT_MARKER.match(comment) else 'comment',
                path=rel,
                line=lineno,
                evidence=lines[lineno - 1].strip()[:200],
                accepted=bool(accept),
                accepted_reason=accept,
            )
