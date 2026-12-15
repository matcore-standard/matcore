"""The checks a JSON Schema cannot make: labels, formulas, identifiers, open terms, a chemical potential's qualifiers,
Unknown values and x-gnu: units (decision 0089 item 3, amended 2026-11-29)."""
import copy
import json
import os
import shutil
import stat
import sys
from pathlib import Path

import pytest

from matcore import validate
from matcore import gnu_units

ROOT = Path(__file__).resolve().parents[1]
# The minimal and DFT examples describe one dataset; together they are a whole record (0094 item 1).
CURRENT = json.loads((ROOT / 'examples/minimal.json').read_text())['minimal']['matcore']['standard-version']
RECORD = json.loads((ROOT / 'examples/minimal.json').read_text(encoding='utf-8')) | json.loads(
    (ROOT / 'examples/dft.json').read_text(encoding='utf-8'))


def record():
    """Return a fresh copy of the minimal example, a conforming record."""
    return copy.deepcopy(RECORD)


def found(r, rule_word):
    """Return the findings of a record whose rule mentions a word, as (pointer, severity) pairs.

    r (dict): the record; rule_word (str): a word of the rules wanted.
    """
    return {(f.pointer, f.severity) for f in validate(r) if rule_word in f.rule}


def test_a_label_must_name_a_structure_or_computation_of_the_record():
    """A link that names nothing cannot be followed by a reader or a viewer's graph (0046, 0062)."""
    r = record()
    r['minimal']['computation'][0]['structure-label'][1] = 'si-surface'
    r['minimal']['computation'][0]['input'] = [{'computation-label': 'relaxation', 'role': 'Initial configuration'},
                                               {'computation-label': 'pbe', 'dataset': 'https://doi.org/10.1234/x',
                                                'role': 'Source data'}]
    r['dft'] = {'settings': [{'computation-label': ['dft-single-points', 'dft-elsewhere']}]}
    assert found(r, 'label') == {('/minimal/computation/0/structure-label/1', 'error'),
                                 ('/minimal/computation/0/input/0/computation-label', 'error'),
                                 ('/dft/settings/0/computation-label/1', 'error')}


@pytest.mark.parametrize('section, allowed', [('dft', True), ('mbpt', False), ('pim', False), ('ps', False),
                                              ('gc', False), ('pf', False), ('ml', False), ('derived', True)])
def test_a_settings_block_names_computations_of_its_method(section, allowed):
    """A method section's settings describe that method's computations (its introduction; minimal `method` names the
    section), so a dft block cannot describe an ML computation; a derived block may name a computation of any method
    that obtains a property (0076). Decided in 0090's fifth amendment."""
    r = record()  # its one computation, dft-single-points, has method DFT
    r[section] = {'settings': [{'computation-label': ['dft-single-points']}]}
    expected = set() if allowed else {(f'/{section}/settings/0/computation-label/0', 'error')}
    assert found(r, 'settings block') == expected


SECTION_OF = {'DFT': 'dft', 'MBPT': 'mbpt', 'PIM': 'pim', 'PS': 'ps', 'GC': 'gc', 'PF': 'pf', 'ML': 'ml',
              'DP': 'derived'}


@pytest.mark.parametrize('method', SECTION_OF)
def test_a_computation_whose_method_has_a_section_is_named_by_a_block_of_it(method):
    """Without a block, a computation escapes the required Properties of its method's section, and the record passes
    though wrong (0094 item 1): an error from 0.13.0, which states the rule; a warning for earlier releases, which
    imply it (0094 item 2)."""
    r = record()
    r['minimal']['computation'][0]['method'] = method
    r.pop('dft')
    assert found(r, 'every computation') == {('/minimal/computation/0/method', 'error')}
    r['minimal']['matcore']['standard-version'] = '0.12.0'
    assert found(r, 'every computation') == {('/minimal/computation/0/method', 'warning')}
    r['minimal']['matcore']['standard-version'] = CURRENT
    r[SECTION_OF[method]] = {'settings': [{'computation-label': ['dft-single-points']}]}
    assert found(r, 'every computation') == set()


def test_a_computation_of_a_method_without_a_section_needs_no_block():
    """CC, QMC, TB and the other methods without a section have no settings to give (0094 item 1)."""
    r = record()
    r['minimal']['computation'][0]['method'] = 'QMC'
    r.pop('dft')
    assert found(r, 'every computation') == set()


