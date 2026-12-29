"""Replaces files in a .bra archive (PDA) and rebuilds it (GL, EU, Common...).

  python brapack.py IN.bra OUT.bra "Name\\in\\archive.fx=local\\path" [...] ["+Name\\new.nif=path" ...]
        (prefix +: adds an entry that does not exist, at its place in the table sorted by name)

Format: ZSIZE of the table = ZSIZE of the data (+16 in Sound and Common); header of each file: SIZE, ZSIZE, CRC
(real CRC32, computed again; 0 in GL.bra, copied), magic; data in raw deflate.
"""
import struct, sys, zlib


def read(b):
    assert b[:4] == b"PDA\0", "not a PDA archive"
    info, n = struct.unpack_from("<II", b, 8)
    p, ents = info, []
    for _ in range(n):
        dummy, z, s, nl, fl, off = struct.unpack_from("<QIIHHI", b, p)
        raw = b[p + 24:p + 24 + nl]
        ents.append(dict(dummy=dummy, z=z, s=s, fl=fl, off=off, raw=raw,
                         name=raw.split(b"\0")[0].decode("latin1")))
        p += 24 + nl
    return ents


def main():
    src, dst = sys.argv[1], sys.argv[2]
    repl, add = {}, {}
    for a in sys.argv[3:]:
        k, v = a.split("=", 1)
        if k.startswith("+"):               # "+Name\\new.nif=path": adds an entry
            add[k[1:]] = open(v, "rb").read()
        else:
            repl[k.lower()] = open(v, "rb").read()
    b = open(src, "rb").read()
    ents = read(b)
    hit = {e["name"].lower() for e in ents} & set(repl)
    missing = set(repl) - hit
    assert not missing, f"not in the archive: {missing}"
    dup = {e["name"].lower() for e in ents} & {k.lower() for k in add}
    assert not dup, f"already in the archive: {dup}"
    out = bytearray(b[:16])
    for e in sorted(ents, key=lambda e: e["off"]):
        hs, hz, crc, magic = struct.unpack_from("<IIII", b, e["off"])
        # ZSIZE of the table = ZSIZE of the data (GL, EU) or 16 + stream (Sound, Common); in Common,
        # 3 small files are "stored" deflate blocks: ZSIZE of the header = SIZE, stream = SIZE + 5
        dz = e["z"] - hz
        assert dz in (0, 16, 21) and hs == e["s"], f"unexpected format: {e['name']}"
        pl = e["z"] if dz == 0 else e["z"] - 16
        new_off = len(out)
        data = repl.get(e["name"].lower())
        if data is None:
            out += b[e["off"]:e["off"] + 16 + pl]
        else:
            # real CRC32 (Common.bra): computed again; null or dummy CRC (GL.bra): copied
            old = zlib.decompressobj(-15).decompress(b[e["off"] + 16:e["off"] + 16 + pl])
            if crc == zlib.crc32(old):
                crc = zlib.crc32(data)
            c = zlib.compressobj(9, zlib.DEFLATED, -15)
            z = c.compress(data) + c.flush()
            out += struct.pack("<IIII", len(data), len(z), crc, magic) + z
            e["s"], e["z"] = len(data), len(z) + (16 if dz else 0)
        e["off"] = new_off
    if add:
        # New entries: the table is sorted by name, whatever the case; header, flags, DUMMY (a date?)
        # and the meaning of ZSIZE are copied from a neighbour
        # Order of each archive: Common = lower case, EU/US/JP = upper case ('_' after the letters)
        def bad(f):
            k = [f(e["name"]) for e in ents]
            return sum(k[j] < k[j - 1] for j in range(1, len(k)))
        key = min((str.lower, str.upper), key=bad)
        if bad(key):
            print("warning: %d entries out of order in the original table" % bad(key))
        for name, data in sorted(add.items(), key=lambda t: key(t[0])):
            # parts sorted separately (EU: scenario scripts at the end of the table): insert among the
            # entries of the same folder if there are any, otherwise in the general order
            d = name.rsplit("\\", 1)[0].upper()
            same = [j for j, e in enumerate(ents) if e["name"].rsplit("\\", 1)[0].upper() == d]
            if same:
                i = next((j for j in same if key(ents[j]["name"]) > key(name)), same[-1] + 1)
            else:
                i = next((j for j, e in enumerate(ents) if key(e["name"]) > key(name)), len(ents))
            ref = ents[max(i - 1, 0)]
            hs, hz, crc, magic = struct.unpack_from("<IIII", out, ref["off"])
            dz = 16 if ref["z"] - hz == 16 else 0
            c = zlib.compressobj(9, zlib.DEFLATED, -15)
            z = c.compress(data) + c.flush()
            off = len(out)
            out += struct.pack("<IIII", len(data), len(z), zlib.crc32(data), magic) + z
            ents.insert(i, dict(dummy=ref["dummy"], z=len(z) + dz, s=len(data), fl=ref["fl"], off=off,
                                raw=name.encode("latin1") + b"\0", name=name))
            repl[name.lower()] = data
        struct.pack_into("<I", out, 12, len(ents))
    struct.pack_into("<I", out, 8, len(out))
    for e in ents:
        out += struct.pack("<QIIHHI", e["dummy"], e["z"], e["s"], len(e["raw"]), e["fl"], e["off"]) + e["raw"]
    # check: everything is read and decompressed again
    for e in read(bytes(out)):
        hs, hz, crc, magic = struct.unpack_from("<IIII", out, e["off"])
        pl = e["z"] if e["z"] == hz else e["z"] - 16
        d = zlib.decompressobj(-15).decompress(out[e["off"] + 16:e["off"] + 16 + pl])
        assert len(d) == e["s"] == hs, f"check failed: {e['name']}"
        assert crc in (0, zlib.crc32(d)) or e["name"].lower() not in repl, f"CRC: {e['name']}"
    assert dst.lower() != src.lower(), "the output must not overwrite the input"
    open(dst, "wb").write(out)
    print(f"{len(repl) - len(add)} file(s) replaced, {len(add)} added -> {dst} ({len(out)} bytes, original {len(b)})")


if __name__ == "__main__":
    main() if len(sys.argv) > 3 else print(__doc__)
