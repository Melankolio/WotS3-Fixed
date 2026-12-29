"""Lists the direct calls (call rel32) to functions of the game program: python callers.py VA [VA...]
Calls through a table of functions are not found: use refs.py for these. Program read: see x86dis.py."""
import sys,os,struct,collections; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import x86dis as X
sec=[s for s in X.pe.sections if s.Name.startswith(b'.text')][0]
off0=sec.PointerToRawData; size=sec.SizeOfRawData; va0=X.base+sec.VirtualAddress
code=X.data[off0:off0+size]
targets={int(a,16) for a in sys.argv[1:]}
res=collections.defaultdict(list)
for i in range(len(code)-5):
    if code[i]==0xE8:
        rel=struct.unpack_from('<i',code,i+1)[0]; t=(va0+i+5+rel)&0xffffffff
        if t in targets: res[t].append(va0+i)
for t in sorted(res): print(hex(t),len(res[t]),[hex(x) for x in res[t]])
