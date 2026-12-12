"""Annex U gains the Kind Area, so that a mean squared displacement has a unit (decision record 0091, amendment)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
UNITS = yaml.safe_load((ROOT / 'schema/units.yaml').read_text())


def test_area_is_a_kind_of_dimension_length_squared():
    """Area is compatible with its units by its SI dimension vector (Annex U Rule 7), anchored to QUDT's Area."""
    k = UNITS['kinds']['Area']
    assert (k['qudt'], k['dimension']) == ('Area', 'A0E0L2I0M0H0T0D0')


def test_area_units_have_their_identifier_and_exact_factor():
    """Each unit converts to coherent SI by an exact decimal factor, traced to QUDT v3.3.0 and GNU Units 2.23."""
    new = {'m^2': ('M2', '1'), 'angstrom^2': (None, '1e-20'), 'nm^2': ('NanoM2', '1e-18')}
    for symbol, (qudt, factor) in new.items():
        u = UNITS['units'][symbol]
        assert (u['kind'], u['qudt'], u['gnu'], u['si_factor']) == ('Area', qudt, symbol, factor), symbol


def test_a_unit_without_a_qudt_iri_is_listed_in_note_7():
    """QUDT has no square angstrom, so the annex says the MatCore symbol is the identifier."""
    note = (ROOT / 'docs/standard/annex-u-units.md').read_text().split('**Note 7')[1].split('\n')[0]
    assert '`angstrom^2`' in note
