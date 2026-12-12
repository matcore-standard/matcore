"""The viewer's local server (decision 0089 step 3): `matcore view [FILE]` serves the page in static/, the bundled
examples, the record named on the command line and validation by this package, on 127.0.0.1 only.

GET  /api/examples        [{name, title}, ...]
GET  /api/example/NAME    the example record
GET  /api/file            {name, text, token} of FILE, or null
POST /api/validate        the record's text in the body; answers {findings: [...]}
POST /api/save            the record's text in the body, written to FILE (0090, fourth amendment); the request carries
                          the token in X-MatCore-Token and the server's own address in Origin
"""
import json
import os
import secrets
import tempfile
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .calls import call

STATIC = Path(__file__).with_name('static')


class Handler(SimpleHTTPRequestHandler):
    """Serve the static files and the API; `target` is FILE and `opened` its {name, text, token}, or both None, set by
    serve()."""
    target = None
    opened = None

    def allowed(self):
        """Refuse a request not addressed to this server by name, so a page rebinding its domain to 127.0.0.1 gets
        nothing; return whether the request may proceed."""
        if self.headers.get('Host') in self.own():
            return True
        self.send_error(403)
        return False

    def own(self):
        """Return the host names, with the port, under which this server is addressed."""
        port = self.server.server_address[1]
        return f'127.0.0.1:{port}', f'localhost:{port}'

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
            self.send_json(call('examples'))
        elif self.path.startswith('/api/example/'):
            record = call('example', self.path.removeprefix('/api/example/'))
            if record is None:
                self.send_error(404)
            else:
                self.send_json(record)
        elif self.path == '/api/file':
            self.send_json(self.opened)
        else:
            super().do_GET()

    def do_POST(self):
        """Answer POST /api/validate with the findings of the record's text, and POST /api/save by writing it to FILE."""
        if not self.allowed():
            return
        if self.path == '/api/save' and self.target is not None:
            self.save()
        elif self.path == '/api/validate':
            self.send_json({'findings': call('validate', self.body())})
        else:
            self.send_error(404)

    def body(self):
        """Return the request's body as text."""
        return self.rfile.read(int(self.headers.get('Content-Length', 0))).decode('utf-8')

    def save(self):
        """Write the body to FILE, for the viewer's own page only: a page elsewhere posting to 127.0.0.1 sends the
        right Host but its own Origin, and cannot read the token. The text goes to a temporary file beside FILE that
        then replaces it, so a failed write leaves FILE as it was."""
        token = self.headers.get('X-MatCore-Token', '')
        if self.headers.get('Origin') not in [f'http://{host}' for host in self.own()] or \
                not secrets.compare_digest(token, self.opened['token']):
            self.send_error(403)
            return
        text = self.body()
        fd, temporary = tempfile.mkstemp(dir=self.target.parent, prefix=f'.{self.target.name}.')
        try:
            os.chmod(temporary, self.target.stat().st_mode)
            with os.fdopen(fd, 'w', encoding='utf-8', newline='') as f:
                f.write(text)
            os.replace(temporary, self.target)
        except BaseException:
            os.unlink(temporary)
            raise
        self.send_json({'saved': self.opened['name']})


def serve(file=None, port=0):
    """Return a server for the viewer on 127.0.0.1, not yet serving.

    file (str | None): a record to open first; port (int): the port, 0 for any free one.
    """
    path = None if file is None else Path(file).resolve()
    opened = None if path is None else {'name': path.name, 'text': path.read_text(encoding='utf-8'),
                                        'token': secrets.token_urlsafe(32)}
    handler = type('Viewer', (Handler,), {'target': path, 'opened': opened})
    return ThreadingHTTPServer(('127.0.0.1', port), partial(handler, directory=str(STATIC)))