def test_a_missing_block_is_an_error_where_the_release_states_the_rule():
    """From the release whose note on `method` states it, a missing block makes the record non-conforming (0094
    item 2); here, the standard in the working tree."""
    sys.path.insert(0, str(ROOT / 'scripts'))
    from build_json_schema import SECTIONS, build
    from check_identifiers import SCHEMES
    import yaml
    from matcore.validate import conformance
    now = {k: yaml.safe_load((ROOT / f'schema/{k}.yaml').read_text())['properties'] for k in SECTIONS}
    r = record()
    r.pop('dft')
    assert {(f.pointer, f.severity) for f in conformance(r, build(), now, SCHEMES) if 'every computation' in f.rule} \
        == {('/minimal/computation/0/method', 'error')}


def test_the_settings_block_rule_leaves_a_label_naming_nothing_to_the_label_check():
    """A label that names no computation is one error, from the label check, not a second one about its method."""
    r = record()
    r['ml'] = {'settings': [{'computation-label': ['no-such-computation']}]}
    assert found(r, 'settings block') == set()
    assert ('/ml/settings/0/computation-label/0', 'error') in found(r, 'label')


def test_labels_are_unique_among_structures_and_computations():
    """A label names one thing, so a reference is never ambiguous (computation › label's note)."""
    r = record()
    r['minimal']['structure'][1]['label'] = 'dft-single-points'
    assert found(r, 'label') == {('/minimal/structure/1/label', 'error'),
                                 ('/minimal/computation/0/label', 'error'),
                                 ('/minimal/computation/0/structure-label/1', 'error')}  # si-slab is gone


def test_a_formula_is_checked_with_its_variables():
    """A count in braces needs its variable, and a misspelled element is no element (0034)."""
    r = record()
    r['minimal']['structure'][0]['material-component'][0]['formula'] = 'Si{x}Ge{1-x}'
    r['minimal']['structure'][1]['material-component'][0]['formula'] = 'Sx'
    assert found(r, 'formula') == {('/minimal/structure/0/material-component/0/formula', 'error'),
                                   ('/minimal/structure/1/material-component/0/formula', 'error')}


def test_an_identifier_passes_its_schemes_check_digit():
    """An ORCID with a wrong last digit matches the pattern but names nobody (Annex I)."""
    r = record()
    r['minimal']['creator'][0]['identifier'] = [{'value': 'https://orcid.org/0000-0003-3311-6299', 'scheme': 'ORCID'}]
    r['minimal']['creator'][1]['identifier'] = [{'value': 'https://orcid.org/0000-0003-3311-6298', 'scheme': 'ORCID'}]
    assert found(r, 'Annex I') == {('/minimal/creator/1/identifier/0/value', 'error')}


def test_an_unlisted_term_is_user_specified_and_a_near_miss_a_possible_typo():
    """Open vocabularies accept any value, but a misspelled term splits a search in two (0013)."""
    r = record()
    r['minimal']['computation'][0]['task'] = 'Singel point'
    r['minimal']['structure'][0]['material-component'][0]['form'] = 'Quantum dot'
    r['minimal']['structure'][1]['material-component'][0]['phase'] = ['single crystal']
    findings = {f.pointer: f for f in validate(r) if 'terms' in f.rule}
    assert findings['/minimal/computation/0/task'].severity == 'warning'
    assert "'Single point'" in findings['/minimal/computation/0/task'].message
    assert findings['/minimal/structure/1/material-component/0/phase/0'].severity == 'warning'
    assert findings['/minimal/structure/0/material-component/0/form'].severity == 'info'
    assert len(findings) == 3


@pytest.mark.parametrize('written', ['SHA-256', 'sha_256', 'SHA 256'])
def test_a_term_written_with_other_case_or_separators_suggests_that_term(written):
    """SPDX writes SHA256; a reader's SHA-256 is the same algorithm, never SHA3-256, a different one (0093 item 1)."""
    r = record()
    r['minimal']['provenance'] = [{'event-type': 'Initial creation', 'date': '2026-12-01',
                                   'agent': [{'name': 'Ellad B. Tadmor'}],
                                   'file': [{'name': 'data.tar', 'checksum': [{'algorithm': written,
                                                                               'value': 'ab12'}]}]}]
    findings = [f for f in validate(r) if 'terms' in f.rule]
    assert [(f.severity, f.message) for f in findings] == [
        ('warning', f"{written!r} is not a listed term; perhaps 'SHA256'.")]


