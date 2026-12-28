"""Tests for the checks of the `argparse-call-layout` rule."""

import collections.abc
import pathlib

import auditor.testing

Builder = collections.abc.Callable[[dict[str, str]], pathlib.Path]
Runner = collections.abc.Callable[..., list[dict]]

LAYOUT = auditor.testing.load_check(__file__)


def test_a_one_line_add_argument_is_a_hit(project: Builder, run_check: Runner) -> None:
    root = project(
        {
            'src/probe/cli.py': """
            import argparse

            parser = argparse.ArgumentParser(prog='probe',)
            parser.add_argument('--name', help='The name')
            """,
        },
    )
    hits = run_check(LAYOUT, root)
    assert [(hit['rule'], hit['variant'], hit['line']) for hit in hits] == [('argparse-call-layout', 'add_argument', 4)]


def test_each_argparse_call_name_is_checked(project: Builder, run_check: Runner) -> None:
    root = project(
        {
            'src/probe/cli.py': """
            import argparse
            from argparse import ArgumentParser

            parser = ArgumentParser(prog='probe')
            other = argparse.ArgumentParser(description='other')
            sub = parser.add_subparsers(dest='command')
            run = sub.add_parser('run', help='Run it')
            group = run.add_argument_group('output')
            either = run.add_mutually_exclusive_group(required=True)
            """,
        },
    )
    assert sorted(hit['variant'] for hit in run_check(LAYOUT, root)) == [
        'ArgumentParser',
        'ArgumentParser',
        'add_argument_group',
        'add_mutually_exclusive_group',
        'add_parser',
        'add_subparsers',
    ]


def test_a_trailing_comma_on_one_line_or_split_is_not_a_hit(project: Builder, run_check: Runner) -> None:
    root = project(
        {
            'src/probe/cli.py': """
            import argparse

            parser = argparse.ArgumentParser(prog='probe',)
            parser.add_argument(
                '--name',
                help='The name',  # the last one, with a comma
            )
            parser.add_argument(
                '--count',
                type=int,
                **{'help': 'How many'},
            )
            """,
        },
    )
    assert run_check(LAYOUT, root) == []


def test_a_split_call_with_no_trailing_comma_is_a_hit(project: Builder, run_check: Runner) -> None:
    root = project(
        {
            'src/probe/cli.py': """
            import argparse

            parser = argparse.ArgumentParser(prog='probe',)
            parser.add_argument(
                '--name',
                help='Café, bar'  # a comma, only in the comment
            )
            """,
        },
    )
    assert [hit['line'] for hit in run_check(LAYOUT, root)] == [4]


def test_a_call_with_no_arguments_or_another_name_is_not_a_hit(project: Builder, run_check: Runner) -> None:
    root = project(
        {
            'src/probe/cli.py': """
            import argparse

            parser = argparse.ArgumentParser()
            args = parser.parse_args(['--name', 'x'])
            print(args, sep='')
            """,
        },
    )
    assert run_check(LAYOUT, root) == []


def test_an_accept_marker_accepts_the_hit(project: Builder, run_check: Runner) -> None:
    root = project(
        {
            'src/probe/cli.py': """
            import argparse

            parser = argparse.ArgumentParser(prog='probe')  # auditme: accept[argparse-call-layout] kept short on purpose
            """,
        },
    )
    hits = run_check(LAYOUT, root)
    assert [(hit['accepted'], hit['accepted_reason']) for hit in hits] == [(True, 'kept short on purpose')]
