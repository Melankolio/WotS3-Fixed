"""Where an address is written in the game program (code, tables of functions, data): python refs.py VA [VA...]
Shows the first 20 places of each. Program read: see x86dis.py."""
import sys,os,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import x86dis as X
d=X.data
def find32(v):
    p=struct.pack('<I',v);r=[];i=0
    while True:
        i=d.find(p,i)
        if i<0:break
        r.append(i);i+=1
    return r
def off2va(o):
    for s in X.pe.sections:
        if s.PointerToRawData<=o<s.PointerToRawData+s.SizeOfRawData: return X.base+s.VirtualAddress+o-s.PointerToRawData
if __name__=='__main__':
    for a in sys.argv[1:]:
        print(a,[hex(off2va(o) or 0) for o in find32(int(a,16))][:20])