@pytest.mark.parametrize('version, updates, warned', [(1, 0, False), (2, 1, False), (3, 2, False),
                                                      (2, 0, True), (1, 1, True), (3, 1, True)])
def test_the_dataset_version_counts_its_version_updates(version, updates, warned):
    """The first version is 1 and each Version update event starts the next, so a missed event shows (0093 item 3)."""
    r = record()
    r['minimal']['matcore']['dataset-version'] = version
    event = {'event-type': 'Version update', 'date': '2026-12-01', 'agent': [{'name': 'Ellad B. Tadmor'}]}
    other = {'event-type': 'Metadata update', 'date': '2026-12-02', 'agent': [{'name': 'Ellad B. Tadmor'}]}
    if updates:
        r['minimal']['provenance'] = [dict(event) for _ in range(updates)] + [other]
    assert found(r, 'dataset-version') == ({('/minimal/matcore/dataset-version', 'warning')} if warned else set())


def test_terms_that_depend_on_a_sibling_use_its_case():
    """method's terms depend on method-class (0013 depends-on): PS is a term of Atomistic, not of Electronic."""
    r = record()
    r['minimal']['computation'][0]['method'] = 'PS'
    assert found(r, 'terms') == {('/minimal/computation/0/method', 'info')}
    r['minimal']['computation'][0]['method-class'] = 'Atomistic'
    assert found(r, 'terms') == set()


def mu(species, qualifier=None):
    """Return a chemical-potential entry.

    species (str): its species; qualifier (str | None): its qualifier, if any.
    """
    return {'value': -1.0, 'unit': 'eV', 'species': species} | ({'qualifier': qualifier} if qualifier else {})


@pytest.mark.parametrize('entries, bad', [
    ([mu('Cu'), mu('Ni')], set()),
    ([mu('Cu', 'Initial'), mu('Cu', 'Final'), mu('Ni')], set()),
    ([mu('Cu'), mu('Cu')], {1}),
    ([mu('Cu', 'Initial'), mu('Ni'), mu('Cu', 'Initial')], {2}),
    ([mu('Cu'), mu('Cu', 'Final')], {1}),
])
def test_a_chemical_potentials_qualifiers_hold_per_species(entries, bad):
    """Each species' entries combine as any condition's do; a JSON Schema cannot group them (0087 items 2, 11)."""
    r = record()
    r['minimal']['computation'][0]['conditions'] = [{'type': {'thermodynamic-state': 'Equilibrium'},
                                                     'chemical-potential': entries}]
    base = '/minimal/computation/0/conditions/0/chemical-potential'
    assert found(r, 'qualifier') == {(f'{base}/{i}', 'error') for i in bad}


def test_each_unknown_value_is_counted():
    """A validator counts what a record leaves unknown, so its author knows what to ask (§1.3, 0087 item 6)."""
    r = record()
    r['minimal']['description'] = 'Unknown'
    r['minimal']['structure'][0]['material-component'][0]['formula'] = 'Unknown'
    assert found(r, 'Unknown') == {('/minimal/description', 'info'),
                                   ('/minimal/structure/0/material-component/0/formula', 'info')}
    assert not [f for f in validate(r) if f.severity != 'info']


def test_an_unknown_the_schema_refuses_is_reported_once_as_the_error():
    """A date, a link or an optional string cannot be Unknown; one error says so, without a note beside it that
    reads as if the value were acceptable (0091 item 4)."""
    r = record()
    r['minimal']['creation-date'] = 'Unknown'
    assert {(f.pointer, f.severity) for f in validate(r)} == {('/minimal/creation-date', 'error')}


FAKE = '''#!/usr/bin/env python3
import sys
args = sys.argv[1:]
if args == ['--version']:
    print('GNU Units version {version}')
elif args[0] == '--terse':
    print('1' if args[1] in ('furlong/fortnight', 'm/s') else 'Unknown unit ' + repr(args[1]))
'''


