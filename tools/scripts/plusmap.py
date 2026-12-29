"""Map of the story events (Way of the Samurai 3, .sx scripts): conditions, choices, effects.

For each phase (block EventStart_PhaseNNN of Common/Script/Start.sx): the
registered events (SetPhaseEvent: script, map, type, flag, GetParam
conditions), then for each script the tree of its sub-scenes (Require /
SetNextScript), each branch with its condition: Parameter, choice of the player
(Scene.SetTalkSelect -> option), result of a QTE (GetResultSata), companion
(GetPartnerID), and also the Parameters written (SetParam / AddParam), the
phase changes (SetParam(1001, n)) and the maps loaded (LoadWaitMap).

  python plusmap.py [--scripts DIR] [--out DIR]
        writes DIR/map.md (to read) and DIR/map.json (same content, for a program)
        --scripts: folder that contains Common/Script/Start.sx and
        <LANG>/Script/scenario, extracted from the game (default: current folder)
        --out: default event_map in the current folder

Needs sxtool.py and plusnav.py, no library.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sxtool  # noqa: E402
import plusnav as N  # noqa: E402

DEF_OUT = 'event_map'
MAPS = dict(N.MAPS)
MAPS.update({19: 'S3_machi_n (town, night)', 20: 'S3_castle_n (castle, night)',
            21: 'S3_hinson_n (village, night)', 22: 'S3_yamasiro_n (fort, night)', 23: 'S3_sekisyo_n (checkpoint, night)',
            24: 'S3_kaido_n (road, night)', 25: 'S3_battlefield_n (battlefield, night)',
            29: 'S3_syukuba_n (post town, night)'})
OPS = {'Add': '+', 'Sub': '-', 'Mul': '*', 'Div': '/'}
CALLS = (b'GetResultSata', b'GetResultID', b'GetPartnerID', b'GetViewerMode', b'Rand')


def back_to(t, i, objs):
    j = i
    while j > 0 and not (t[j][0] == 0x38 and t[j][1] in objs):
        j -= 1
    return j


class Script:
    def __init__(self, path, key):
        self.key = key
        t = self.t = sxtool.parse(open(path, 'rb').read())
        self.sel, self.selcall = {}, []
        env, funcs = {}, {}
        # function that contains Scene.SetTalkSelect: `... 00 39 FunctionName` after the body
        for i, (op, v) in enumerate(t):
            if op == 0x50 and v == b'SetTalkSelect':
                j = back_to(t, i, (b'Scene',))
                m = 'SEL%d' % len(self.sel)
                self.sel[m] = [x for o, x in t[j:i] if o == 0x22]
                k = i + 1
                while k < len(t) and not (t[k][0] == 0x39 and t[k - 1][0] == 0x00):
                    k += 1
                if k < len(t):
                    funcs[t[k][1]] = m
                if t[i + 1][0] == 0x35 and t[i + 2][0] == 0x39:   # selectNum = SetTalkSelect(...)
                    var = t[i + 2][1].decode()
                    env[var] = ('id', 'SELVAR:' + var)
                    self.selcall.append((i, m, t[k][1] if k < len(t) else None))
        for i in range(len(t) - 2):
            op, v = t[i]
            if op != 0x50 or t[i + 1][0] != 0x35 or t[i + 2][0] != 0x39:
                continue
            name = t[i + 2][1].decode()
            if v == b'GetParam':
                e = N.evaluate(t, back_to(t, i, (b'Parameter',)), i + 1)
                if e and isinstance(e[-1], tuple) and e[-1][0] == 'P':
                    env[name] = e[-1]
            elif v in funcs:
                env[name] = ('id', funcs[v])
            elif v in CALLS:
                env[name] = ('id', v.decode())
        self.env = env
        self.regions = self._regions()

    def at(self, e, i):
        """Choice variable -> menu (SEL) opened last before i (direct call or function)."""
        if isinstance(e, tuple) and e[0] == 'id' and e[1].startswith('SELVAR:'):
            calls = {f: m for _, m, f in self.selcall if f}
            for j in range(i, -1, -1):
                op, v = self.t[j]
                if op == 0x50 and (v in calls or v == b'SetTalkSelect'):
                    if v in calls:
                        return ('id', calls[v])
                    for k, m, _ in self.selcall:
                        if k == j:
                            return ('id', m)
            return ('id', 'choice')
        if isinstance(e, tuple):
            return tuple(self.at(x, i) if isinstance(x, tuple) else x for x in e)
        return e

    def _regions(self):
        t, out = self.t, []
        for i, (op, v) in enumerate(t):
            if op == 0x38 and v == b'__switch' and t[i + 1][0] == 0x34:
                k = i + 2
                while k + 1 < len(t) and not (t[k][0] == 0x23 or (t[k][0] == 0x21 and t[k + 1][0] == 0x23)):
                    k += 1
                x = N.evaluate(t, i + 2, k, self.env)
                x = self.at(x[-1], i) if x else ('id', 'switch')
                prev = []
                while k + 1 < len(t):
                    if t[k][0] == 0x21 and t[k + 1][0] == 0x23 and t[k + 1][1] > k:
                        c = ('cmp', 'eq', x, N.i32(t[k][1]))
                        out.append(((k + 2, t[k + 1][1]), prev + [c]))
                        prev = prev + [('not', c)]
                        k = t[k + 1][1]
                    elif t[k][0] == 0x23 and isinstance(t[k][1], int) and t[k][1] > k:
                        out.append(((k + 1, t[k][1]), prev))
                        break
                    else:
                        break
                continue
            if op == 0x38 and v == b'__if' and t[i + 1][0] == 0x34 and t[i + 2][0] == 0x23:
                cl, k = [], i + 2
                while k < len(t) and t[k][0] == 0x23 and isinstance(t[k][1], int) and t[k][1] > k:
                    cl.append((k + 1, t[k][1]))
                    k = t[k][1]
                prev = []
                for n in range(0, len(cl), 2):
                    if n + 1 < len(cl):
                        c = N.evaluate(t, cl[n][0], cl[n][1], self.env)
                        c = self.at(c[-1], i) if c else ('id', 'condition')
                        out.append((cl[n + 1], prev + [c]))
                        prev = prev + [('not', c)]
                    else:
                        out.append((cl[n], prev))
        return out

    def conds(self, i):
        return [c for (a, b), cs in self.regions if a <= i < b for c in cs]

    def fmt(self, e):
        """show() of plusnav, with the choices (text of the option) and the calls by name."""
        if isinstance(e, tuple):
            k = e[0]
            if k == 'cmp' and isinstance(e[2], tuple) and e[2][0] == 'id':
                m = e[2][1]
                if m in self.sel and isinstance(e[3], int):
                    opts = self.sel[m]
                    o = opts[e[3]] if 0 <= e[3] < len(opts) else '#%d' % e[3]
                    if e[1] in ('eq', 'ne'):
                        return 'choice %s "%s"' % ('=' if e[1] == 'eq' else '≠', o)
                    return 'choice %s %d' % (N.CMP[e[1]], e[3])
                return '%s %s %s' % (m + '()' if m.encode() in CALLS else m, N.CMP[e[1]], N.show(e[3]))
            if k == 'not':
                n = N.negate(e[1])
                return self.fmt(n) if n[0] != 'not' else 'NOT ' + self.fmt(e[1])
            if k in ('and', 'or'):
                return '(%s %s %s)' % (self.fmt(e[1]), 'AND' if k == 'and' else 'OR', self.fmt(e[2]))
            if k == 'id' and (e[1] in self.sel or e[1].startswith('SELVAR') or e[1] == 'choice'):
                return 'choice'
            if k == 'id':
                return e[1] + '()' if e[1].encode() in CALLS else e[1] + '?'
            if k == 'cmp':
                return '%s %s %s' % (self.fmt(e[2]), N.CMP[e[1]], self.fmt(e[3]))
            if k == 'call' and e[1] in OPS and len(e[3]) == 1:
                return '(%s %s %s)' % (self.fmt(e[2]), OPS[e[1]], self.fmt(e[3][0]))
            if k == 'P':
                return 'P[%s%s]' % (e[1], ''.join(',' + self.fmt(x) for x in e[2]))
        return N.show(e)

    def events(self, names):
        """[(index, kind, value)]: children, writes, phase, maps, QTE, companion."""
        t, out = self.t, []
        for i, (op, v) in enumerate(t):
            if op == 0x22 and isinstance(v, str):
                k = resolve(v, names)
                if k and k != self.key:
                    out.append((i, 'scene', k))
            elif op == 0x50 and v in (b'SetParam', b'AddParam'):
                e = N.evaluate(t, back_to(t, i, (b'Parameter',)), i + 1, self.env)
                if e and e[-1][0] == 'call' and e[-1][3]:
                    a = e[-1][3]
                    val = self.fmt(a[1]) if len(a) > 1 else '?'
                    if a[0] == 1001 and v == b'SetParam':
                        out.append((i, 'phase', val))
                    else:
                        out.append((i, 'param', 'P[%s] %s %s' % (self.fmt(a[0]), '=' if v == b'SetParam' else '+=', val)))
            elif op == 0x50 and v == b'LoadWaitMap':
                e = N.evaluate(t, back_to(t, i, (b'Scene',)), i + 1, self.env)
                if e and e[-1][0] == 'call' and e[-1][3]:
                    m = e[-1][3][0]
                    out.append((i, 'map', '%s' % MAPS.get(m, m) if isinstance(m, int) else self.fmt(m)))
            elif op == 0x50 and v in (b'GetResultSata', b'GetPartnerID', b'SetTalkSelect'):
                out.append((i, v.decode(), ''))
        return out


def resolve(s, names):
    s = s.replace('\\', '/')
    if s.startswith('scenario/'):
        s = s[9:]
    if s in names:
        return s
    base = s.split('/')[-1]
    c = names.get('@' + base)
    return c


def load_all(sc):
    scripts, names = {}, {}
    for r, _, fs in os.walk(sc):
        for f in fs:
            if f.endswith('.sx'):
                p = os.path.join(r, f)
                k = os.path.relpath(p, sc).replace('\\', '/')[:-3]
                names[k] = p
                names.setdefault('@' + k.split('/')[-1], k)
    for k, p in names.items():
        if not k.startswith('@'):
            scripts[k] = Script(p, k)
    return scripts, names


EVC = {}


def tidy(cs):
    """Removes the "choice ≠" when there is a "choice =", and the duplicates."""
    if any(c.startswith('choice = ') for c in cs):
        cs = [c for c in cs if not c.startswith('choice ≠ ')]
    out = []
    for c in cs:
        if c not in out:
            out.append(c)
    return out


def cached(s, names):
    if s.key not in EVC:
        EVC[s.key] = [(i, k, v, tidy([s.fmt(c) for c in s.conds(i)])) for i, k, v in s.events(names)]
    return EVC[s.key]


MEMO = {}


def tree(key, scripts, names, seen, depth=0):
    """Tree of a scene; a sub-scene already read is taken from MEMO."""
    s = scripts.get(key)
    if not s or key in seen or depth > 12:
        return {'scene': key, 'loop': key in seen}
    if key in MEMO:
        return dict(MEMO[key])
    seen = seen | {key}
    node = {'scene': key, 'effects': [], 'children': [], 'qte': False, 'companion': False, 'choices': list(s.sel.values())}
    for i, kind, val, cs in cached(s, names):
        if kind == 'scene':
            ch = dict(tree(val, scripts, names, seen, depth + 1))
            ch['if'] = cs
            node['children'].append(ch)
        elif kind == 'GetResultSata':
            node['qte'] = True
        elif kind == 'GetPartnerID':
            node['companion'] = True
        elif kind == 'SetTalkSelect':
            pass
        else:
            node['effects'].append({'kind': kind, 'value': val, 'if': cs})
    MEMO[key] = node
    return node


DONE = set()


def md_node(n, out, ind):
    pad = '  ' * ind
    if n['scene'] in DONE and (n.get('effects') or n.get('children')):
        cond = ', if ' + ' AND '.join(n['if']) if n.get('if') else ''
        out.append('%s- **%s** (detailed above)%s' % (pad, n['scene'], cond))
        return
    DONE.add(n['scene'])
    flags = []
    if n.get('qte'):
        flags.append('QTE')
    if n.get('companion'):
        flags.append('companion')
    if n.get('choices'):
        flags.append('%d choices' % len(n['choices']))
    cond = ', if ' + ' AND '.join(n['if']) if n.get('if') else ''
    out.append('%s- **%s**%s%s%s' % (pad, n['scene'], ' [%s]' % ', '.join(flags) if flags else '',
                                    ' (already open)' if n.get('loop') else '', cond))
    for e in n.get('effects', []):
        lab = {'phase': 'phase ←', 'param': '', 'map': 'map ←'}[e['kind']]
        cond = ', if ' + ' AND '.join(e['if']) if e['if'] else ''
        out.append('%s  - %s %s%s' % (pad, lab, e['value'], cond))
    for c in n.get('children', []):
        md_node(c, out, ind + 1)


def main(a):
    root = N.opt(a, '--scripts', N.DEF_DIR)
    outd = N.opt(a, '--out', DEF_OUT)
    start, sc = N.find_dirs(root)
    regs = N.registrations(start)
    scripts, names = load_all(sc)
    phases, js = {}, []
    for ph, script, args, conds in regs:
        phases.setdefault(ph, []).append((script, args, conds))
    md = ['# Event map', '',
          'Source: `%s`. Made by `tools/re/plus/plusmap.py`.' % root.replace('\\', '/'),
          'Types: 0 = on entering the map, 2 = at the point (x, y, z), 6 = trigger n. '
          'The event starts if P[flag] == 0 (flag 0: always) and if its conditions are true.', '']
    for ph in sorted(phases):
        md += ['## Phase %03d' % ph, '']
        for script, args, conds in phases[ph]:
            k = resolve(script, names) or script
            mapid, typ, n, flag = args[1], args[2], args[3], args[4]
            where = '%s, %s' % (MAPS.get(mapid, 'map %d' % mapid), N.TYPES.get(typ, 'type %d' % typ))
            if typ == 2 and len(args) >= 8:
                where += ' (%.0f, %.0f, %.0f)' % tuple(args[5:8])
            elif typ == 6:
                where += ' %d' % n
            cs = [N.show(c) for c in conds]
            md.append('### %s: %s; flag P[%d]%s' % (k, where, flag, '; if ' + ' AND '.join(cs) if cs else ''))
            t = tree(k, scripts, names, frozenset())
            body = []
            md_node(t, body, 0)
            md += body + ['']
            js.append({'phase': ph, 'script': k, 'map': mapid, 'type': typ, 'n': n, 'flag': flag,
                       'pos': list(args[5:8]) if len(args) >= 8 else None, 'if': cs, 'tree': t})
    # index of the Parameters
    writers, readers = {}, {}
    for k, s in scripts.items():
        for i, kind, val, _ in cached(s, names):
            if kind in ('param', 'phase'):
                p = 'phase' if kind == 'phase' else val.split(']')[0] + ']'
                writers.setdefault(p, []).append('%s: %s' % (k, val if kind == 'param' else 'phase ← ' + val))
    for ph, script, args, conds in regs:
        for c in conds:
            for p in set(x for x in N.show(c).replace('(', ' ').replace(')', ' ').split() if x.startswith('P[')):
                readers.setdefault(p, set()).add('phase %03d: %s' % (ph, script))
    md += ['## Index of the Parameters (conditions of Start.sx → scripts that write them)', '']
    for p in sorted(readers, key=lambda x: (len(x), x)):
        md.append('- **%s** read by %d registrations; written by: %s' % (
            p, len(readers[p]), '; '.join(sorted(set(writers.get(p, []))))[:1500] or '-'))
    md += ['', '## Phase changes', '']
    for w in sorted(set(writers.get('phase', []))):
        md.append('- ' + w)
    os.makedirs(outd, exist_ok=True)
    open(os.path.join(outd, 'map.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(md) + '\n')
    json.dump(js, open(os.path.join(outd, 'map.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('%d registrations, %d scripts -> %s' % (len(regs), len(scripts), outd))


if __name__ == '__main__':
    main(sys.argv[1:])
