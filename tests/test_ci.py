"""CI deploys the site from one run at a time (decision 0010's deploys share the gh-pages branch)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_deploys_wait_for_one_another_and_none_is_dropped():
    """A push to main and a tag pushed with it both deploy to gh-pages; run together, the second push of gh-pages is
    rejected. Pushes share one concurrency group, so a deploy waits for the one before it, and the queue keeps every
    waiting run, so a release is never cancelled by a later push. Pull requests deploy nothing and are not held."""
    job = yaml.safe_load((ROOT / '.github/workflows/ci.yml').read_text())['jobs']['validate-and-build']
    c = job['concurrency']
    assert c['group'] == "${{ github.event_name == 'push' && 'deploy-gh-pages' || github.run_id }}"
    assert c['cancel-in-progress'] is False
    assert c['queue'] == 'max'


def test_every_run_tests_the_viewer_and_checks_its_committed_bundle():
    """The package ships the viewer's built JavaScript, committed so that no user needs Node.js (0089, second
    amendment). CI installs the locked npm packages, runs the JavaScript tests, rebuilds the bundle and its licence
    notices, and fails if the committed copies differ, all before the Python tests that serve them."""
    steps = yaml.safe_load((ROOT / '.github/workflows/ci.yml').read_text())['jobs']['validate-and-build']['steps']
    runs = [s.get('run', '') for s in steps]
    npm = [runs.index(r) for r in ('npm ci', 'npm test', 'npm run build')]
    assert all(steps[i].get('working-directory') == 'viewer' for i in npm)
    check = runs.index('git diff --exit-code -- src/matcore/viewer/static')
    assert npm == sorted(npm) and npm[-1] < check < runs.index('uv run pytest -q')
    assert any(s.get('uses', '').startswith('actions/setup-node@') for s in steps[:npm[0]])


def test_every_run_tests_the_package_and_the_standard():
    """A pull request is merged on CI's word, so CI runs the test suite, which covers the standard's rules and the
    matcore package (0089, Consequences), before anything is built or deployed."""
    steps = [s.get('run', '') for s in
             yaml.safe_load((ROOT / '.github/workflows/ci.yml').read_text())['jobs']['validate-and-build']['steps']]
    tests = steps.index('uv run pytest -q')
    assert tests < steps.index('uv run python scripts/build_docs.py')
