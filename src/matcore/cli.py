"""The matcore command line (decision 0089 item 2).

matcore validate [--json] FILE...   prints the findings of each record; exits 1 when any finding is an error.
matcore examples                    lists the bundled example records with their titles.
matcore example NAME                prints an example record as JSON.
matcore view [FILE]                 opens the viewer in the browser, served from this machine.
matcore skill install DIR           copies the skill for writing records to DIR/writing-matcore-records/.
"""
import argparse
import json
import shutil
import sys
from importlib.resources import as_file, files
from pathlib import Path

from . import examples
from .validate import Finding, validate


def findings_of(path):
    """Return the findings of a record file, a file that is not JSON being one error.

    path (str): the file's path.
    """
    with open(path, encoding='utf-8') as f:
        return findings_of_text(f.read())


def findings_of_text(text):
    """Return the findings of a record's text, text that is not JSON being one error at its line and column.

    text (str): the record as written.
    """
    try:
        record = json.loads(text)
    except json.JSONDecodeError as e:
        return [Finding('', 'error', 'JSON (RFC 8259)', f'Not valid JSON: {e.msg} at line {e.lineno}, column {e.colno}.')]
    return validate(record)


def view_record(file, port, browser):
    """Serve the viewer until interrupted and return 0.

    file (str | None): a record to open first; port (int): the port, 0 for any free one; browser (bool): whether to
    open the address in the browser.
    """
    import webbrowser
    from .viewer import serve
    server = serve(file, port)
    url = f'http://127.0.0.1:{server.server_address[1]}/'
    print(f'MatCore viewer at {url} (Ctrl-C to stop)', flush=True)
    if browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    server.server_close()
    return 0


SKILL = 'writing-matcore-records'


def install_skill(directory, force):
    """Copy the bundled skill to DIR/writing-matcore-records/, print that path and return 0, or return 1 when the
    folder exists and force is false (decision 0090, third amendment).

    directory (str): the folder an agent reads skills from; force (bool): whether to replace an existing copy.
    """
    target = Path(directory) / SKILL
    if target.exists() and not force:
        print(f'{target} exists; give --force to replace it.', file=sys.stderr)
        return 1
    with as_file(files(__package__).joinpath('skills', SKILL)) as source:
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(source, target, ignore=shutil.ignore_patterns('__pycache__'))
    print(target)
    return 0


def main(argv=None):
    """Run the command line and return its exit status.

    argv (list[str] | None): the arguments, sys.argv[1:] when None.
    """
    parser = argparse.ArgumentParser(prog='matcore', description='Tools for MatCore metadata records.')
    commands = parser.add_subparsers(dest='command', required=True)
    check = commands.add_parser('validate', help='check records against the standard version each one names')
    check.add_argument('--json', action='store_true', help='print the findings as JSON')
    check.add_argument('files', nargs='+', metavar='FILE')
    commands.add_parser('examples', help='list the bundled example records')
    show = commands.add_parser('example', help='print an example record as JSON')
    show.add_argument('name', choices=examples.names(), metavar='NAME')
    view = commands.add_parser('view', help='open the viewer in the browser, served from this machine')
    view.add_argument('file', nargs='?', metavar='FILE', help='a record to open')
    view.add_argument('--port', type=int, default=0, help='the port to serve on (default: any free one)')
    view.add_argument('--no-browser', action='store_true', help='print the address without opening it')
    skill = commands.add_parser('skill', help='the skill for writing MatCore records').add_subparsers(
        dest='action', required=True)
    install = skill.add_parser('install', help=f'copy the skill to DIR/{SKILL}/')
    install.add_argument('directory', metavar='DIR', help='the folder your agent reads skills from')
    install.add_argument('--force', action='store_true', help='replace a copy already there')
    args = parser.parse_args(argv)
    if args.command == 'skill':
        return install_skill(args.directory, args.force)
    if args.command == 'view':
        return view_record(args.file, args.port, not args.no_browser)
    if args.command == 'examples':
        for name in examples.names():
            print(f'{name}: {examples.load(name)["minimal"]["title"]}')
        return 0
    if args.command == 'example':
        json.dump(examples.load(args.name), sys.stdout, indent=2, ensure_ascii=False)
        print()
        return 0
    results = {path: findings_of(path) for path in args.files}
    if args.json:
        json.dump({p: [f.to_dict() for f in fs] for p, fs in results.items()}, sys.stdout, indent=1, ensure_ascii=False)
        print()
    else:
        for path, fs in results.items():
            print(f'{path}: no findings' if not fs else '\n'.join(
                f'{path}: {f.severity} {f.pointer or "/"} {f.message} ({f.rule})' for f in fs))
    return int(any(f.severity == 'error' for fs in results.values() for f in fs))
