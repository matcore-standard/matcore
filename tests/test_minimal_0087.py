"""The minimal metadata after a second assessment in use: answers written as notes, runs as `conditions` entries,
included quantities, access terms and handling restrictions, `Unknown`, container tags (decision 0087 items 1-7 and its
amendment of 2026-11-29)."""
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from check_formula import component_errors, formula_errors  # noqa: E402

MINIMAL = yaml.safe_load(open(ROOT / 'schema/minimal.yaml'))


def top(name):
    """Return a top-level property of schema/minimal.yaml.

    name (str): the property's name.
    """
    return next(p for p in MINIMAL['properties'] if p['name'] == name)


def sub(p, name):
    """Return the subproperty of p with the given name.

    p (dict): property entry; name (str): the subproperty's name.
    """
    return next(s for s in p['subproperties'] if s['name'] == name)


def flat(text):
    """Return text with its whitespace collapsed, as a folded YAML block reads.

    text (str): the text.
    """
    return ' '.join(text.split())


def notes(p):
    """Return a property's notes, flattened.

    p (dict): property entry.
    """
    return [flat(n) for n in p.get('notes') or []]


def definitions(p):
    """Return the term definitions of a property's values note, by term.

    p (dict): property entry.
    """
    out = {}
    for line in p['values']['note'].splitlines():
        if line.startswith('- "'):
            term, _, text = line[3:].partition('" – ')
            out[term] = text
    return out


COMPUTATION = top('computation')
CONDITIONS = sub(COMPUTATION, 'conditions')
REPEATED = [c for c in CONDITIONS['subproperties'] if c['repeatable']]

RUN_NOTE = (
    'Give one entry for each distinct set of imposed values used in the computation; runs with the same values, e.g. '
    'the same settings applied to many structures, share one entry. A computation groups runs with different imposed '
    'values only when they differ in nothing else, e.g. one molecular dynamics simulation at several temperatures; '
    "each run's values are then stored in the dataset and listed as `included-quantity` entries, so that each result "
    'can be matched to its entry. Within an entry, a condition that varies during the run is given as several entries, '
    'each with a qualifier; the description explains how it varies.')
VARYING = (
    'When it varies, give one entry for each {what} that applies, each at most once, e.g. Initial and Final for a '
    'ramp, Minimum and Maximum for a range, Average for a mean. Initial values of different conditions are all taken '
    'at the start of the run and Final values at the end, so together they describe the starting and ending states; '
    "each condition's Minimum and Maximum are its own lowest and highest values, which need not occur at the same "
    "time as another condition's.")
CONDITION_NOTE = 'Give one entry without a qualifier when the value holds throughout the run. ' + \
    VARYING.format(what='qualifier')
SPECIES_NOTE = 'Give one entry for each species when the value holds throughout the run. ' + \
    VARYING.format(what='species and qualifier')


def test_answers_given_only_in_a_decision_record_are_notes_of_the_standard():
    """An adopter reads the published standard, not the decision records; answers that changed nothing in the schema
    were invisible to a second reading and must stand as notes on the Properties they govern (0087 item 1)."""
    version = notes(sub(top('matcore'), 'dataset-version'))
    assert any('immutable snapshot' in n and 'belong to the next version' in n for n in version)
    grouping = ' '.join(notes(COMPUTATION))
    assert 'Calculations whose settings follow one rule' in grouping
    assert 'differ only in the output requested are one computation' in grouping
    assert 'each output an `included-quantity` entry' in grouping
    assert any('Property calculation' in n and 'any method' in n for n in notes(sub(COMPUTATION, 'task')))
    assert 'Wannier functions' in definitions(sub(sub(COMPUTATION, 'input'), 'role'))['Source data']
    assert 'used only in post-processing' in notes(CONDITIONS)[0] and 'not a condition' in notes(CONDITIONS)[0]


def test_conditions_hold_one_entry_for_each_set_of_imposed_values():
    """A computation may group runs that differ only in imposed values; a list keeps each run's values paired, and
    runs with the same values share an entry so that the record does not grow with the dataset (0087 item 2,
    amended)."""
    assert CONDITIONS['repeatable'] is True
    assert notes(CONDITIONS)[0].endswith(RUN_NOTE)
    assert 'Give one entry for each run.' not in notes(CONDITIONS)[0]


@pytest.mark.parametrize('condition', REPEATED, ids=lambda c: c['name'])
def test_each_condition_says_when_it_repeats(condition):
    """A repeated condition is read as a ramp, a range or a mean only if the record says how its entries combine with
    each other and with other conditions' (0087 item 2)."""
    expected = SPECIES_NOTE if condition['name'] == 'chemical-potential' else CONDITION_NOTE
    assert any(n.startswith('Note') and n.split(': ', 1)[1] == expected for n in notes(condition))
    qualifier = flat(sub(condition, 'qualifier')['values']['note'])
    assert 'throughout the run' in qualifier and 'simulation' not in qualifier


