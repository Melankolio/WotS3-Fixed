"""Disassembles the NPC scripts As (Transition/AsPackFile, .l on PC, .b on PS3).

  python asdis.py dis   PACK ENTRY [-L LabelDefinition] [-t TABLE] [-r FIRST:LAST]   listing
  python asdis.py find  PACK ENTRY TEXT [-L ...] [-c N]      instructions whose line of dialogue contains TEXT (+/- N lines)
  python asdis.py refs  PACK ENTRY RANK [-t TABLE]           instructions that jump to RANK
  python asdis.py stats PACK [ENTRY...]                      opcodes used, opcodes unknown to the PC program
  python asdis.py labels LabelDefinition [OTHER]             groups and labels; with OTHER: differences by id
PACK and LabelDefinition: .b = big-endian (PS3), otherwise little-endian (PC). Needs asconv.py.
"""
import struct, sys, collections, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asconv

PC_OPS = set(range(2890, 3048)) - {2992}        # opcodes known to the PC program (0x625800)
NAMES = {}                                       # filled below (OPS)


def load_pack(path):
    e = '>' if path.lower().endswith('.b') else '<'
    p = asconv.load(path, e)
    return {k: (asconv.conv(v) if e == '>' else v) for k, v in p.items()}


def load_labels(path):
    """-> (groups [(number, count, first id, capacity)], {id: value}, {id: vector?})"""
    e = '>' if path.lower().endswith('.b') else '<'
    d = open(path, 'rb').read()
    n = d[0]
    end = struct.unpack_from(e + 'I', d, 12)[0]
    p = 22
    groups = []
    for _ in range(n):
        no, _z, cnt, start, cap = struct.unpack_from(e + 'BB3H', d, p)
        groups.append((no, cnt, start, cap)); p += 8
    p += 2
    val, vec = {}, {}
    while p < end:
        f0, f1, i, v = struct.unpack_from(e + 'BBHI', d, p)
        val[i] = v; vec[i] = f0; p += 8
    return groups, val, vec


def parse(b):
    """entry (little-endian bytes) -> tables [[(table, n, flags, rank, opcode, text, [words])]], texts"""
    nt, _u, _x, a, c = struct.unpack_from('<HHIII', b, 0)
    tabs = []
    for k in range(nt):
        off, cnt = struct.unpack_from('<IH', b, 16 + k * 16)
        recs = []
        for j in range(cnt):
            b0, fl, rank, op, si, co = struct.unpack_from('<BBHHHI', b, off + j * 12)
            n = b0 & 15
            recs.append((b0 >> 4, n, fl, rank, op, si, list(struct.unpack_from('<%dH' % n, b, a + co))))
        tabs.append(recs)
    S = []
    if c < len(b):
        t = b[c:]
        N = struct.unpack_from('<H', t, 0)[0]
        e = 4 + 4 * (N + 3)
        for o in struct.unpack_from('<%dI' % (N + 3), t, 4)[3:]:
            f = s = e + o
            while f + 2 <= len(t) and t[f:f + 2] != b'\0\0':
                f += 2
            S.append(t[s:f].decode('utf-16-le', 'replace'))
    return tabs, S


# for each opcode, the operands that hold the rank of a target
JUMPS = {2915: [4], 2924: [0], 3021: [4], 3022: [0, 1, 2, 3, 4, 5, 6, 7], 2917: [0, 1], 3000: [0], 2916: [1],
         2919: [2], 2920: [1, 2], 2922: [1], 2923: [7], 2928: [7], 2930: [3], 2931: [3], 2932: [1], 2933: [2],
         2937: [0], 2939: [1], 2940: [0], 2941: [1], 3001: [0], 2978: [1, 2, 3, 4, 5, 6], 2993: [1], 2997: [1],
         2995: [1, 2], 2998: [1], 3050: [1]}


def targets(rec):
    """targets of a jump (0xFFFF = next instruction)"""
    _t, n, fl, rank, op, si, w = rec
    return [w[k] for k in JUMPS.get(op, []) if k < n and w[k] != 0xFFFF and not fl >> k & 1]


def fmt(rec, S, L):
    _t, n, fl, rank, op, si, w = rec
    ops = []
    for k, x in enumerate(w):
        if fl >> k & 1:
            ops.append('L%d%s' % (x, ('=%d' % L[x] if x in L else '=?') if L is not None else ''))
        else:
            ops.append(str(x))
    txt = ''
    if op in (3021, 3022) and si < len(S):
        txt = '  "%s"' % S[si].replace('\n', '/')
    nm = NAMES.get(op, '')
    miss = '' if op in PC_OPS or op == 0 else '  !! unknown to the PC program'
    return '%5d  %-4d %-10s %s%s%s' % (rank, op, nm, ' '.join(ops), txt, miss)


