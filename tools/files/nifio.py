"""Reads and writes Gamebryo 20.3.0.9 NIF models (PC little-endian, PS3 big-endian) block by block; an unchanged model is written back byte for byte."""
import struct
class Nif:
    def __init__(s,d):
        s.d=d; i=d.index(b'\n')+1; s.hstr=d[:i]
        s.ver=struct.unpack('<I',d[i:i+4])[0]; s.e=d[i+4]; E=s.E='<' if s.e else '>'; i+=5
        s.uv,nb=struct.unpack('<II',d[i:i+8]); i+=8
        nt=struct.unpack(E+'H',d[i:i+2])[0]; i+=2; s.T=[]
        for _ in range(nt):
            l=struct.unpack(E+'I',d[i:i+4])[0]; s.T.append(d[i+4:i+4+l].decode()); i+=4+l
        s.idx=list(struct.unpack(E+'%dH'%nb,d[i:i+2*nb])); i+=2*nb
        s.sz=list(struct.unpack(E+'%dI'%nb,d[i:i+4*nb])); i+=4*nb
        ns,s.maxl=struct.unpack(E+'II',d[i:i+8]); i+=8; s.S=[]
        for _ in range(ns):
            l=struct.unpack(E+'I',d[i:i+4])[0]; s.S.append(d[i+4:i+4+l]); i+=4+l
        ng=struct.unpack(E+'I',d[i:i+4])[0]; s.G=list(struct.unpack(E+'%dI'%ng,d[i+4:i+4+4*ng])); i+=4+4*ng
        s.blocks=[]
        for n in s.sz: s.blocks.append(d[i:i+n]); i+=n
        s.footer=d[i:]
    def tname(s,k): return s.T[s.idx[k]&0x7fff]
    def build(s):
        E=s.E; o=bytearray(s.hstr)+struct.pack('<I',s.ver)+bytes([s.e])+struct.pack('<II',s.uv,len(s.blocks))
        o+=struct.pack(E+'H',len(s.T))
        for t in s.T: o+=struct.pack(E+'I',len(t))+t.encode()
        o+=struct.pack(E+'%dH'%len(s.idx),*s.idx)+struct.pack(E+'%dI'%len(s.blocks),*[len(b) for b in s.blocks])
        o+=struct.pack(E+'II',len(s.S),max([len(x) for x in s.S]+[0]))
        for x in s.S: o+=struct.pack(E+'I',len(x))+x
        o+=struct.pack(E+'I',len(s.G))+struct.pack(E+'%dI'%len(s.G),*s.G)
        for b in s.blocks: o+=b
        return bytes(o+s.footer)
# NiPixelFormat 20.3.0.9: fmt u32, bpp u8, hint u32, extra u32, flags u8, tiling u32, srgb u8, 4x(type u32, conv u32, bits u8, signed u8)
def pixfmt(b,E):
    fmt,bpp,hint,extra,fl,til,srgb=struct.unpack(E+'IBIIBIB',b[:19]); ch=[struct.unpack(E+'IIBB',b[19+10*k:29+10*k]) for k in range(4)]
    return dict(fmt=fmt,bpp=bpp,hint=hint,extra=extra,flags=fl,tiling=til,srgb=srgb,ch=ch),59
def texdata(b,E):
    f,i=pixfmt(b,E); pal,nm,bypp=struct.unpack(E+'iII',b[i:i+12]); i+=12
    mips=[struct.unpack(E+'III',b[i+12*k:i+12*k+12]) for k in range(nm)]; i+=12*nm
    return f,pal,bypp,mips,i
