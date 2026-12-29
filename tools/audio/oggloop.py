#!/usr/bin/env python3
"""Adds or replaces LOOPDEFS=start,end in an Ogg Vorbis file, the comment that makes the music loop in the game.
  python oggloop.py in.ogg out.ogg [start] [end] [--size=BYTES]     start and end in samples; default: whole file
--size: fills the comment with spaces to reach exactly this size."""
import sys,struct
def crc_table():
    t=[]
    for i in range(256):
        r=i<<24
        for _ in range(8): r=((r<<1)^0x04c11db7)&0xffffffff if r&0x80000000 else (r<<1)&0xffffffff
        t.append(r)
    return t
T=crc_table()
def crc(b):
    c=0
    for x in b: c=((c<<8)&0xffffffff)^T[(c>>24)^x]
    return c
def parse(b):
    p=0;pages=[]
    while p<len(b):
        assert b[p:p+4]==b'OggS'
        ht,gp,ser,seq=struct.unpack('<BqII',b[p+5:p+22]); n=b[p+26]
        seg=list(b[p+27:p+27+n]); ds=p+27+n; size=sum(seg)
        pages.append((ht,gp,ser,seq,seg,b[ds:ds+size])); p=ds+size
    return pages
def build(ht,gp,ser,seq,seg,data):
    h=b'OggS\0'+bytes([ht])+struct.pack('<qIII',gp,ser,seq,0)+bytes([len(seg)])+bytes(seg)
    pg=bytearray(h+data); struct.pack_into('<I',pg,22,crc(bytes(pg))); return bytes(pg)
def lace(pkt):
    n=len(pkt);return [255]*(n//255)+[n%255]
def main(a):
    src,dst=a[0],a[1]
    pad=0
    b=open(src,'rb').read(); pages=parse(b)
    ser=pages[0][2]
    # the 3 header packets
    pk=[];cur=b'';hp=0
    for i,(ht,gp,s,seq,seg,data) in enumerate(pages):
        o=0
        for L in seg:
            cur+=data[o:o+L];o+=L
            if L<255: pk.append(cur);cur=b''
        if len(pk)>=3 and not cur: hp=i+1;break
    ident,comm,setup=pk[:3]
    assert comm[:7]==b'\x03vorbis'
    vl=struct.unpack('<I',comm[7:11])[0]; vendor=comm[11:11+vl]
    q=11+vl; n=struct.unpack('<I',comm[q:q+4])[0]; q+=4; cm=[]
    for _ in range(n):
        l=struct.unpack('<I',comm[q:q+4])[0]; cm.append(comm[q+4:q+4+l]); q+=4+l
    # number of samples = last granule
    total=pages[-1][1]
    start=int(a[2]) if len(a)>2 else 0
    end=int(a[3]) if len(a)>3 else total
    cm=[c for c in cm if not c.upper().startswith(b'LOOPDEFS=')]
    cm.append(b'LOOPDEFS=%d,%d'%(start,end)+b' '*PAD)
    nc=b'\x03vorbis'+struct.pack('<I',len(vendor))+vendor+struct.pack('<I',len(cm))
    for c in cm: nc+=struct.pack('<I',len(c))+c
    nc+=b'\x01'
    out=build(0x02,0,ser,0,lace(ident),ident); seq=1
    data=nc+setup; segs=lace(nc)+lace(setup)
    first=True
    while segs:
        part=segs[:255];segs=segs[255:]
        sz=sum(part);d,data=data[:sz],data[sz:]
        last=not segs
        ht=0 if first else 1
        out+=build(ht,0 if last else -1,ser,seq,part,d);seq+=1;first=False
    for ht,gp,s,sq,seg,d in pages[hp:]:
        out+=build(ht,gp,ser,seq,seg,d);seq+=1
    open(dst,'wb').write(out)
    print('LOOPDEFS=%d,%d  headers pages %d -> %d  out %d bytes'%(start,end,hp,seq-(len(pages)-hp),len(out)))
import os
args=sys.argv[1:]
tgt=None
if args and args[-1].startswith('--size='): tgt=int(args.pop().split('=')[1])
PAD=0
if tgt:
    for PAD in range(0,2000):
        main(args)
        if os.path.getsize(args[1])==tgt: break
    else: sys.exit('this size cannot be reached')
else: main(args)
