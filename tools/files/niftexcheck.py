"""Finds the meshes of a model that would show without their texture: python niftexcheck.py FILE.nif [...]
Gamebryo 20.3.0.9, PC or PS3; properties inherited from the nodes are followed. Needs nifio.py, in the same folder or in plus/.
NO_TEXTURE: no texturing property; NO_BASE: no base texture; NO_UV: no texture coordinates;
UV_SET_s/n: asks for set s out of n; CONSTANT_UV: the same coordinates everywhere."""
import sys,os,struct,collections
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'plus'))
from nifio import Nif
def load(f):
    n=Nif(open(f,'rb').read()); E=n.E
    def S(i): return n.S[i].decode('latin1') if 0<=i<len(n.S) else None
    info={}
    for k,b in enumerate(n.blocks):
        t=n.tname(k); o=0
        def u(fmt):
            nonlocal o; v=struct.unpack_from(E+fmt,b,o); o+=struct.calcsize(E+fmt); return v
        d={'t':t}
        try:
            if t.startswith('Ni') and not t.endswith('Data') and t not in('NiPixelData','NiSkinInstance','NiSkinPartition','NiTransformInterpolator','NiFloatInterpolator'):
                name,=u('i'); ne,=u('I'); u('%di'%ne); ctl,=u('i'); d['name']=S(name)
            if t in('NiNode','NiLODNode','NiSwitchNode','NiTriStrips','NiTriShape','NiRoom','NiRoomGroup','NiPortal','NiBillboardNode'):
                u('H'); u('3f'); u('9f'); u('f'); np,=u('I'); d['props']=list(u('%di'%np)); u('i')
                if t in('NiNode','NiLODNode','NiSwitchNode','NiRoomGroup','NiRoom','NiBillboardNode'):
                    nc,=u('I'); d['ch']=list(u('%di'%nc))
                    if t=='NiLODNode':
                        ne,=u('I'); u('%di'%ne); u('H'); u('I'); d['lod']=u('i')[0]
                if t in('NiTriStrips','NiTriShape'): d['data']=u('i')[0]
            elif t=='NiTexturingProperty':
                u('H'); tc,=u('I'); hb,=u('B'); d['base']=u('i')[0] if hb else None
            elif t=='NiSourceTexture':
                ext,=u('B'); fn,=u('i'); r,=u('i'); d['ext']=ext; d['file']=S(fn); d['ref']=r
            elif t=='NiMaterialProperty':
                d['raw']=b[o:o+60].hex()
        except Exception as e: d['err']=str(e)
        info[k]=d
    return n,info
def walk(info,k,inh,path,out):
    d=info[k]; props=dict(inh)
    for p in d.get('props',[]):
        if p>=0: props[info[p]['t']]=p
    path=path+[d.get('name') or d['t']]
    for c in d.get('ch',[]):
        if c>=0: walk(info,c,props,path,out)
    if d['t'] in('NiTriStrips','NiTriShape'): out.append((k,path,props))
def gdata(b,E):
    o=0; gid,nv,kf,cf,hv=struct.unpack_from(E+'iHBBB',b,o); o+=9
    if hv: o+=12*nv
    vf,=struct.unpack_from(E+'H',b,o); o+=2
    hn=b[o]; o+=1
    if hn: o+=12*nv
    if hn and vf&0xf000: o+=24*nv
    o+=16; hc=b[o]; o+=1
    cols=None
    if hc: cols=struct.unpack_from(E+'%df'%(4*nv),b,o); o+=16*nv
    nuv=vf&0x3f; uvs=[]
    for i in range(nuv): uvs.append(struct.unpack_from(E+'%df'%(2*nv),b,o)); o+=8*nv
    return nv,nuv,cols,uvs

def check(f):
    """[(block, reason, path)] of the meshes with a problem"""
    n,info=load(f); E=n.E; out=[]; walk(info,0,{},[],out); bad=[]
    for g,path,pr in out:
        p='/'.join(x for x in path if x); tp=pr.get('NiTexturingProperty')
        if tp is None: bad.append((g,'NO_TEXTURE',p)); continue
        bb=info[tp].get('base')
        if bb is None or bb<0: bad.append((g,'NO_BASE',p)); continue
        b=n.blocks[tp]; o=4; ne=struct.unpack_from(E+'I',b,o)[0]; o+=4+4*ne+4+6+1; src,tf=struct.unpack_from(E+'iH',b,o)
        nv,nuv,cols,uvs=gdata(n.blocks[info[g]['data']],E); s=tf&0xff
        if nuv==0: bad.append((g,'NO_UV',p))
        elif s>=nuv: bad.append((g,'UV_SET_%d/%d'%(s,nuv),p))
        else:
            u=uvs[s]
            if max(u[0::2])-min(u[0::2])<1e-4 and max(u[1::2])-min(u[1::2])<1e-4: bad.append((g,'CONSTANT_UV',p))
    return bad
if __name__=='__main__':
    for f in sys.argv[1:]:
        for g,why,p in check(f): print(os.path.basename(f),g,why,p[-100:])
