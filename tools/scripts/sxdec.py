"""Turns a .sx script of the game into readable text: python sxdec.py FILE.sx
"BAD n" at the end (error output) = n calls whose arguments could not be sorted out. Needs sxtool.py."""
import sys,os,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sxtool
OPS={'eq':'==','ne':'!=','ge':'>=','le':'<=','lt':'<','gt':'>','And':'&&','Or':'||','Add':'+','Sub':'-','Mul':'*','Div':'/','Mod':'%'}
class F:
    def __init__(s): s.recv=[];s.args=[];s.mode=0;s.res=None;s.target=None;s.argc=None
    def lst(s): return s.args if s.mode else s.recv
BAD=[0]
def parse_block(t,a,b):
    stmts=[];st=[];ctx=[];i=a;target=None;argc=None
    while i<b:
        op,v=t[i]
        prev=t[i-1][0] if i>a else None
        if op in (0x20,0x34):
            has=prev not in (0x30,None,0x36,0x54,0x00) if op==0x20 else True
            if has and not st: has=False
            ctx.append((len(st)-1 if has else len(st),has))
        elif op==0x38: st.append(('id',v.decode('latin1')))
        elif op==0x21: st.append(struct.unpack('<i',v)[0])
        elif op==0x24: st.append(('f',struct.unpack('<f',v)[0]))
        elif op==0x22: st.append(('s',v))
        elif op==0x23:
            st.append(('block',parse_block(t,i+1,v))); i=v; continue
        elif op==0x25: argc=struct.unpack('<I',v)[0]
        elif op in (0x50,0x51):
            if ctx: d,has=ctx.pop()
            else: d,has=len(st),False; BAD[0]+=1
            if has: rc=[st[d]]; args=st[d+1:]
            else: rc=[]; args=st[d:]
            del st[d:]
            if op==0x50:
                if argc is not None and len(args)!=argc and argc<50: BAD[0]+=1
                st.append(('call',rc,v.decode('latin1'),args))
            else: st.append(('invoke',rc,args))
            argc=None
        elif op==0x39: target=v.decode('latin1')
        elif op==0x36:
            if st:
                val=st[-1] if len(st)==1 else ('seq',st[:])
                if target: val=('assign',target,val)
                stmts.append(val)
            elif target: stmts.append(('raw','def '+target))
            st=[];ctx=[];target=None
        elif op==0x37:
            stmts.extend(st); st=[]; ctx=[]
        elif op in(0x33,0x53): st.append(('raw','%02x %d'%(op,struct.unpack('<H',v)[0])))
        i+=1
    if target: stmts.append(('unclosed',('seq',st)))
    else: stmts.extend(st)
    return stmts
def r(v):
    if isinstance(v,int): return str(v)
    if v is None: return 'None'
    k=v[0]
    if k=='id': return v[1]
    if k=='f': return '%gf'%v[1]
    if k=='s': return '"%s"'%v[1].replace('\n','\\n').replace('\r','\\r')
    if k=='seq':
        xs=v[1]
        return ' '.join(r(x) for x in xs) if xs else '()'
    if k=='call':
        _,rc,n,a=v
        if n in OPS and len(rc)==1 and len(a)==1: return '(%s %s %s)'%(r(rc[0]),OPS[n],r(a[0]))
        if n=='Not' and len(rc)==1 and not a: return '!'+r(rc[0])
        if n=='Inv' and len(rc)==1 and not a: return '-'+r(rc[0])
        pre=('.'.join(r(x) for x in rc)+'.') if rc else ''
        return '%s%s(%s)'%(pre,n,', '.join(r(x) for x in a))
    if k=='assign': return '%s = %s'%(v[1],r(v[2]))
    if k=='block': return '{...}'
    if k=='invoke': return 'invoke'
    if k=='raw': return '<%s>'%v[1]
    if k=='unclosed': return '<unclosed %s>'%r(v[1])
    return repr(v)
def inline(blk):
    return ' ; '.join(r(s) for s in blk if not(isinstance(s,tuple) and s[0]=='block'))
def emit(stmts,ind,out):
    p='  '*ind
    for s in stmts:
        if isinstance(s,tuple) and s[0]=='invoke' or (isinstance(s,tuple) and s[0]=='assign' and isinstance(s[2],tuple) and s[2][0] in('block','seq') and any(isinstance(x,tuple) and x[0]=='block' for x in (s[2][1] if s[2][0]=='seq' else [s[2]]))):
            pass
        if isinstance(s,tuple) and s[0]=='invoke':
            kind=r(s[1][0]) if s[1] else '?'
            blks=[x[1] for x in s[2] if isinstance(x,tuple) and x[0]=='block']
            if kind=='__if':
                for j in range(0,len(blks),2):
                    if j+1<len(blks):
                        out.append(p+('IF ' if j==0 else 'ELIF ')+inline(blks[j]))
                        emit(blks[j+1],ind+1,out)
                    else:
                        out.append(p+'ELSE'); emit(blks[j],ind+1,out)
                out.append(p+'ENDIF')
            else:
                out.append(p+kind+' '+' '.join(r(x) for x in s[2] if not(isinstance(x,tuple) and x[0]=='block')))
                for b in blks:
                    out.append(p+'{'); emit(b,ind+1,out); out.append(p+'}')
            continue
        if isinstance(s,tuple) and s[0]=='assign':
            val=s[2]; blks=[]
            if isinstance(val,tuple) and val[0]=='seq': blks=[x for x in val[1] if isinstance(x,tuple) and x[0]=='block']
            if isinstance(val,tuple) and val[0]=='block': blks=[val]
            if blks:
                out.append(p+'FUNC %s:'%s[1]); 
                for b in blks: emit(b[1],ind+1,out)
                continue
            if isinstance(val,tuple) and val[0]=='invoke':
                out.append(p+'%s = <invoke>'%s[1]); emit([val],ind+1,out); continue
        if isinstance(s,tuple) and s[0]=='block':
            out.append(p+'{'); emit(s[1],ind+1,out); out.append(p+'}'); continue
        if isinstance(s,tuple) and s[0]=='seq' and any(isinstance(x,tuple) and x[0]=='block' for x in s[1]):
            for x in s[1]:
                if isinstance(x,tuple) and x[0]=='block': emit(x[1],ind,out)
                else: out.append(p+r(x))
            continue
        out.append(p+r(s))
def decompile(path):
    t=sxtool.parse(open(path,'rb').read())
    out=[]; emit(parse_block(t,0,len(t)),0,out); return out
if __name__=='__main__':
    print('\n'.join(decompile(sys.argv[1])))
    if BAD[0]: print('BAD',BAD[0],file=sys.stderr)
