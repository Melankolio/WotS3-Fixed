"""Schemas PS3 -> PC: BladePartsList, BladePartsObjectList, LabelDefinition, NpcDefinition, NpcLocation (see tblconv.py)."""


def cstr(c):
    """ASCII string that ends with a zero byte (copied, zero included)."""
    s = bytearray()
    while True:
        x = c.b()
        s.append(x)
        if x == 0:
            return bytes(s[:-1])


def bladepartslist(c):
    c.b()                           # version / flag (always 1)
    n = c.h()                       # number of entries
    for _ in range(n):
        for _ in range(14):
            c.h()                   # id, ..., u16 fields (the u16 of the statistics are sometimes ffxx = signed)
        c.b(); c.b()                # two last bytes


def bladepartsobjectlist(c):
    n = c.h()                       # number of entries
    for _ in range(n):
        c.h()                       # id
        c.h()                       # type (0..3)
        cstr(c)                     # path of the .nif, ends with 0


def labeldefinition(c):
    n = c.b()                       # number of entries of the 1st list
    c.raw(11)                       # 11 bytes, always 0 (types unknown)
    end = c.i()                     # offset of the floats (end of the label entries)
    c.h(); c.h(); c.h()             # 0x52, 0, 0x64 (constants?)
    for _ in range(n):
        c.b(); c.b()                # id (byte), 0
        c.h(); c.h(); c.h()         # 3 u16
    c.h()                           # 0 (separator; assumed to be u16)
    while c.pos < end:              # label entries: 8 bytes
        c.b(); c.b()                # flags (00 00, or 01 01 = points to a vector)
        c.h()                       # id of the label
        c.i()                       # value (or byte offset in the floats when the flags are 1)
    while not c.end():
        c.i()                       # floats (x, y, z) by groups of 3


def npcdefinition(c):
    n = c.h()                       # number of NPCs
    c.raw(10)                       # 10 bytes, always 0 (types unknown)
    pool = c.i()                    # offset of the block of strings (after the records)
    size = (pool - c.pos) // n      # size of a record: 48 (US), 52 (Plus)
    nb = []
    for _ in range(n):
        d = c.pos
        c.h(); c.h(); c.h()         # 0: model/text id, ...
        c.b(); c.b(); c.b(); c.b()  # 6..9
        c.h()                       # 10
        c.h()                       # 12 (always 0 in US; assumed to be u16)
        c.h()                       # 14 (0 or ffff/signed)
        c.i(); c.i(); c.i()         # 16, 20, 24: offsets in the block (string 1, string 2, end of the 2 strings)
        nb.append(c.b())            # 28: number of u16 after the strings
        c.raw(3)                    # 29..31
        c.h(); c.h()                # 32, 34
        c.raw(size - (c.pos - d) - 2)  # 36..: bytes (10 in US; 14 in Plus: 4 more bytes near 40..43)
        c.h()                       # last u16: US = NPC id (n+3); Plus = always 0x000a (!)
        assert c.pos - d == size
    assert c.pos == pool, (c.pos, pool)
    for k in nb:                    # block: for each NPC, 2 ASCII strings (final 0) then k u16
        cstr(c); cstr(c)
        for _ in range(k):
            c.h()


def npclocation(c):
    n = c.h()                       # number of records
    c.raw(10)                       # 10 bytes, always 0 (types unknown)
    c.i()                           # file size
    size = (c.n - c.pos) // n       # 84 (US) or 96 (Plus)
    assert (c.n - c.pos) % n == 0 and size in (84, 96), size
    plus = size == 96               # Plus: ids of the first 8 places are u16 (byte in US) + 1 more place in the 2nd list
    for _ in range(n):
        c.h()                       # 0: NPC id
        c.h(); c.h(); c.h()         # 2, 4, 6
        c.raw(4)                    # 8..11
        c.h(); c.h()                # 12, 14
        c.raw(4)                    # 16..19
        c.h()                       # 20
        c.b(); c.b()                # 22, 23
        c.h(); c.b(); c.b()         # 0x18: NPC condition 1 (u16 NPC, type<<4|bit, expected value)
        c.h(); c.b(); c.b()         # 0x1c: NPC condition 2
        for _ in range(8):          # 8 conditions on a flag (id, op, value)
            c.h() if plus else c.b()    # id: u16 in Plus (>255), byte in US
            c.b(); c.b()
        for _ in range(5 if plus else 4):   # places (u16 id, 2 bytes)
            c.h(); c.b(); c.b()
        for _ in range(2):          # 2 conditions on an amount: u16 id, op, ?, u16 value
            c.h(); c.b(); c.b(); c.h()
