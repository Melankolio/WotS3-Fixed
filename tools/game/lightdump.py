"""Reads in memory (read only) the lights that light the geometry of the map: ground (shadow_map, under the shadow
scene) and objects (Obj, under SceneNode). NiGeometry +0xb0 = NiDynamicEffectState (vtable 0x87bbcc), whose list
of lights is at +0xc (node {next, light, previous}). NiLight: dimmer +0xe0, ambient +0xe4,
diffuse +0xf0, specular +0xfc; affected nodes: head +0xc4, count +0xcc. NiNode: children +0xb0, size +0xb4.
Usage: python -I lightdump.py OUTPUT.txt [max_wait_s=900]
64-bit Python, no library; needs shadowdump.py in the same folder. Start the game and load a map."""
import sys, os, time, struct
_src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shadowdump.py")
g = {"__name__": "sd"}
exec(compile(open(_src, encoding="utf-8").read().split("\nt0 = time.time()")[0], _src, "exec"), g)
P, u32, rd, cls, name, desc, k, findpid = (g[x] for x in ("P", "u32", "rd", "cls", "name", "desc", "k", "findpid"))
WAIT = int(sys.argv[2]) if len(sys.argv) > 2 else 900
NINODE = 0x87bbd8
def ptr(v): return v and 0x00400000 < v < 0x7fff0000 and v & 3 == 0
def children(nd):
    if u32(nd + 0xac) != 0x888210: return []
    arr = u32(nd + 0xb0); cnt = (u32(nd + 0xb4) or 0) & 0xffff
    if not ptr(arr) or cnt > 5000: return []
    return [e for e in (u32(arr + 4 * i) for i in range(cnt)) if e]
def first_geoms(nd, out, maxn=3, dep=0):
    if len(out) >= maxn or dep > 12: return out
    kids = children(nd)
    if not kids and u32(nd) != NINODE: out.append(nd); return out
    for c in kids: first_geoms(c, out, maxn, dep + 1)
    return out
SEEN = {}
def light_info(L):
    if L in SEEN: P(f"      light n{SEEN[L]} {desc(L)} (already seen)"); return
    SEEN[L] = len(SEEN) + 1
    b = rd(L + 0xe0, 0x40)
    if not b: P(f"      light {L:#x} unreadable"); return
    f = struct.unpack("<16f", b); r = lambda v: [round(x, 3) for x in v]
    P(f"      light n{SEEN[L]} {desc(L)} dimmer {f[0]:.3f} ambient {r(f[1:4])} diffuse {r(f[4:7])} specular {r(f[7:10])} direction {r(f[11:14])}")
    nd, i, aff = u32(L + 0xc4), 0, []
    while nd and i < 30: aff.append(desc(u32(nd + 8))); nd = u32(nd); i += 1
    P(f"        affected nodes ({u32(L + 0xcc)}):", aff)
def effect_state(geo, tag):
    es = u32(geo + 0xb0); P(f"== {tag}: geometry {desc(geo)}, effect state {es or 0:#x} (vtable {u32(es) or 0:#x})")
    nd, i = u32(es + 0xc), 0
    while nd and i < 16: light_info(u32(nd + 4)); nd = u32(nd); i += 1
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
mgr = u32(0x96c854); sm = u32(mgr + 0x14); scn = u32(mgr + 0x18)
P("shadow_map", desc(sm), " SceneNode", desc(scn))
kids = children(scn); P("children of SceneNode:", len(kids), [name(c) for c in kids[:8]])
obj = next((c for c in kids if name(c) == "Obj"), None)
dsm = u32(mgr + 0xc); P("shadow light dsm+0x24:"); light_info(u32(dsm + 0x24))
for gg in first_geoms(sm, [], 2): effect_state(gg, "ground shadow_map")
if obj:
    for gg in first_geoms(obj, [], 3): effect_state(gg, "Obj")
else:
    P("Obj not found")
g6 = u32(0x96c6f4)
for off, tag in ((0, "R"), (4, "A"), (0xc, "B")):
    nd = u32(g6 + off); ks = children(nd)
    P(f"== node {tag} [0x96c6f4+{off:#x}] {desc(nd)}: {len(ks)} children", [name(c) for c in ks[:40]])
for off, tag in ((4, "A"), (0xc, "B")):
    for j, c in enumerate(children(u32(g6 + off))[:8]):
        for gg in first_geoms(c, [], 2): effect_state(gg, f"{tag}/{j}:{name(c)}/{name(gg)}")
P("end")
