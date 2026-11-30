"""The matcore package is published to PyPI from CI by trusted publishing, on a tag of its own, under the licences of
what it contains (decision 0089 items 2 and 11)."""
import tomllib
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = yaml.safe_load((ROOT / '.github/workflows/publish-package.yml').read_text())
PROJECT = tomllib.loads((ROOT / 'pyproject.toml').read_text())['project']


def steps(job):
    """Return the steps of a job of the publishing workflow.

    job (str): the job's name.
    """
    return WORKFLOW['jobs'][job]['steps']


def test_only_a_package_tag_publishes():
    """A standard release (tag vX.Y.Z) deploys the site and must not publish the package; a package release has its
    own tag, matcore-vX.Y.Z, which the site's workflow ignores (0085: tools never make a version of the standard)."""
    assert WORKFLOW[True] == {'push': {'tags': ['matcore-v*']}}  # PyYAML reads the key `on` as True
    ci = yaml.safe_load((ROOT / '.github/workflows/ci.yml').read_text())
    assert ci[True]['push']['tags'] == ['v*']


def test_the_tag_must_match_the_package_version_and_the_tests_must_pass():
    """A published version cannot be withdrawn and replaced on PyPI, so nothing is uploaded unless the tag names the
    version in pyproject.toml and the test suite passes."""
    runs = [s.get('run', '') for s in steps('build')]
    check = next(r for r in runs if 'uv version --short' in r)
    assert '"$GITHUB_REF_NAME" = "matcore-v$version"' in check and 'exit 1' in check
    assert runs.index(check) < runs.index('uv run pytest -q') < runs.index('uv build')


def test_publication_uses_trusted_publishing_in_an_environment():
    """No PyPI token is stored: PyPI trusts this workflow through OpenID Connect, and the environment `pypi` lets the
    human approve each upload (PyPI's trusted-publishing documentation, read 2026-11-29)."""
    job = WORKFLOW['jobs']['publish']
    assert job['needs'] == 'build' and job['environment'] == 'pypi'
    assert job['permissions'] == {'id-token': 'write'}
    assert 'permissions' not in WORKFLOW  # granted to the publishing job only
    assert steps('publish')[-1]['uses'] == 'pypa/gh-action-pypi-publish@release/v1'


def test_each_release_deploys_the_site_viewer_with_its_own_wheel():
    """The site's viewer comes from the tag that built the wheel, deployed beside it in gh-pages' viewer/, outside the
    versioned pages, without waiting for the PyPI upload (0089, third amendment). It pushes gh-pages, so it waits for
    ci.yml's deploys, in the same concurrency group, and is the only job of this workflow allowed to write."""
    job = WORKFLOW['jobs']['deploy-viewer']
    assert job['needs'] == 'build' and job['permissions'] == {'contents': 'write'}
    ci = yaml.safe_load((ROOT / '.github/workflows/ci.yml').read_text())['jobs']['validate-and-build']['concurrency']
    assert job['concurrency'] == {'group': 'deploy-gh-pages', 'cancel-in-progress': False, 'queue': 'max'}
    assert "'deploy-gh-pages'" in ci['group'] and ci['queue'] == 'max'
    artifact = next(s for s in steps('deploy-viewer') if s.get('uses', '').startswith('actions/download-artifact@'))
    assert artifact['with']['name'] == 'dist'
    deploy = next(s['run'] for s in steps('deploy-viewer') if 'site.js' in s.get('run', ''))
    assert 'rm -rf site/viewer' in deploy and 'node viewer/site.js site/viewer dist/matcore-*.whl' in deploy
    assert 'git push origin HEAD:gh-pages' in deploy


def test_the_package_declares_the_licences_of_what_it_ships():
    """The code is Apache-2.0; the bundled releases of the standard are CC BY 4.0 (0000), so both are declared and
    both licence texts ship."""
    assert PROJECT['license'] == 'Apache-2.0 AND CC-BY-4.0'
    assert PROJECT['license-files'] == ['LICENSE', 'LICENSE-CC-BY-4.0', 'NOTICE']
    assert all((ROOT / f).exists() for f in PROJECT['license-files'])
    assert (ROOT / PROJECT['readme']).read_text().startswith('# matcore')


def test_the_pypi_page_points_to_matcore_org_and_states_each_licence():
    """matcore.org is the standard's address, whatever site serves it (0004); a user of the package must see that the
    code is Apache-2.0 and the bundled standard CC BY 4.0, not one licence for both (0000)."""
    assert PROJECT['urls'] == {'Homepage': 'https://matcore.org'}
    readme = ' '.join((ROOT / PROJECT['readme']).read_text().split())
    assert 'All code in this package is licensed under Apache-2.0.' in readme
    assert 'The bundled releases of the standard (matcore/releases/) are data licensed under CC BY 4.0.' in readme
