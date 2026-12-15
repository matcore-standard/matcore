"""The skill for writing MatCore records ships with the matcore package (decision 0090 item 5 and its third
amendment): it conforms to the Agent Skills specification, names the current release of the standard, cites only
Properties that release defines, and is installed by `matcore skill install DIR`."""
import re
import subprocess
import sys
from importlib.resources import files
from pathlib import Path

import pytest
import yaml

from matcore import examples, releases

ROOT = Path(__file__).resolve().parents[1]
NAME = 'writing-matcore-records'
SKILL = Path(str(files('matcore').joinpath('skills', NAME)))
CURRENT = yaml.safe_load((ROOT / 'schema/releases.yaml').read_text())['releases'][0]['version']
SPEC_FIELDS = {'name', 'description', 'license', 'compatibility', 'metadata', 'allowed-tools'}


def frontmatter():
    """Return the SKILL.md frontmatter, parsed, and the body."""
    text = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
    match = re.match(r'---\n(.*?)\n---\n(.*)', text, re.S)
    assert match, 'SKILL.md opens with YAML frontmatter'
    return yaml.safe_load(match.group(1)), match.group(2)


def test_the_skill_conforms_to_the_agent_skills_specification():
    """agentskills.io/specification: name 1-64 characters of a-z, 0-9 and single inner hyphens, equal to the folder's
    name; description 1-1024 characters; no field outside the specification's six; metadata maps strings to strings.
    Its recommendation keeps SKILL.md under 500 lines and references one level deep."""
    meta, body = frontmatter()
    assert set(meta) <= SPEC_FIELDS
    assert meta['name'] == SKILL.name == NAME
    assert re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', meta['name']) and len(meta['name']) <= 64
    assert 1 <= len(meta['description']) <= 1024
    assert all(isinstance(k, str) and isinstance(v, str) for k, v in meta.get('metadata', {}).items())
    assert len(body.splitlines()) < 500
    for link in re.findall(r'\]\(([^)#]+)\)', body):
        if '://' not in link:
            assert (SKILL / link).is_file(), link
            assert link.count('/') <= 1, f'{link} is nested more than one level'


def test_the_skill_names_the_current_release():
    """A release makes the skill name it, as it makes the examples name it (0086 item 15), so the skill's guidance is
    read against the standard it was written for."""
    meta, body = frontmatter()
    assert meta['metadata']['standard-version'] == CURRENT
    assert f'MatCore {CURRENT}' in body


def skill_texts():
    """Return every Markdown file of the skill with its text."""
    return {p.relative_to(SKILL).as_posix(): p.read_text(encoding='utf-8') for p in sorted(SKILL.rglob('*.md'))}


def resolves(path, version):
    """Return whether a Property path, e.g. 'dft › settings › smearing › width', names a Property of a release.

    path (str): the section key, then the Property names, separated by ' › '; version (str): the release.
    """
    section, *names = path.split(' › ')
    try:
        level = releases.load(version, section)['properties']
    except FileNotFoundError:
        return False
    for name in names:
        match = [p for p in level or [] if p['name'] == name]
        if not match:
            return False
        level = match[0].get('subproperties')
    return True


def test_every_property_the_skill_cites_exists_in_its_release():
    """The skill points to the standard instead of restating it; a pointer that the release does not define would send
    an agent to write a member the validator refuses. Each Property path in backticks, section key first, resolves."""
    paths = {(f, p) for f, text in skill_texts().items() for p in re.findall(r'`([a-z]+(?: › [a-z0-9-]+)+)`', text)}
    assert len(paths) >= 50
    assert [(f, p) for f, p in sorted(paths) if not resolves(p, CURRENT)] == []


NOT_TABLES = {'judgments.md', 'new-code.md'}
CODE_TABLES = sorted(p.name for p in (SKILL / 'references').glob('*.md') if p.name not in NOT_TABLES)


def test_the_skill_has_a_table_for_each_decided_code_and_rules_for_the_rest():
    """0090's fourth amendment: tables for VASP, Quantum ESPRESSO, LAMMPS and ABINIT, and new-code.md for a code
    without one. SKILL.md links every reference file, so an agent finds each."""
    assert CODE_TABLES == ['abinit.md', 'lammps.md', 'quantum-espresso.md', 'vasp.md']
    _, body = frontmatter()
    for name in CODE_TABLES + sorted(NOT_TABLES):
        assert f'](references/{name})' in body, name


