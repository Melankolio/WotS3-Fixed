"""Writes a PC table (.l) again in the format of 侍道３plus, without changing its content.

Usage: python tblwiden.py <table> IN.l OUT.l      (SkillData, Drop, NPCWeaponDataList, NpcDefinition, NpcLocation)
        python tblwiden.py check                   compares widen(PC) with the converted .b of Plus (tblconv), record by record;
                                                   same folders as `tblconv.py check`
Added fields (values as found in the data of Plus):
  SkillData          last u16 = 0
  Drop               4th level = copy of the 3rd
  NPCWeaponDataList  5th level = copy of the 4th (skipped by the patched exe)
  NpcDefinition      array +0x24: places 0..3 + copy of place 3 + 3 x 0xff; offset of the block of strings +4n
  NpcLocation        ids of list 1 as u16; 5th condition of list 2 empty; file size updated
A patched exe that reads the wider records is needed. Needs only the standard library.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
H = lambda d, o: struct.unpack_from('<H', d, o)[0]
I = lambda d, o: struct.unpack_from('<I', d, o)[0]


def skilldata(d):
    n = H(d, 0); assert 2 + 118 * n == len(d)
    return d[:2] + b''.join(d[2 + 118 * k:2 + 118 * (k + 1)] + b'\0\0' for k in range(n))


def drop(d):
    n = d[0]; r = 1 + 61 * 3; assert 1 + n * r == len(d)
    out = bytearray(d[:1])
    for k in range(n):
        e = d[1 + k * r:1 + (k + 1) * r]
        out += e + e[-61:]
    return bytes(out)


def npcweapondatalist(d):
    n = H(d, 0); r = 2 + 40 * 4; assert 2 + n * r == len(d)
    return d[:2] + b''.join(d[2 + k * r:2 + (k + 1) * r] + d[2 + (k + 1) * r - 40:2 + (k + 1) * r] for k in range(n))


def npcdefinition(d):
    n = H(d, 0); pool = I(d, 12); assert pool == 16 + 48 * n
    out = bytearray(d[:12]) + struct.pack('<I', pool + 4 * n)
    for k in range(n):
        e = d[16 + 48 * k:16 + 48 * (k + 1)]
        out += e[:0x28] + e[0x27:0x28] + b'\xff' * 3 + e[0x28:]
    return bytes(out + d[pool:])


def npclocation(d):
    n = H(d, 0); assert 16 + 84 * n == len(d) == I(d, 12)
    out = bytearray(d[:12]) + struct.pack('<I', 16 + 96 * n)
    for k in range(n):
        e = d[16 + 84 * k:16 + 84 * (k + 1)]
        r = bytearray(e[:0x20])
        for j in range(8):                      # (id u8, op, val) -> (id u16, op, val)
            i, op, v = e[0x20 + 3 * j:0x23 + 3 * j]
            r += struct.pack('<HBB', i, op, v)
        r += e[0x38:0x48] + b'\0' * 4           # list 2: 4 conditions + 1 empty
        r += e[0x48:0x54]                       # 2 conditions on an amount
        assert len(r) == 96
        out += r
    return bytes(out)


def check():
    import tblconv
    T = [('SkillData', 'Common/Skill/SkillData', 2, None), ('Drop', 'Common/Item/Drop', 1, None),
         ('NPCWeaponDataList', 'Common/Weapon/NPCWeaponDataList', 2, None),
         ('NpcDefinition', 'Common/Transition/NpcDefinition', 16, 'pool'), ('NpcLocation', 'Common/Transition/NpcLocation', 16, None)]
    for name, p, hdr, _ in T:
        pc = open(os.path.join(tblconv.PC_DIR, p + '.l'), 'rb').read()
        pl = tblconv.convert(name, open(os.path.join(tblconv.PLUS_DIR, p + '.b'), 'rb').read())
        w = globals()[name.lower()](pc)
        if name == 'SkillData': rs = 120
        elif name == 'Drop': rs = 1 + 61 * 4
        elif name == 'NPCWeaponDataList': rs = 2 + 40 * 5
        else: rs = 52 if name == 'NpcDefinition' else 96
        end = lambda d: I(d, 12) if name == 'NpcDefinition' else len(d)
        key = (lambda r: r[0]) if name == 'Drop' else (lambda r: H(r, 0))
        def rec(d):
            m = {}
            for o in range(hdr, end(d), rs):
                m.setdefault(key(d[o:o + rs]), []).append(d[o:o + rs])
            return m
        a, b = rec(w), rec(pl)
        same = sum(1 for k in a if k in b and a[k] == b[k])
        print(f'{name:18s} {len(a)} ids: {same} identical to the converted Plus table, {sum(1 for k in a if k in b) - same} different, {sum(1 for k in a if k not in b)} not in Plus')
        if name == 'NpcDefinition':
            print(f'{"":18s} block of strings identical: {w[I(w, 12):] == pl[I(pl, 12):]}')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['check']:
        check()
    elif len(a) == 3:
        open(a[2], 'wb').write(globals()[a[0].lower()](open(a[1], 'rb').read()))
        print(a[2], 'written')
    else:
        sys.exit(__doc__)
