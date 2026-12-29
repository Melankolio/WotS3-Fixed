"""d3dtrace.py: starts the game under a debugger and notes the creation of D3D9 surfaces (textures, targets, depth).

python d3dtrace.py LOG [seconds=600]   (64-bit Python, no library; game closed; Steam open)
Program started: the environment variable WOTS3_EXE, otherwise WayOfTheSamurai3.exe in the current folder
(steam_appid.txt is written next to it for the run, then removed). Puts an int3 on each `call reg` site of the
device vtable (CreateTexture +0x5c, CreateRenderTarget +0x70, CreateDepthStencilSurface +0x74; sites found by
pattern, some belong to other objects: the log shows everything), and on the entry of 0x5ff1e0 (creation of the
shadow map). For each call: site, 9 words of the stack (this, width, height, ...), then the return code (eax) at the
next instruction. Changes nothing else; stops when the game ends or when the time is up (bytes restored, detached).
"""
import ctypes as C, ctypes.wintypes as W, os, sys, time

EXE = os.path.abspath(os.environ.get('WOTS3_EXE', 'WayOfTheSamurai3.exe')); GAME = os.path.dirname(EXE)
SITES = {  # site of the call reg -> supposed method
    0x69e806: 'CreateTexture', 0x6f5e89: 'CreateTexture', 0x7c483e: 'CreateTexture', 0x7c496e: 'CreateTexture',
    0x7c4c46: 'CreateTexture', 0x7c50ce: 'CreateTexture', 0x7c527c: 'CreateTexture', 0x7c53b0: 'CreateTexture',
    0x7c5760: 'CreateTexture', 0x7c608e: 'CreateTexture', 0x7c78ca: 'CreateTexture', 0x7ca24a: 'CreateTexture',
    0x7f23c8: 'CreateTexture', 0x804235: 'CreateTexture', 0x8044b8: 'CreateTexture', 0x808442: 'CreateTexture',
    0x808899: 'CreateTexture', 0x8088cc: 'CreateTexture', 0x808924: 'CreateTexture',
    0x669aaa: 'CreateRenderTarget',
    0x6964d6: 'CreateDepthStencil', 0x697156: 'CreateDepthStencil', 0x6d91d6: 'CreateDepthStencil',
    0x6dafd6: 'CreateDepthStencil', 0x6db9d5: 'CreateDepthStencil', 0x708656: 'CreateDepthStencil',
    0x7f333c: 'CreateDepthStencil', 0x7f3a5e: 'CreateDepthStencil',
}
MARKS = {0x5ff1e0: 'shadow 0x5ff1e0'}

k = C.WinDLL('kernel32', use_last_error=True)
k.OpenThread.restype = W.HANDLE
k.ContinueDebugEvent.argtypes = [W.DWORD, W.DWORD, W.DWORD]
k.ReadProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t, C.POINTER(C.c_size_t)]
k.WriteProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t, C.POINTER(C.c_size_t)]
k.VirtualProtectEx.argtypes = [W.HANDLE, C.c_void_p, C.c_size_t, W.DWORD, C.POINTER(W.DWORD)]
k.FlushInstructionCache.argtypes = [W.HANDLE, C.c_void_p, C.c_size_t]
k.Wow64GetThreadContext.argtypes = [W.HANDLE, C.c_void_p]
k.Wow64SetThreadContext.argtypes = [W.HANDLE, C.c_void_p]
k.CloseHandle.argtypes = [W.HANDLE]
DBG_CONTINUE, DBG_NOT_HANDLED = 0x10002, 0x80010001
BP = (0x80000003, 0x4000001F); SS = (0x80000004, 0x4000001E)


class CTX(C.Structure):  # WOW64_CONTEXT
    _fields_ = [('flags', W.DWORD), ('dr', W.DWORD * 6), ('fs', C.c_byte * 112), ('seg', W.DWORD * 4),
                ('Edi', W.DWORD), ('Esi', W.DWORD), ('Ebx', W.DWORD), ('Edx', W.DWORD), ('Ecx', W.DWORD), ('Eax', W.DWORD),
                ('Ebp', W.DWORD), ('Eip', W.DWORD), ('Cs', W.DWORD), ('EFlags', W.DWORD), ('Esp', W.DWORD), ('Ss', W.DWORD),
                ('ext', C.c_byte * 512)]


class SI(C.Structure):
    _fields_ = [('cb', W.DWORD), ('r', C.c_void_p * 2), ('t', C.c_void_p), ('d', W.DWORD * 8), ('f', W.WORD * 2),
                ('r2', C.c_void_p), ('h', W.HANDLE * 3)]


class PI(C.Structure):
    _fields_ = [('hp', W.HANDLE), ('ht', W.HANDLE), ('pid', W.DWORD), ('tid', W.DWORD)]


