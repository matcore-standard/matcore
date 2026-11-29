"""Whole MatCore records of typical datasets, each drawn from a published dataset where one exists (decision 0089
item 6). They follow the standard: CI checks them against the standard in the repository, and a release makes them
name it.
"""
import json
from importlib.resources import files


def names():
    """Return the names of the examples, sorted."""
    return sorted(f.name.removesuffix('.json') for f in files(__package__).iterdir() if f.name.endswith('.json'))


def load(name):
    """Return an example record, parsed.

    name (str): one of names().
    """
    return json.loads(files(__package__).joinpath(f'{name}.json').read_text(encoding='utf-8'))
