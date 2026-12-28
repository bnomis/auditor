# argparse-call-layout

Flag a call to `ArgumentParser`, `add_argument`, `add_parser`,
`add_subparsers`, `add_argument_group` or `add_mutually_exclusive_group` that
passes arguments and has no trailing comma after the last one. The shared
`python/argparse.md` rule asks for that comma so that `ruff format` puts each
argument on its own line; ruff alone does not ask for it, because `ruff
format` keeps a call that fits the line length on one line and `COM812` asks
for the comma only in a call already split over lines.

The variant is the name called. The fix is to add the comma and run
`ruff format`.
