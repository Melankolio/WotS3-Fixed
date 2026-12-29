"""One reading of the state of the shadows (read only). To compare two versions, run it at the same place and the same hour.
1. Lights: n1 = shadow light [[0x96c854]+0xc]+0x24, n4 = sun without shadow [[0x96c658]+0x44]: colours,
   affected nodes (+0xc4, count +0xcc) and unaffected nodes (+0xd4, count +0xdc).
2. Generator [dsm+0x28]: lists +0x10 (non-casters) and +0x20.
3. Actual casters: active pass generator = [[sm+0x9c] + [sm+0xa8]*4], sm = [0x9a1234] (0x6ae530)
   (0x6e5a7a: 0x6c3200 fills its list +0x3c, head +0x40, node {next, ?, data}): count, grouping by
   ancestor (A/i, B, root of the map), names of LOD/variants (NiBoneLOD#Skin#1/2, *_switch, lodGroup*, *low*).
4. Rebuilds: the head of the list changes at each rebuild (0x6e5cf5 makes the nodes again): sampled
   for DURATION s (an indication, not an exact count).
Usage: python -I shadowlist.py OUTPUT.txt [duration_s=10] [max_wait_s=900]
64-bit Python, no library; needs shadowdump.py in the same folder. Start the game and load a map."""
import sys, os, time, struct, re, collections
_src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shadowdump.py")
g = {"__name__": "sd"}
_argv = sys.argv[:]; sys.argv = sys.argv[:2]
exec(compile(open(_src, encoding="utf-8").read().split("\nt0 = time.time()")[0], _src, "exec"), g)
sys.argv = _argv
P, u32, rd, cls, name, desc, k, findpid = (g[x] for x in ("P", "u32", "rd", "cls", "name", "desc", "k", "findpid"))
DURATION = float(sys.argv[2]) if len(sys.argv) > 2 else 10
WAIT = int(sys.argv[3]) if len(sys.argv) > 3 else 900
def ptr(v): return bool(v) and 0x00400000 < v < 0x7fff0000 and v & 3 == 0
def children(nd):
    if u32(nd + 0xac) != 0x888210: return []
    arr = u32(nd + 0xb0); cnt = (u32(nd + 0xb4) or 0) & 0xffff
    if not ptr(arr) or cnt > 5000: return []
    return [e for e in (u32(arr + 4 * i) for i in range(cnt)) if e]
def walk(lst, maxn=20000):
    nd, i, out = u32(lst + 4), 0, []
    while ptr(nd) and i < maxn: out.append(u32(nd + 8)); nd = u32(nd); i += 1
    return out
def light(tag, L):
    b = rd(L + 0xe0, 0x40) if L else None
    if not b: P(f"== {tag}: {L or 0:#x} unreadable"); return
    f = struct.unpack("<16f", b); r = lambda v: [round(x, 3) for x in v]
    P(f"== {tag} {desc(L)} dimmer {f[0]:.3f} ambient {r(f[1:4])} diffuse {r(f[4:7])} specular {r(f[7:10])} direction {r(f[11:14])}")
    for off, t in ((0xc0, "affected"), (0xd0, "unaffected")):
        xs = walk(L + off, 400); P(f"   {t} ({u32(L + off + 0xc)}):", [f"{name(x)}|{cls(x)}" for x in xs])
def chain(o, n=12):
    out = []
    while o and len(out) < n: out.append(o); o = u32(o + 0x18)
    return out

t0 = time.time()
while time.time() - t0 < WAIT:
    pid = findpid()
    if pid:
        g["hp"] = k.OpenProcess(0x0010 | 0x0400, False, pid)
        mgr = u32(0x96c854); g6 = u32(0x96c6f4)
        dsm = u32(mgr + 0xc) if mgr else 0; gen = u32(dsm + 0x28) if dsm else 0; n1 = u32(dsm + 0x24) if dsm else 0
        if gen and n1 and g6 and u32(g6 + 4) and u32(gen + 0x10 + 0xc) and u32(n1 + 0xcc): break   # map loaded: lists filled
    time.sleep(2)
else:
    sys.exit("no running game with a map loaded")
time.sleep(10)
mgr = u32(0x96c854); g6 = u32(0x96c6f4); dsm = u32(mgr + 0xc)
n1 = u32(dsm + 0x24); gen = u32(dsm + 0x28); lm = u32(0x96c658); n4 = u32(lm + 0x44) if lm else 0
root = None
lvl = u32(0x96ac78)
P(f"mgr {mgr:#x} dsm {dsm:#x} gen {desc(gen)} mgr+0x18 {desc(u32(mgr + 0x18))} [0x96ac78] {lvl or 0:#x}")
# --- 0. root of the map (0x54a3a0([0x96ac78]) = direct child of [lvl+4]?: mgr+0x18 and its children are read)
def tree(nd, dep, maxdep, pre=""):
    ks = children(nd)
    P(f"   {pre}{name(nd)}|{cls(nd)} ({len(ks)})")
    if dep < maxdep:
        for c in ks[:60]: tree(c, dep + 1, maxdep, pre + "  ")
