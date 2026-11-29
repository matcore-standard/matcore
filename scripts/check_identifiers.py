#!/usr/bin/env python3
"""Check identifiers against schema/identifier-schemes.yaml (decision 0014).

identifier_errors() checks one value against its scheme's pattern and check digit (the check
lives in the matcore package, src/matcore/identifiers.py, decision 0089); table_errors() checks
that each table entry is complete and that its own example passes; scheme_terms_errors() checks that a
`scheme` property under an `identifier` lists only schemes the table defines. Called by
scripts/validate_schema.py; identifier_errors() is also what an instance validator applies.
"""
from pathlib import Path

import yaml

from matcore.identifiers import CHECKSUMS
from matcore.identifiers import identifier_errors as scheme_errors

ROOT = Path(__file__).resolve().parents[1]
SCHEMES = yaml.safe_load((ROOT / 'schema/identifier-schemes.yaml').read_text())['schemes']
FIELDS = {'identifies', 'form', 'pattern', 'checksum', 'example', 'source'}


def identifier_errors(scheme, value, schemes=SCHEMES):
    """Return the errors of an identifier value, as messages, against the repository's scheme table by default.

    scheme (str): the identifier's scheme; value (str): its value; schemes (dict): the scheme table.
    """
    return scheme_errors(scheme, value, schemes)


def table_errors(schemes):
    """Return the errors in a scheme table, as messages.

    schemes (dict): scheme name -> entry, as in schema/identifier-schemes.yaml.
    """
    out = []
    for name, s in schemes.items():
        if set(s) != FIELDS:
            out.append(f'{name}: fields must be {sorted(FIELDS)}')
        elif s['checksum'] not in CHECKSUMS:
            out.append(f'{name}: unknown checksum {s["checksum"]!r}')
        else:
            out += [f'{name}: example {e}' for e in identifier_errors(name, s['example'], schemes)]
    return out


def scheme_terms_errors(props, path):
    """Return errors for schemes that a `scheme` property under an `identifier` lists but the table lacks.

    props (list[dict]): properties, with nested subproperties; path (str): location for messages.
    """
    out = []
    for p in props:
        here = f"{path}/{p['name']}"
        for sub in p.get('subproperties') or []:
            if p['name'] == 'identifier' and sub['name'] == 'scheme':
                out += [f'{here}/scheme: term {t!r} is not in identifier-schemes.yaml'
                        for t in (sub.get('values') or {}).get('terms', []) if t not in SCHEMES]
        out += scheme_terms_errors(p.get('subproperties') or [], here)
    return out
