"""Whole-record examples ship with the matcore package and follow the standard: CI checks them against the standard in
the working tree, a release makes them name it, and a package is published only with examples its bundled release
accepts (decision 0089 item 6)."""
import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from matcore import examples
from matcore.validate import conformance

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from build_json_schema import SECTIONS, build  # noqa: E402
from check_identifiers import SCHEMES  # noqa: E402

CURRENT = yaml.safe_load((ROOT / 'schema/releases.yaml').read_text())['releases'][0]['version']
STANDARD = (build(), {k: yaml.safe_load((ROOT / f'schema/{k}.yaml').read_text())['properties'] for k in SECTIONS},
            SCHEMES, yaml.safe_load((ROOT / 'schema/units.yaml').read_text())['units'])


def test_the_package_ships_examples():
    """A user learns the standard from whole records of typical datasets, listed and loaded by name."""
    names = examples.names()
    assert names == sorted(names) and len(names) >= 2
    for name in names:
        assert examples.load(name)['minimal']['title']


@pytest.mark.parametrize('name', examples.names())
def test_each_example_follows_the_standard_in_the_working_tree(name):
    """Examples follow the standard (0012): a change to the schema that an example no longer satisfies fails here, so
    the change updates the example with it. Notes (info) are allowed; errors and warnings are not."""
    findings = conformance(examples.load(name), *STANDARD)
    assert [f for f in findings if f.severity != 'info'] == []


@pytest.mark.parametrize('name', examples.names())
def test_each_example_names_the_current_release(name):
    """A release makes every example name it, as examples/minimal.json does (0086 item 15)."""
    matcore = examples.load(name)['minimal']['matcore']
    assert matcore['standard-version'] == CURRENT
    assert matcore['standard-link'] == f'https://github.com/matcore-standard/matcore/tree/v{CURRENT}/schema'


def run(*args):
    """Run the matcore command line and return the completed process.

    args (str): its arguments.
    """
    return subprocess.run([sys.executable, '-m', 'matcore', *args], capture_output=True, text=True)


def test_the_command_line_lists_and_prints_examples():
    """`matcore examples` lists each example with its title; `matcore example NAME` prints it to start a record from."""
    listing = run('examples')
    assert listing.returncode == 0
    for name in examples.names():
        assert f'{name}: {examples.load(name)["minimal"]["title"]}' in listing.stdout
    name = examples.names()[0]
    shown = run('example', name)
    assert shown.returncode == 0 and json.loads(shown.stdout) == examples.load(name)
    assert run('example', 'no-such-example').returncode != 0


def test_a_package_is_published_only_with_examples_its_release_accepts():
    """Between releases the examples follow the working tree, which a bundled release may not accept; the publishing
    workflow checks them against the version they name before anything is built."""
    runs = [s.get('run', '') for s in
            yaml.safe_load((ROOT / '.github/workflows/publish-package.yml').read_text())['jobs']['build']['steps']]
    assert runs.index('uv run matcore validate src/matcore/examples/*.json') < runs.index('uv build')