@pytest.mark.parametrize('name', CODE_TABLES)
def test_each_code_table_has_the_one_form(name):
    """A table names the documentation it was read from and the code's version, so a later version is a refresh;
    each mapping row names the Property it fills, so the citation test can check it against the release."""
    text = (SKILL / 'references' / name).read_text(encoding='utf-8')
    assert re.search(r'^Source: https://\S+, read for version \S+\.$', text, re.M), 'no Source line'
    rows, in_table = 0, False
    for line in text.splitlines():
        if line == '| Input | Property | How |':
            in_table = True
        elif in_table and line.startswith('|') and not line.startswith('|---'):
            cells = [c.strip() for c in line.strip('|').split(' | ')]
            assert len(cells) == 3 and re.search(r'`[a-z]+(?: › [a-z0-9-]+)+`', cells[1]), line
            rows += 1
        elif not line.startswith('|'):
            in_table = False
    assert rows >= 15


def test_the_examples_table_lists_the_bundled_examples():
    """The agent reads the closest examples before writing (0090, fourth amendment), so SKILL.md lists exactly the
    examples the package carries, and a new or removed example fails here until the table follows."""
    _, body = frontmatter()
    listed = re.findall(r'^\| `([a-z0-9-]+)` \|', body, re.M)
    assert listed == examples.names()


def test_interview_mode_shows_the_record_in_the_viewer():
    """In interview mode the person reviews and saves the record in the viewer, and the agent validates it again."""
    _, body = frontmatter()
    assert 'matcore view' in body and 'Save' in body


def test_the_skill_says_what_only_the_producer_can_give():
    """The dataset's own date and version are required and cannot be Unknown, nor can any value with a pattern or a
    format, so the agent asks for them instead of finding out from the validator (0091 item 3)."""
    _, body = frontmatter()
    for text in ('`minimal › creation-date`', '`minimal › matcore › dataset-version`', 'a pattern or a format'):
        assert text in body, text


def test_the_skill_gives_the_route_for_a_unit_annex_u_lacks():
    """A unit with no Annex U symbol is given in GNU Units syntax where the schema does not fix the Kind (Annex U
    Rule 4), not dropped (0091 item 3)."""
    _, body = frontmatter()
    assert 'x-gnu:' in body and 'Rule 4' in body


def test_the_judgments_name_which_stages_and_upstream_computations_a_record_gives():
    """A stage is a computation only when the dataset holds or depends on its data; the computation that produced
    stored configurations is named, by address or in the record (0091 items 1, 2)."""
    text = (SKILL / 'references/judgments.md').read_text(encoding='utf-8')
    for phrase in ('whose data the dataset contains or depends on', 'is always named', '`selection`'):
        assert phrase in text, phrase


def always_required_strings(version):
    """Return two sets of minimal's string Properties that every record gives: those that accept Unknown, and those
    whose pattern, format or closed list refuses it.

    version (str): the release whose minimal section is read.
    """
    accepts, refuses = set(), set()

    def walk(properties, path):
        for p in properties or []:
            if not p['required']:
                continue
            here = f'{path} › {p["name"]}'
            if p.get('subproperties'):
                walk(p['subproperties'], here)
            elif p['type'] == 'string':
                closed = any(k in (p.get('values') or {}) for k in ('enum', 'pattern', 'format'))
                (refuses if closed else accepts).add(here)
    walk(releases.load(version, 'minimal')['properties'], 'minimal')
    return accepts, refuses


def test_the_unknown_table_covers_each_required_string_of_the_current_release():
    """An agent must not leave out a required string nor write Unknown where a responsible party knows the answer: the
    table names, for every string of minimal each record gives, when Unknown can be legitimate, and lists the strings
    that never take it. Computed from the current release, so a change to the standard fails here until the table
    follows it (0092 item 1)."""
    accepts, refuses = always_required_strings(CURRENT)
    assert len(accepts) >= 10 and len(refuses) >= 5
    text = (SKILL / 'references/judgments.md').read_text(encoding='utf-8')
    section = text.split('## When to write Unknown', 1)[1].split('\n## ', 1)[0]
    rows = [line.split(' | ') for line in section.splitlines() if line.startswith('| `minimal')]
    assert all(len(cells) == 3 and all(c.strip(' |') for c in cells) for cells in rows), 'three filled columns'
    tabled = {p for cells in rows for p in re.findall(r'`([a-z]+(?: › [a-z0-9-]+)+)`', cells[0])}
    assert tabled == accepts
    never = next(par for par in section.split('\n\n') if 'never accept `Unknown`' in par)
    assert set(re.findall(r'`([a-z]+(?: › [a-z0-9-]+)+)`', never)) == refuses


def test_a_process_never_writes_unknown_on_its_own():
    """An Unknown in place of a value the producer must decide is a decision nobody made: the emitter refuses to run
    without its constants and fails on an Unknown outside an upstream computation; in interview mode the person says
    the information is lost before the agent writes it (0092 item 2)."""
    _, body = frontmatter()
    for phrase in ('configuration file', 'refuses to run', 'upstream', 'only after the person says'):
        assert phrase in body, phrase


