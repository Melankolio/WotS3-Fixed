"""Schemas PS3 -> PC: SkillData, ShopData, Evaluation, Drop, NPCWeaponDataList (see tblconv.py)."""


def evaluation(c):
    n = c.h()                       # number of records (52)
    k = c.h()                       # number of blocks (h, b, i) at the end of a record (3)
    # record size computed from the file size: the number of u32
    # differs (9 in US, 6 in Plus) while n and k are the same.
    rec = (c.n - 4) // n
    nv = (rec - 2 - 7 * k) // 4
    assert 4 + n * rec == c.n and 2 + 4 * nv + 7 * k == rec
    for _ in range(n):
        c.h()                       # id
        c.i(); c.i()                # 2 ids (text?)
        for _ in range(nv - 2):
            c.i()                   # limits / values by rank
        for _ in range(k):
            c.h(); c.b(); c.i()     # (effect id, byte, value)


def shopdata(c):
    for _ in range(10):
        c.h()                       # header: 8, 5,3,1,0,4,2,2,6, total-1; exact role unknown
    while not c.end():
        c.h(); c.h(); c.h()         # (category 0-7, shop 0-9, item id)


def skilldata(c):
    n = c.h()                       # number of records (951)
    rec = (c.n - 2) // n            # 118 in US, 120 in Plus (one more h at the end)
    assert 2 + n * rec == c.n and rec in (118, 120)
    for _ in range(n):
        s = c.pos
        c.h()                       # id
        c.h(); c.h(); c.h()         # ids / parameters
        c.b()                       # type?
        c.h(); c.h()
        c.raw(3)                    # 3 bytes (flags)
        c.h()
        c.raw(6)                    # 6 bytes (03 01 ...), copied as they are
        for _ in range(15):
            c.h()                   # 15 u16 values (pairs min/max, 0x0048 and others)
        for _ in range(5):
            c.h()                   # 54..63
        c.h(); c.h()                # 64..67: always 0 (type not proved)
        for _ in range(12):
            c.h()                   # 68..91
        c.h(); c.h()                # 92..95: always 0 (type not proved)
        for _ in range(3):
            c.h()                   # 96..101
        c.h(); c.h()                # 102..105: always 0 (type not proved)
        for _ in range(6):
            c.h()                   # 106..117
        if rec == 120:
            c.h()                   # field added in Plus (0, once 1)
        assert c.pos - s == rec


def drop(c):
    n = c.b()                       # number of NPCs / loot tables (72 US, 73 Plus)
    # number of levels (difficulties) per id: no counter in the file,
    # computed from the size (3 in US, 4 in Plus); each level = 1 + 10*6 bytes.
    nl, r = divmod(c.n - 1 - n, n * 61)
    assert r == 0 and nl in (3, 4)
    for _ in range(n):
        c.b()                       # id
        for _ in range(nl):
            c.b()                   # level (10..100, for example 60/70/80)
            for _ in range(10):     # 10 places of loot (ffff,0,0 = empty)
                c.h(); c.h(); c.h()  # (type 0x15c / item, chance, item id)


def npcweapondatalist(c):
    n = c.h()                       # number of NPCs (88)
    # number of levels per NPC: no counter, computed from the size
    # (4 in US, 5 in Plus); record = id (2) + levels * 40 bytes.
    nl, r = divmod((c.n - 2) // n - 2, 40)
    assert 2 + n * (2 + 40 * nl) == c.n and r == 0 and nl in (4, 5)
    for _ in range(n):
        c.h()                       # NPC id
        for _ in range(nl):         # one block per level / difficulty
            for _ in range(10):
                c.h(); c.h()        # (weapon id, chance in %); empty places = 0
