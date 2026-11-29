"""The generated JSON Schema enforces the rules the notes state: the either-or pairs, `Unknown` only where a value is
required, and how qualified entries of a condition combine (decision 0087 item 11)."""
import sys
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import build_json_schema  # noqa: E402

SCHEMA = build_json_schema.build()


def valid(doc, ref):
    """Return whether doc satisfies the generated subschema at ref.

    doc: a parsed JSON value; ref (str): a JSON pointer into the generated schema, e.g. '#/$defs/minimal'.
    """
    return Draft202012Validator({'$ref': ref} | {'$defs': SCHEMA['$defs']},
                                format_checker=Draft202012Validator.FORMAT_CHECKER).is_valid(doc)


MINIMAL = '#/$defs/minimal/properties'
STRUCTURE = f'{MINIMAL}/structure/items'
INPUT = f'{MINIMAL}/computation/items/properties/input/items'
CONDITIONS = f'{MINIMAL}/computation/items/properties/conditions/items/properties'
MESH = '#/$defs/dft/properties/settings/items/properties/k-point-mesh'
COMPONENT = {'formula': 'Si', 'form': 'Bulk'}


@pytest.mark.parametrize('entry, ok', [
    ({'label': 's', 'material-component': [COMPONENT]}, True),
    ({'label': 's', 'population': {'count': 5}}, True),
    ({'label': 's', 'material-component': [COMPONENT], 'population': {'count': 5}}, False),
    ({'label': 's'}, False),
])
def test_a_structure_gives_its_components_or_its_population(entry, ok):
    """A structure with neither cannot be read, and one with both says two things about one system (0086 item 2)."""
    assert valid(entry, STRUCTURE) is ok


@pytest.mark.parametrize('entry, ok', [
    ({'computation-label': 'dft', 'role': 'Source data'}, True),
    ({'dataset': 'https://doi.org/10.1234/abc', 'role': 'Source data'}, True),
    ({'computation-label': 'dft', 'dataset': 'https://doi.org/10.1234/abc', 'role': 'Source data'}, True),
    ({'role': 'Source data'}, False),
])
def test_an_input_names_a_computation_or_a_dataset(entry, ok):
    """An input that names nothing cannot be followed; both together name a computation in another dataset's record
    (0086 item 3)."""
    assert valid(entry, INPUT) is ok


RULE = {'type': 'Spacing', 'value': 0.2, 'unit': '1/angstrom', 'convention': '2pi excluded'}


@pytest.mark.parametrize('mesh, ok', [
    ({'type': 'Regular gamma-centered', 'number-of-points': [4, 4, 4]}, True),
    ({'type': 'Regular gamma-centered', 'rule': RULE}, True),
    ({'type': 'Irregular'}, True),
    ({'type': 'Regular gamma-centered', 'number-of-points': [4, 4, 4], 'rule': RULE}, False),
])
def test_a_k_point_mesh_never_gives_both_its_count_and_its_rule(mesh, ok):
    """A count and a rule can contradict each other (0004 item 47); an Irregular mesh has neither (0086 item 11)."""
    assert valid(mesh, MESH) is ok


def test_unknown_is_refused_where_a_value_is_optional():
    """An optional Property whose information is missing is omitted (§1.3); Unknown stays valid where a value is
    required, including where a note asks for one in a given case (0087 items 6 and 11)."""
    description = f'{MINIMAL}/computation/items/properties/description'
    task = f'{MINIMAL}/computation/items/properties/task'
    gw = '#/$defs/mbpt/properties/settings/items/properties/mbpt-method/properties/gw-self-consistency'
    phase = f'{STRUCTURE}/properties/material-component/items/properties/phase'
    assert not valid('Unknown', description) and valid('A search.', description)
    assert valid('Unknown', task) and valid('Unknown', gw)
    assert not valid(['Unknown'], phase) and valid(['Single crystal'], phase)


