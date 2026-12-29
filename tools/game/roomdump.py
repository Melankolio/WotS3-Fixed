"""Reads in memory (read only) the RoomGroup* subtree of the loaded map (child of SceneNode, [[0x96c854]+0x18]):
name, RTTI class, number of children, and for each object the floats +0x1c..+0xa0 (transforms and bounding volume,
not identified one by one).
Purpose: find which children of RoomGroup darken everything when they cast a shadow.
Usage: python -I roomdump.py OUTPUT.txt [max_depth=4] [max_wait_s=900]
64-bit Python, no library; needs shadowdump.py in the same folder. Start the game and load a map."""
import sys, os, time, struct
_src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shadowdump.py")
g = {"__name__": "sd"}
sys_argv = sys.argv[:]
sys.argv = sys.argv[:2]
exec(compile(open(_src, encoding="utf-8").read().split("\nt0 = time.time()")[0], _src, "exec"), g)
sys.argv = sys_argv
P, u32, rd, cls, name, desc, k, findpid = (g[x] for x in ("P", "u32", "rd", "cls", "name", "desc", "k", "findpid"))
MAXDEP = int(sys.argv[2]) if len(sys.argv) > 2 else 4
WAIT = int(sys.argv[3]) if len(sys.argv) > 3 else 900
def ptr(v): return v and 0x00400000 < v < 0x7fff0000 and v & 3 == 0
def children(nd):
    if u32(nd + 0xac) != 0x888210: return []
    arr = u32(nd + 0xb0); cnt = (u32(nd + 0xb4) or 0) & 0xffff
    if not ptr(arr) or cnt > 5000: return []
    return [e for e in (u32(arr + 4 * i) for i in range(cnt)) if e]
def floats(o):
    b = rd(o + 0x1c, 0x84)
    if not b: return "?"
    return " ".join(f"{x:.4g}" for x in struct.unpack("<33f", b))
def walk(nd, dep, path):
    ks = children(nd)
    P(f"{'  ' * dep}{desc(nd)} children={len(ks)}")
    P(f"{'  ' * dep}  f: {floats(nd)}")
    if dep >= MAXDEP:
        if ks: P(f"{'  ' * dep}  ... {len(ks)} children not detailed:", [name(c) for c in ks[:30]])
        return
    for c in ks: walk(c, dep + 1, path + [name(c)])
t0 = time.time()
while time.time() - t0 < WAIT:
    pid = findpid()
    if pid:
        g["hp"] = k.OpenProcess(0x0010 | 0x0400, False, pid)
        mgr = u32(0x96c854)
        if mgr and u32(mgr + 0x14) and u32(mgr + 0x18): break
    time.sleep(2)
else:
    sys.exit("no running game with a map loaded")
time.sleep(5)
mgr = u32(0x96c854); scn = u32(mgr + 0x18)
kids = children(scn)
P("SceneNode", desc(scn), "children:", [name(c) for c in kids])
for c in kids:
    if (name(c) or "").startswith("RoomGroup"): walk(c, 0, [])
P("end")
