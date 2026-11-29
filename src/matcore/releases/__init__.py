"""Each released version of the MatCore standard, as published with that release (decision 0089, amended 2026-11-29).

A version's folder, e.g. 0.10.0/, holds the tag's `schema/` files and its generated JSON Schema,
`matcore.schema.json`, all copied unchanged. JSON Schemas exist from release 0.8.0.
"""
import json
from functools import cache
from importlib.resources import files

import yaml

NOT_SECTIONS = {'identifier-schemes', 'meta-schema', 'releases', 'units'}


def _key(version):
    """Return a version as a tuple of integers, for ordering.

    version (str): a version MAJOR.MINOR.PATCH.
    """
    return tuple(int(part) for part in version.split('.'))


def supported_versions():
    """Return the versions bundled, oldest first."""
    return sorted((d.name for d in files(__package__).iterdir() if d.is_dir() and d.name[0].isdigit()), key=_key)


@cache
def load_schema(version):
    """Return the JSON Schema of a released version.

    version (str): the version, e.g. '0.10.0'; it must be one of supported_versions().
    """
    return json.loads(files(__package__).joinpath(version, 'matcore.schema.json').read_text(encoding='utf-8'))


@cache
def load(version, name):
    """Return one of a release's schema/ files, parsed.

    version (str): the version; name (str): the file's name without .yaml, e.g. 'units' or 'minimal'.
    """
    return yaml.safe_load(files(__package__).joinpath(version, 'schema', f'{name}.yaml').read_text(encoding='utf-8'))


@cache
def sections(version):
    """Return the sections of a release, by key, each the list of its top-level properties.

    version (str): the version.
    """
    names = (f.name.removesuffix('.yaml') for f in files(__package__).joinpath(version, 'schema').iterdir())
    return {n: load(version, n)['properties'] for n in sorted(names) if n not in NOT_SECTIONS}
