"""Schemas PS3 -> PC: PartnerData, AccessoryData, ItemData, ItemList, ItemModelData (see tblconv.py)."""


def partnerdata(c):
    c.b()                                   # ? (9 in US, 9 in Plus)
    for _ in range(c.b()):                  # number of partners
        c.h(); c.h()                        # index, text id (047a...)
        c.b()                               # partner id
        k = c.b(); c.raw(4 * k)             # k u32, little-endian on PS3 too (copied)
        c.b(); c.b(); c.b()                 # ?, ?, always 0x32
        c.i(); c.i()                        # flags/model (0x810...), id (0x7b3...)
        c.b()                               # ?
    for _ in range(2):                      # two tables (byte, u16 id)
        for _ in range(c.b()):
            c.b(); c.h()
    for _ in range(c.b()):                  # entries: byte + 5 u32
        c.b()
        for _ in range(5): c.i()
    for _ in range(c.b()):                  # entries: id, n, n groups of 3 u16
        c.b()
        for _ in range(c.b()):
            c.h(); c.h(); c.h()
    c.raw(3)                                # 01 05 14 (?)
    while not c.end():                      # positions: x, y, z, angle (f32)
        c.i()


def accessorydata(c):
    n = c.h()                               # number of accessories (0x82)
    for _ in range(c.h()):                  # number of bones (0x0d)
        c.h()                               # index of the bone
        c.raw(c.h())                        # name (u16 length, final NUL included)
    for _ in range(n):                      # 20 bytes; the last record ends with the file
        c.h(); c.h()                        # (links: next index, -1 ...)
        c.h(); c.h(); c.h(); c.h()          # id, params, params, 000a
        c.h()                               # 0 or 1 (the data prove that it is a u16)
        c.raw(4)                            # 4 bytes (flags)
        c.h()                               # 0064 / 0003 ...


def itemdata(c):
    for _ in range(c.h()):                  # number of items (0x3c)
        for _ in range(14):                 # 28 bytes = 14 u16: id, category, -1, 0/1, model/text, links, quantities...
            c.h()


def itemlist(c):
    for _ in range(c.h()):                  # number of entries (0x219)
        for _ in range(5):                  # 10 bytes = 5 u16: id, type (4/2...), object id, price, value when sold
            c.h()


def itemmodeldata(c):
    n = c.h()                               # number of models (0xbc)
    c.s8()                                  # folder "Item/mdl/"
    c.s8()                                  # extension ".nif"
    for _ in range(n):
        c.h()                               # id
        c.s8()                              # name of the model (final NUL included in the length)
        c.b(); c.b()                        # ff/01/02 (category?), 00
