"""Validate a MatCore record against the standard version it names: its JSON Schema, then the checks a JSON Schema
cannot make (decision 0089 item 3; matcore.checks).

Each problem is a Finding: where it is (a JSON pointer), how serious it is, which rule it breaks and what is wrong.
"""
import re
from dataclasses import asdict, dataclass

from jsonschema import Draft202012Validator

from .checks import UNKNOWN, check
from .releases import load, load_schema, sections, supported_versions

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


def schema_findings(error):
    """Return the findings of one JSON Schema error: one per unexpected name, at its own key, else one at the value.

    error (jsonschema.ValidationError): the error.
    """
    if error.validator == 'additionalProperties' and isinstance(error.instance, dict):
        named = set(error.schema.get('properties', {}))
        patterns = list(error.schema.get('patternProperties', {}))
        return [Finding(pointer([*error.absolute_path, k]), 'error', 'JSON Schema: additionalProperties',
                        f'{k!r} is not a Property of the standard here; a record\'s own Properties begin with x-.')
                for k in error.instance if k not in named and not any(re.search(p, k) for p in patterns)]
    return [Finding(pointer(error.absolute_path), 'error', f'JSON Schema: {error.validator}', error.message)]


def conformance(record, schema, sections, schemes, units=None):
    """Return the findings of a record against one state of the standard: its JSON Schema, then the other checks.

    record: a parsed JSON value; schema (dict): the JSON Schema; sections (dict): each section's top-level properties,
    by key; schemes (dict): the Annex I scheme table; units (dict | None): Annex U's units, by symbol. validate() passes a bundled release; the repository's CI passes
    the standard in the working tree.
    """
    validator = Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER)
    errors = sorted(validator.iter_errors(record), key=lambda e: (list(map(str, e.absolute_path)), e.message))
    findings = [f for e in errors for f in schema_findings(e)]
    refused = {f.pointer for f in findings if f.severity == 'error'}
    if isinstance(record, dict):
        # An Unknown the schema refuses is reported once, as the error (0091 item 4).
        findings += sorted((Finding(pointer(path), severity, rule, message)
                            for path, severity, rule, message in check(record, sections, schemes, units)
                            if not (rule == UNKNOWN and pointer(path) in refused)),
                           key=lambda f: f.pointer)
    return findings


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
    findings = conformance(record, load_schema(version), sections(version), load(version, 'identifier-schemes')['schemes'],
                           load(version, 'units')['units'])
    if version != supported[-1]:
        findings.append(Finding(VERSION, 'warning', 'minimal › matcore › standard-version',
                                f'The record follows {version}; the current version is {supported[-1]}.'))
    return findings