def test_the_skill_says_where_the_id_and_the_records_author_come_from():
    """The agent asks for the dataset's id and never mints one, and names who answers for the record (0092 item 3)."""
    _, body = frontmatter()
    for phrase in ('its id', 'Never mint', 'record\'s author is the person'):
        assert phrase in body, phrase


def test_the_skill_states_the_task_and_date_rules_of_0092():
    """A computation giving any property beyond energies, forces and stress has task Property calculation, the
    dataset's date is its first version's, and a run average is per Structure (0092 items 4-6)."""
    judgments = (SKILL / 'references/judgments.md').read_text(encoding='utf-8')
    vasp = (SKILL / 'references/vasp.md').read_text(encoding='utf-8')
    lammps = (SKILL / 'references/lammps.md').read_text(encoding='utf-8')
    _, body = frontmatter()
    assert 'energies, forces or stress' in judgments and 'a ground state another computation starts from' in judgments and 'one computation' in vasp
    assert 'first version' in body and '"Version update"' in body
    assert '`per` Structure' in lammps


def test_the_lammps_version_takes_the_form_of_the_bundled_example():
    """LAMMPS prints its version as a date with spaces, e.g. 13 Nov 2026; the table and the example agree (0092 item 7)."""
    software = (SKILL / 'references/lammps.md').read_text(encoding='utf-8').split('## Software', 1)[1]
    record = examples.load('md-thermal-conductivity-cu')
    versions = {s['version'] for c in record['minimal']['computation'] for s in c['software'] if 'version' in s}
    pattern = r'\d{1,2} [A-Z][a-z]{2} \d{4}'
    assert versions and all(re.fullmatch(pattern, v) for v in versions)
    assert re.search(pattern, software) and not re.search(r'\d[A-Z][a-z]{2}\d{4}', software)


@pytest.mark.parametrize('name, inputs', [
    ('lammps', ['bonding-type', 'compute msd', 'fix ave/time', 'mom', 'rot']),
    ('vasp', ['LCALCEPS', 'LBERRY', 'LREAL', 'NCORE'])])
def test_the_tables_map_the_inputs_a_test_found_missing(name, inputs):
    """Each input a producer's record needed is mapped, traced to the code's documentation (0091 item 3)."""
    text = (SKILL / f'references/{name}.md').read_text(encoding='utf-8')
    for word in inputs:
        assert word in text, word


def run(*args):
    """Run the matcore command line and return the completed process.

    args (str): its arguments.
    """
    return subprocess.run([sys.executable, '-m', 'matcore', *args], capture_output=True, text=True)


def test_install_copies_the_skill_and_prints_where(tmp_path):
    """An agent reads skills from its own folder, not from the installed package, so the command copies the skill
    there and says where."""
    done = run('skill', 'install', str(tmp_path))
    assert done.returncode == 0, done.stderr
    target = tmp_path / NAME
    assert done.stdout.strip() == str(target)
    assert sorted(p.relative_to(target).as_posix() for p in target.rglob('*') if p.is_file()) == \
        sorted(p.relative_to(SKILL).as_posix() for p in SKILL.rglob('*') if p.is_file() and '__pycache__' not in p.parts)


def test_install_leaves_an_existing_skill_unless_forced(tmp_path):
    """A folder already there may hold the user's own edits; only --force replaces it, as after an upgrade."""
    target = tmp_path / NAME
    target.mkdir()
    (target / 'mine.md').write_text('kept')
    refused = run('skill', 'install', str(tmp_path))
    assert refused.returncode == 1 and '--force' in refused.stderr
    assert (target / 'mine.md').read_text() == 'kept' and not (target / 'SKILL.md').exists()
    forced = run('skill', 'install', '--force', str(tmp_path))
    assert forced.returncode == 0 and (target / 'SKILL.md').is_file() and not (target / 'mine.md').exists()


def test_install_needs_a_directory():
    """Each agent reads its own folder, so no default could be right for every user."""
    assert run('skill', 'install').returncode != 0


@pytest.mark.parametrize('folder', ['.claude/skills', '.agents/skills'])
def test_the_readme_names_where_agents_read_skills(folder):
    """The README tells a user which DIR to give for Claude Code and for Codex."""
    assert folder in (ROOT / 'src/matcore/README.md').read_text()


def judgments():
    """Return the text of references/judgments.md."""
    return (SKILL / 'references/judgments.md').read_text(encoding='utf-8')


