"""One entry of an AsPackFile (NPC scripts): 13 tables of records, code in u16, texts. parse(little-endian bytes) -> dict.
  python asdump.py AsPackFile.l ENTRY       tables and texts. Needs asconv.py."""
import sys,struct
import os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import asconv
def parse(b):
    nt,u,x,a,c=struct.unpack_from('<HHIII',b,0)
    tabs=[]
    for k in range(nt):
        off,cnt,u2=struct.unpack_from('<IHH',b,16+k*16)
        recs=[struct.unpack_from('<BBHHHI',b,off+j*12) for j in range(cnt)]
        tabs.append((off,cnt,u2,recs))
    code=struct.unpack_from('<%dH'%((c-a)//2),b,a)
    t=b[c:]; N=struct.unpack_from('<H',t,0)[0]; e=4+4*(N+3)
    hdr=struct.unpack_from('<%dI'%(N+3),t,4); S=[]
    for o in hdr[3:]:
        s=e+o; f=s
        while t[f:f+2]!=b'\0\0': f+=2
        S.append(t[s:f].decode('utf-16-le'))
    return dict(nt=nt,u=u,x=x,a=a,c=c,tabs=tabs,code=code,S=S,thdr=hdr[:3],traw=t[2:4])

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    r = parse(asconv.load(sys.argv[1], '<')[sys.argv[2]])
    print('a', r['a'], 'c', r['c'], 'code', len(r['code']), 'words')
    for k, (off, cnt, u2, recs) in enumerate(r['tabs']):
        print('T%d' % k, off, cnt, recs[:4])
    for i, s in enumerate(r['S']):
        print(i, repr(s))
