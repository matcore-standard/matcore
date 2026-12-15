"""The checks a JSON Schema cannot make (decision 0089 item 3, amended 2026-11-29).

Each check reads the property definitions of the release a record names and pairs them with the record's values:
labels refer to structures and computations of the record and are unique; a method section's settings block names
computations of that method (0090, fifth amendment), and each computation of a method with a section is named by
a block of it (0094); formulas follow their grammar; identifiers
pass their scheme's check digit (Annex I); a value outside an open vocabulary is user-specified, or a possible typo
when it is close to a listed term (0013); dataset-version counts the Version update events (0093); a chemical
potential's qualified entries combine per species (0087 item 2); each Unknown is counted (§1.3); an x-gnu: unit is
read by GNU Units where it is installed, and one that Annex U has draws a warning (0094).
"""
import difflib
import re
from collections import Counter, defaultdict

from . import gnu_units
from .formula import component_errors
from .identifiers import identifier_errors


def nodes(props, obj, path):
    """Yield each value of a record that a property defines: (property, value, path, container).

    props (list[dict]): the property definitions; obj: the record's object holding them; path (tuple): its path.
    A repeatable property yields each entry with its index; a value of the wrong JSON type is skipped, the JSON Schema
    having reported it.
    """
    if not isinstance(obj, dict):
        return
    for p in props:
        if p['name'] not in obj:
            continue
        value, at = obj[p['name']], (*path, p['name'])
        entries = enumerate(value) if p['repeatable'] and isinstance(value, list) else [(None, value)]
        for i, entry in entries:
            here = at if i is None else (*at, i)
            yield p, entry, here, obj
            if p.get('subproperties'):
                yield from nodes(p['subproperties'], entry, here)


def scalars(value, path):
    """Yield each string of a leaf's value with its path, descending into arrays (an Extent of [:] or more).

    value: the leaf's value; path (tuple): its path.
    """
    if isinstance(value, list):
        for i, v in enumerate(value):
            yield from scalars(v, (*path, i))
    elif isinstance(value, str):
        yield value, path


def label_findings(found):
    """Return (path, severity, rule, message) for duplicate labels and labels that name nothing.

    found (list[tuple]): the nodes of the record.
    """
    defined = {'structure': [], 'computation': []}
    for p, v, at, _ in found:
        if p['name'] == 'label' and len(at) == 4 and at[:2] in (('minimal', 'structure'), ('minimal', 'computation')):
            if isinstance(v, str):
                defined[at[1]].append((v, at))
    rule = 'labels (computation › label; 0046, 0062)'
    count = Counter(v for pairs in defined.values() for v, _ in pairs)
    out = [(at, 'error', rule, f'The label {v!r} names more than one structure or computation.')
           for pairs in defined.values() for v, at in pairs if count[v] > 1]
    names = {kind: {v for v, _ in pairs} for kind, pairs in defined.items()}
    for p, v, at, container in found:
        kind = {'structure-label': 'structure', 'computation-label': 'computation'}.get(p['name'])
        if kind and not (kind == 'computation' and 'dataset' in container):
            out += [(where, 'error', rule, f'No {kind} of the record has the label {s!r}.')
                    for s, where in scalars(v, at) if s not in names[kind]]
    return out


# The method term of each section whose settings describe one method's computations; derived names any (0076).
METHOD = {'dft': 'DFT', 'mbpt': 'MBPT', 'pim': 'PIM', 'ps': 'PS', 'gc': 'GC', 'pf': 'PF', 'ml': 'ML'}


def block_findings(found):
    """Return (path, severity, rule, message) for a settings block that names a computation of another method.

    found (list[tuple]): the nodes of the record. A label naming no computation is left to label_findings().
    """
    method = {}
    for p, v, at, container in found:
        if p['name'] == 'label' and at[:2] == ('minimal', 'computation') and len(at) == 4 and isinstance(v, str):
            method[v] = container.get('method')
    rule = 'settings blocks name computations of their method (0090, fifth amendment)'
    out = []
    for p, v, at, _ in found:
        if p['name'] == 'computation-label' and at[0] in METHOD and at[1] == 'settings':
            out += [(where, 'error', rule, f'The {at[0]} settings describe {METHOD[at[0]]} computations, but '
                     f'{s!r} has method {method[s]!r}.')
                    for s, where in scalars(v, at) if s in method and method[s] != METHOD[at[0]]]
    return out


