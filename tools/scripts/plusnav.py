"""Reaches a key scene of the story to test its .sx script (Way of the Samurai 3 PC).

The game chooses the story scenes in Common/Script/Start.sx: the block
EventStart_PhaseNNN of the current phase (closure `30 23 ->end <body> 00 39
EventStart_PhaseNNN`: the name comes AFTER the body) registers events
  Parameter.SetPhaseEvent(script, id, map, type, n, flag[, x, y, z])
under __if conditions on Parameter.GetParam(i). The event starts when
the player is on `map` (type 0: on entering it; 2: at the point x,y,z;
6: trigger n) and Param[flag] == 0 (flag 0: always).

Save file (.SAV): phase = i16 at g+0xb0 (file 0x30); Parameter 0..319 =
i8 at g+0xf0+i (file 0x70+i), ids 5..17 are read at 75..87 (0x580fe0);
Parameter >= 1000 = values computed by the program; handled: 1001 (phase), 1016 (night: hour
g+0xac outside 6..17), 1017 (byte g+0xb3 >= 2), 1050/1051 (one byte per character,
g+0x56dba / 0x56db6 + 16 n).

  python plusnav.py list [--scripts DIR] [--save F]
        scenes changed by the port of the Plus content, chain that starts them,
        condition, and whether the save file F already meets it
  python plusnav.py goto SRC DST SCENE [--scripts DIR] [--phase N]
        copies SRC -> DST: phase, Parameter of the condition, flag set back to 0,
        signature computed again; SCENE = e.g. p300/Ead_1_01 (or a sub-scene:
        its parents are followed up to the scene registered in Start.sx)

        --debug START: with the debug Start.sx, also sets to 1 the flag of the
        other entry events of the same map that would start before
  python plusnav.py debug IN_Start.sx OUT_Start.sx SCENE... [--scripts DIR]
        debug Start.sx: each registration of the root scene of SCENE
        (all phases) becomes type 0 = started on entering the map,
        instead of a point (type 2) or a trigger (type 6); conditions and
        flag unchanged (set them with goto)

DIR = folder that contains Common/Script/Start.sx and <LANG>/Script/scenario,
extracted from the game (default: current folder). Needs sxtool.py, no library.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sxtool  # noqa: E402

DEF_DIR = '.'
SIZE, BODY = 0x596cc, 0x596c8
PHASE_F = 0x30
PARAM_F = 0x70
MAPS = {4: 'S3_battlefield (battlefield)', 5: 'S3_hinson (village)', 6: 'S3_machi (town)',
        7: 'S3_castle (castle)', 8: 'S3_kaido (road)', 9: 'S3_sekisyo (checkpoint)',
        10: 'S3_yamasiro (fort)', 28: 'S3_syukuba (post town)', 27: 'S3_OP'}
TYPES = {0: 'on entering the map', 2: 'at point', 6: 'trigger'}
# .sx scenes changed by the port of the Plus content
CHANGED = """etc/D00_4_00 p110/A00_3_00a p110/A00_3_00b p110/A00_3_00b_S210 p110/A00_3_00b_S230
p110/Gate_Open p110/nobushi_battle p220/B00_0_00a p220/B00_0_00a_Win p220/B00_0_00c p300/B00_4_00
p300/Ead_1_01 p310/Ead_3_00y p320/C00_4_01 p320/C00_4_01_S040 p320/C00_4_01_S090 p400/C00_2_01
p400/D00_3_00_S110 p410/D00_2_00_S070 p500/E00_0_00 p500/E00_0_00a p500/E00_0_00b p500/E00_0_00c
p510/E00_1_01 p510/E00_1_02a_S090 p510/E00_4_01a_S170 p510/E00_4_01a_S175 p510/Ead_2_00_S010
p510/Ead_2_00_S020 p530/E00_1_04a p530/E00_1_04aa p530/E00_1_04b3 p530/E00_1_04c3 p530/E00_3_03a
p530/E00_3_03b p530/E00_3_03c p530/E00_3_03d p530/F00_3_01 p530/F00_3_01a p530/F00_3_01a_S010
p530/F00_3_01a_S020 p530/F00_3_01b p530/F00_3_01c p530/F00_3_01c_S080 p530/F00_3_01c_S081
p630/G00_1_03a p630/G00_1_03b p630/G00_1_03c p999/Z00_0_00 p999/Z00_1_00 p999/Z00_4_01""".split()
CMP = {'eq': '==', 'ne': '!=', 'ge': '>=', 'le': '<=', 'lt': '<', 'gt': '>'}


def i32(v):
    return struct.unpack('<i', v)[0] if isinstance(v, bytes) else v


def f32(v):
    return struct.unpack('<f', v)[0] if isinstance(v, bytes) else v


def u32(v):
    return struct.unpack('<I', v.ljust(4, b'\0'))[0] if isinstance(v, bytes) else v


# --- expressions: stack machine (30/20/35/52 = structure, 25 n = number of arguments, 50 = call)
def evaluate(t, a, b, env=None):
    st, argc = [], 0
    for op, v in t[a:b]:
        if op in (0x38, 0x39):
            n = v.decode() if isinstance(v, bytes) else '?'
            st.append((env or {}).get(n, ('id', n)))
        elif op == 0x21:
            st.append(i32(v))
        elif op == 0x24:
            st.append(f32(v))
        elif op == 0x22:
            st.append(('s', v))
        elif op == 0x25:
            argc = u32(v)
        elif op == 0x50:
            n = v.decode() if isinstance(v, bytes) else '?'
            args = [st.pop() if st else None for _ in range(argc)][::-1]
            r = st.pop() if st else None
            if n == 'GetParam':
                st.append(('P', args[0], args[1:]))
            elif n in CMP:
                st.append(('cmp', n, r, args[0]))
            elif n in ('And', 'Or'):
                st.append((n.lower(), r, args[0]))
            elif n == 'Not':
                st.append(('not', r))
            elif n == 'Inv' and not args and isinstance(r, (int, float)):
                st.append(-r)
            else:
                st.append(('call', n, r, args))
    return st


def show(e):
    if isinstance(e, tuple):
        k = e[0]
        if k == 'P':
            return 'P[%s%s]' % (e[1], ''.join(',%s' % show(x) for x in e[2]))
        if k == 'cmp':
            return '%s %s %s' % (show(e[2]), CMP[e[1]], show(e[3]))
        if k in ('and', 'or'):
            return '(%s %s %s)' % (show(e[1]), k.upper(), show(e[2]))
        if k == 'not':
            return 'NOT %s' % show(e[1])
        if k == 's':
            return repr(e[1])
        if k == 'id':
            return e[1] + '?'
        return '%s(...)' % e[1]
    return '%g' % e if isinstance(e, float) else str(e)


def registrations(start):
    """[(phase, script, args, [conditions])] for each SetPhaseEvent of Start.sx."""
    t = sxtool.parse(open(start, 'rb').read())
    out, phase, conds = [], None, []
    for i, (op, v) in enumerate(t):
        conds = [c for c in conds if c[0] > i]
        # block = `30 23 ->end <body> 00 39 EventStart_PhaseNNN`: the name comes after the body
        if op == 0x23 and isinstance(v, int) and v < len(t) and t[v][0] == 0x39 \
                and isinstance(t[v][1], bytes) and t[v][1].startswith(b'EventStart_Phase'):
            phase, conds = int(t[v][1][16:]), []
        elif op == 0x38 and v == b'__if' and t[i + 1][0] == 0x34 and t[i + 2][0] == 0x23:
            cb = t[i + 2][1]
            if t[cb][0] == 0x23:
                c = evaluate(t, i + 3, cb)
                if c:
                    conds.append((t[cb][1], c[-1]))
        elif op == 0x50 and v == b'SetPhaseEvent':
            j = i
            while not (t[j][0] == 0x38 and t[j][1] == b'Parameter'):
                j -= 1
            call = evaluate(t, j, i + 1)[-1]
            args = call[3]
            out.append((phase, args[0][1], args[1:], [c[1] for c in conds]))
    return out


def parents(root):
    """script -> [scripts that name it] (UTF-16 string of the name, with or without the folder pNNN/)."""
    names = {}
    for r, _, fs in os.walk(root):
        for f in fs:
            if f.endswith('.sx') and 'scenario' in r.replace('\\', '/'):
                p = os.path.join(r, f)
                k = p.replace('\\', '/').split('/scenario/')[-1][:-3]
                names[k] = {v for op, v in sxtool.parse(open(p, 'rb').read()) if op == 0x22 and isinstance(v, str)}
    par = {}
    for k in names:
        base = k.split('/')[-1]
        par[k] = sorted(o for o, s in names.items() if o != k and any(x == base or x == k or x.endswith('/' + base) for x in s))
    return par


def branch_conds(path, child):
    """Conditions (list) under which the script `path` names `child` (Require inside an __if).

    Local variables `v = Parameter.GetParam(i)` are replaced by P[i]; branch k of an
    __if(c1, b1, c2, b2, ..., else): ck AND NOT c1..c(k-1)."""
    t = sxtool.parse(open(path, 'rb').read())
    env = {}
    for i in range(len(t) - 2):
        if t[i][0] == 0x50 and t[i][1] == b'GetParam' and t[i + 1][0] == 0x35 and t[i + 2][0] == 0x39:
            j = i
            while not (t[j][0] == 0x38 and t[j][1] == b'Parameter'):
                j -= 1
            e = evaluate(t, j, i + 1)
            if e and isinstance(e[-1], tuple) and e[-1][0] == 'P':
                env[t[i + 2][1].decode()] = e[-1]
    regions = []
    for i, (op, v) in enumerate(t):
        if op == 0x38 and v == b'__if' and t[i + 1][0] == 0x34 and t[i + 2][0] == 0x23:
            cl, k = [], i + 2
            while k < len(t) and t[k][0] == 0x23 and t[k][1] > k:
                cl.append((k + 1, t[k][1]))
                k = t[k][1]
            prev = []
            for n in range(0, len(cl), 2):
                if n + 1 < len(cl):
                    c = evaluate(t, cl[n][0], cl[n][1], env)
                    c = c[-1] if c else ('id', 'condition')
                    regions.append((cl[n + 1], prev + [c]))
                    prev = prev + [('not', c)]
                else:
                    regions.append((cl[n], prev))
    base = child.split('/')[-1]
    for i, (op, v) in enumerate(t):
        if op == 0x22 and isinstance(v, str) and (v == child or v == base or v.endswith('/' + base)):
            return [c for (a, b), cs in regions if a <= i < b for c in cs]
    return []


NEG = {'eq': 'ne', 'ne': 'eq', 'ge': 'lt', 'lt': 'ge', 'le': 'gt', 'gt': 'le'}


def negate(e):
    k = e[0]
    if k == 'cmp':
        return ('cmp', NEG[e[1]], e[2], e[3])
    if k == 'and':
        return ('or', negate(e[1]), negate(e[2]))
    if k == 'or':
        return ('and', negate(e[1]), negate(e[2]))
    if k == 'not':
        return e[1]
    return ('not', e)


def find_dirs(root):
    start = os.path.join(root, 'Common', 'Script', 'Start.sx')
    if not os.path.exists(start):
        sys.exit('Start.sx not found: %s' % start)
    for lang in ('JP', 'US', 'EU', 'FR'):
        sc = os.path.join(root, lang, 'Script', 'scenario')
        if os.path.isdir(sc):
            return start, sc
    sys.exit('folder <LANG>/Script/scenario not found under %s' % root)


def chain(scene, regs, par, seen=None):
    """Paths up to a scene registered in Start.sx: [[scene, parent, ..., root]]."""
    seen = (seen or set()) | {scene}
    if any(r[1] == scene for r in regs):
        return [[scene]]
    out = []
    for p in par.get(scene, []):
        if p not in seen and not p.startswith('etc/Rec_Ending'):
            out += [[scene] + c for c in chain(p, regs, par, seen)]
    return out


# --- save file
def load(p):
    b = open(p, 'rb').read()
    if len(b) != SIZE:
        sys.exit('%s: size %d, expected %d' % (p, len(b), SIZE))
    return bytearray(b)


def getp(b, i):
    if 5 <= i <= 17:
        i += 70
    return struct.unpack_from('<b', b, PARAM_F + i)[0]


def setp(b, i, v):
    struct.pack_into('<b', b, PARAM_F + i, v)
    if 5 <= i <= 17:
        struct.pack_into('<b', b, PARAM_F + i + 70, v)


HOUR_F = 0x2c                      # g+0xac: hour (byte), g+0xad: minutes
CHARF = {1050: 0x56dba, 1051: 0x56db6}  # byte of character n: g+base+16*n


def getx(b, e):
    """Value of a Parameter (P, id, [args]); None if the program computes it in another way."""
    i = e[1]
    if i < 320:
        return getp(b, i)
    if i == 1001:   # phase (g+0xb0)
        return struct.unpack_from('<h', b, PHASE_F)[0]
    if i == 1017:   # 0x5810db: byte g+0xb3 >= 2
        return 1 if b[0x33] >= 2 else 0
    if i == 1016:   # 0x580940: night = hour outside 6..17 (0x635470), if the current mode allows it
        return 1 if not 6 <= b[HOUR_F] <= 17 else 0
    if i in CHARF and e[2] and isinstance(e[2][0], int):
        return b[CHARF[i] - 0xa0 + 0x20 + 16 * e[2][0]]
    return None


def setx(b, e, v):
    i = e[1]
    if i < 320:
        setp(b, i, max(-128, min(127, v)))
    elif i == 1001:
        struct.pack_into('<h', b, PHASE_F, v)
    elif i == 1017:
        b[0x33] = 2 if v == 1 else 0
    elif i == 1016:
        b[HOUR_F], b[HOUR_F + 1] = (22, 0) if v == 1 else (12, 0)
    elif i in CHARF and e[2] and isinstance(e[2][0], int):
        b[CHARF[i] - 0xa0 + 0x20 + 16 * e[2][0]] = v & 0xff
    else:
        return False
    return True


def value(e, b):
    if isinstance(e, tuple) and e[0] == 'P':
        return getx(b, e)
    return e if isinstance(e, (int, float)) else None


def holds(e, b):
    """True / False / None (depends on a Parameter >= 1000)."""
    k = e[0]
    if k == 'cmp':
        x, y = value(e[2], b), value(e[3], b)
        if x is None or y is None:
            return None
        return {'eq': x == y, 'ne': x != y, 'ge': x >= y, 'le': x <= y, 'lt': x < y, 'gt': x > y}[e[1]]
    if k in ('and', 'or'):
        x, y = holds(e[1], b), holds(e[2], b)
        if k == 'and':
            return False if False in (x, y) else (None if None in (x, y) else True)
        return True if True in (x, y) else (None if None in (x, y) else False)
    if k == 'not':
        x = holds(e[1], b)
        return None if x is None else not x
    return None


def satisfy(e, b, unknown, keep=()):
    """Writes to b values that make e true without making a condition of keep false;
    what cannot be written goes to unknown."""
    k = e[0]
    if k == 'and':
        satisfy(e[1], b, unknown, keep)
        satisfy(e[2], b, unknown, list(keep) + [e[1]])
    elif k == 'or':
        if holds(e, b):
            return
        for br in (e[1], e[2]):
            t, u = bytearray(b), []
            satisfy(br, t, u, keep)
            if not u and holds(br, t) and all(holds(x, t) is not False for x in keep):
                b[:] = t
                return
        satisfy(e[1], b, unknown, keep)
    elif k == 'not':
        if holds(e, b) is not True:
            n = negate(e[1])
            if n[0] == 'not':
                unknown.append(show(e))
            else:
                satisfy(n, b, unknown, keep)
    elif k == 'cmp':
        lhs, rhs = e[2], e[3]
        if not (isinstance(lhs, tuple) and lhs[0] == 'P' and isinstance(rhs, int)):
            unknown.append(show(e))
            return
        if holds(e, b):
            return
        v = {'eq': rhs, 'ne': 0 if rhs != 0 else 1, 'ge': rhs, 'gt': rhs + 1,
             'le': rhs, 'lt': rhs - 1}[e[1]]
        if not setx(b, lhs, v):
            unknown.append(show(e))


def dnf(e, cap=256):
    """Disjunctive normal form: list of terms, term = list of atoms ('cmp', op, P, n) or ('unk', e)."""
    k = e[0] if isinstance(e, tuple) else None
    if k == 'not':
        n = negate(e[1])
        return [[('unk', e)]] if n[0] == 'not' else dnf(n, cap)
    if k == 'or':
        return (dnf(e[1], cap) + dnf(e[2], cap))[:cap]
    if k == 'and':
        return [x + y for x in dnf(e[1], cap) for y in dnf(e[2], cap)][:cap]
    if k == 'cmp' and isinstance(e[2], tuple) and e[2][0] == 'P' and isinstance(e[3], int) \
            and all(isinstance(x, int) for x in e[2][2]):
        return [[e]]
    return [[('unk', e)]]


def keyof(a):
    return (a[2][1],) + tuple(a[2][2])


def domain(key):
    if key[0] == 1001:
        return -32768, 32767
    if key[0] in (1016, 1017):
        return 0, 1
    if key[0] in CHARF:
        return 0, 255
    return -128, 127


def pick(atoms, cur):
    """Integer value that satisfies all the atoms (same Parameter), close to cur; None if there is none."""
    lo, hi = domain(keyof(atoms[0]))
    ex = set()
    for _, op, _, n in atoms:
        if op == 'eq':
            lo, hi = max(lo, n), min(hi, n)
        elif op == 'ne':
            ex.add(n)
        elif op == 'ge':
            lo = max(lo, n)
        elif op == 'gt':
            lo = max(lo, n + 1)
        elif op == 'le':
            hi = min(hi, n)
        elif op == 'lt':
            hi = min(hi, n - 1)
    if cur is not None and lo <= cur <= hi and cur not in ex:
        return cur
    if lo > hi:
        return None
    c = min(max(cur or 0, lo), hi)
    for d in range(0, hi - lo + 1):
        for v in (c + d, c - d):
            if lo <= v <= hi and v not in ex:
                return v
    return None


def solve(conds, b, unknown):
    """Chooses one term of the DNF of each condition, consistent with the others; writes b."""
    forms = []
    for e in conds:
        terms = dnf(e)
        terms.sort(key=lambda t: (sum(1 for a in t if a[0] == 'unk'),
                                  sum(1 for a in t if a[0] == 'cmp' and not holds(a, b))))
        forms.append((e, terms))
    best = [None]

    def dfs(i, chosen):
        if i == len(forms):
            best[0] = list(chosen)
            return True
        for t in forms[i][1]:
            grp = {}
            for a in chosen + [x for x in t if x[0] == 'cmp']:
                grp.setdefault(keyof(a), []).append(a)
            if all(pick(v, getx(b, v[0][2])) is not None for v in grp.values()):
                if dfs(i + 1, chosen + [x for x in t if x[0] == 'cmp']):
                    for x in t:
                        if x[0] == 'unk' and holds(x[1], b) is not True:
                            unknown.append(show(x[1]))
                    return True
        return False

    if not dfs(0, []):
        unknown.append('conditions contradict each other')
        return False
    grp = {}
    for a in best[0]:
        grp.setdefault(keyof(a), []).append(a)
    for v in grp.values():
        val = pick(v, getx(b, v[0][2]))
        if val != getx(b, v[0][2]) and not setx(b, v[0][2], val):
            unknown.append(show(v[0]))
    return True


def describe(reg):
    phase, script, a, conds = reg
    mapid, typ, n, flag = a[1], a[2], a[3], a[4]
    where = '%s, %s' % (MAPS.get(mapid, 'map %d' % mapid), TYPES.get(typ, 'type %d' % typ))
    if typ == 2 and len(a) >= 8:
        where += ' (%.0f, %.0f, %.0f)' % tuple(a[5:8])
    elif typ == 6:
        where += ' %d' % n
    cond = ' AND '.join(show(c) for c in conds) or '-'
    return 'phase %d: %s; flag P[%d]; if %s' % (phase, where, flag, cond)


def cmd_list(a):
    root = opt(a, '--scripts', DEF_DIR)
    save = opt(a, '--save', None)
    start, sc = find_dirs(root)
    regs, par = registrations(start), parents(sc)
    b = load(save) if save else None
    if b:
        print('save file %s: phase %d' % (save, struct.unpack_from('<h', b, PHASE_F)[0]))
    for s in CHANGED:
        cs = chain(s, regs, par)
        if not cs:
            print('%-26s no chain from Start.sx' % s)
            continue
        c = min(cs, key=len)
        print('%-26s %s' % (s, ' <- '.join(c[1:]) if len(c) > 1 else '(Start.sx)'))
        root_s = c[-1]
        rs = [r for r in regs if r[1] == root_s]
        shown = set()
        for r in rs:
            d = describe(r)
            key = d.split(': ', 1)[1]
            if key in shown:
                continue
            shown.add(key)
            ph = sorted({x[0] for x in rs if describe(x).split(': ', 1)[1] == key})
            mark = ''
            if b:
                ok = [holds(x, b) for x in r[3]]
                f = r[2][4]
                mark = ' [%s]' % ('met' if all(o is True for o in ok) and (f == 0 or getp(b, f) == 0)
                                  else 'to set' if False in ok or (f and getp(b, f)) else '?')
            print('    phases %s: %s%s' % (','.join(map(str, ph)), key, mark))


def cmd_goto(a):
    if len(a) < 3:
        sys.exit(__doc__)
    src, dst, scene = a[0], a[1], a[2]
    root = opt(a, '--scripts', DEF_DIR)
    want = opt(a, '--phase', None)
    dbg = opt(a, '--debug', None)
    start, sc = find_dirs(root)
    regs, par = registrations(dbg or start), parents(sc)
    cs = chain(scene, regs, par)
    if not cs:
        sys.exit('%s: no chain from Start.sx' % scene)
    c = min(cs, key=len)
    rs = [r for r in regs if r[1] == c[-1]]
    b = load(src)
    cur = struct.unpack_from('<h', b, PHASE_F)[0]
    phases = sorted({r[0] for r in rs})
    ph = int(want) if want else (cur if cur in phases else phases[0])
    rs = [r for r in rs if r[0] == ph] or sys.exit('phase %d: %s not registered (phases %s)' % (ph, c[-1], phases))
    r = rs[0]
    struct.pack_into('<h', b, PHASE_F, ph)
    unknown = []
    links = []
    for child, parent in zip(c, c[1:]):
        bc = branch_conds(os.path.join(sc, *parent.split('/')) + '.sx', child)
        links.append((parent, child, bc))
    keep = list(r[3]) + [x for _, _, bc in reversed(links) for x in bc]
    solve(keep, b, unknown)
    for e in keep:
        if holds(e, b) is False:
            unknown.append('conflict: ' + show(e))
    ph2 = struct.unpack_from('<h', b, PHASE_F)[0]
    quiet = []
    if dbg:   # debug Start.sx: block the other entry events of the same map
        for x in registrations(dbg):
            if x[0] != ph2 or x[1] == c[-1] or x[2][2] != 0 or x[2][1] != r[2][1]:
                continue
            f = x[2][4]
            if f and getp(b, f) != 0:
                continue
            if any(holds(e, b) is False for e in x[3]):
                continue
            if f:
                setp(b, f, 1)
                quiet.append('%s (P[%d] = 1)' % (x[1], f))
            else:
                t2, u2 = bytearray(b), []
                if x[3] and solve([negate(x[3][0])] + keep, t2, u2) and not u2:
                    b[:] = t2
                    quiet.append('%s (condition made false)' % x[1])
                else:
                    unknown.append('%s may start before (no flag)' % x[1])
    if ph2 != ph and ph2 not in phases:
        unknown.append('phase %d required by the chain, %s not registered in this phase' % (ph2, c[-1]))
    if r[2][4]:
        setp(b, r[2][4], 0)
    struct.pack_into('<I', b, BODY, sum(struct.unpack('<%dI' % (BODY // 4), bytes(b[:BODY]))) & 0xffffffff)
    old = load(src)
    diff = ['P[%d] %d->%d' % (i, struct.unpack_from('<b', old, PARAM_F + i)[0], struct.unpack_from('<b', b, PARAM_F + i)[0])
            for i in range(320) if old[PARAM_F + i] != b[PARAM_F + i] and not 75 <= i <= 87]
    open(dst, 'wb').write(b)
    print('%s -> %s' % (src, dst))
    print('chain: %s' % ' <- '.join(c))
    if old[HOUR_F:HOUR_F + 2] != b[HOUR_F:HOUR_F + 2]:
        diff.append('hour %02d:%02d -> %02d:%02d' % (old[HOUR_F], old[HOUR_F + 1], b[HOUR_F], b[HOUR_F + 1]))
    nch = sum(1 for k, base in CHARF.items() for x in range(0, 0x2000, 16)
              if old[base - 0x80 + x] != b[base - 0x80 + x])
    if nch:
        diff.append('%d character byte(s) (P[1050/1051])' % nch)
    print('phase %d -> %d; %s' % (cur, struct.unpack_from('<h', b, PHASE_F)[0], ', '.join(diff) or 'no Parameter changed'))
    print('go to: %s' % describe(r).split('; ')[0].split(': ', 1)[1])
    if len(rs) > 1:
        print('  (other points: %s)' % ' | '.join(describe(x).split('; ')[0].split(': ', 1)[1] for x in rs[1:]))
    if quiet:
        print('blocked: %s' % ', '.join(sorted(set(quiet))))
    if unknown:
        print('conditions computed by the game, to be met in the game: %s' % '; '.join(unknown))
    for parent, child, bc in reversed(links):
        st = [holds(e, b) for e in bc]
        print('  %s -> %s: %s' % (parent, child, 'no condition (choice or direct sequel)' if not bc else
                                   'conditions met' if all(x is True for x in st) else
                                   'to check: ' + ' AND '.join(show(e) for e, x in zip(bc, st) if x is not True)))


def neg_tokens(n):
    """-n as the compiler writes it: n.Inv()."""
    return [(0x21, struct.pack('<i', n)), (0x52, None), (0x20, None), (0x25, struct.pack('<I', 0)),
            (0x50, b'Inv'), (0x35, None)]


def cmd_debug(a):
    root = opt(a, '--scripts', DEF_DIR)
    if len(a) < 3:
        sys.exit(__doc__)
    src, dst, scenes = a[0], a[1], a[2:]
    start, sc = find_dirs(root)
    regs, par = registrations(src), parents(sc)
    roots = set()
    for sname in scenes:
        cs = chain(sname, regs, par)
        if not cs:
            sys.exit('%s: no chain from Start.sx' % sname)
        roots.add(min(cs, key=len)[-1])
    t = sxtool.parse(open(src, 'rb').read())
    spans = []
    for i, (op, v) in enumerate(t):
        if op == 0x50 and v == b'SetPhaseEvent':
            j = i
            while not (t[j][0] == 0x38 and t[j][1] == b'Parameter'):
                j -= 1
            if t[j + 2][0] == 0x22 and t[j + 2][1] in roots:
                # script, id, map, then type... up to the 25 (number of arguments) before the call
                ty = j + 5
                flag = evaluate(t, j, i + 1)[-1][3][5]
                if t[ty][0] == 0x21 and struct.unpack('<i', t[ty][1])[0] == 0 and len(evaluate(t, j, i + 1)[-1][3]) == 6:
                    continue
                spans.append((ty, i - 1, [(0x21, struct.pack('<i', 0))] + neg_tokens(1) +
                              [(0x21, struct.pack('<i', flag)), (0x25, struct.pack('<I', 6))]))
    out, newidx = [], {}
    k = 0
    for a0, b0, rep in spans:
        while k < a0:
            newidx[k] = len(out)
            out.append(t[k])
            k += 1
        for x in range(a0, b0 + 1):
            newidx[x] = len(out)
        out.extend(rep)
        k = b0 + 1
    while k < len(t):
        newidx[k] = len(out)
        out.append(t[k])
        k += 1
    newidx[len(t)] = len(out)
    out = [(op, newidx[v]) if op == 0x23 else (op, v) for op, v in out]
    open(dst, 'wb').write(sxtool.assemble(out))
    chk = registrations(dst)
    for r in chk:
        if r[1] in roots:
            print('phase %d: %s' % (r[0], describe(r).split(': ', 1)[1].split('; ')[0]) + ' <- ' + r[1])
    print('%d registration(s) changed, %s -> %s' % (len(spans), src, dst))


def opt(a, k, d):
    if k in a:
        i = a.index(k)
        v = a[i + 1]
        del a[i:i + 2]
        return v
    return d


def main(a):
    if not a or a[0] not in ('list', 'goto', 'debug'):
        sys.exit(__doc__)
    {'list': cmd_list, 'goto': cmd_goto, 'debug': cmd_debug}[a[0]](a[1:])


if __name__ == '__main__':
    main(sys.argv[1:])
