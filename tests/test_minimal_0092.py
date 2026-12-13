"""The task of a computation that gives more than energies and forces, and the dataset's date across versions (decision
0092 items 4 and 5)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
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


def test_single_point_gives_energies_forces_or_stress_only():
    """A computation giving any other property of its configurations is a Property calculation, even beside energies and
    forces, while an interaction model evaluated for another computation stays Single point whatever it returns, and so
    does a ground state another computation starts from, e.g. the DFT run before GW (0092, amendment)."""
    task = sub(top('computation'), 'task')
    note = task['values']['note']
    assert ('- "Single point" – Energies, forces or stress, or an electronic ground state that another computation '
            'starts from, evaluated for given configurations, without modifying them, including every quantity an '
            'interaction model returns when another computation requests its evaluations\n') in note
    assert 'other quantities' not in note
    assert any('has the task Property calculation, whether or not it also gives energies and forces.' in ' '.join(n.split())
               for n in task['notes'])


def test_the_dataset_date_is_its_first_versions():
    """Every version's record gives the same dataset date, as it gives the same id; later versions are dated in
    provenance."""
    notes = ' '.join(' '.join(n.split()) for n in top('creation-date')['notes'])
    assert "the date the dataset's first version was created, the same in the record of every version" in notes
    assert '`event-type` is "Version update"' in notes