def main():
    log = open(sys.argv[1], 'w', encoding='utf-8')
    limit = time.time() + (int(sys.argv[2]) if len(sys.argv) > 2 else 600)

    def w(s):
        log.write(s + '\n'); log.flush(); print(s, flush=True)

    appid = os.path.join(GAME, 'steam_appid.txt')
    made = not os.path.exists(appid)
    if made: open(appid, 'w').write('427510')
    si = SI(); si.cb = C.sizeof(SI); pi = PI()
    exe = EXE
    if not k.CreateProcessW(exe, None, None, None, False, 2, None, GAME, C.byref(si), C.byref(pi)):  # DEBUG_ONLY_THIS_PROCESS
        w(f'CreateProcess failed: {C.get_last_error()}'); return
    k.DebugSetProcessKillOnExit(False)
    hp = pi.hp
    w(f'== {time.strftime("%H:%M:%S")} pid {pi.pid}')

    def rd(a, n):
        b = C.create_string_buffer(n); r = C.c_size_t()
        k.ReadProcessMemory(hp, C.c_void_p(a), b, n, C.byref(r)); return b.raw[:r.value]

    def wr(a, data):
        old = W.DWORD(); r = C.c_size_t()
        k.VirtualProtectEx(hp, C.c_void_p(a), len(data), 0x40, C.byref(old))
        k.WriteProcessMemory(hp, C.c_void_p(a), data, len(data), C.byref(r))
        k.VirtualProtectEx(hp, C.c_void_p(a), len(data), old.value, C.byref(old))
        k.FlushInstructionCache(hp, C.c_void_p(a), len(data))

    orig = {}      # address -> original byte (int3 set)
    ret = {}       # return address -> [(tid, text)]
    rearm = {}     # tid -> address to set again after the single step

    def arm(a):
        if a in orig: return
        b = rd(a, 1)
        if b and b != b'\xcc':
            orig[a] = b; wr(a, b'\xcc')

    armed = False
    ev = C.create_string_buffer(256)
    t0 = time.time()
    while True:
        if time.time() > limit:
            w('time limit reached'); break
        if not k.WaitForDebugEvent(ev, 500): continue
        code, p, t = C.cast(ev, C.POINTER(W.DWORD))[0:3]
        cont = DBG_CONTINUE
        if code == 3 and not armed:  # process creation: modules mapped
            armed = True
            for a in list(SITES) + list(MARKS):
                b = rd(a, 2)
                if a in SITES and not (b[:1] == b'\xff' and 0xd0 <= b[1] <= 0xd7):
                    w(f'site {a:#x} unexpected ({b.hex()}): skipped'); continue
                arm(a)
            w(f'{len(orig)} breakpoints')
        elif code == 1:
            xc = C.cast(C.addressof(ev) + 16, C.POINTER(W.DWORD))[0]
            addr = C.cast(C.addressof(ev) + 32, C.POINTER(C.c_uint64))[0]
            if xc in BP and addr in orig:
                ht = k.OpenThread(0x1FFFFF, False, t)
                c = CTX(); c.flags = 0x10007; k.Wow64GetThreadContext(ht, C.byref(c))
                dt = time.time() - t0
                if addr in SITES:
                    s = rd(c.Esp, 36); a9 = [int.from_bytes(s[i:i + 4], 'little') for i in range(0, 36, 4)]
                    txt = f'{dt:7.1f}s {SITES[addr]:18} {addr:#x} stack ' + ' '.join(f'{x:x}' for x in a9)
                    ret.setdefault(addr + 2, []).append((t, txt)); arm(addr + 2)
                elif addr in MARKS:
                    w(f'{dt:7.1f}s -- {MARKS[addr]} (ShadowDetail is read next)')
                if addr in ret:
                    lst = ret[addr]
                    for i, (tt, txt) in enumerate(lst):
                        if tt == t:
                            w(f'{txt} -> eax {c.Eax:08x}'); del lst[i]; break
                wr(addr, orig[addr])
                c.Eip = addr; c.EFlags |= 0x100
                k.Wow64SetThreadContext(ht, C.byref(c)); k.CloseHandle(ht)
                rearm[t] = addr
            elif xc in SS and t in rearm:
                a = rearm.pop(t)
                if a in SITES or a in MARKS or ret.get(a):
                    wr(a, b'\xcc')
                else:
                    orig.pop(a, None)
            elif xc in BP or xc in SS:
                pass
            else:
                cont = DBG_NOT_HANDLED
                first = C.cast(C.addressof(ev) + 16 + 152, C.POINTER(W.DWORD))[0]
                if xc not in (0xE06D7363, 0x406D1388):
                    w(f'{time.time() - t0:7.1f}s exception {xc:08x} at {addr:08x} tid {t} {"1st" if first else "2nd"} chance')
        elif code == 5:
            w(f'end of the process, code {C.cast(C.addressof(ev) + 16, C.POINTER(W.DWORD))[0]:#x}'); break
        k.ContinueDebugEvent(p, t, cont)
    if code != 5:
        for a, b in orig.items(): wr(a, b)
        k.DebugActiveProcessStop(pi.pid); w('detached')
    if made:
        try: os.remove(appid)
        except OSError: pass


if __name__ == '__main__':
    main()
