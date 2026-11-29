"""Tools for MatCore metadata records: validate a record against the standard version it names (decision 0089)."""
from importlib.metadata import version

from .validate import Finding, validate

__version__ = version('matcore')
__all__ = ['Finding', 'validate', '__version__']
