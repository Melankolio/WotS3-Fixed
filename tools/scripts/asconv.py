"""NPC scripts As*.l (Transition/AsPackFile): from PS3 (big-endian) to PC.

  python asconv.py check PS3.b PC.l          converts each entry and compares
  python asconv.py list  PACK [e]            e = '>' for PS3
  python asconv.py merge PC.l PS3PLUS.b OUT.l NAME [NAME...]   adds or replaces entries, converted

Pack: u32 n, u32 0x10, 8 bytes; n x (u32 offset of the name, u32 offset of the data); ASCII names ending in 0; data.
Entry (may be empty):
  +0  u16 number of tables (13), u16, u32, u32 a (start of the code), u32 c (start of the texts)
  +16 13 x (u32 offset, u16 number of records, u16, 8 bytes)
  tables: records of 12 bytes = 2 bytes, u16, u16, u16, u32
  [a, c): code, u16
  [c, end): u16 N, 2 bytes, (N + 3) u32 (header + offsets), then UTF-16 texts up to the end
"""
import struct, sys


def load(path, e):
    d = open(path, 'rb').read()
    n = struct.unpack_from(e + 'I', d, 0)[0]
    ents = [struct.unpack_from(e + 'II', d, 16 + 8 * i) for i in range(n)]
    out = {}
    for i, (no, do) in enumerate(ents):
        name = d[no:d.index(b'\0', no)].decode()
        end = ents[i + 1][1] if i + 1 < n else len(d)
        out[name] = d[do:end]
    return out


def save(path, ents):
    names = list(ents)  # order given by the caller
    n = len(names)
    hdr = struct.pack('<IIII', n, 0x10, 0, 0)
    tbl_size = 8 * n
    pool = b''
    noffs = []
    for nm in names:
        noffs.append(16 + tbl_size + len(pool))
        pool += nm.encode() + b'\0'
    data_start = 16 + tbl_size + len(pool)
    body = b''
    doffs = []
    for nm in names:
        doffs.append(data_start + len(body))
        body += ents[nm]
    tbl = b''.join(struct.pack('<II', a, b) for a, b in zip(noffs, doffs))
    open(path, 'wb').write(hdr + tbl + pool + body)


def sw2(x):
    return b''.join(x[p:p + 2][::-1] for p in range(0, len(x) - 1, 2))


def sw4(x):
    return b''.join(x[p:p + 4][::-1] for p in range(0, len(x) - 3, 4))


def conv(b):
    if not b:
        return b
    o = bytearray(len(b))
    nt = struct.unpack_from('>H', b, 0)[0]
    o[0:4] = sw2(b[0:4])
    o[4:16] = sw4(b[4:16])
    a, c = struct.unpack_from('>II', b, 8)
    done = 16
    for t in range(nt):
        p = 16 + 16 * t
        o[p:p + 4] = sw4(b[p:p + 4]); o[p + 4:p + 8] = sw2(b[p + 4:p + 8]); o[p + 8:p + 16] = b[p + 8:p + 16]
        off, cnt = struct.unpack_from('>IH', b, p)
        for r in range(cnt):
            q = off + 12 * r
            o[q:q + 2] = b[q:q + 2]; o[q + 2:q + 8] = sw2(b[q + 2:q + 8]); o[q + 8:q + 12] = sw4(b[q + 8:q + 12])
            done = max(done, q + 12)
        done = max(done, p + 16)
    assert done <= a, (done, a)
    o[done:a] = b[done:a]
    o[a:c] = sw2(b[a:c])
    t = b[c:]
    N = struct.unpack_from('>H', t, 0)[0]
    e = 4 + 4 * (N + 3)
    o[c:c + 2] = t[1::-1]; o[c + 2:c + 4] = t[2:4]
    o[c + 4:c + min(e, len(t))] = sw4(t[4:e])
    o[c + e:] = sw2(t[e:])
    return bytes(o)


def main():
    cmd = sys.argv[1]
    if cmd == 'check':
        B, L = load(sys.argv[2], '>'), load(sys.argv[3], '<')
        bad = [k for k in B if conv(B[k]) != L.get(k)]
        print('%d entries, %d different' % (len(B), len(bad)), bad[:10])
    elif cmd == 'list':
        for k, v in load(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else '<').items():
            print(len(v), k)
    elif cmd == 'merge':
        pc, pl = load(sys.argv[2], '<'), load(sys.argv[3], '>')
        order, plist = list(pc), list(pl)
        for nm in sys.argv[5:]:
            if nm not in order:  # placed after the one before it in the PS3 pack (AsOtomo_14 after _13)
                prev = plist[plist.index(nm) - 1]
                order.insert(order.index(prev) + 1, nm)
            pc[nm] = conv(pl[nm])
        save(sys.argv[4], {k: pc[k] for k in order})


if __name__ == '__main__':
    main()
