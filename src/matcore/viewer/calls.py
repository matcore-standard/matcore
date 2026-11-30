"""What the viewer page asks of the package: the local server answers it over HTTP, the site's Web Worker through
Pyodide (decision 0089, third amendment). Pure Python, no server, so it runs in the browser too."""

from .. import examples
from ..cli import findings_of_text


def call(name, arg=None):
    """Return the answer to one of the page's calls, as JSON-ready values.

    name (str): 'examples' (a list of {name, title}), 'example' (the record named arg, or None if there is none) or
    'validate' (the findings of the record's text arg, as dicts); arg (str | None): the call's argument.
    """
    if name == 'examples':
        return [{'name': n, 'title': examples.load(n)['minimal']['title']} for n in examples.names()]
    if name == 'example':
        return examples.load(arg) if arg in examples.names() else None
    if name == 'validate':
        return [f.to_dict() for f in findings_of_text(arg)]
    raise ValueError(f'No call {name!r}.')
