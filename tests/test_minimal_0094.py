"""A block for every computation whose method has a section (decision 0094 item 1)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
MINIMAL = yaml.safe_load(open(ROOT / 'schema/minimal.yaml'))


def test_a_computation_of_a_method_with_a_section_is_named_by_a_block_of_it():
    """A computation named by no block escapes its section's required Properties, so the record passes wrong; the
    note on `method` states the rule the validator applies (0094 item 1)."""
    computation = next(p for p in MINIMAL['properties'] if p['name'] == 'computation')
    method = next(p for p in computation['subproperties'] if p['name'] == 'method')
    assert method['notes'][1] == (
        'Note: A computation whose method is DFT, MBPT, PIM, PS, GC, PF, ML or DP is named by a settings block of '
        "that method's section (dft, mbpt, pim, ps, gc, pf, ml or derived), whose required Properties then apply; "
        "a required string whose information is not available to the record's author is `Unknown` (§1.3).")
