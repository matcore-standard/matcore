"""The JSON Schema of each released version of the MatCore standard, as published with that release (decision 0078).

Each file is named for its version, e.g. 0.10.0.json, and is copied unchanged from docs/standard/matcore.schema.json at
the release's tag. JSON Schemas exist from release 0.8.0.
"""
import json
from functools import cache
from importlib.resources import files


def _key(version):
    """Return a version as a tuple of integers, for ordering.

    version (str): a version MAJOR.MINOR.PATCH.
    """
    return tuple(int(part) for part in version.split('.'))


def supported_versions():
    """Return the versions whose JSON Schema is bundled, oldest first."""
    names = (f.name for f in files(__package__).iterdir() if f.name.endswith('.json'))
    return sorted((n.removesuffix('.json') for n in names), key=_key)


@cache
def load_schema(version):
    """Return the JSON Schema of a released version.

    version (str): the version, e.g. '0.10.0'; it must be one of supported_versions().
    """
    return json.loads(files(__package__).joinpath(f'{version}.json').read_text(encoding='utf-8'))
