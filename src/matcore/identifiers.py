"""Check an identifier against its scheme in Annex I: pattern and check digit (decision 0014).

The scheme table is a release's schema/identifier-schemes.yaml; identifier_errors() takes it as an argument, so a
record is checked against the table of the version it names.
"""
import re

CROCKFORD = '0123456789abcdefghjkmnpqrstvwxyz'


def mod11_2(chars):
    """Return True if the last of chars (str) is the ISO/IEC 7064 MOD 11-2 check character of the rest."""
    total = 0
    for c in chars[:-1]:
        total = (total + int(c)) * 2
    r = (12 - total % 11) % 11
    return chars[-1] == ('X' if r == 10 else str(r))


def mod97_10_ror(chars):
    """Return True if the last two of chars (str, e.g. '02mhbdp94') are ROR's checksum of the six before them."""
    n = 0
    for c in chars[1:7]:
        n = n * 32 + CROCKFORD.index(c)
    return chars[7:] == str(98 - (n * 100) % 97).zfill(2)


CHECKSUMS = {'iso7064-mod11-2': mod11_2, 'iso7064-mod97-10-ror': mod97_10_ror, None: None}


def identifier_errors(scheme, value, schemes):
    """Return the errors of an identifier value, as messages; none for a scheme outside the table.

    scheme (str): the identifier's scheme; value (str): its value; schemes (dict): the scheme table.
    """
    s = schemes.get(scheme)
    if s is None:
        return []
    if not re.fullmatch(s['pattern'], value):
        return [f'{value!r} is not in the form of {scheme}: {s["form"]}']
    check = CHECKSUMS[s['checksum']]
    if check and not check(value.rsplit('/', 1)[-1].replace('-', '')):
        return [f'{value!r} fails the {scheme} check digit']
    return []
