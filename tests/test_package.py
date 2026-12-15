"""The matcore package validates a record against the JSON Schema of the version it names and reports each finding
by JSON pointer, from Python and from the command line (decision 0089 items 2 and 3)."""
import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

import matcore
from matcore import Finding, validate
from matcore.releases import load_schema, sections, supported_versions

ROOT = Path(__file__).resolve().parents[1]
# The minimal and DFT examples describe one dataset; together they are a whole record (0094 item 1).
RECORD = json.loads((ROOT / 'examples/minimal.json').read_text(encoding='utf-8')) | json.loads(
    (ROOT / 'examples/dft.json').read_text(encoding='utf-8'))
RELEASES = [r['version'] for r in yaml.safe_load((ROOT / 'schema/releases.yaml').read_text())['releases']]


def with_version(record, version):
    """Return a copy of record naming another standard version.

    record (dict): a MatCore record; version (str): the version it is to name.
    """
    r = copy.deepcopy(record)
    r['minimal']['matcore']['standard-version'] = version
    return r


def test_every_release_with_a_json_schema_is_bundled():
    """A record names the version it follows, so the package carries the schema of each release that has one; JSON
    Schemas exist from 0.8.0 (0078)."""
    with_schema = [v for v in RELEASES if tuple(map(int, v.split('.'))) >= (0, 8, 0)]
    assert supported_versions() == sorted(with_schema, key=lambda v: tuple(map(int, v.split('.'))))
    for v in with_schema:
        assert load_schema(v)['title'] == f'MatCore record, standard version {v}'
        assert set(sections(v)) == set(load_schema(v)['properties'])  # each section's YAML is bundled with it


def test_a_conforming_record_has_no_findings():
    """The standard's own minimal and DFT examples, one record, follow the current release."""
    assert validate(RECORD) == []


def test_a_finding_points_to_the_offending_value():
    """A viewer underlines a finding and a person finds it by its JSON pointer; the rule says what was broken."""
    r = copy.deepcopy(RECORD)
    r['minimal']['computation'][0]['task'] = 7
    findings = validate(r)
    assert Finding('/minimal/computation/0/task', 'error', 'JSON Schema: type', "7 is not of type 'string'") in findings
    assert all(f.severity == 'error' for f in findings)


def test_an_unexpected_name_is_reported_at_its_own_key():
    """A misspelled name is the error, not the object holding it, so the viewer marks the name itself; each one is a
    finding of its own, and a record's own x- Properties are not reported (0079)."""
    r = copy.deepcopy(RECORD)
    r['minimal']['computation'][0].update({'tsk': 'Dynamics', 'methd': 'PS', 'x-note': 1})
    r['minimal']['structure'][0]['lable'] = 's'
    unexpected = [f for f in validate(r) if f.rule == 'JSON Schema: additionalProperties']
    assert sorted(f.pointer for f in unexpected) == ['/minimal/computation/0/methd', '/minimal/computation/0/tsk',
                                                     '/minimal/structure/0/lable']
    assert all(f.severity == 'error' and 'x-' in f.message for f in unexpected)


def test_a_record_is_checked_against_the_version_it_names():
    """A record that follows 0.9.0 is valid against 0.9.0 even where 0.10.0 changed the rules: 0.9.0's access terms
    are valid there and not in 0.10.0 (0087 item 5). An older version is reported, not refused."""
    old = with_version(RECORD, '0.9.0')
    old['minimal']['matcore']['standard-link'] = 'https://github.com/matcore-standard/matcore/tree/v0.9.0/schema'
    old['minimal']['access'] = {'right': 'open access'}
    findings = validate(old)
    assert [f.severity for f in findings] == ['warning']
    assert findings[0].pointer == '/minimal/matcore/standard-version' and supported_versions()[-1] in findings[0].message
    new = with_version(old, supported_versions()[-1])
    assert any(f.pointer == '/minimal/access/right' and f.severity == 'error' for f in validate(new))


@pytest.mark.parametrize('version', ['0.7.0', '9.9.9', None])
def test_a_record_without_a_bundled_schema_is_reported(version):
    """Without the schema of its version a record cannot be checked; the finding says so instead of guessing."""
    r = copy.deepcopy(RECORD)
    if version is None:
        del r['minimal']['matcore']['standard-version']
    else:
        r['minimal']['matcore']['standard-version'] = version
    findings = validate(r)
    assert len(findings) == 1 and findings[0].severity == 'error'
    assert findings[0].pointer == '/minimal/matcore/standard-version'


def run(*args):
    """Run the matcore command line and return the completed process.

    args (str): its arguments.
    """
    return subprocess.run([sys.executable, '-m', 'matcore', *args], capture_output=True, text=True)


def test_the_command_line_reports_findings_and_fails_on_errors(tmp_path):
    """`matcore validate` serves scripts and CI: one line per finding, exit status 1 when any is an error, and JSON
    on request for a viewer or another program (0089 item 3)."""
    good, bad = tmp_path / 'good.json', tmp_path / 'bad.json'
    good.write_text(json.dumps(RECORD))
    r = copy.deepcopy(RECORD)
    r['minimal']['computation'][0]['task'] = 7
    bad.write_text(json.dumps(r))
    ok = run('validate', str(good))
    assert ok.returncode == 0 and 'no findings' in ok.stdout
    failed = run('validate', str(bad))
    assert failed.returncode == 1 and f'{bad}: error /minimal/computation/0/task' in failed.stdout
    out = json.loads(run('validate', '--json', str(bad)).stdout)
    assert out[str(bad)][0] == {'pointer': '/minimal/computation/0/task', 'severity': 'error',
                                'rule': 'JSON Schema: type', 'message': "7 is not of type 'string'"}


def test_a_file_that_is_not_json_is_an_error(tmp_path):
    """A viewer's Evaluate on a half-edited file must report where the JSON breaks, not crash."""
    f = tmp_path / 'broken.json'
    f.write_text('{"minimal": ')
    result = run('validate', str(f))
    assert result.returncode == 1 and 'error' in result.stdout and 'JSON' in result.stdout


def test_the_package_has_a_version():
    """A tools release carries its own version, apart from the standard's (0089 item 2; 0085)."""
    assert matcore.__version__
