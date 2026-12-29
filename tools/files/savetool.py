"""Reads and edits the PC saves of Way of the Samurai 3 (Samurai3_NN.SAV, 366,284 bytes).

Layout: 0x20 bytes of header (g+0x80) + block g+0xa0 (0x596a8 bytes) + u32 checksum
(sum of the little-endian u32 of the first 0x596c8 bytes, read by the exe at 0x60ea10).
g is the global game state; offset in g = position in the file + 0x80.

  python savetool.py show F               state in clear: time, money, samurai points, endings seen, wives, Wakahiko...
  python savetool.py set SRC DST R...     copies SRC -> DST, applies the settings R in order, writes the
                                          checksum again; DST in the saves folder of the game: --game
  python savetool.py presets              list of the settings
  python savetool.py check F...           tests the checksum
  python savetool.py fix F                writes the checksum again (changes F)
  python savetool.py inv F                money, item bags, weapon parts in the bag and in the chest
  python savetool.py diff A B             bytes that differ, grouped, with the offset in g
  python savetool.py inject SRC DST [--money N] [--parts A-B] [--table BladePartsList.l]
        copies SRC -> DST with this money and the parts A..B (default 273-312, the parts of 侍道３plus)
        added in the free places of the bag, then writes the checksum again
        --acc A-B   owns the accessories A..B (like the game does at 0x5e7970)
        --items A-B:N   puts N of each item A..B (ItemData) in the bag g+0xab38
        --parts none    adds no part

Needs only the standard library.
Game tables read, extracted from Common.bra and JP.bra into the folder given by the environment variable WOTS3_FILES
(default: files, in the current folder):
  weapon=   Common/Weapon/BladeList.l and JP/Weapon/Bladename.l
  inject    Common/Weapon/BladePartsList.l, or the one given with --table (the parts of 侍道３plus are not in the PC table)

Carried weapon (setting weapon=N:ID): 3 x 0xCC bytes from g+0x7e0 (file 0x760), 0x74 bytes copied into the weapon
object (+0x20, 0x5b10e0): u16 id (BladeList), u16 name (Bladename), UTF-16 0x40 bytes, +0x44 six i16 of BladeList,
+0x50 category, +0x52 and +0x54..0x5a parts, +0x68 level, +0x6c text of the description. Script condition 2921
("carries weapon n") compares the id.

Example: savetool.py set Samurai3_03.SAV out/Samurai3_03.SAV osei-date evening endings=1,14,18 item=金のたまご:3

Fields (found by comparing saves made before and after a purchase of part 232, 500 ryo):
  g+0xa4      u32 money (760 -> 260)         g+0x2a8 / g+0x5973c  u32 total spent (+500)
  g+0x50824   300 x 20 bytes, weapon parts in the bag: u32 part id, i32 f3, i32 f4 (BladePartsList,
              drawn within +-1 when bought), u32 1, u32 130 (f8 = 135; this tool writes f8); empty = ff ff ff ff + zeros
  g+0x59480   byte[300] parts already bought (mark of the shop, not needed to own the part)
  g+0xaa70 / g+0xab38 / g+0xac00   3 bags of 50 x 4 bytes of items: i16 id, u8 number, u8;
              empty = ff ff 00 00 (0x5e7890); dried fish = id 3 in g+0xab38 (id = ItemData)
  g+0xacc8    byte[200] accessory owned; g+0xad90 200 x 64 bytes of state: zeros, f32 1.0 at +0x34 and +0x38,
              +0x3c/+0x3d = 10, +0x3e = order of acquisition (highest + 1, 0x5aa110; ff = never)
"""
import os
import struct
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

SIZE = 0x596cc
BODY = 0x596c8
MONEY = 0xa4
INV = (0x50824, 300)      # g, number of places (20 bytes)
VAULT = (0x51f94, 1000)
BAGS = (0xaa70, 0xab38, 0xac00)   # 50 x 4 bytes
ACC_OWN, ACC_ST = 0xacc8, 0xad90  # 200 bytes, 200 x 64 bytes
PC = os.environ.get('WOTS3_FILES', 'files')
TABLE = os.path.join(PC, 'Common', 'Weapon', 'BladePartsList.l')
WEAPONS, WSIZE = 0x7e0, 0xcc   # 3 carried weapons

# WotS3+ Fixed: bits 2 (open) and 3 (chosen) of g+0x755+k = hidden costume of Osei, Itsuse, Araragi, Sensei;
# accessories given by its rewards
COSTUME, C_OPEN, C_CHOSEN, C_WHO = 0x755, 0x04, 0x08, (0, 2, 3, 4)
PLUS_ACC = [84, 117, 118, 96, 97, 102, 85, 106, 95, 119, 132, 120, 107, 104, 105, 101, 103]

