"""Schemas PS3 -> PC: ModelList, ModelSet, SmithData, DrivenDat, JointExtra, S3_machi_01_Path, PositionData (see tblconv.py)."""


def modellist(c):
    n1 = c.h(); n2 = c.h(); n3 = c.h(); n4 = c.h()   # counters of the 4 sections
    c.s8(); c.s8()              # ".nif", "Character/Model/"
    for _ in range(n1):         # models (24 bytes)
        c.h(); c.h(); c.h()     # ref, index, model id
        c.h(); c.h()
        c.raw(4)                # 4 bytes of flags
        c.h(); c.h(); c.h()
        c.i()                   # f32 scale
    c.h()                       # 0000 (same in both byte orders)
    for _ in range(n2):         # heads (16 bytes)
        c.h(); c.h(); c.h(); c.h()
        c.raw(2)
        c.h(); c.h(); c.h()
    for _ in range(n3):         # 6 pairs (id, value)
        c.h(); c.h()
    c.s8()                      # first string (no id)
    for _ in range(n4 - 1):     # strings: u16 id + s8
        c.h(); c.s8()


def modelset(c):
    n = c.h()                   # number of records
    for _ in range(n):          # 8 x u16 = 16 bytes
        for _ in range(8):
            c.h()


def smithdata(c):
    # First some u16 (prices; 6 more values in Plus), then 2 sections
    # [u16 count][records of 18 bytes: u16 id + 4 x (u16, u16)].
    # The first part has no counter: search the place from which 2 sections end exactly with the file.
    def sections(p):
        d, pos = c.d, p
        for _ in range(2):
            if pos + 2 > c.n:
                return False
            pos += 2 + 18 * int.from_bytes(d[pos:pos + 2], 'big')
        return pos == c.n
    p = c.pos
    while not sections(p):
        p += 2
        if p >= c.n:
            raise ValueError('SmithData: start of the sections not found')
    while c.pos < p:
        c.h()
    for _ in range(2):
        for _ in range(c.h()):
            c.h()
            for _ in range(8):
                c.h()


def drivendat(c):
    ngrp = c.i()                # number of groups
    c.i(); c.i(); c.i()         # zeros in the data (assumed to be u32)
    for _ in range(ngrp):
        c.i()                   # id of the group (0x1d, 0x1e, 0x16...)
        nb = c.i()              # number of bones
        c.i(); c.i()            # zeros (assumed to be u32)
        cnt = []
        for _ in range(nb):     # bones: name (32 bytes) + number of keys + 12 bytes
            c.raw(32)
            cnt.append(c.i())   # number of keys of this bone
            c.i(); c.i(); c.i() # zeros (assumed to be u32)
        for _ in range(sum(cnt)):   # keys (112 bytes): bone name (32 bytes) + 80 bytes
            c.raw(32)
            for _ in range(8):  # u16: the first 5 are used, the last 3 are always 0
                c.h()
            for _ in range(8):  # 8 f32/u32 (one is 0xa723ffff: probably a u32 of flags)
                c.i()
            for _ in range(8):  # 32 bytes, always 0 (assumed to be u32/f32)
                c.i()


def jointextra(c):
    c.b()                       # 02 (version?)
    nblk = c.b()                # number of blocks (0x36 US, 0x3c Plus)
    for _ in range(nblk):
        c.b()                   # block number (0, 1, 2...)
        n = c.b()               # number of joints
        flag = c.b()            # 1 -> two bone names follow (chest_fix_Base, chest_Base)
        for _ in range(n):
            c.s8()              # name of the joint
            c.b()               # flag 0/1
            for _ in range(5):  # 5 f32 (settings of the spring, limits)
                c.i()
        if flag:
            c.s8(); c.s8()


def s3_machi_01_path(c):
    n = c.h()                   # number of points
    for _ in range(n):
        c.i(); c.i(); c.i()     # x, y, z (f32)
    n = c.h()                   # number of nodes of the graph
    for _ in range(n):
        for _ in range(c.h()):  # number of edges of the node
            c.h(); c.h()        # source node, target node
            c.i()               # length (f32)
            c.i()               # flags (0 or 0x100)
    for _ in range(5):          # last 5 f32 (bounding box / centre?)
        c.i()


def positiondata(c):
    """Map/PositionData (read by the exe at 0x54c500): arrival points of the hero."""
    c.h()                       # 3 (not read)
    n, g, z = c.b(), c.b(), c.b()
    c.raw(3)
    for _ in range(4 * n):      # x y z angle (f32)
        c.i()
    for _ in range(g):
        c.h()                   # id
        for _ in range(4 * c.h()):
            c.i()
    for _ in range(3 * z):      # x, radius?, z (f32)
        c.i()
