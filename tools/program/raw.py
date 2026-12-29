"""Searches the code of the game program for bytes: python raw.py "8b 44 24 04" [...] -> addresses.
Program read: see x86dis.py. As a module: find(pattern), a regular expression on bytes."""
import sys,os,struct,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import x86dis as X
sec=[s for s in X.pe.sections if s.Name.startswith(b'.text')][0]
o0=sec.PointerToRawData;va0=X.base+sec.VirtualAddress;code=X.data[o0:o0+sec.SizeOfRawData]
def va(i): return va0+i
def find(pat):
    return [va(m.start()) for m in re.finditer(pat,code,re.S)]
if __name__=='__main__':
    for a in sys.argv[1:]:
        pat=bytes.fromhex(a) if re.fullmatch(r'[0-9a-f ]+',a) else None
        print(a,[hex(x) for x in find(re.escape(pat))])
