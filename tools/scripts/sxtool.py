""".sx scripts (TH00) of Way of the Samurai 3: reads them as tokens and writes them back.

  python sxtool.py roundtrip FOLDER     reads and rewrites every .sx, and compares

Format (the same on PS3 and PC, little-endian):
  header, 20 bytes: "TH00", u32 0, u32 A (length of the code), u32 B (A rounded up to 4), u32 0
  code: tokens
    00 20 30 31 32 34 35 36 37 51 52 54   without operand
    21 i32 (integer)  24 f32  25 u32 (number of arguments)
    23 i32: jump, relative to the next token
    22 u16 n + n UTF-16LE characters (text)
    33 u16, 53 u16
    38 / 39 / 50 i16 n: n > 0 -> ASCII name of n bytes; n < 0 -> back to the
      last place where this name was written (relative to the start of the token, <= 0x7f00)
  filled with 00 up to B.
A token in memory: (op, value); a name is in bytes, a jump is the index of the token it goes to.
"""
import struct, sys, os

NOOP = {0x00, 0x20, 0x30, 0x31, 0x32, 0x34, 0x35, 0x36, 0x37, 0x51, 0x52, 0x54}
NAME = {0x38, 0x39, 0x50}
MAXREF = 0x7f00


def parse(d, withpos=False):
    assert d[:4] == b'TH00', 'magic'
    A, B = struct.unpack_from('<II', d, 8)
    end = 20 + A
    i = 20
    raw = []                      # (pos, op, val)
    inline = {}
    while i < end:
        op = d[i]
        if op in (0x21, 0x23, 0x24, 0x25):
            raw.append((i, op, d[i + 1:i + 5])); i += 5
        elif op == 0x22:
            n = struct.unpack_from('<H', d, i + 1)[0]
            raw.append((i, op, d[i + 3:i + 3 + 2 * n].decode('utf-16le'))); i += 3 + 2 * n
        elif op in NAME:
            n = struct.unpack_from('<h', d, i + 1)[0]
            if n > 0:
                v = d[i + 3:i + 3 + n]; inline[i] = v; raw.append((i, op, v)); i += 3 + n
            else:
                raw.append((i, op, inline[i + n])); i += 3
        elif op in (0x33, 0x53):
            raw.append((i, op, d[i + 1:i + 3])); i += 3
        elif op in NOOP:
            raw.append((i, op, None)); i += 1
        else:
            raise ValueError('unknown opcode %02x at %x' % (op, i))
    assert i == end, 'end of the code'
    idx = {p: k for k, (p, _, _) in enumerate(raw)}
    idx[end] = len(raw)
    toks = []
    for k, (p, op, v) in enumerate(raw):
        if op == 0x23:
            nxt = raw[k + 1][0] if k + 1 < len(raw) else end
            v = idx[nxt + struct.unpack('<i', v)[0]]
        toks.append((op, v))
    if withpos:
        return toks, [p for p, _, _ in raw]
    return toks


def assemble(toks):
    # the sizes depend on the references to earlier names, which depend on the
    # positions: repeat until nothing moves
    def emit(pos_of):
        out = bytearray(); last = {}; pos = []
        for k, (op, v) in enumerate(toks):
            p = 20 + len(out); pos.append(p)
            if op in NAME:
                if v in last and p - last[v] <= MAXREF:
                    out += bytes([op]) + struct.pack('<h', last[v] - p)
                else:
                    last[v] = p
                    out += bytes([op]) + struct.pack('<h', len(v)) + v
            elif op == 0x22:
                out += b'\x22' + struct.pack('<H', len(v)) + v.encode('utf-16le')
            elif op == 0x23:
                nxt = pos_of[k + 1] if pos_of else 0
                tgt = pos_of[v] if pos_of else 0
                out += b'\x23' + struct.pack('<i', tgt - nxt)
            elif op in (0x21, 0x24, 0x25, 0x33, 0x53):
                out += bytes([op]) + v
            else:
                out.append(op)
        pos.append(20 + len(out))
        return out, pos
    pos = None
    for _ in range(10):
        out, npos = emit(pos)
        if npos == pos:
            break
        pos = npos
    else:
        raise RuntimeError('positions do not settle')
    A = len(out); B = (A + 3) & ~3
    return b'TH00' + struct.pack('<IIII', 0, A, B, 0) + bytes(out) + b'\0' * (B - A)


def strings(toks):
    return [v for op, v in toks if op == 0x22]


if __name__ == '__main__':
    if sys.argv[1] == 'roundtrip':
        ok = ko = 0
        for r, _, fs in os.walk(sys.argv[2]):
            for f in fs:
                if not f.endswith('.sx'):
                    continue
                p = os.path.join(r, f); d = open(p, 'rb').read()
                if assemble(parse(d)) == d:
                    ok += 1
                else:
                    ko += 1
                    if ko <= 5: print('diff', p)
        print('identical', ok, 'different', ko)