P("== root (mgr+0x18):"); tree(u32(mgr + 0x18), 0, 2)
# --- 1. lights
light("n1 shadow light", n1); light("n4 sun without shadow", n4)
# --- 2. generator
P(f"== generator [gen+8] = {u32(gen + 8) or 0:#010x}")
for off in (0x10, 0x20):
    xs = walk(gen + off, 400); P(f"   list +{off:#x} ({len(xs)}):", [f"{name(x)}|{cls(x)}" for x in xs])
# --- 3. actual casters
sm = u32(0x9a1234); cg = None
P(f"== NiShadowManager [0x9a1234] = {sm or 0:#x}")
arr = u32(sm + 0x9c); idx = u32(sm + 0xa8)                     # active generator, like 0x6ae530
v = u32(arr + 4 * idx) if ptr(arr) and idx is not None and idx < 16 else None
if ptr(v) and ptr(u32(v)): cg = v; P(f"   pass generator [[sm+0x9c]+{idx}*4]: {v:#x} vtable {u32(v):#x} [+0x20] {u32(u32(v) + 0x20) or 0:#x}")
if not cg:
    P("   pass generator not found; fields of the manager:")
    for off in range(0, 0x100, 4):
        v = u32(sm + off)
        if ptr(v) and ptr(u32(v)): P(f"     +{off:#x} {v:#x} vtable {u32(v):#x} [+0x20] {u32(u32(v) + 0x20) or 0:#x}")
else:
    cs = walk(cg + 0x3c)
    P(f"   actual casters: {len(cs)} (list count {u32(cg + 0x48)})")
    A = u32(g6 + 4); B = u32(g6 + 0xc)
    lab = {}
    for i, c in enumerate(children(A)): lab[c] = f"A/{i}"
    if B: lab[B] = "B"
    scn = u32(mgr + 0x18)                                  # families of mkrecv.py --castsel (children of SceneNode)
    FAM = {b"Obj\0": "Obj", b"EFFE": "EFFECT", b"map\0": "map", b"grou": "group", b"lodG": "lodGroup"}
    for c in children(scn):
        nm = u32(c + 8); w = rd(nm, 4) if nm else None
        lab[c] = "fam:" + FAM.get(w, "others") + ("" if FAM.get(w) else ":" + str(name(c)))
    a3n = collections.Counter()
    groups = collections.Counter(); lodn = collections.Counter(); ex = collections.defaultdict(list)
    LOD = re.compile(r"LOD#|Skin#[12]|_switch|lodGroup|low|_lod", re.I)
    for c in cs:
        ch = chain(c); tag = next((lab[x] for x in ch if x in lab), None)
        if tag is None: tag = "root:" + str(name(ch[-2]) if len(ch) > 1 else name(ch[-1]))
        groups[tag] += 1
        if tag == "A/3":                                   # objects of the game: name of the child of A/3 (or of its first child)
            a3 = children(A)[3]; top = next((x for x in ch if u32(x + 0x18) == a3), None)
            nm = str(name(top)) if top else "?"
            if nm == "SceneNode" and children(top): nm = "SceneNode/" + str(name(children(top)[0]))
            a3n[nm] += 1
        path = "/".join(str(name(x)) for x in reversed(ch[:5]))
        if LOD.search(path): lodn[tag] += 1; ex[tag].append(path)
    P("   by ancestor:", dict(groups.most_common()))
    P("   of which LOD / variants (name):", dict(lodn.most_common()))
    if a3n: P("   A/3 by object:", dict(a3n.most_common()))
    for t, ps in ex.items():
        P(f"     {t}:", ps[:12])
    P("   first 20:", [f"{name(c)}|{cls(c)}|parent {name(u32(c + 0x18))}|{cls(u32(c + 0x18))}" for c in cs[:20]])
    # --- 4. rebuilds
    heads = []; t1 = time.time()
    while time.time() - t1 < DURATION: heads.append((u32(cg + 0x40), u32(cg + 0x48))); time.sleep(0.02)
    ch_ = sum(1 for a, b in zip(heads, heads[1:]) if a != b)
    P(f"== rebuilds: {ch_} changes of head/count over {len(heads)} readings in {DURATION:.0f} s; counts seen {sorted(set(h[1] for h in heads))[:10]}")
P("end")
