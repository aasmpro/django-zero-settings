#!/usr/bin/env -S uv run --locked python
"""Check documentation, run examples, and maintain comparison pages and evidence."""

import argparse


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check", help="Validate the built documentation")
    examples = commands.add_parser(
        "examples", help="Run documentation examples in isolated environments"
    )
    examples.add_argument("--package", help="Use this local ZeroSettings wheel")
    comparison = commands.add_parser("comparison", help="Maintain comparison pages and evidence")
    comparison.add_argument("action", choices=("render", "refresh", "verify"))
    comparison.add_argument("arguments", nargs=argparse.REMAINDER, help="Action-specific options")
    args = parser.parse_args(argv)
    if args.command == "comparison":
        if args.action == "render":
            from _tools.comparison_render import main as command
        elif args.action == "refresh":
            from _tools.comparison_refresh import main as command
        else:
            from _tools.comparison_verify import main as command
        return command(args.arguments)
    if args.command == "check":
        from _tools.docs_check import main as command
    else:
        from _tools.docs_examples import main as command

        return command(["--package", args.package] if args.package else [])
    return command()


if __name__ == "__main__":
    raise SystemExit(main())