@pytest.fixture
def gnu(tmp_path, monkeypatch):
    """Put a stand-in for GNU Units on PATH as `gunits`; return a function that sets its version.

    tmp_path (Path): pytest's temporary folder; monkeypatch: pytest's monkeypatch fixture.
    """
    def install(version='2.23'):
        program = tmp_path / 'gunits'
        program.write_text(FAKE.format(version=version))
        program.chmod(program.stat().st_mode | stat.S_IEXEC)
        gnu_units.find.cache_clear()
    monkeypatch.setenv('PATH', f'{tmp_path}{os.pathsep}{Path(sys.executable).parent}')  # python3 for the stand-in
    gnu_units.find.cache_clear()
    yield install
    gnu_units.find.cache_clear()


def unit_record(unit):
    """Return the minimal example with one included quantity in a unit.

    unit (str): the unit.
    """
    r = record()
    r['minimal']['computation'][0]['included-quantity'] = [{'name': 'speed', 'unit': unit}]
    return r


UNIT = '/minimal/computation/0/included-quantity/0/unit'


def test_an_x_gnu_unit_is_unchecked_without_gnu_units(gnu):
    """Nothing from GNU Units is bundled (GPL-3.0-or-later), so without the program the unit is only noted."""
    assert found(unit_record('x-gnu:furlong/fortnight'), 'GNU') == {(UNIT, 'info')}


def test_gnu_units_accepts_or_rejects_an_x_gnu_unit(gnu):
    """Where GNU Units is installed, an expression it cannot read is an error (0089 amendment item 2)."""
    gnu()
    assert found(unit_record('x-gnu:furlong/fortnight'), 'GNU') == set()
    rejected = [f for f in validate(unit_record('x-gnu:furlongs/fortnite')) if 'GNU' in f.rule]
    assert [(f.pointer, f.severity) for f in rejected] == [(UNIT, 'error')]
    assert 'Unknown unit' in rejected[0].message


@pytest.mark.parametrize('unit, symbol', [('x-gnu:eV/angstrom^3', 'eV/angstrom^3'), ('x-gnu:e*angstrom', 'e*angstrom'),
                                          ('x-gnu:rydberg', 'Ry'), ('x-gnu:debye', 'D')])
def test_an_x_gnu_unit_that_annex_u_has_draws_a_warning_naming_its_symbol(unit, symbol):
    """x-gnu: is for units Annex U lacks (Annex U Rule 4); written for one it has, by its symbol or its GNU Units form,
    the unit hides from the Kind check. A string comparison: GNU Units is not needed (0094 item 4)."""
    hits = [f for f in validate(unit_record(unit)) if 'Annex U lacks' in f.rule]
    assert [(f.pointer, f.severity) for f in hits] == [(UNIT, 'warning')]
    assert f'perhaps {symbol!r}' in hits[0].message


def test_an_x_gnu_unit_that_annex_u_lacks_draws_no_such_warning():
    """x-gnu:cm^2/s, a diffusivity, has no Annex U unit (0091), so it stays."""
    assert found(unit_record('x-gnu:cm^2/s'), 'Annex U lacks') == set()


def test_a_gnu_units_version_other_than_annex_us_is_noted(gnu):
    """Annex U Rule 4 pins GNU Units 2.23; another version may define a unit differently."""
    gnu('2.25')
    assert found(unit_record('x-gnu:m/s'), 'GNU') == {(UNIT, 'info')}


def test_another_program_named_units_is_not_gnu_units(gnu, tmp_path):
    """macOS ships a different `units`; its answers are not GNU Units' (0089 amendment item 2)."""
    other = tmp_path / 'units'
    other.write_text('#!/usr/bin/env python3\nprint("Darwin units")\n')
    other.chmod(other.stat().st_mode | stat.S_IEXEC)
    gnu_units.find.cache_clear()
    assert gnu_units.find() is None


@pytest.mark.skipif(not any(shutil.which(n) for n in ('gunits', 'units')) or gnu_units.find() is None,
                    reason='GNU Units is not installed')
def test_the_installed_gnu_units_reads_a_unit_and_refuses_nonsense():
    """With the real program, a known unit converts to itself and a made-up one does not."""
    assert gnu_units.errors('furlong/fortnight') == [] and gnu_units.errors('blorgs') != []
