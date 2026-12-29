"""From a C++ class to its table of functions: python rtti.py VA, where VA is the type descriptor of the class
(8 bytes before its name, ".?AVName@@"). Shows each table and its first 16 functions. Program read: see x86dis.py."""
import sys,os,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import x86dis as X
from refs import find32,off2va
td=int(sys.argv[1],16)
for o in find32(td):
    col=off2va(o)-8
    # complete object locator: signature, offset, cdOffset, type descriptor, hierarchy
    for o2 in find32(col):
        v=off2va(o2)
        print('COL',hex(col),'vtable at',hex(v+4))
        vt=v+4
        print([hex(struct.unpack('<I',X.read(vt+4*k,4))[0]) for k in range(16)])