# The section of each method that has one (0094 item 1).
SECTION = {**{m: s for s, m in METHOD.items()}, 'DP': 'derived'}
# The words of minimal `method`'s note in a release that states the rule (0094 item 1).
STATED = 'is named by a settings block'


def missing_block_findings(found, stated):
    """Return (path, severity, rule, message) for a computation whose method has a section but no block of it names.

    found (list[tuple]): the nodes of the record; stated (bool): whether the release states the rule, which makes a
    missing block an error; earlier releases only imply it, so a warning (0094 item 2).
    """
    named = {(at[0], s) for p, v, at, _ in found
             if p['name'] == 'computation-label' and at[0] in SECTION.values() and at[1] == 'settings'
             for s, _ in scalars(v, at)}
    rule = 'every computation is named by a block of its method (0094)'
    return [((*at[:3], 'method'), 'error' if stated else 'warning', rule,
             f'No {SECTION[c["method"]]} settings block names the {c["method"]} computation {v!r}.')
            for p, v, at, c in found
            if p['name'] == 'label' and at[:2] == ('minimal', 'computation') and len(at) == 4
            and c.get('method') in SECTION and (SECTION[c['method']], v) not in named]


def formula_findings(found):
    """Return findings for material components whose formula breaks its grammar or its variables (0034).

    found (list[tuple]): the nodes of the record.
    """
    out = []
    for p, v, at, _ in found:
        if p['name'] == 'material-component' and isinstance(v, dict) and isinstance(v.get('formula'), str):
            variables = [(x.get('name'), x.get('value'), x.get('qualifier')) for x in v.get('variable', [])
                         if isinstance(x, dict) and isinstance(x.get('name'), str)
                         and isinstance(x.get('value'), (int, float))]
            topologies = [t.get('substance') for t in v.get('topology', []) if isinstance(t, dict)]
            out += [((*at, 'formula'), 'error', 'formula (minimal › structure › material-component › formula; 0034)', e)
                    for e in component_errors(v['formula'], variables, topologies)]
    return out


def identifier_findings(found, schemes):
    """Return findings for identifiers that fail their scheme's form or check digit.

    found (list[tuple]): the nodes of the record; schemes (dict): the release's Annex I table.
    """
    return [((*at, 'value'), 'error', 'identifier (Annex I)', e)
            for p, v, at, _ in found if p['name'] == 'identifier' and isinstance(v, dict)
            and isinstance(v.get('value'), str) and isinstance(v.get('scheme'), str)
            for e in identifier_errors(v['scheme'], v['value'], schemes)]


def terms_of(p, container):
    """Return the open terms that apply to a leaf, or None when it has none: its own, or its sibling's case (0013).

    p (dict): the property; container (dict): the object holding its value.
    """
    values = p.get('values') or {}
    if 'depends-on' in values:
        case = values['cases'].get(container.get(values['depends-on']))
        return case.get('terms') if isinstance(case, dict) else None
    return values.get('terms')


def bare(term):
    """Return a term in lower case without hyphens, underscores or spaces, so SHA-256 meets SHA256 (0093 item 1).

    term (str): the term.
    """
    return re.sub(r'[-_ ]', '', term.lower())


def term_findings(found):
    """Return findings for values outside an open vocabulary: a warning when close to a term, else info (0013).

    found (list[tuple]): the nodes of the record.
    """
    out = []
    rule = 'open terms (0013)'
    for p, v, at, container in found:
        terms = None if p.get('subproperties') else terms_of(p, container)
        for s, where in scalars(v, at) if terms else []:
            if s in terms or s == 'Unknown':
                continue
            near = [t for t in terms if bare(t) == bare(s)] or difflib.get_close_matches(s, terms, 1, 0.8)
            if near:
                out.append((where, 'warning', rule, f'{s!r} is not a listed term; perhaps {near[0]!r}.'))
            else:
                out.append((where, 'info', rule, f'{s!r} is not a listed term; it is read as user-specified.'))
    return out


