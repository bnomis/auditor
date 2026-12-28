import ast
import typing

import auditor.api

if typing.TYPE_CHECKING:
    import pathlib


ARGPARSE_CALLS = frozenset(
    {
        'ArgumentParser',
        'add_argument',
        'add_argument_group',
        'add_mutually_exclusive_group',
        'add_parser',
        'add_subparsers',
    },
)


def called_name(call: ast.Call) -> str | None:
    if isinstance(call.func, ast.Attribute):
        return call.func.attr
    if isinstance(call.func, ast.Name):
        return call.func.id
    return None


def text_between(lines: list[str], start: tuple[int, int], end: tuple[int, int]) -> str:
    """Return the source from `start` up to `end`, each line's comment removed.

    Lines count from 1 and columns are UTF-8 byte offsets, as `ast` gives them."""
    (start_line, start_col), (end_line, end_col) = start, end
    encoded = [line.encode('utf-8') for line in lines[start_line - 1 : end_line]]
    if start_line == end_line:
        pieces = [encoded[0][start_col:end_col]]
    else:
        pieces = [encoded[0][start_col:], *encoded[1:-1], encoded[-1][:end_col]]
    return '\n'.join(piece.decode('utf-8', errors='replace').split('#', 1)[0] for piece in pieces)


def lacks_trailing_comma(call: ast.Call, lines: list[str]) -> bool:
    arguments: list[ast.expr | ast.keyword] = [*call.args, *call.keywords]
    if not arguments:
        return False

    # A lone generator argument cannot take a trailing comma.
    if len(arguments) == 1 and isinstance(arguments[0], ast.GeneratorExp):
        return False

    # The text after the last argument, up to the closing parenthesis, holds the comma if there is one.
    last = max(arguments, key=lambda node: (node.end_lineno or 0, node.end_col_offset or 0))
    if last.end_lineno is None or last.end_col_offset is None or call.end_lineno is None or call.end_col_offset is None:
        return False
    tail = text_between(lines, (last.end_lineno, last.end_col_offset), (call.end_lineno, call.end_col_offset - 1))
    return ',' not in tail


def check(scope: pathlib.Path, src_root: pathlib.Path) -> None:
    """Flag an argparse call whose last argument has no trailing comma, so `ruff format` keeps it on one line."""
    for path in auditor.api.all_py_files(src_root):
        rel = auditor.api.relpath(path, scope)
        lines = auditor.api.source_lines(path)
        tree = auditor.api.read_and_parse(path)
        if tree is None:
            continue
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            name = called_name(node)
            if name not in ARGPARSE_CALLS or not lacks_trailing_comma(node, lines):
                continue
            accept = auditor.api.accept_reason(lines, node.lineno, rule='argparse-call-layout')
            auditor.api.emit(
                rule='argparse-call-layout',
                variant=name,
                path=rel,
                line=node.lineno,
                evidence=lines[node.lineno - 1].strip()[:200],
                accepted=bool(accept),
                accepted_reason=accept,
            )
