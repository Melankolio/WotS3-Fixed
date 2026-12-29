"""Disassembles parts of the game program, by virtual address.

  python x86dis.py VA [VA...]        from each address to the first ret
Needs capstone and pefile (pip install capstone pefile).
Program read: the environment variable WOTS3_EXE, otherwise WayOfTheSamurai3.exe in the current folder.
As a module: read(va, n), va2off(va), dis(va), rng(va, n) = n bytes without stopping at a ret.
Do not name a script dis.py in this folder: it would hide the standard library module.
"""
import sys,os
import pefile, capstone
EXE=os.environ.get('WOTS3_EXE','WayOfTheSamurai3.exe')
pe=pefile.PE(EXE); base=pe.OPTIONAL_HEADER.ImageBase
data=open(EXE,'rb').read()
def va2off(va):
    rva=va-base
    for s in pe.sections:
        if s.VirtualAddress<=rva<s.VirtualAddress+max(s.Misc_VirtualSize,s.SizeOfRawData): return rva-s.VirtualAddress+s.PointerToRawData
    raise ValueError(hex(va))
def read(va,n): o=va2off(va); return data[o:o+n]
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
def strat(va):
    """the text at this address, if there is one, as a comment"""
    try:
        b=read(va,64); e=b.split(b'\0')[0]
        if len(e)>=3 and all(32<=c<127 for c in e): return ' ; "%s"'%e.decode()
    except Exception: pass
    return ''
def dis(va,maxbytes=400,stop_ret=True):
    code=read(va,maxbytes)
    for i in md.disasm(code,va):
        s=''
        if i.mnemonic in('push','mov') and i.op_str.count('0x')==1:
            try:
                v=int(i.op_str.split('0x')[-1].rstrip(']'),16)
                if 0x400000<v<0x1000000: s=strat(v)
            except Exception: pass
        print(f'{i.address:08x}  {i.mnemonic:6} {i.op_str}{s}')
        if stop_ret and i.mnemonic in('ret',): break
if __name__=='__main__':
    for a in sys.argv[1:]:
        print('====',a); dis(int(a,16))

def rng(a,n):
    print('====',hex(a))
    for i in md.disasm(read(a,n),a):
        s=''
        if i.op_str.count('0x')>=1:
            try:
                v=int(i.op_str.split('0x')[-1].rstrip(']'),16)
                if 0x400000<v<0x1000000: s=strat(v)
            except Exception: pass
        print(f'{i.address:08x}  {i.mnemonic:6} {i.op_str}{s}')
