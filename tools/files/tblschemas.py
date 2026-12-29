"""Schemas of the tables, PS3 -> PC (see tblconv.py). One function per table, name in lower case.
Each schema passes `tblconv.py check <table>` (converted US PS3 table == PC table, byte for byte).
`raw` fields: same bytes on PS3 and PC (already little-endian, or single bytes).
"""
for _m in ("tblschemas_a", "tblschemas_b", "tblschemas_c", "tblschemas_d"):
    try:
        exec(f"from {_m} import *")
    except ImportError:
        pass


def omakepoint(c):
    c.h()                       # number of entries
    while not c.end():
        c.i(); c.i()            # id, points