def test_checksum_algorithms_are_named_as_the_release_lists_them():
    """SHA-256 draws a near-miss warning; the skill's examples write SPDX's names, and say a checksum is a list
    (0093 item 1)."""
    minimal = releases.load(CURRENT, 'minimal')['properties']
    terms = next(s for s in next(p for p in minimal if p['name'] == 'provenance')['subproperties']
                 if s['name'] == 'file')['subproperties'][1]['subproperties'][0]['values']['terms']
    for name, text in skill_texts().items():
        for algorithm in re.findall(r'\b(?:SHA3?-?\d+|MD\d|BLAKE\w+)\b', text):
            assert algorithm in terms, (name, algorithm)
    for name in ('vasp', 'quantum-espresso'):
        row = next(l for l in (SKILL / f'references/{name}.md').read_text().splitlines() if '› checksum`' in l)
        assert 'a list' in row, name


def test_the_skill_states_the_rules_of_0093_on_unknown_drafts_and_versions():
    """A Version update event has an agent; an upstream computation brings its section's required settings; in
    interview mode every Unknown waits for the person, and errors in a draft are expected; a pipeline may write a
    draft that is never published; the configuration holds only what no input file gives (0093 items 2, 4-6, 13)."""
    _, body = frontmatter()
    text = judgments()
    assert '`agent`' in body.split('"Version update"', 1)[1][:300]
    assert 'required Properties of its method section' in text and '`pim › settings`' in text
    assert 'every `Unknown` waits for the person' in body and 'describes the finished record' in body
    assert 'record.draft.json' in body and 'never ingested or published' in body
    assert 'method choices' not in body and 'no input file gives' in body


def test_no_code_table_prescribes_unknown():
    """Pipeline mode fails a run on Unknown in the producer's own computations, so a table never prescribes it; VASP's
    integrator follows MDALGO as the VASP Wiki tabulates it (0093 item 8)."""
    for name in ('vasp', 'quantum-espresso', 'lammps', 'abinit'):
        for row in (SKILL / f'references/{name}.md').read_text().splitlines():
            if row.startswith('|'):
                assert not re.search(r'\bor Unknown\b|[Ww]rite Unknown', row), (name, row)
    vasp = (SKILL / 'references/vasp.md').read_text()
    row = next(l for l in vasp.splitlines() if '`ps › settings › algorithm`' in l)
    assert 'Leap frog' in row and 'Velocity Verlet' in row and 'MDALGO' in row


def test_the_skill_says_how_to_write_numbers_units_and_defaults():
    """A generic parameter's number always carries a unit; a setting is converted into Annex U, stored data keep their
    unit; a default is written when the input leaves a variable unset (0093 items 9, 11, 12)."""
    _, body = frontmatter()
    new_code = (SKILL / 'references/new-code.md').read_text()
    assert "a generic parameter's number always carries a unit" in body
    assert 'unit it is stored in' in body and 'unit it is stored in' in new_code
    assert 'leaves the variable unset' in judgments() and 'shows that the default was used' not in judgments()


def test_the_skill_says_who_supplies_the_values_that_never_take_unknown():
    """The agent writes the standard version, the record's date and the labels; it asks only for the dataset's date
    and version (0093 item 10)."""
    text = judgments()
    assert 'Ask for all six' not in text
    paragraph = next(p for p in text.split('\n\n') if 'You write' in p)
    for path in ('minimal › matcore › standard-version', 'minimal › matcore › creation-date', 'minimal › creation-date',
                 'minimal › matcore › dataset-version'):
        assert path in paragraph, path


def test_the_software_file_is_a_list():
    """`software › file` is repeatable, a pseudopotential's `file` is not; the LAMMPS row says which (0093 item 7)."""
    row = next(l for l in (SKILL / 'references/lammps.md').read_text().splitlines() if l.startswith('| pair_coeff'))
    assert 'a list' in row


def test_the_skill_closes_the_gaps_of_0094():
    """Every computation of a method with a section gets a block, and with its software; an agent can read Annex U
    before reaching for x-gnu:; checksums and MDALGO 13 are named (0094 items 1, 5, 6)."""
    _, body = frontmatter()
    step = body.split('\n6. ', 1)[1].split('\n7. ', 1)[0]
    assert 'every computation whose method has a section' in step and '`software`' in step
    assert 'annex-u-units' in body and 'units.yaml' in body
    assert 'SHA256' in body
    row = next(l for l in (SKILL / 'references/lammps.md').read_text().splitlines() if l.startswith('| pair_coeff'))
    assert 'SHA256' in row
    vasp = (SKILL / 'references/vasp.md').read_text()
    row = next(l for l in vasp.splitlines() if '`ps › settings › algorithm`' in l)
    assert '5 and 13 Leap frog' in row and 'MDALGO page' in row
