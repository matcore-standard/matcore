"""Validate a MatCore record against the standard version it names: its JSON Schema, then the checks a JSON Schema
cannot make (decision 0089 item 3; matcore.checks).

Each problem is a Finding: where it is (a JSON pointer), how serious it is, which rule it breaks and what is wrong.
"""
from dataclasses import asdict, dataclass

from jsonschema import Draft202012Validator

from .checks import check
from .releases import load_schema, supported_versions

VERSION = '/minimal/matcore/standard-version'


@dataclass(frozen=True)
class Finding:
    """One problem found in a record.

    pointer (str): the JSON pointer (RFC 6901) of the offending value, '' for the whole record; severity (str):
    'error' (the record does not conform), 'warning' (it conforms, but something should change) or 'info';
    rule (str): the rule applied; message (str): what is wrong.
    """
    pointer: str
    severity: str
    rule: str
    message: str

    def to_dict(self):
        """Return the finding as a dict of its four fields."""
        return asdict(self)


def pointer(path):
    """Return the JSON pointer of a path of keys and indices, escaping ~ and / (RFC 6901 §3).

    path (iterable of str | int): the keys and array indices from the root.
    """
    return ''.join('/' + str(p).replace('~', '~0').replace('/', '~1') for p in path)


def validate(record):
    """Return the findings of a record, an empty list when it conforms.

    record: a parsed JSON value, expected to be a MatCore record.
    """
    try:
        version = record['minimal']['matcore']['standard-version']
    except (KeyError, TypeError):
        return [Finding(VERSION, 'error', 'minimal › matcore › standard-version',
                        'The record does not name the standard version it follows.')]
    supported = supported_versions()
    if version not in supported:
        return [Finding(VERSION, 'error', 'minimal › matcore › standard-version',
                        f'No JSON Schema is bundled for version {version!r}; this package checks versions '
                        f'{", ".join(supported)}.')]
    validator = Draft202012Validator(load_schema(version), format_checker=Draft202012Validator.FORMAT_CHECKER)
    errors = sorted(validator.iter_errors(record), key=lambda e: (list(map(str, e.absolute_path)), e.message))
    findings = [Finding(pointer(e.absolute_path), 'error', f'JSON Schema: {e.validator}', e.message) for e in errors]
    findings += sorted((Finding(pointer(path), severity, rule, message)
                        for path, severity, rule, message in check(record, version)), key=lambda f: f.pointer)
    if version != supported[-1]:
        findings.append(Finding(VERSION, 'warning', 'minimal › matcore › standard-version',
                                f'The record follows {version}; the current version is {supported[-1]}.'))
    return findings