def opt(args, k, d=None):
    if k in args:
        i = args.index(k); v = args[i + 1]; del args[i:i + 2]; return v
    return d


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = sys.argv[1:]
    cmd = a.pop(0)
    lp = opt(a, '-L'); tb = opt(a, '-t'); rg = opt(a, '-r'); ctx = int(opt(a, '-c', '0'))
    L = load_labels(lp)[1] if lp else None
    if cmd == 'labels':
        g, v, vec = load_labels(a[0])
        print('%d groupes, %d labels' % (len(g), len(v)))
        for no, cnt, start, cap in g:
            print('group %2d: %4d labels, ids %d..%d (capacity %d)' % (no, cnt, start, start + cnt - 1, cap))
        if len(a) > 1:
            g2, v2, _ = load_labels(a[1])
            for i in sorted(set(v) | set(v2)):
                if v.get(i) != v2.get(i): print('L%d: %s -> %s' % (i, v.get(i), v2.get(i)))
        return
    P = load_pack(a[0])
    if cmd == 'stats':
        names = a[1:] or [k for k in P if P[k]]
        c = collections.Counter(); wh = collections.defaultdict(set)
        for nm in names:
            for recs in parse(P[nm])[0]:
                for r in recs: c[r[4]] += 1; wh[r[4]].add(nm)
        for op in sorted(c):
            print('%d %-10s x%d%s' % (op, NAMES.get(op, ''), c[op], '' if op in PC_OPS or op == 0 else '  !! unknown to the PC program: ' + ', '.join(sorted(wh[op])[:6])))
        return
    tabs, S = parse(P[a[1]])
    sel = range(len(tabs)) if tb is None else [int(tb)]
    if cmd == 'dis':
        lo, hi = (int(x) if x else None for x in rg.split(':')) if rg else (None, None)
        for t in sel:
            tg = collections.Counter(x for r in tabs[t] for x in targets(r))
            print('== table %d: %d instructions' % (t, len(tabs[t])))
            for r in tabs[t]:
                if (lo is None or r[3] >= lo) and (hi is None or r[3] <= hi):
                    print(('>' if tg[r[3]] else ' ') + fmt(r, S, L))
    elif cmd == 'find':
        for t in sel:
            for i, r in enumerate(tabs[t]):
                if r[4] in (3021, 3022) and r[5] < len(S) and a[2] in S[r[5]]:
                    print('== table %d' % t)
                    for q in tabs[t][max(0, i - ctx):i + ctx + 1]: print(fmt(q, S, L))
    elif cmd == 'refs':
        for t in sel:
            for r in tabs[t]:
                if int(a[2]) in targets(r): print('t%d ' % t + fmt(r, S, L))


OPS = """
2890 WAIT
2891 WAIT_RAND
2892 END
2895 LOC_ADD
2896 LOC_SET
2897 LOC_SUB
2898 LOC_RAND
2899 STAT_ADD
2900 STAT_SET
2901 STAT_SUB
2903 PARAM_ADD
2904 PARAM_SET
2905 PARAM_SUB
2910 CHR_ADD
2911 CHR_SET
2912 CHR_SUB
2915 IF
2916 IF_STATE
2917 IF_PLAYER
2919 IF_ITEM_N
2920 IF_ITEM
2922 IF_ZONE
2923 IF_NEAR
2924 GOTO
2925 INTR_CLEAR
2928 INTR_DEST
2930 INTR_INVA
2931 INTR_INVA2
2932 INTR_LIFE
2933 INTR_TIME
2958 SIGHT
2960 AI_TASK
2967 SETPOS
2974 WARP
2978 SWITCH
2993 IF_COMP
2995 COMP_JOIN
2996 COMP_LEAVE
2997 IF_PARTNER
2998 PART_SET
2999 PART_UNSET
3021 SAY
3022 MENU
3023 SYSMSG
3034 ITEM_DEL
3035 ITEM_DROP
3048 PLUS_ACC
3049 PLUS_NOP
3050 PLUS_IFEND
"""
for _l in OPS.strip().split('\n'):
    _k, _v = _l.split(None, 1); NAMES[int(_k)] = _v

if __name__ == '__main__':
    main()