# Offsets in g
DIFF = 0xa1               # u8 difficulty 0..3 (4 = 超難しい); g+0xa2 / 0xa3 = hard / one-hit kill open
HOUR, MINUTE = 0xac, 0xad
PHASE = 0xb0              # i16; writing it sets g+0xb2 to 0 (like Parameter 1001)
FORBID = (0xb4, 0xb5, 0xb6)   # text number and state: g+0xb6 & 7 != 0 = partial reset, HP <= 300
NAME = (0xbe, 0xe0)       # UTF-16LE
RESUME = 0xe0             # i32 x3
HP, HPMAX = 0xec, 0xee    # i16
PARAM = 0xf0              # i8[320]; ids 5..17 are stored at 75..87, ids 0..4 are copied to g+0x136
OMAKE = 0x230             # i32, <= 100,000
PENALTY = 0x2d4           # i32 faults (cost samurai points)
HEADS, BODIES = (0x3b8, 8), (0x3c0, 18)
TIERS = (0x754, 49)       # rewards given (bit 0)
DAY = 0x787               # u8 1..100
ENDS = (0x788, 23)        # endings seen: byte = variant + 1
CHR = 0x56db4             # 512 x 16 bytes, field k = byte k

# Wives of Plus: (character, story version of the character, Parameter "meeting arranged", Parameter "met")
WIVES = {'osei': (33, 7, 254, 23), 'itsuse': (34, 8, 255, 31), 'araragi': (35, 6, 256, 28), 'sensei': (36, 10, None, None)}
# Items named by the scripts of Plus (ItemData ids, bag g+0xab38)
ITEMS = {'金のたまご': 32, 'kin-no-tamago': 32, '藁人形': 52, '櫛': 56, '阿修羅きのこ': 28, '武士ノ心得': 55,
         '兵法書': 35, '茶器': 33}
SAVEDIR = os.path.normcase(os.path.join(os.path.expanduser('~'), 'Documents', 'My Games', 'Ghostlight Ltd'))


def load(p):
    b = open(p, 'rb').read()
    if len(b) != SIZE:
        sys.exit('%s: size %d, expected %d' % (p, len(b), SIZE))
    return bytearray(b)