def test_included_quantities_cover_results_configurations_and_stored_settings():
    """A dataset column is not always a result: a number of atoms or a stored k-point count is still a quantity the
    dataset includes for the configurations of a computation (0087 item 3)."""
    names = [s['name'] for s in COMPUTATION['subproperties']]
    assert 'included-quantity' in names and 'quantity' not in names
    assert flat(sub(COMPUTATION, 'included-quantity')['description']) == (
        'A quantity the dataset includes for the configurations of this computation: a result, e.g. an energy; a '
        'property of a configuration, e.g. its number of atoms; or a setting stored with each result, e.g. the '
        'number of k-points.')


def test_a_value_may_belong_to_a_structure():
    """A gamma surface or a thermal conductivity belongs to a structure, not to one of its configurations; per says
    what a value belongs to, not how it was made (0087 item 4)."""
    per = sub(sub(COMPUTATION, 'included-quantity'), 'per')
    assert per['values']['terms'] == ['Atom', 'Configuration', 'Structure']
    assert definitions(per)['Structure'] == (
        'One value for each structure, obtained from many of its configurations, e.g. a gamma surface or a thermal '
        'conductivity')


COAR = {'open': ('open access', 'c_abf2'), 'embargoed': ('embargoed access', 'c_f1cf'),
        'restricted': ('restricted access', 'c_16ec'), 'metadata-only': ('metadata only access', 'c_14cb')}


def test_access_terms_say_who_can_obtain_the_data_and_map_to_coar():
    """Whether data reached by staff only are restricted or metadata-only must not depend on who reads the record;
    MatCore's own terms say so and each maps to its COAR Access Rights 1.1 term (0087 item 5)."""
    right = sub(top('access'), 'right')
    assert right['values']['enum'] == list(COAR)
    d = definitions(right)
    assert d['restricted'].startswith('Data is hosted/obtainable, but only by authorized groups')
    assert d['metadata-only'].startswith('Only the descriptive record is available')
    for term, (coar, uri) in COAR.items():
        assert f'COAR {coar}, http://purl.org/coar/access_right/{uri}' in d[term]


REGIMES = {'ITAR': '22 CFR chapter I, subchapter M', 'EAR': '15 CFR chapter VII, subchapter C',
           'CUI': '32 CFR part 2002', 'EU dual-use': 'Regulation (EU) 2021/821'}


def test_a_handling_restriction_names_its_regime_and_is_informative_only():
    """Export-controlled or controlled-unclassified data must say so where the access is described, citing the
    regulation; the entry informs and does not replace the regime's own marking (0087 item 5)."""
    a = top('access')
    assert [s['name'] for s in a['subproperties']] == ['right', 'embargo-date', 'handling-restriction']
    h = sub(a, 'handling-restriction')
    assert (h['required'], h['repeatable'], h['type']) == (False, True, None)
    assert [(s['name'], s['required'], s['type']) for s in h['subproperties']] == [
        ('regime', True, 'string'), ('designation', False, 'string'), ('description', False, 'string')]
    regime = sub(h, 'regime')
    assert regime['values']['terms'] == list(REGIMES)
    assert all(citation in definitions(regime)[term] for term, citation in REGIMES.items())
    note = ' '.join(notes(h))
    for phrase in ('one entry for each regime', 'does not replace the marking', 'may itself be subject',
                   'personal, health or financial data'):
        assert phrase in note


def test_unknown_is_for_information_the_author_does_not_have():
    """A record is often written by someone other than the data's producer; Unknown lets a draft be valid and lets a
    validator count what remains to be asked, without guessing (0087 item 6)."""
    text = flat((ROOT / 'docs/standard/index.md').read_text())
    for phrase in ('When the information for a required string Property is not available to the record\'s author, '
                   'the reserved value `Unknown` is given; it is never guessed.',
                   "the author fills in what the data's producers can supply",
                   'counts as required in that case',
                   'An optional Property whose information is missing is omitted'):
        assert phrase in text


def test_unknown_is_a_whole_formula():
    """A composition the author does not have is written Unknown, as any required string is; a partly known one is
    not (0087 item 6)."""
    assert formula_errors('Unknown') == [] and component_errors('Unknown', [], []) == []
    assert formula_errors('Unknown2') and formula_errors('SiUnknown')
    mc = sub(top('structure'), 'material-component')
    assert flat(sub(mc, 'formula')['values']['note']).endswith(
        "`Unknown` when the composition is not available to the record's author (§1.3).")


def test_a_container_image_known_only_by_its_tag_names_it():
    """A digest that was not kept cannot be given; the tag goes in the name and the absent version says the digest is
    missing (0087 item 7)."""
    role = sub(sub(sub(COMPUTATION, 'software'), 'dependency'), 'role')
    assert definitions(role)['Container image'].endswith(
        'When only the tag was kept, give the image with its tag as its name, e.g. ghcr.io/org/image:2026-10-16, and '
        'omit the version.')
