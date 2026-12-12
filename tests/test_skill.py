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