def qualifier_findings(found):
    """Return findings for a chemical potential's entries that do not combine, species by species: an entry without
    a qualifier stands alone, and each listed qualifier occurs at most once (0087 item 2).

    found (list[tuple]): the nodes of the record.
    """
    out = []
    for p, v, at, _ in found:
        cp = next((s for s in p.get('subproperties') or [] if s['name'] == 'chemical-potential'), None)
        if p['name'] != 'conditions' or cp is None or not isinstance(v, dict):
            continue
        listed = next(s for s in cp['subproperties'] if s['name'] == 'qualifier')['values']['terms']
        seen = defaultdict(list)
        for i, entry in enumerate(v.get('chemical-potential') or []):
            if not isinstance(entry, dict):
                continue
            q, before = entry.get('qualifier'), seen[entry.get('species')]
            if (q is None and before) or (q is not None and (None in before or (q in listed and q in before))):
                out.append(((*at, 'chemical-potential', i), 'error', 'chemical-potential qualifiers (0087 item 2)',
                            f'For species {entry.get("species")!r}, an entry without a qualifier stands alone, and '
                            f'each listed qualifier occurs at most once.'))
            before.append(q)
    return out


def version_findings(found):
    """Return a warning when dataset-version is not 1 plus the number of Version update events (0045; 0093 item 3).

    found (list[tuple]): the nodes of the record.
    """
    version = [(v, at) for p, v, at, _ in found if at == ('minimal', 'matcore', 'dataset-version')]
    updates = sum(1 for p, v, at, _ in found
                  if p['name'] == 'event-type' and at[:2] == ('minimal', 'provenance') and v == 'Version update')
    return [(at, 'warning', 'dataset-version counts Version update events (0045; 0093 item 3)',
             f'The dataset-version is {v}, but the record gives {updates} Version update event(s), so {updates + 1}.')
            for v, at in version if isinstance(v, int) and v != updates + 1]


UNKNOWN = 'Unknown (§1.3)'


def unknown_findings(found):
    """Return an info finding for each Unknown, so a validator counts what a record leaves unknown (§1.3).

    found (list[tuple]): the nodes of the record.
    """
    return [(where, 'info', UNKNOWN, "The information was not available to the record's author.")
            for p, v, at, _ in found if not p.get('subproperties')
            for s, where in scalars(v, at) if s == 'Unknown']


def gnu_findings(found):
    """Return findings for x-gnu: units: checked by an installed GNU Units, else noted as unchecked.

    found (list[tuple]): the nodes of the record.
    """
    rule = 'x-gnu: units (GNU Units; Annex U Rule 4)'
    out = []
    for p, v, at, _ in found:
        if p['name'] != 'unit' or not isinstance(v, str) or not v.startswith('x-gnu:'):
            continue
        program = gnu_units.find()
        if program is None:
            out.append((at, 'info', rule, 'Not checked: GNU Units is not installed.'))
            continue
        out += [(at, 'error', rule, e) for e in gnu_units.errors(v.removeprefix('x-gnu:'))]
        if program[1] != gnu_units.PINNED:
            out.append((at, 'info', rule, f'Checked with GNU Units {program[1]}; Annex U Rule 4 pins '
                                          f'{gnu_units.PINNED}.'))
    return out


def annex_findings(found, units):
    """Return a warning for each x-gnu: unit that Annex U has, by its symbol or its GNU Units form (0094 item 4).

    found (list[tuple]): the nodes of the record; units (dict): Annex U's units, by symbol.
    """
    forms = {**{u['gnu']: s for s, u in units.items() if u.get('gnu')}, **{s: s for s in units}}
    return [(at, 'warning', 'x-gnu: only for units Annex U lacks (Annex U Rule 4; 0094)',
             f'Annex U has this unit; perhaps {forms[v.removeprefix("x-gnu:")]!r}.')
            for p, v, at, _ in found if p['name'] == 'unit' and isinstance(v, str)
            and v.startswith('x-gnu:') and v.removeprefix('x-gnu:') in forms]


def check(record, sections, schemes, units=None):
    """Return the findings of the checks a JSON Schema cannot make, as (path, severity, rule, message).

    record (dict): the record; sections (dict): each section's top-level properties, by key; schemes (dict): the
    Annex I scheme table; units (dict | None): Annex U's units, by symbol, or None to skip the check that needs them.
    """
    method = next(s for c in sections['minimal'] if c['name'] == 'computation'
                  for s in c['subproperties'] if s['name'] == 'method')
    stated = any(STATED in n for n in method.get('notes') or [])
    found = [n for key, props in sections.items() if isinstance(record.get(key), dict)
             for n in nodes(props, record[key], (key,))]
    return (label_findings(found) + block_findings(found) + missing_block_findings(found, stated)
            + annex_findings(found, units or {}) + formula_findings(found)
            + identifier_findings(found, schemes)
            + term_findings(found) + version_findings(found) + qualifier_findings(found) + unknown_findings(found) + gnu_findings(found))
