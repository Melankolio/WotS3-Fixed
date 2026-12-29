"""Programs of a NiGPUProgram cache (Common/Shaders/Win32/*.cache) by key, with the samplers named in
their constant table (Base, Normal, DirShadow...).
Key of the pixel programs of CColorDepthMaterial: in the first word, bit 0x100 = base texture, 0x6 = lighting per pixel.
  python shadercache.py X.cache          number of programs for each set of samplers
  python shadercache.py X.cache --keys   every key with its samplers
"""
import re,sys,struct,collections
def entries(path):
    d=open(path,'rb').read()
    K=re.compile(rb'([0-9A-F]{8}-[0-9A-F]{8}-[0-9A-F]{8}-[0-9A-F]{8})\x00')
    ks=[(m.start(),m.group(1).decode()) for m in K.finditer(d)]
    out={}
    for i,(o,k) in enumerate(ks):
        e=d[o:ks[i+1][0] if i+1<len(ks) else len(d)]
        c=e.find(b'CTAB'); smp=[]
        if c>=0:
            t=c+4; size,creator,ver,nc,ci=struct.unpack_from('<5I',e,t)
            for j in range(nc):
                no,rs,ri,rc,res,ti,dv=struct.unpack_from('<IHHHHII',e,t+ci+20*j)
                name=e[t+no:e.index(b'\0',t+no)].decode()
                if rs==3: smp.append((ri,name))
        out[k]=sorted(smp)
    return out
if __name__=='__main__':
    e=entries(sys.argv[1])
    if '--keys' in sys.argv:
        for k,v in sorted(e.items()): print(k,[n for _,n in v])
        sys.exit()
    C=collections.Counter(tuple(n for _,n in v) for v in e.values())
    for s,c in C.most_common(): print(c,s)
