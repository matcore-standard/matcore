"""Check an x-gnu: unit expression with an installed GNU Units (decision 0089, amended 2026-11-29).

Nothing from GNU Units is bundled: its database is licensed GPL-3.0-or-later. The program is looked for as `gunits`,
then `units`, and used only if its --version output names GNU Units (macOS ships a different `units`). An expression
is accepted when GNU Units converts it to itself with factor 1; the manual states no exit status for an unknown unit,
so the answer, not the status, decides.
"""
import re
import shutil
import subprocess
from functools import cache

PINNED = '2.23'  # the version Annex U Rule 4 pins
TIMEOUT = 10


@cache
def find():
    """Return (path, version) of an installed GNU Units, or None when there is none."""
    for name in ('gunits', 'units'):
        path = shutil.which(name)
        if not path:
            continue
        try:
            out = subprocess.run([path, '--version'], capture_output=True, text=True, timeout=TIMEOUT).stdout
        except (OSError, subprocess.SubprocessError):
            continue
        if 'gnu units' in out.lower():
            version = re.search(r'\d+\.\d+(\.\d+)?', out)
            return path, version.group() if version else ''
    return None


def errors(expression):
    """Return GNU Units' complaint about an expression, as a list of at most one message; empty when it reads it.

    expression (str): the expression after `x-gnu:`. find() must have found GNU Units.
    """
    path, _ = find()
    try:
        r = subprocess.run([path, '--terse', expression, expression], capture_output=True, text=True,
                           timeout=TIMEOUT)
    except (OSError, subprocess.SubprocessError) as e:
        return [f'GNU Units could not be run: {e}']
    try:
        if abs(float(r.stdout.strip()) - 1) < 1e-9:
            return []
    except ValueError:
        pass
    return [' '.join((r.stdout + r.stderr).split()) or 'GNU Units could not read the expression']
