"""pim and ml after a second assessment in use: what a model gives, how a trained interatomic model is used, and
training data produced in the record (decision 0087 items 8-10)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def settings(key):
    """Return the settings block of a section.

    key (str): the section key.
    """
    props = yaml.safe_load(open(ROOT / f'schema/{key}.yaml'))['properties']
    return next(p for p in props if p['name'] == 'settings')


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


def test_a_pim_names_the_quantities_it_gives():
    """A model trained on polarizations or Born charges gives more than energies and forces, and a reader of a PIM
    computation must know which quantities its evaluations supply (0087 item 8)."""
    s = settings('pim')
    names = [p['name'] for p in s['subproperties']]
    assert names[names.index('model-type') + 1] == 'predicted-quantity'
    q = sub(s, 'predicted-quantity')
    assert (q['required'], q['repeatable'], q['type'], q['extent'], q['kind']) == (
        False, True, 'string', [], 'inapplicable')
    assert q['description'] == 'A quantity the model gives for a configuration.'
    assert q['values'] == {'examples': ['Energy', 'Forces', 'Stress', 'Charges', 'Polarization',
                                        'Born effective charges', 'Polarizability']}
    assert [flat(n) for n in q['notes']] == ['Note: Give one entry for each quantity, energy and forces included.']


def test_a_trained_interatomic_model_is_used_through_its_evaluation():
    """An MD computation names a PIM evaluation as its interaction model, never the training (0046 item 8); the
    training note says how the three computations link (0087 item 9)."""
    t = sub(settings('pim'), 'training')
    assert [flat(n) for n in t['notes']] == [
        'Note: Give it for a computation whose task is Training. The PIM computation that evaluates the trained model '
        'names this one in `input` with the role Parameters, and computations using its energies and forces name that '
        'evaluation as Interaction model; a model trained elsewhere is given as software.']


def test_training_data_from_the_record_is_still_described():
    """The input link says where the data came from; the entry still says what an item is, how many and how split, so
    only `source` is left out (0087 item 10). ml and pim keep one wording."""
    ml = sub(sub(sub(settings('ml'), 'ml-model'), 'training-data'), 'source')
    pim = sub(sub(sub(settings('pim'), 'training'), 'training-data'), 'source')
    assert ml['values'] == pim['values']
    note = flat(ml['values']['note'])
    assert note.endswith(
        'For training data produced by a computation of the record, omit `source`: the training computation names '
        'that computation in minimal `computation › input` with the role Training data. The other members still '
        'describe the data as used.')
    assert 'is not given here' not in note