# The optional strings that a note asks for in a given case ("Give it when ...", "Give it for ..."), where Unknown
# stands (0087 item 6). A change to this list is a change to which Properties may hold Unknown.
CONDITIONAL = [
    'minimal.computation.input.dataset', 'minimal.computation.included-quantity.unit', 'minimal.access.embargo-date',
    'dft.settings.xc-functional.xc-parameter.unit', 'dft.settings.dispersion-correction',
    'dft.settings.k-point-mesh.rule.convention', 'dft.settings.smearing.parameter.unit',
    'pim.settings.architecture-parameter.unit', 'pim.settings.training.training-method.hyperparameter.unit',
    'ps.settings.computation-parameter.unit', 'ps.settings.thermodynamic-constraint.td-parameter.unit',
    'mbpt.settings.mbpt-method.gw-self-consistency', 'mbpt.settings.mbpt-method.bse-self-consistency',
    'mbpt.settings.bse-kernel-truncation', 'ml.settings.ml-model.architecture-parameter.unit',
    'ml.settings.ml-model.training-method.hyperparameter.unit', 'ml.settings.inference.inference-parameter.unit',
    'pf.settings.numerical-method.evolved-variable', 'pf.settings.numerical-method.spatial-discretization-parameter.unit',
    'pf.settings.variables.model-parameter.unit', 'derived.settings.derived-property.calculation-parameter.unit',
    'gc.settings.construction-parameter.unit']


def test_the_optional_strings_that_may_hold_unknown_are_listed():
    """The generator finds them by their note; the list makes each one visible to a reviewer (0087 item 11)."""
    found = []

    def walk(props, path):
        for p in props:
            here = f'{path}.{p["name"]}'
            if p.get('subproperties'):
                walk(p['subproperties'], here)
            elif p.get('type') == 'string' and not p['required'] and build_json_schema.conditional(p):
                found.append(here)
    for key in build_json_schema.SECTIONS:
        walk(yaml.safe_load((ROOT / f'schema/{key}.yaml').read_text())['properties'], key)
    assert sorted(found) == sorted(CONDITIONAL)


T = lambda value, qualifier=None: {'value': value, 'unit': 'K'} | ({'qualifier': qualifier} if qualifier else {})


@pytest.mark.parametrize('entries, ok', [
    ([T(300)], True),
    ([T(300, 'Initial'), T(600, 'Final')], True),
    ([T(300, 'Minimum'), T(600, 'Maximum'), T(450, 'Average')], True),
    ([T(300), T(600)], False),
    ([T(300), T(600, 'Final')], False),
    ([T(300, 'Initial'), T(350, 'Initial')], False),
    ([T(300, 'Ramped'), T(350, 'Ramped')], True),
])
def test_qualified_entries_of_a_condition_combine_one_way(entries, ok):
    """Two Initial temperatures, or a constant one beside a ramp, cannot both hold for one run; an unlisted qualifier
    is user-specified and not limited (0087 item 2)."""
    assert valid(entries, f'{CONDITIONS}/temperature') is ok


def test_chemical_potentials_repeat_by_species():
    """Each species has its own entries, so the qualifier rules hold per species, which a JSON Schema cannot group;
    the instance validator checks them (0087 item 11)."""
    mu = lambda species, qualifier=None: {'value': -1.0, 'unit': 'eV', 'species': species} | (
        {'qualifier': qualifier} if qualifier else {})
    assert valid([mu('Cu'), mu('Ni')], f'{CONDITIONS}/chemical-potential')
    assert valid([mu('Cu', 'Initial'), mu('Ni', 'Initial')], f'{CONDITIONS}/chemical-potential')


def test_serialization_names_the_rules_the_schema_checks():
    """A reader of §1.4 learns what a JSON Schema validator will catch, now including the rules of the notes (0087
    item 11)."""
    text = (ROOT / 'docs/standard/index.md').read_text()
    assert ('that each unit fits its Kind, and the rules some notes state, e.g. that a structure gives its material '
            'components or a population, not both.') in text
