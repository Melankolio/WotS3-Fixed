# Runs the real X3DAudioCalculate (X3DAudio1_7.dll of Windows, part of the DirectX runtime) with the listener
# orientation of the PC game (wrong) and with the correct one of the PS3 game, and prints the volume of each speaker.
# Usage: python x3dsim.py   (64-bit Python, no library)
import ctypes as C, math
V3 = C.c_float * 3
class L(C.Structure):
    _pack_ = 1
    _fields_ = [("F", V3), ("T", V3), ("P", V3), ("V", V3), ("cone", C.c_void_p)]
class E(C.Structure):
    _pack_ = 1
    _fields_ = [("cone", C.c_void_p), ("F", V3), ("T", V3), ("P", V3), ("V", V3), ("ir", C.c_float), ("ira", C.c_float),
                ("cc", C.c_uint32), ("cr", C.c_float), ("az", C.c_void_p), ("vc", C.c_void_p), ("lfe", C.c_void_p),
                ("lpfd", C.c_void_p), ("lpfr", C.c_void_p), ("rev", C.c_void_p), ("scaler", C.c_float), ("dop", C.c_float)]
class D(C.Structure):
    _pack_ = 1
    _fields_ = [("m", C.c_void_p), ("dt", C.c_void_p), ("src", C.c_uint32), ("dst", C.c_uint32), ("lpfd", C.c_float),
                ("lpfr", C.c_float), ("rev", C.c_float), ("dop", C.c_float), ("ang", C.c_float), ("dist", C.c_float),
                ("evc", C.c_float), ("lvc", C.c_float)]
x = C.WinDLL(r"C:\Windows\System32\X3DAudio1_7.dll")
def calc(mask, nch, front, top, emit, scaler=14.0):
    h = (C.c_ubyte * 20)()
    x.X3DAudioInitialize(mask, C.c_float(343.5), h)
    l = L(V3(*front), V3(*top), V3(0, 0, 0), V3(0, 0, 0), None)
    e = E(None, V3(0, 0, 1), V3(0, 1, 0), V3(*emit), V3(0, 0, 0), 0.0, 0.0, 1, 0.0, None, None, None, None, None, None, scaler, 1.0)
    m = (C.c_float * nch)()
    d = D(C.cast(m, C.c_void_p), None, 1, nch, 0, 0, 0, 0, 0, 0, 0, 0)
    x.X3DAudioCalculate(h, C.byref(l), C.byref(e), 1, C.byref(d))
    return [round(v, 3) for v in m], round(d.dist, 2)
def cam(pitch_deg):   # camera looking to +Z, tilted down by pitch_deg
    p = math.radians(pitch_deg)
    return (0, -math.sin(p), math.cos(p)), (0, math.cos(p), math.sin(p))
# sources: (name, position relative to the camera; camera about 3 units above the character)
SRC = [("front, on ground", (0, -3, 10)), ("left, on ground", (-10, -3, 2)), ("right, on ground", (10, -3, 2)),
       ("behind, on ground", (0, -3, -10)), ("front, above", (0, 3, 10)), ("hero (below camera)", (0, -3, 4))]
for pitch in (0, 20, 45):
    fwd, up = cam(pitch)
    print(f"\n== camera tilted {pitch} deg; PS3/correct: front={tuple(round(v,2) for v in fwd)} top={tuple(round(v,2) for v in up)}; PC: front={tuple(round(v,2) for v in up)} top=(0,1,0)")
    for name, pos in SRC:
        ok2 = calc(0x3, 2, fwd, up, pos)[0]
        pc2 = calc(0x3, 2, up, (0, 1, 0), pos)[0]
        pc8 = calc(0x63F, 8, up, (0, 1, 0), pos)[0]
        ok8 = calc(0x63F, 8, fwd, up, pos)[0]
        print(f"  {name:22s} correct stereo {ok2}  | PC stereo {pc2}  | PC 7.1 {pc8} (L,R visible={pc8[0]:.2f},{pc8[1]:.2f}) | correct 7.1 {ok8}")
