"""Reads in memory (read only) the objects of the C++ classes whose name contains one of the WORDS (default: Camera, Shadow,
RenderedTexture): vtables found in the program image (RTTI descriptor .?AV -> COL -> vtable), instances found by
scanning the private memory of the process. For each one: name, then the words from +0 to +SIZE as hex and floats.
Purpose: size of the view (frustum) of the shadow camera and of the shadow map, to compare two versions.
Usage: python -I camdump.py OUTPUT.txt [max_wait_s=900] [SIZE=0x180] [WORDS...]
64-bit Python, no library; needs shadowdump.py in the same folder. Start the game and load a map."""
import sys, os, time, struct, re
import ctypes as C, ctypes.wintypes as W
_src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shadowdump.py")
g = {"__name__": "sd", "__builtins__": __builtins__}
exec(compile(open(_src, encoding="utf-8").read().split("\nt0 = time.time()")[0], _src, "exec"), g)
P, u32, rd, cls, name, k, findpid = (g[x] for x in ("P", "u32", "rd", "cls", "name", "k", "findpid"))
WAIT = int(sys.argv[2]) if len(sys.argv) > 2 else 900
SIZE = int(sys.argv[3], 0) if len(sys.argv) > 3 else 0x180
WORDS = sys.argv[4:] or ["Camera", "Shadow", "RenderedTexture"]
class MBI(C.Structure):
    _fields_ = [("BaseAddress", C.c_void_p), ("AllocationBase", C.c_void_p), ("AllocationProtect", W.DWORD),
                ("RegionSize", C.c_size_t), ("State", W.DWORD), ("Protect", W.DWORD), ("Type", W.DWORD)]
t0 = time.time()
while time.time() - t0 < WAIT:
    pid = findpid()
    if pid:
        g["hp"] = k.OpenProcess(0x0010 | 0x0400, False, pid)
        mgr = u32(0x96c854)
        if mgr and u32(mgr + 0x14): break
    time.sleep(2)
else:
    sys.exit("no running game with a map loaded")
time.sleep(5)
img = rd(0x400000, 0x5e5000) or b""
IMG = 0x400000
vt = {}
for m in re.finditer(rb"\.\?AV([A-Za-z0-9_]+)@@\0", img):
    cname = m.group(1).decode()
    if not any(w in cname for w in WORDS): continue
    td = IMG + m.start() - 8
    for c in re.finditer(re.escape(struct.pack("<I", td)), img):
        col = IMG + c.start() - 12
        if c.start() % 4: continue
        for r in re.finditer(re.escape(struct.pack("<I", col)), img):
            if r.start() % 4 == 0: vt[IMG + r.start() + 4] = cname
P("vtables:", ", ".join(f"{v:#x} {n}" for v, n in sorted(vt.items())))
pats = {struct.pack("<I", v): v for v in vt}
rx = re.compile(b"|".join(re.escape(p) for p in pats))
hits = []
a, mbi = 0x10000, MBI()
while a < 0x7fff0000:
    if not k.VirtualQueryEx(g["hp"], C.c_void_p(a), C.byref(mbi), C.sizeof(mbi)): break
    base, sz = mbi.BaseAddress or 0, mbi.RegionSize
    if mbi.State == 0x1000 and mbi.Type == 0x20000 and mbi.Protect & 0xee and not mbi.Protect & 0x100:
        b = rd(base, sz)
        if b:
            for m in rx.finditer(b):
                if m.start() % 4 == 0: hits.append((base + m.start(), pats[m.group(0)]))
    a = base + sz
P(f"{len(hits)} instances")
for o, v in hits[:200]:
    b = rd(o, SIZE)
    if not b: continue
    P(f"== {o:#x} {vt[v]} '{name(o)}'")
    for i in range(0, len(b) - 3, 16):
        ws = struct.unpack_from("<4I", b + b"\0" * 16, i)
        fs = struct.unpack_from("<4f", b + b"\0" * 16, i)
        P(f"  +{i:03x} " + " ".join(f"{w:08x}" for w in ws) + "  | " +
          " ".join(f"{f:11.4g}" if 1e-6 < abs(f) < 1e9 else f"{'.':>11}" for f in fs))
