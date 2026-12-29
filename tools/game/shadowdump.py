"""Reads in memory (read only) the state of the shadows of a running WayOfTheSamurai3.exe, once a map is loaded:
CShadowDataManager [0x96c854], object [0x96c6f4], light and NiShadowGenerator, lists of nodes (name + RTTI class).
Usage: python shadowdump.py OUTPUT.txt [max_wait_s=900]
64-bit Python, no library. The other *dump.py tools and shadowlist.py run the first half of this file (up to the
line that sets t0) for its functions."""
import ctypes as C, ctypes.wintypes as W, sys, time, struct

k = C.WinDLL("kernel32", use_last_error=True)
k.CreateToolhelp32Snapshot.restype = W.HANDLE; k.OpenProcess.restype = W.HANDLE
class PE32(C.Structure):
    _fields_ = [("dwSize", W.DWORD), ("cntUsage", W.DWORD), ("th32ProcessID", W.DWORD), ("th32DefaultHeapID", C.c_void_p),
                ("th32ModuleID", W.DWORD), ("cntThreads", W.DWORD), ("th32ParentProcessID", W.DWORD),
                ("pcPriClassBase", C.c_long), ("dwFlags", W.DWORD), ("szExeFile", C.c_wchar * 260)]
def findpid():
    snap = k.CreateToolhelp32Snapshot(2, 0); pe = PE32(); pe.dwSize = C.sizeof(PE32); pid = None
    ok = k.Process32FirstW(snap, C.byref(pe))
    while ok:
        if pe.szExeFile.lower() == "wayofthesamurai3.exe": pid = pe.th32ProcessID
        ok = k.Process32NextW(snap, C.byref(pe))
    k.CloseHandle(snap); return pid
out = open(sys.argv[1], "w", encoding="utf-8"); WAIT = int(sys.argv[2]) if len(sys.argv) > 2 else 900
def P(*a):
    s = " ".join(str(x) for x in a); print(s); out.write(s + "\n"); out.flush()
hp = None
def rd(a, n):
    if not a: return None
    b = C.create_string_buffer(n); got = C.c_size_t()
    if not k.ReadProcessMemory(hp, C.c_void_p(a), b, n, C.byref(got)): return None
    return b.raw[:got.value]
def u32(a):
    b = rd(a, 4); return struct.unpack("<I", b)[0] if b and len(b) == 4 else None
def cstr(a, n=64):
    b = rd(a, n)
    if not b: return None
    b = b.split(b"\0")[0]
    return b.decode("latin-1") if all(32 <= c < 127 for c in b) else None
def cls(o):
    vt = u32(o); col = u32(vt - 4) if vt else None; td = u32(col + 12) if col else None
    n = cstr(td + 8, 80) if td else None
    return n[4:].split("@@")[0] if n and n.startswith(".?AV") else (hex(vt) if vt else "?")
def name(o): return cstr(u32(o + 8)) if o else None
def desc(o):
    if not o: return "0"
    return f"{o:#x} {cls(o)} '{name(o)}'"
def plist(lst, tag, maxn=200):
    head = u32(lst + 4); cnt = u32(lst + 12); P(f"  {tag} (list {lst:#x}, count {cnt}):")
    nd, i = head, 0
    while nd and i < maxn:
        P("    ", desc(u32(nd + 8))); nd = u32(nd); i += 1
def node_children(o, dep, maxdep):
    # NiNode: NiTObjectArray of the children; the array is found by trial (+0xa0..+0xc0: ptr, max size, size, ...)
    pass
def hexd(o, n=0x40):
    b = rd(o, n)
    if b: P("   ", " ".join(f"{struct.unpack_from('<I', b, i)[0]:08x}" for i in range(0, len(b) - 3, 4)))

t0 = time.time(); pid = None
while time.time() - t0 < WAIT:
    pid = findpid()
    if pid:
        hp = k.OpenProcess(0x0010 | 0x0400, False, pid)
        mgr = u32(0x96c854); g6 = u32(0x96c6f4)
        if mgr and u32(mgr + 0x14) and g6 and u32(g6 + 0x14): break
    time.sleep(2)
else:
    sys.exit("no running game with a map loaded")
time.sleep(5)
mgr = u32(0x96c854); g6 = u32(0x96c6f4)
P("== CShadowDataManager", desc(mgr)); hexd(mgr, 0x40)
for off in (0x14, 0x18, 0x1c, 0x20, 0x24, 0x28):
    P(f"  mgr+{off:#x}:", desc(u32(mgr + off)))
P("== [0x96c6f4]", desc(g6)); hexd(g6, 0x30)
for off in range(0, 0x30, 4):
    v = u32(g6 + off)
    if v and 0x01000000 < v < 0x7fff0000:
        P(f"  g6+{off:#x}:", desc(v), " parent(+0x18):", desc(u32(v + 0x18)))
dsm = u32(mgr + 0xc); P("== CShadowDataManager [mgr+0xc]", desc(dsm)); hexd(dsm, 0x40)
for off in (0x14, 0x18, 0x1c, 0x20, 0x24, 0x28):
    P(f"  dsm+{off:#x}:", desc(u32(dsm + off)))
light = u32(dsm + 0x24); gen = u32(dsm + 0x28)
P("== light", desc(light)); plist(light + 0xc0, "affected nodes (+0xc0)")
P("== generator", desc(gen)); hexd(gen, 0x80)
plist(gen + 0x10, "list +0x10"); plist(gen + 0x20, "list +0x20")
for off in range(0x30, 0x80, 4):
    v = u32(gen + off)
    if v and 0x01000000 < v < 0x7fff0000:
        c = cls(v)
        if not c.startswith("0x") and c != "?": P(f"  gen+{off:#x}:", desc(v))
P("== parent chains")
for tag, o in (("mgr+0x14", u32(mgr + 0x14)), ("mgr+0x18", u32(mgr + 0x18)), ("g6+0x14", u32(g6 + 0x14)), ("g6+0xc", u32(g6 + 0xc)), ("g6+0x10", u32(g6 + 0x10))):
    chain = []; x = o
    for _ in range(8):
        if not x: break
        chain.append(f"{x:#x} {cls(x)} '{name(x)}'"); x = u32(x + 0x18)
    P(f"  {tag}:", " <- ".join(chain))
P("end")