def csum(b):
    return sum(struct.unpack('<%dI' % (BODY // 4), bytes(b[:BODY]))) & 0xffffffff


def g2f(g):
    return g - 0xa0 + 0x20


def f2g(f):
    return f - 0x20 + 0xa0


def slots(b, g, n):
    for i in range(n):
        o = g2f(g) + 20 * i
        e = bytes(b[o:o + 20])
        if e[:4] != b'\xff' * 4:
            yield i, o, e


class Save:
    """Access by offset in g; put() refuses to write g+0xb4..0xb6."""

    def __init__(self, b):
        self.b = b

    def get(self, fmt, g):
        return struct.unpack_from('<' + fmt, self.b, g2f(g))[0]

    def put(self, fmt, g, v):
        n = struct.calcsize('<' + fmt)
        if any(g <= x < g + n for x in FORBID):
            sys.exit('g+0x%x: forbidden field (g+0xb4..0xb6)' % g)
        struct.pack_into('<' + fmt, self.b, g2f(g), v)

    @staticmethod
    def pslot(i):
        if not 0 <= i <= 319:
            sys.exit('Parameter %d: only 0..319 are bytes of g (1000+: use the other settings)' % i)
        return i + 0x46 if 5 <= i <= 17 else i      # 0x5814cd

    def param(self, i):
        return self.get('b', PARAM + self.pslot(i))

    def set_param(self, i, v):
        k = self.pslot(i)
        if k <= 15 or 70 <= k <= 85:                # limits of 0x5814b0
            v = max(0, min(v, 99))
        elif k in (16, 17, 86, 87):
            v = max(0, min(v, 100))
        self.put('B', PARAM + k, v & 0xff)
        if k <= 4:
            self.put('B', 0x136 + k, v & 0xff)

    def chr(self, n, k):
        return self.b[g2f(CHR + 16 * n + k)]

    def set_chr(self, n, k, v):
        if not (0 <= n < 512 and 0 <= k < 16):
            sys.exit('CHR(%d).f%d is outside the table' % (n, k))
        self.put('B', CHR + 16 * n + k, v & 0xff)

    def bag(self):
        o = BAGS[1]
        return [(j, self.get('h', o + 4 * j), self.get('B', o + 4 * j + 2)) for j in range(50)]

    def set_item(self, i, n):
        L = self.bag()
        cur = [j for j, k, _ in L if k == i]
        free = [j for j, k, _ in L if k == -1]
        if not cur and not free:
            sys.exit('the bag g+0xab38 is full')
        j = cur[0] if cur else free[0]
        if n:
            self.put('h', BAGS[1] + 4 * j, i)
            self.put('B', BAGS[1] + 4 * j + 2, n)
            self.put('B', BAGS[1] + 4 * j + 3, 0)
        elif cur:
            self.put('I', BAGS[1] + 4 * j, 0x0000ffff)

    def set_time(self, h, m=0):
        if not (0 <= h <= 23 and 0 <= m <= 59):
            sys.exit('wrong time %d:%02d' % (h, m))
        self.put('B', HOUR, h)
        self.put('B', MINUTE, m)


def blade(i):
    """BladeList record (u8 1, u16 count, then 19 i16 per weapon) and Japanese name of weapon i."""
    d = open(os.path.join(PC, 'Common', 'Weapon', 'BladeList.l'), 'rb').read()
    for o in range(3, len(d) - 37, 38):
        r = struct.unpack_from('<19h', d, o)
        if r[0] == i:
            break
    else:
        sys.exit('weapon %d is not in BladeList' % i)
    d = open(os.path.join(PC, 'JP', 'Weapon', 'Bladename.l'), 'rb').read()
    names, o = [], 2
    while o < len(d):
        e = o
        while d[e:e + 2] != b'\0\0':
            e += 2
        names.append(d[o:e].decode('utf-16-le'))
        o = e + 2
    return r, names[r[1]]


def set_weapon(s, slot, i):
    """Replaces the carried weapon (1..3) with a new weapon i; the techniques (+0x74..) stay."""
    if not 1 <= slot <= 3:
        sys.exit('weapon: place 1..3')
    r, name = blade(i)
    n = name.encode('utf-16-le')
    if len(n) > 0x3e:
        sys.exit('name too long: %s' % name)
    e = struct.pack('<hh', r[0], r[1]) + n.ljust(0x40, b'\0')          # 0x00..0x43
    e += struct.pack('<6h', *r[2:8])                                   # 0x44 attack, defence, ...
    e += struct.pack('<6h', r[8], r[9], *r[15:19])                     # 0x50 category, parts
    e += b'\0' * 12                                                    # 0x5c..0x67 wear
    e += struct.pack('<4h', 1, 0, r[10], r[11]) + b'\0' * 4            # 0x68 level 1, description
    assert len(e) == 0x74
    o = g2f(WEAPONS + WSIZE * (slot - 1))
    if s.b[o:o + 4] == b'\xff' * 4:
        sys.exit('weapon %d: this place is empty' % slot)
    s.b[o:o + 0x74] = e


def rng(s):
    a, _, b = s.partition('-')
    return range(int(a), int(b or a) + 1)


def wife_date(s, w):
    x, story, p, met = WIVES[w]
    if p is not None:
        s.set_param(p, 1)                  # set by the script of わかひこ
        s.set_chr(x, 3, 2)                 # introduced by わかひこ
    else:                                  # Sensei: duel of the dojo won, masters alive
        s.set_chr(10, 6, 1)
        s.set_chr(254, 2, 0)
        s.set_chr(255, 2, 0)
    s.set_chr(story, 2, 0)


def wife_marry(s, w):
    x, story, p, met = WIVES[w]
    wife_date(s, w)
    if met is not None:
        s.set_param(met, 1)
    s.set_chr(x, 1, 1)                     # already met
    s.set_chr(x, 2, 0)
    s.set_chr(x, 0, 30)                    # can be married
    s.set_chr(x, 6, 95)                    # affection >= 90: the game keeps 30 when it computes f0 again
    s.set_chr(x, 7, 0)                     # free: recruit her again, then marry her at home
    s.set_chr(455, 2, 0)                   # no general refusal (6 companions dead)


def amanojaku(s):
    for n in range(20, 30):                # 10 of the 18 companions counted by the script are dead
        s.set_chr(n, 2, 1)
    s.set_chr(73, 1, 1)
    s.set_chr(73, 5, 3)
    s.set_chr(73, 3, 3)                    # わかひこ changes his attitude
    s.set_chr(455, 6, 10)                  # g+0x58a2a, companions dead


def set_hp(s, n):
    s.put('h', HP, n)
    s.put('h', HPMAX, n)


def apply(s, tok):
    k, eq, v = tok.partition('=')
    k = k.lower()
    if k == 'money':
        s.put('I', MONEY, max(0, min(int(v), 99999)))
    elif k == 'omake':
        s.put('i', OMAKE, max(0, min(int(v), 100000)))
    elif k == 'rewards':                   # PC rewards 0-48 (bit 0) marked given / not given, without the reward itself
        if v not in ('0', 'all'):
            sys.exit('rewards=0 or rewards=all')
        for i in range(TIERS[1]):
            s.put('B', TIERS[0] + i, s.get('B', TIERS[0] + i) & ~0x01 | (0x01 if v == 'all' else 0))
    elif k in ('costumes', 'costumes-chosen'):   # bits 2 (open) and 3 (chosen) of g+0x755+k (WotS3+ Fixed)
        names = ('osei', 'itsuse', 'araragi', 'sensei'); bit = C_OPEN if k == 'costumes' else C_CHOSEN
        want = names if v == 'all' else () if v == '0' else v.split(',')
        if set(want) - set(names):
            sys.exit('%s=0, all or a list of osei,itsuse,araragi,sensei' % k)
        for n, w in zip(names, C_WHO):
            s.put('B', COSTUME + w, s.get('B', COSTUME + w) & ~bit | (bit if n in want else 0))
    elif k == 'rewards-plus':              # Plus rewards 49-79 (bit 1) and 超難しい (bit 2 of g+0x754)
        lo, _, hi = v.partition('-')
        if v not in ('0', 'all') and not (lo.isdigit() and hi.isdigit() and 49 <= int(lo) <= int(hi) <= 79):
            sys.exit('rewards-plus=0 (none given), rewards-plus=all (all given) or rewards-plus=A-B (ranks A..B, 49..79)')
        r = range(49, 80) if v == 'all' else range(int(lo), int(hi) + 1) if v != '0' else range(0)
        for i in range(31):
            b = s.get('B', TIERS[0] + i) & ~0x02 & (~0x04 if i == 0 else 0xff)
            s.put('B', TIERS[0] + i, b | (0x02 if 49 + i in r else 0))
    elif k == 'faults':
        s.put('i', PENALTY, int(v))
    elif k == 'day':
        d = int(v)
        if not 1 <= d <= 100:
            sys.exit('day 1..100')
        s.put('B', DAY, d)
    elif k == 'time':
        h, _, m = v.partition(':')
        s.set_time(int(h), int(m or 0))
    elif k in ('morning', 'noon', 'evening', 'night'):
        s.set_time({'morning': 8, 'noon': 12, 'evening': 18, 'night': 22}[k], 30 if k == 'evening' else 0)
    elif k == 'phase':
        s.put('h', PHASE, int(v))
        s.put('h', PHASE + 2, 0)
    elif k == 'diff':
        d = int(v)
        if not 0 <= d <= 4:
            sys.exit('diff 0..4 (4 = 超難しい: needs the program of WotS3+ Fixed)')
        s.put('B', DIFF, d)
    elif k == 'unlocks':                   # difficulty menu: 0 = easy/normal, pc = + hard/one-hit kill, all = + 超難しい
        if v not in ('0', 'pc', 'all'):
            sys.exit('unlocks=0, pc or all')
        s.put('B', 0xa2, int(v != '0')); s.put('B', 0xa3, int(v != '0'))
        s.put('B', TIERS[0], s.get('B', TIERS[0]) & ~0x04 | (0x04 if v == 'all' else 0))
    elif k == 'hp':
        set_hp(s, int(v))
    elif k == 'p':                         # p=254:1
        i, _, x = v.partition(':')
        s.set_param(int(i), int(x))
    elif k == 'chr':                       # chr=33.6:90
        n, _, rest = v.partition('.')
        f, _, x = rest.partition(':')
        s.set_chr(int(n), int(f.lstrip('f')), int(x))
    elif k == 'item':                      # item=金のたまご:3 or item=32:3 (0 = remove)
        i, _, n = v.rpartition(':') if ':' in v else (v, '', '1')
        i = ITEMS.get(i, None) if not i.lstrip('-').isdigit() else int(i)
        if i is None:
            sys.exit('unknown item: %s (known: %s)' % (v, ', '.join(ITEMS)))
        s.set_item(i, max(0, min(int(n), 255)))
    elif k == 'weapon':                    # weapon=1:112 (carried place 1..3: BladeList id)
        n, _, x = v.partition(':')
        set_weapon(s, int(n), int(x))
    elif k == 'strong':                    # strong=1: very strong carried weapon N (these values work in play)
        o = WEAPONS + WSIZE * (int(v) - 1)
        if s.get('H', o) == 0xffff:
            sys.exit('strong: place %s is empty' % v)
        for off, fmt, x in ((0x44, 'h', 9999), (0x46, 'h', 5), (0x4a, 'h', 9), (0x68, 'B', 50), (0x70, 'B', 22)):
            s.put(fmt, o + off, x)
    elif k == 'durability':                # durability=1:6: durability of the carried weapon N (+0x68 of the object = +0x48 of the record)
        n, _, x = v.partition(':')
        if not (1 <= int(n) <= 3 and 0 <= int(x) <= 6):
            sys.exit('durability=N:K, N 1..3, K 0..6')
        o = WEAPONS + WSIZE * (int(n) - 1)
        if s.get('H', o) == 0xffff:
            sys.exit('durability: place %s is empty' % n)
        s.put('h', o + 0x48, int(x))
    elif k == 'endings':                   # endings=1,14,18 (index in the table 0x93d348; 0 = none)
        o = ENDS[0]
        for j in range(ENDS[1]):
            s.put('B', o + j, 0)
        for x in v.split(','):
            if x and int(x):
                if not 0 <= int(x) < ENDS[1]:
                    sys.exit('ending %s is not in 0..22' % x)
                s.put('B', o + int(x), 1)
    elif k in ('heads', 'outfits'):
        g, n = HEADS if k == 'heads' else BODIES
        for j in range(n):
            s.put('B', g + j, 1)
        if k == 'outfits':                      # outfits 18-19 = bit 1 of g+0x3c0/0x3c1 (plushero.py)
            for j in range(2):
                s.put('B', g + j, s.get('B', g + j) | 2)
    elif k == 'acc':
        own = lambda i: ACC_OWN + i
        st = lambda i: ACC_ST + 64 * i
        rank = max([s.get('B', st(i) + 0x3e) for i in range(200) if s.get('B', st(i) + 0x3e) != 0xff] + [-1]) + 1
        for i in rng(v):
            if i >= 200:
                sys.exit('accessory %d >= 200' % i)
            if s.get('B', own(i)) == 1:
                continue
            s.put('B', own(i), 1)
            e = bytearray(64)
            struct.pack_into('<ff', e, 0x34, 1.0, 1.0)
            e[0x3c:0x40] = bytes((10, 10, rank, 0))
            s.b[g2f(st(i)):g2f(st(i)) + 64] = e
            rank += 1
    elif k.endswith('-date') and k[:-5] in WIVES:
        wife_date(s, k[:-5])
        if not 18 <= s.get('B', HOUR) <= 23:
            s.set_time(18, 30)
    elif k.endswith('-marriable') and k[:-10] in WIVES:
        wife_marry(s, k[:-10])
        if not 18 <= s.get('B', HOUR) <= 23:
            s.set_time(18, 30)
    elif k == 'amanojaku':
        amanojaku(s)
    elif k == 'yaku':                      # 厄払い of Araragi: 0 normal, 1 keeps away, 2 draws
        s.set_chr(505, 3, int(v))
    elif k == 'fushinsha':                 # 不審者 killed, the price of Itsuse
        s.set_chr(505, 5, int(v))
    else:
        sys.exit('unknown setting: %s (see: savetool.py presets)' % tok)


PRESETS = """Settings of "set" (applied in order):
  money=N           g+0xa4, limited to 0..99,999
  omake=N           samurai points g+0x230, limited to 100,000 (the rewards are given on the ending screen)
  rewards=0|all     PC rewards 0-48 (bit 0 of g+0x754+i) not given / given, without the reward itself (to see only
                    the Plus rewards on the ending screen); "all" also sets the bytes that the program reads
                    directly (rank 37: two swords; 40-44: options)
  rewards-plus=0    Plus rewards (ranks 49-79, bit 1 of g+0x754..0x772) and 超難しい (bit 2 of g+0x754) back to
                    "not given"; rewards-plus=all: ranks 49-79 given (without 超難しい); rewards-plus=A-B: only
                    ranks A..B. The PC rewards 0-48 do not change
  costumes=0|all|osei,araragi...         hidden costumes open (bit 2 of g+0x755/757/758/759); needs the program of WotS3+ Fixed
  costumes-chosen=0|all|osei,...     hidden costumes chosen for the game (bit 3); Osei also counts for Shizuru
  faults=N          faults g+0x2d4 (each one costs samurai points)
  day=N             g+0x787, 1..100
  time=HH:MM        g+0xac/ad; shortcuts morning (8:00), noon, evening (18:30), night (22:00)
  phase=N           g+0xb0 (sets g+0xb2 to 0, like Parameter 1001)
  diff=N            difficulty g+0xa1, 0..4 (4 = 超難しい, needs the program of WotS3+ Fixed)
  unlocks=0|pc|all  difficulty menu: g+0xa2/0xa3 (hard, one-hit kill); all = + 超難しい (bit 2 of g+0x754)
  hp=N              current and maximum HP of the hero (g+0xec/0xee)
  p=I:V             Parameter I (0..319), same limits and same place as SetParam (0x5814b0)
  chr=N.K:V         CHR(N).fK = V (table of characters, g+0x56db4+16N+K)
  item=NAME|ID:N    N of this item in the bag g+0xab38 (0 = remove); names: 金のたまご (32), 藁人形 (52),
                    櫛 (56), 阿修羅きのこ (28), 武士ノ心得 (55), 兵法書 (35), 茶器 (33)
  weapon=N:ID       carried weapon N (1..3) = weapon ID of BladeList, new (level 1); asked by condition 2921: 89 村柾,
                    54 貫誠, 79 微熱, 66 紅姫, 22 サムライソード, 112 マグロ
  strong=N          carried weapon N (1..3): attack 9999, defence 5, +0x4a = 9, level 50, +0x70 = 22
  durability=N:K    durability of the carried weapon N (1..3) = K (0 broken .. 5 highest on PC, 6 = 硬度∞,
                    needs the program of WotS3+ Fixed)
  endings=1,14,18   endings seen g+0x788 (1 Osei, 14/15 Araragi, 18 Itsuse for わかひこ); endings=0 clears them
  heads / outfits   opens all the heads (8) / outfits (18, and 18-19 of Plus, bit 1 of g+0x3c0/0x3c1) of the hero
  acc=A-B           owns the accessories A..B
  X-date            X = osei, itsuse, araragi, sensei: meeting arranged (P[254/255/256] = 1, CHR(X).f3 = 2,
                    story version of the character alive; Sensei: CHR(10).f6 = 1, masters 254/255 alive);
                    time 18:30 if not between 18 and 24 h. Place: Osei 高種村, Itsuse 街道の古寺 (0x18),
                    Araragi 御幹町の屋敷 (0x13), Sensei Guard Gate (0x17)
  X-marriable       X-date + already met, f0 = 30, affection 95, free (f7 = 0): recruit her
                    (menu to recruit again) then marry her at home (this dialogue was not tried in play)
  amanojaku         last part of the story of わかひこ: CHR(20..29).f2 = 1 (10 companions dead), CHR(73).f1/f5/f3 = 1/3/3,
                    CHR(455).f6 = 10; the rest (天邪鬼, CHR(75).f6 >= 9) is left to the game (not tried in play)
  yaku=N            厄払い of Araragi CHR(505).f3: 0 normal, 1 keeps the 不審者 away, 2 draws them
  fushinsha=N       不審者 killed CHR(505).f5 (price of Itsuse: 3)
Forbidden: g+0xb4..0xb6 (g+0xb6 & 7 != 0 = partial reset when loading, HP <= 300).
Limit: the state only counts when the save is loaded; the exact position is not saved (start place g+0xe0)."""

QUAL = {0: 'not judged yet', 1: 'none', 2: 'O', 3: 'I', 4: 'R', 5: 'O+I', 6: 'O+R', 7: 'I+R', 8: 'O+I+R'}


def show(p):
    b = load(p)
    s = Save(b)
    sig = struct.unpack_from('<I', b, BODY)[0]
    print('%s: checksum %08x %s' % (p, sig, 'OK' if sig == csum(b) else 'WRONG (%08x)' % csum(b)))
    name = bytes(b[g2f(NAME[0]):g2f(NAME[1])]).decode('utf-16-le', 'replace').split('\0')[0]
    print('hero %s  HP %d/%d  difficulty %d (unlocks %d %d %d)' % (
        name, s.get('h', HP), s.get('h', HPMAX), s.get('B', DIFF), s.get('B', 0xa2), s.get('B', 0xa3), s.get('B', TIERS[0]) >> 2 & 1))
    print('day %d  %02d:%02d  phase %d  start place %s  state g+0xb6 = %d%s' % (
        s.get('B', DAY), s.get('B', HOUR), s.get('B', MINUTE), s.get('h', PHASE),
        struct.unpack_from('<iii', b, g2f(RESUME)), s.get('B', 0xb6),
        ' (partial reset when loading)' if s.get('B', 0xb6) & 7 else ''))
    print('money %d  chest of the household %d  omake %d (faults %d)' % (
        s.get('I', MONEY), s.get('I', 0xa8), s.get('i', OMAKE), s.get('i', PENALTY)))
    tiers = [i for i in range(TIERS[1]) if s.get('B', TIERS[0] + i) & 1]
    plus = [49 + i for i in range(31) if s.get('B', TIERS[0] + i) & 0x02]
    print('rewards given %s  Plus rewards %s  超難しい %s  other bits %s' % (tiers or '-', plus or '-',
          'open' if s.get('B', TIERS[0]) & 0x04 else 'no',
          [hex(s.get('B', TIERS[0] + i)) for i in range(31) if s.get('B', TIERS[0] + i) & (0xf0 if i in (1, 3, 4, 5) else 0xf8)] or '-'))
    print('hidden costumes               %s' % '  '.join('%s %s' % (n, ('no', 'open', 'CHOSEN BUT NOT OPEN', 'chosen')[s.get('B', COSTUME + w) >> 2 & 3])
          for n, w in zip(('Osei', 'Itsuse', 'Araragi', 'Sensei'), C_WHO)))
    acc = PLUS_ACC
    print('accessories of the Plus rewards owned: %d/%d %s' % (sum(1 for x in acc if s.get('B', ACC_OWN + x)), len(acc),
          [hex(x) for x in acc if s.get('B', ACC_OWN + x)] or '-'))
    print('heads %s  outfits %s  Plus outfits 18-19: %s' % (bytes(b[g2f(HEADS[0]):g2f(HEADS[0]) + HEADS[1]]).hex(),
          bytes(b[g2f(BODIES[0]):g2f(BODIES[0]) + BODIES[1]]).hex(), ''.join('1' if s.get('B', BODIES[0] + j) & 2 else '0' for j in range(2))))
    ends = ['%d%s' % (i, '' if s.get('B', ENDS[0] + i) == 1 else '(v%d)' % (s.get('B', ENDS[0] + i) - 1))
            for i in range(ENDS[1]) if s.get('B', ENDS[0] + i)]
    print('endings seen %s' % (' '.join(ends) or '-'))
    bag = ' '.join('%d x%d' % (k, n) for _, k, n in s.bag() if k != -1)
    print('bag g+ab38: %s' % (bag or '-'))
    print('carried weapons: %s' % ', '.join(
        '%d %s (level %d, durability %d)' % (s.get('h', g), bytes(b[g2f(g) + 4:g2f(g) + 0x44]).decode('utf-16-le', 'replace').split('\0')[0],
                                        s.get('B', g + 0x68), s.get('h', g + 0x48))
        for g in range(WEAPONS, WEAPONS + 3 * WSIZE, WSIZE)))
    print('wives         P25x met         f0 f1 f2 f3 f4 f6 f7  story version dead')
    for w, (x, story, p, met) in WIVES.items():
        print('  %-7s %3d   %s    %s       %3d %2d %2d %2d %2d %3d %2d   CHR(%d).f2 = %d' % (
            w, x, '-' if p is None else s.param(p), '-' if met is None else s.param(met),
            s.chr(x, 0), s.chr(x, 1), s.chr(x, 2), s.chr(x, 3), s.chr(x, 4), s.chr(x, 6), s.chr(x, 7),
            story, s.chr(story, 2)))
    print('companions (g+0x514 A, g+0x60c B, 0xf8 bytes): A %s, B %s' % tuple(
        '%#x (+0xf4 = %d)' % (s.get('H', g), s.get('B', g + 0xf4)) if s.get('H', g) else '-' for g in (0x514, 0x60c)))
    print('  Sensei: CHR(10).f6 = %d, masters 254/255 dead %d/%d' % (s.chr(10, 6), s.chr(254, 2), s.chr(255, 2)))
    print('わかひこ CHR(73): f1 %d  f3 %d  f4 %d  f5 %d  f6 %d (qualification %s)  dead %d' % (
        s.chr(73, 1), s.chr(73, 3), s.chr(73, 4), s.chr(73, 5), s.chr(73, 6),
        QUAL.get(s.chr(73, 6), '?'), s.chr(73, 2)))
    print('CHR(455): wife at home %d, general refusal %d, companions dead %d; CHR(505): 厄 %d, hunt %d, 不審者 %d' % (
        s.chr(455, 1), s.chr(455, 2), s.chr(455, 6), s.chr(505, 3), s.chr(505, 4), s.chr(505, 5)))
    dead = [n for n in list(range(20, 33)) + [7, 8, 6, 10, 55] if s.chr(n, 2)]
    print('companions and story versions dead (last part of わかひこ, 10 needed): %d %s; P[88] = %d' % (
        len(dead), dead or '', s.param(88)))


def main(a):
    if not a:
        sys.exit(__doc__)
    cmd = a[0]
    if cmd == 'show':
        for p in a[1:]:
            show(p)
    elif cmd == 'presets':
        print(PRESETS)
    elif cmd == 'set':
        args = [x for x in a[1:] if x != '--game']
        if len(args) < 3:
            sys.exit('set SRC DST SETTING...')
        src, dst, toks = args[0], args[1], args[2:]
        if os.path.abspath(src) == os.path.abspath(dst):
            sys.exit('DST must not be SRC')
        if os.path.normcase(os.path.abspath(dst)).startswith(SAVEDIR) and '--game' not in a:
            sys.exit('DST is in the saves folder of the game: add --game to confirm')
        b = load(src)
        if struct.unpack_from('<I', b, BODY)[0] != csum(b):
            sys.exit('%s: wrong checksum' % src)
        s = Save(b)
        for t in toks:
            apply(s, t)
        struct.pack_into('<I', b, BODY, csum(b))
        d = os.path.dirname(os.path.abspath(dst))
        os.makedirs(d, exist_ok=True)
        open(dst, 'wb').write(b)
        print('%s: %s, checksum %08x' % (dst, ' '.join(toks), csum(b)))
    elif cmd == 'check':
        for p in a[1:]:
            b = load(p)
            c, s = csum(b), struct.unpack_from('<I', b, BODY)[0]
            print('%s: %08x / %08x %s' % (p, s, c, 'OK' if c == s else 'WRONG'))
    elif cmd == 'fix':
        b = load(a[1])
        struct.pack_into('<I', b, BODY, csum(b))
        open(a[1], 'wb').write(b)
        print('checksum %08x' % csum(b))
    elif cmd == 'inv':
        b = load(a[1])
        print('money: %d' % struct.unpack_from('<I', b, g2f(MONEY))[0])
        for g in BAGS:
            L = [struct.unpack_from('<hBB', b, g2f(g) + 4 * i) for i in range(50)]
            print('bag g+%x: %s' % (g, ' '.join('%d x%d' % (k, c) for k, c, _ in L if k != -1)))
        for nm, (g, n) in (('parts in the bag', INV), ('parts in the chest', VAULT)):
            L = list(slots(b, g, n))
            print('%s: %d places used' % (nm, len(L)))
            for i, o, e in L:
                print('  %4d f%06x  %s  u16 %s' % (i, o, e.hex(' '), struct.unpack('<10H', e)))
    elif cmd == 'diff':
        x, y = load(a[1]), load(a[2])
        d = [i for i in range(BODY) if x[i] != y[i]]
        runs, s = [], None
        for i in d:
            if s is None or i > e + 8:
                if s is not None:
                    runs.append((s, e))
                s = i
            e = i
        if s is not None:
            runs.append((s, e))
        print('%d bytes differ, %d zones' % (len(d), len(runs)))
        for s, e in runs:
            lo, hi = s & ~3, (e | 3) + 1
            tag = ''
            for nm, (g, n) in (('inv', INV), ('chest', VAULT)):
                if g2f(g) <= s < g2f(g) + 20 * n:
                    tag = ' %s place %d +%d' % (nm, (s - g2f(g)) // 20, (s - g2f(g)) % 20)
            g = f2g(s)
            if CHR <= g < CHR + 16 * 512:
                tag = ' CHR(%d).f%d' % ((g - CHR) // 16, (g - CHR) % 16)
            elif PARAM <= g < PARAM + 320:
                tag = ' P[%d]' % (g - PARAM - 0x46 if 75 <= g - PARAM <= 87 else g - PARAM)
            print('f%06x g+%05x (%d bytes)%s' % (s, g, e - s + 1, tag))
            print('   A %s' % bytes(x[lo:hi]).hex(' '))
            print('   B %s' % bytes(y[lo:hi]).hex(' '))
    elif cmd == 'inject':
        src, dst, opt = a[1], a[2], dict(zip(a[3::2], a[4::2]))
        if os.path.abspath(src) == os.path.abspath(dst):
            sys.exit('DST must not be SRC')
        b = load(src)
        if struct.unpack_from('<I', b, BODY)[0] != csum(b):
            sys.exit('%s: wrong checksum' % src)
        t = open(opt.get('--table', TABLE), 'rb').read()
        parts = {}
        for k in range(struct.unpack_from('<H', t, 1)[0]):
            r = struct.unpack_from('<15h', t, 3 + 30 * k)
            parts[r[0]] = r
        pr = opt.get('--parts', '273-312')
        lo, hi = (1, 0) if pr == 'none' else map(int, pr.split('-'))
        base = g2f(INV[0])
        free = [i for i in range(INV[1]) if b[base + 20 * i:base + 20 * i + 4] == b'\xff' * 4]
        want = [p for p in range(lo, hi + 1)]
        if len(want) > len(free):
            sys.exit('%d free places for %d parts' % (len(free), len(want)))
        for p, i in zip(want, free):
            r = parts[p]
            struct.pack_into('<IiiII', b, base + 20 * i, p, r[3], r[4], 1, r[8])
        s = Save(b)
        if '--acc' in opt:
            apply(s, 'acc=' + opt['--acc'])
            print('accessories %s owned' % opt['--acc'])
        if '--items' in opt:
            r, n = opt['--items'].split(':')
            for k in rng(r):
                s.set_item(k, int(n))
            print('items %s x%s' % (r, n))
        if '--money' in opt:
            struct.pack_into('<I', b, g2f(MONEY), int(opt['--money']))
        struct.pack_into('<I', b, BODY, csum(b))
        open(dst, 'wb').write(b)
        print('%s: %d parts (%d-%d), money %d, checksum %08x' % (
            dst, len(want), lo, hi, struct.unpack_from('<I', b, g2f(MONEY))[0], csum(b)))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
