"""The viewer's local server (decision 0089 step 3): `matcore view [FILE]` serves the page in static/, the bundled
examples, the record named on the command line and validation by this package, on 127.0.0.1 only.

GET  /api/examples        [{name, title}, ...]
GET  /api/example/NAME    the example record
GET  /api/file            {name, text} of FILE, or null
POST /api/validate        the record's text in the body; answers {findings: [...]}
"""
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .. import examples
from ..cli import findings_of_text

STATIC = Path(__file__).with_name('static')


class Handler(SimpleHTTPRequestHandler):
    """Serve the static files and the API; `opened` is the {name, text} of FILE or None, set by serve()."""
    opened = None

    def allowed(self):
        """Refuse a request not addressed to this server by name, so a page rebinding its domain to 127.0.0.1 gets
        nothing; return whether the request may proceed."""
        port = self.server.server_address[1]
        if self.headers.get('Host') in (f'127.0.0.1:{port}', f'localhost:{port}'):
            return True
        self.send_error(403)
        return False

    def end_headers(self):
        """Ask the browser to check each file before reusing its copy, so an upgraded package's viewer is loaded."""
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def send_json(self, value, status=200):
        """Send a value as a JSON response.

        value (any): what to send; status (int): the HTTP status.
        """
        body = json.dumps(value, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        """Answer the API's GET requests; any other path is a file of static/."""
        if not self.allowed():
            return
        if self.path == '/api/examples':
            self.send_json([{'name': n, 'title': examples.load(n)['minimal']['title']} for n in examples.names()])
        elif self.path.startswith('/api/example/'):
            name = self.path.removeprefix('/api/example/')
            if name in examples.names():
                self.send_json(examples.load(name))
            else:
                self.send_error(404)
        elif self.path == '/api/file':
            self.send_json(self.opened)
        else:
            super().do_GET()

    def do_POST(self):
        """Answer POST /api/validate with the findings of the record's text."""
        if not self.allowed():
            return
        if self.path != '/api/validate':
            self.send_error(404)
            return
        text = self.rfile.read(int(self.headers.get('Content-Length', 0))).decode('utf-8')
        self.send_json({'findings': [f.to_dict() for f in findings_of_text(text)]})


def serve(file=None, port=0):
    """Return a server for the viewer on 127.0.0.1, not yet serving.

    file (str | None): a record to open first; port (int): the port, 0 for any free one.
    """
    opened = None if file is None else {'name': Path(file).name, 'text': Path(file).read_text(encoding='utf-8')}
    handler = type('Viewer', (Handler,), {'opened': opened})
    return ThreadingHTTPServer(('127.0.0.1', port), partial(handler, directory=str(STATIC)))
