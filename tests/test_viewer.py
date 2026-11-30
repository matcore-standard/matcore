"""`matcore view` serves the viewer on the user's own machine: the page, the bundled examples, the record named on the
command line, and validation by the package's own validator, with no network beyond 127.0.0.1 (decision 0089 step 3)."""
import json
import re
import subprocess
import sys
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from matcore import examples, validate
from matcore.viewer import serve

ROOT = Path(__file__).resolve().parents[1]
RECORD_TEXT = (ROOT / 'examples/minimal.json').read_text(encoding='utf-8')


@pytest.fixture
def viewer(request):
    """Start a viewer on a free port and yield its address; an indirect parameter names a record to open."""
    server = serve(getattr(request, 'param', None), port=0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f'http://127.0.0.1:{server.server_address[1]}'
    server.shutdown()
    server.server_close()


def get(url, headers=None):
    """Return the status and body of a GET request, an HTTP error being a status like any other.

    url (str): the address; headers (dict | None): extra request headers.
    """
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers or {})) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def post(url, text):
    """Return the status and parsed JSON body of a POST of text.

    url (str): the address; text (str): the request body.
    """
    with urllib.request.urlopen(urllib.request.Request(url, data=text.encode('utf-8'), method='POST')) as r:
        return r.status, json.loads(r.read())


def test_the_page_is_served(viewer):
    """Opening the address shows the viewer, and its style sheet loads from the same place."""
    status, body = get(viewer + '/')
    assert status == 200 and b'<title>MatCore viewer</title>' in body
    assert get(viewer + '/style.css')[0] == 200


def test_the_site_viewer_gets_the_same_answers_without_a_server(viewer):
    """The site's viewer runs the package in the browser (0089, third amendment) and asks it what the local page asks
    the server, so both viewers show the same examples and the same findings."""
    from matcore.viewer.calls import call
    assert call('examples') == json.loads(get(viewer + '/api/examples')[1])
    assert call('example', 'gc-cu-nb-interface') == json.loads(get(viewer + '/api/example/gc-cu-nb-interface')[1])
    assert call('example', 'no-such-example') is None
    text = '{"minimal": {}}'
    assert call('validate', text) == post(viewer + '/api/validate', text)[1]['findings']


def test_the_site_menu_leads_to_the_viewer():
    """The viewer is a top-level menu entry, Home, About, Standard, Viewer, Contact (0089, third amendment, amending
    0008), and a page of the site, with its menu, header and footer (fourth amendment). The page loads the viewer
    from the unversioned viewer/ folder at the site's root, which each package release replaces: one level above the
    version's folder (dev/, X.Y.Z/) and one above the page's own."""
    config = (ROOT / 'mkdocs.yml').read_text()
    nav = config[config.index('\nnav:\n'):].split('\n', 2)[2]
    top = re.findall(r'^  - ([^:]+): ?(.*)$', nav[:re.search(r'^\S', nav, re.M).start()], re.M)
    assert [name for name, _ in top] == ['Home', 'About', 'Standard', 'Viewer', 'Contact']
    assert dict(top)['Viewer'] == 'viewer.md'
    page = (ROOT / 'docs/viewer.md').read_text()
    assert '<div id="mc-viewer"></div>' in page
    assert '<link rel="stylesheet" href="../../viewer/style.css">' in page
    script = re.search(r'<script type="module" src="\.\./\.\./viewer/viewer\.js" onerror="([^"]*)"></script>', page)
    # A local build of the site (mkdocs serve) has no viewer/ folder: the page says so instead of staying blank.
    assert 'matcore view' in script.group(1)


def test_the_browser_checks_the_files_each_time(viewer):
    """After an upgrade of the package the browser loads the new viewer, not a copy it kept of the old one."""
    with urllib.request.urlopen(viewer + '/viewer.js') as r:
        assert r.headers['Cache-Control'] == 'no-cache'


def test_only_the_viewer_files_are_served(viewer):
    """A path outside the viewer's own files reveals nothing else on the machine."""
    assert get(viewer + '/../../validate.py')[0] == 404
    assert get(viewer + '/%2e%2e/validate.py')[0] == 404


def test_the_examples_are_listed_and_loaded_by_name(viewer):
    """The examples menu lists every bundled example with its title and loads the one chosen."""
    status, body = get(viewer + '/api/examples')
    assert status == 200
    assert json.loads(body) == [{'name': n, 'title': examples.load(n)['minimal']['title']} for n in examples.names()]
    name = examples.names()[0]
    status, body = get(viewer + f'/api/example/{name}')
    assert status == 200 and json.loads(body) == examples.load(name)
    assert get(viewer + '/api/example/no-such-example')[0] == 404


def test_validation_gives_the_validators_findings(viewer):
    """Evaluate sends the editor's text; the findings are those of `matcore validate`, pointer by pointer."""
    record = json.loads(RECORD_TEXT)
    del record['minimal']['title']
    status, body = post(viewer + '/api/validate', json.dumps(record))
    assert status == 200
    assert body == {'findings': [f.to_dict() for f in validate(record)]}
    assert any(f['severity'] == 'error' for f in body['findings'])


def test_text_that_is_not_json_is_one_error_at_its_line_and_column(viewer):
    """A parse error is reported where it is, so the editor can mark the spot."""
    status, body = post(viewer + '/api/validate', '{\n  "minimal": ,\n}')
    assert status == 200
    [finding] = body['findings']
    assert finding['severity'] == 'error' and 'line 2, column 14' in finding['message']


@pytest.mark.parametrize('viewer', [str(ROOT / 'examples/minimal.json')], indirect=True)
def test_the_file_named_on_the_command_line_opens_first(viewer):
    """`matcore view FILE` opens with that file's text, as written, and its name for the download."""
    status, body = get(viewer + '/api/file')
    assert status == 200 and json.loads(body) == {'name': 'minimal.json', 'text': RECORD_TEXT}


def test_without_a_file_the_viewer_opens_empty(viewer):
    """With no FILE the page starts from the examples menu or an upload."""
    status, body = get(viewer + '/api/file')
    assert status == 200 and json.loads(body) is None


def test_a_page_from_another_host_is_refused(viewer):
    """A web page that rebinds its own name to 127.0.0.1 cannot read the user's file: only requests addressed to the
    viewer's own host are answered."""
    assert get(viewer + '/api/file', {'Host': 'attacker.example'})[0] == 403
    assert get(viewer.replace('127.0.0.1', 'localhost') + '/api/examples')[0] == 200


def test_the_command_line_starts_the_viewer():
    """`matcore view [FILE]` takes a record, a port and whether to open the browser."""
    shown = subprocess.run([sys.executable, '-m', 'matcore', 'view', '--help'], capture_output=True, text=True)
    assert shown.returncode == 0
    assert all(word in shown.stdout for word in ('FILE', '--port', '--no-browser'))
