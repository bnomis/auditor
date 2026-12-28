"""Tests for the checks of the `end-of-line-comment` rule."""

import collections.abc
import pathlib

import auditor.testing

Builder = collections.abc.Callable[[dict[str, str]], pathlib.Path]
Runner = collections.abc.Callable[..., list[dict]]

END_OF_LINE = auditor.testing.load_check(__file__)


def test_a_comment_after_code_is_a_hit(project: Builder, run_check: Runner) -> None:
    root = project(
        {
            'src/probe/mod.py': """
            import dataclasses

            DEFAULT_WORKERS = 8  # requests in flight at once


            @dataclasses.dataclass
            class Job:
                name: str  # shown in the log
            """,
        },
    )
    hits = run_check(END_OF_LINE, root)
    assert [(hit['rule'], hit['variant'], hit['line']) for hit in hits] == [
        ('end-of-line-comment', 'comment', 3),
        ('end-of-line-comment', 'comment', 8),
    ]


def test_a_comment_on_its_own_line_is_not_a_hit(project: Builder, run_check: Runner) -> None:
    root = project(
        {
            'src/probe/mod.py': """
            # Requests sent at once.
            DEFAULT_WORKERS = 8

            CALLS = (
                # the first call
                'run',
            )
            """,
        },
    )
    assert run_check(END_OF_LINE, root) == []


def test_a_hash_inside_a_string_is_not_a_hit(project: Builder, run_check: Runner) -> None:
    root = project(
        {
            'src/probe/mod.py': '''
            COLOUR = '#fff'
            TEXT = """
            # not a comment
            """
            ''',
        },
    )
    assert run_check(END_OF_LINE, root) == []


def test_a_comment_after_a_multi_line_string_is_a_hit(project: Builder, run_check: Runner) -> None:
    root = project(
        {
            'src/probe/mod.py': '''
            TEXT = """
            body
            """  # the closing line holds code
            ''',
        },
    )
    assert [hit['line'] for hit in run_check(END_OF_LINE, root)] == [3]


def test_a_pragma_is_not_a_hit(project: Builder, run_check: Runner) -> None:
    root = project(
        {
            'src/probe/mod.py': """
            import subprocess

            subprocess.run(['ls'], check=True)  # noqa: S603, S607
            value: int = 'x'  # type: ignore[assignment]
            other = 1  # pragma: no cover
            table = [1,2]  # fmt: skip
            again = 2  # pyright: ignore
            loud = 3  # NOQA
            """,
        },
    )
    assert run_check(END_OF_LINE, root) == []


def test_a_trailing_accept_marker_is_a_hit_of_its_own_variant(project: Builder, run_check: Runner) -> None:
    root = project(
        {
            'src/probe/mod.py': """
            CACHE = {}  # auditme: accept[mutable-module-level-exported] cleared by the tests
            """,
        },
    )
    hits = run_check(END_OF_LINE, root)
    assert [(hit['variant'], hit['accepted']) for hit in hits] == [('accept-marker', False)]


def test_an_accept_marker_for_this_rule_accepts_the_hit(project: Builder, run_check: Runner) -> None:
    root = project(
        {
            'src/probe/mod.py': """
            # auditme: accept[end-of-line-comment] kept beside the value on purpose
            LIMIT = 10  # the service's own limit
            """,
        },
    )
    hits = run_check(END_OF_LINE, root)
    assert [(hit['accepted'], hit['accepted_reason']) for hit in hits] == [(True, 'kept beside the value on purpose')]
