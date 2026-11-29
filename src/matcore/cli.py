"""The matcore command line (decision 0089 item 2).

matcore validate [--json] FILE...   prints the findings of each record; exits 1 when any finding is an error.
"""
import argparse
import json
import sys

from .validate import Finding, validate


def findings_of(path):
    """Return the findings of a record file, a file that is not JSON being one error.

    path (str): the file's path.
    """
    try:
        with open(path, encoding='utf-8') as f:
            record = json.load(f)
    except json.JSONDecodeError as e:
        return [Finding('', 'error', 'JSON (RFC 8259)', f'Not valid JSON: {e.msg} at line {e.lineno}, column {e.colno}.')]
    return validate(record)


def main(argv=None):
    """Run the command line and return its exit status.

    argv (list[str] | None): the arguments, sys.argv[1:] when None.
    """
    parser = argparse.ArgumentParser(prog='matcore', description='Tools for MatCore metadata records.')
    commands = parser.add_subparsers(dest='command', required=True)
    check = commands.add_parser('validate', help='check records against the standard version each one names')
    check.add_argument('--json', action='store_true', help='print the findings as JSON')
    check.add_argument('files', nargs='+', metavar='FILE')
    args = parser.parse_args(argv)
    results = {path: findings_of(path) for path in args.files}
    if args.json:
        json.dump({p: [f.to_dict() for f in fs] for p, fs in results.items()}, sys.stdout, indent=1, ensure_ascii=False)
        print()
    else:
        for path, fs in results.items():
            print(f'{path}: no findings' if not fs else '\n'.join(
                f'{path}: {f.severity} {f.pointer or "/"} {f.message} ({f.rule})' for f in fs))
    return int(any(f.severity == 'error' for fs in results.values() for f in fs))
