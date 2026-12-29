"""Types of blocks in NIF models: python nifhdr.py FILE.nif [...]
Up to 4 files: number of each type per file; 5 or more: the list of all the types met."""
import sys,struct,collections
def types(p):
    d=open(p,'rb').read(); i=d.index(b'\n')+1
    ver=struct.unpack('<I',d[i:i+4])[0]; e=d[i+4]; E='<' if e else '>'; i+=5
    uv,nb=struct.unpack('<II',d[i:i+8]); i+=8
    nt=struct.unpack(E+'H',d[i:i+2])[0]; i+=2; T=[]
    for _ in range(nt):
        l=struct.unpack(E+'I',d[i:i+4])[0]; T.append(d[i+4:i+4+l].decode()); i+=4+l
    idx=struct.unpack(E+'%dH'%nb,d[i:i+2*nb]); i+=2*nb
    return e,nb,collections.Counter(T[x&0x7fff] for x in idx)
allT=collections.Counter()
for p in sys.argv[1:]:
    e,nb,c=types(p); allT.update(c)
    if len(sys.argv)<6: print(p,'endian',e,'blocks',nb,dict(c))
if len(sys.argv)>=6: print(sorted(allT))
