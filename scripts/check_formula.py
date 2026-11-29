#!/usr/bin/env python3
"""Check the chemical formulas of the standard's examples (decision 0034).

The grammar and component_errors() live in the matcore package (src/matcore/formula.py, decision 0089);
example_errors() applies component_errors() to every material component in examples/. Called by
scripts/validate_schema.py.
"""
import json
from pathlib import Path

import yaml

from build_json_schema import SECTIONS
from matcore.formula import ELEMENTS, FormulaError, Parser, component_errors, counts, formula_errors  # noqa: F401

ROOT = Path(__file__).resolve().parents[1]


def material_components(obj):
    """Yield every material-component entry found anywhere in a parsed JSON instance (0044).

    obj: a parsed JSON value.
    """
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key == 'material-component' and isinstance(value, list):
                yield from (mc for mc in value if isinstance(mc, dict))
            yield from material_components(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from material_components(value)


def example_errors():
    """Return the composition errors of every material component in the examples the section files list."""
    out = []
    for section in SECTIONS:
        for ex in yaml.safe_load(open(ROOT / f'schema/{section}.yaml')).get('examples') or []:
            doc = json.loads((ROOT / 'examples' / ex['file']).read_text(encoding='utf-8'))
            for mc in material_components(doc):
                variables = [(v.get('name'), v.get('value'), v.get('qualifier')) for v in mc.get('variable', [])]
                topologies = [t.get('substance') for t in mc.get('topology', [])]
                out += [f'examples/{ex["file"]}: {e}'
                        for e in component_errors(mc.get('formula') or '', variables, topologies)]
    return out
