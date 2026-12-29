"""Converts the PS3 tables (.b, big-endian) into PC tables (.l), with schemas written by hand.

A schema is a function `schema(c)` (module tblschemas.py, name = name of the table without extension, in lower case)
that walks through the file with the cursor `c`:
  c.b()   1 byte, copied             -> value
  c.h()   u16, swapped                -> value (read as big-endian)
  c.i()   u32/f32, swapped            -> value
  c.sh()/c.si()  the same, signed
  c.raw(n)  n bytes copied as they are   -> bytes
  c.s8()  string: u8 length L, then L bytes copied -> bytes
  c.end() true when everything is read; c.pos, c.n (size)
The schema must read exactly the whole file (otherwise: error).

Usage:
  python tblconv.py check [table ...]       tests convert(US PS3 .b) == PC .l, byte for byte,
                                            then that the .b of 侍道３plus is read to its end
  python tblconv.py conv <table> IN.b OUT.l  converts one file (for example from 侍道３plus)
Folders of `check`, in the one given by the environment variable WOTS3_TABLES (default: tables, in the current folder):
us (tables of the American PS3 game), pc (extracted from the .bra archives), plus (tables of 侍道３plus).
`conv` does not need them.
Needs only the standard library.
"""
import os, struct, sys, importlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
TABLES = os.environ.get('WOTS3_TABLES', 'tables')
US_DIR, PC_DIR, PLUS_DIR = (os.path.join(TABLES, n) for n in ('us', 'pc', 'plus'))


class Cur:
    def __init__(s, d):
        s.d, s.o, s.pos, s.n = d, bytearray(d), 0, len(d)

    def _need(s, k):
        if s.pos + k > s.n:
            raise EOFError(f'reading {k} bytes at {s.pos:#x} goes past the end ({s.n:#x})')

    def _sw(s, k, fmt):
        s._need(k)
        v = struct.unpack_from('>' + fmt, s.d, s.pos)[0]
        s.o[s.pos:s.pos + k] = s.d[s.pos:s.pos + k][::-1]
        s.pos += k
        return v

    def b(s):
        s._need(1); v = s.d[s.pos]; s.pos += 1; return v
    def h(s): return s._sw(2, 'H')
    def sh(s): return s._sw(2, 'h')
    def i(s): return s._sw(4, 'I')
    def si(s): return s._sw(4, 'i')
    def raw(s, k):
        s._need(k); v = bytes(s.d[s.pos:s.pos + k]); s.pos += k; return v
    def s8(s):
        return s.raw(s.b())
    def end(s): return s.pos >= s.n


def convert(name, d):
    import tblschemas
    importlib.reload(tblschemas)
    f = getattr(tblschemas, name.lower(), None)
    if f is None:
        raise KeyError(f'no schema for {name}')
    c = Cur(d)
    f(c)
    if c.pos != c.n:
        raise ValueError(f'schema ended at {c.pos:#x} of {c.n:#x}')
    return bytes(c.o)


def find(root, name, ext):
    for r, _, fs in os.walk(root):
        for f in fs:
            if f.lower() == name.lower() + ext:
                return os.path.join(r, f)


def check(names):
    import tblschemas
    if not names:
        names = sorted(os.path.splitext(f)[0] for r, _, fs in os.walk(US_DIR) for f in fs if f.endswith('.b'))
    ok = 0
    for n in names:
        us, pc = find(US_DIR, n, '.b'), find(PC_DIR, n, '.l')
        if not (us and pc):
            print(f'{n:24s} files missing'); continue
        if not hasattr(tblschemas, n.lower()):
            print(f'{n:24s} -- no schema'); continue
        b, l = open(us, 'rb').read(), open(pc, 'rb').read()
        try:
            o = convert(n, b)
        except Exception as e:
            print(f'{n:24s} ERROR {e}'); continue
        if o == l:
            pl = find(PLUS_DIR, n, '.b'); st = 'no Plus file'
            if pl:
                try: convert(n, open(pl, 'rb').read()); st = 'Plus read to the end'
                except Exception as e: st = f'Plus ERROR {e}'
            print(f'{n:24s} OK ({len(b)} bytes); {st}'); ok += 'ERROR' not in st
        else:
            k = next(i for i in range(min(len(o), len(l))) if o[i] != l[i]) if len(o) == len(l) else -1
            print(f'{n:24s} DIFF first difference at {k:#x}: output {o[k:k+8].hex()} / PC {l[k:k+8].hex()}')
    print(f'{ok} table(s) correct')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'check':
        check(a[1:])
    elif len(a) == 4 and a[0] == 'conv':
        open(a[3], 'wb').write(convert(a[1], open(a[2], 'rb').read()))
        print(a[3], 'written')
    else:
        sys.exit(__doc__)
