"""culltrace.py: trace of the D3D9 calls of two frames (face culling, targets, viewports), made for the shadow pass.

python -I culltrace.py LOG [--poke 0xADDR=HH ...] [--frames 2] [--minutes 20]
(64-bit Python, no library; game closed; Steam open)
Starts the game under a debugger: the environment variable WOTS3_EXE, otherwise WayOfTheSamurai3.exe in the current
folder (steam_appid.txt is written next to it for the run, then removed). --poke writes a byte into the loaded
program at start (before anything runs; e.g. --poke 0x5fd7c0=20).
Nothing is set before F11 (game in the foreground): then int3 on the known call sites of Draw*Primitive to read the
device (this), then int3 on the entry of the device methods in d3d9.dll (vtable read in memory): BeginScene,
EndScene, Present, SetRenderTarget, SetDepthStencilSurface, Clear, SetViewport, SetRenderState, DrawPrimitive,
DrawIndexedPrimitive, SetVertexShader, SetPixelShader. Records FRAMES frames (after the first Present; the partial
frame before it is kept), restores the bytes and detaches (the game goes on).
Log: events in order; consecutive draws with the same state are grouped (count, triangles);
states noted: CULLMODE (with probable return addresses in the program), Z*, ALPHABLEND, COLORWRITE, DEPTHBIAS,
SLOPESCALEDEPTHBIAS; totals per viewport (width x height) and culling mode.
"""
import ctypes as C, ctypes.wintypes as W, os, sys, time, struct, collections

EXE = os.path.abspath(os.environ.get('WOTS3_EXE', 'WayOfTheSamurai3.exe')); GAME = os.path.dirname(EXE)
DRAWSITES = [0x7eb10c, 0x7eb7fd, 0x7eba9a, 0x7ebdf1, 0x7ec102, 0x82c1e5, 0x82c590, 0x7ebad9, 0x7ebe30,
             0x74e7b0, 0x74e7e8, 0x74e863, 0x69235f, 0x6923bf, 0x69241f]   # call reg (pattern mov r,[r+0x148/0x144])
METH = {0xa4: 'BeginScene', 0xa8: 'EndScene', 0x44: 'Present', 0x94: 'SetRenderTarget', 0x9c: 'SetDepthStencil',
        0xac: 'Clear', 0xbc: 'SetViewport', 0xe4: 'SetRenderState', 0x144: 'DrawPrimitive',
        0x148: 'DrawIndexedPrimitive', 0x170: 'SetVertexShader', 0x1ac: 'SetPixelShader'}
RS = {22: 'CULLMODE', 7: 'ZENABLE', 14: 'ZWRITEENABLE', 23: 'ZFUNC', 27: 'ALPHABLENDENABLE', 15: 'ALPHATESTENABLE',
      168: 'COLORWRITEENABLE', 195: 'DEPTHBIAS', 175: 'SLOPESCALEDEPTHBIAS'}
CULL = {1: 'NONE', 2: 'CW', 3: 'CCW'}
FLOATRS = {195, 175}

k = C.WinDLL('kernel32', use_last_error=True)
u = C.WinDLL('user32', use_last_error=True)
u.GetForegroundWindow.restype = W.HWND
u.GetWindowThreadProcessId.argtypes = [W.HWND, C.POINTER(W.DWORD)]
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
VK_F11 = 0x7A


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


def f32(x): return struct.unpack('<f', struct.pack('<I', x))[0]


def main():
    a = sys.argv[1:]
    logp = a.pop(0); pokes = []; frames = 2; minutes = 20
    while a:
        o = a.pop(0)
        if o == '--poke':
            ad, v = a.pop(0).split('='); pokes.append((int(ad, 16), int(v, 16)))
        elif o == '--frames': frames = int(a.pop(0))
        elif o == '--minutes': minutes = float(a.pop(0))
    log = open(logp, 'w', encoding='utf-8')
    limit = time.time() + minutes * 60

    def w(s, show=True):
        log.write(s + '\n'); log.flush()
        if show: print(s, flush=True)

    appid = os.path.join(GAME, 'steam_appid.txt')
    made = not os.path.exists(appid)
    if made: open(appid, 'w').write('427510')
    si = SI(); si.cb = C.sizeof(SI); pi = PI()
    exe = EXE
    if not k.CreateProcessW(exe, None, None, None, False, 2, None, GAME, C.byref(si), C.byref(pi)):
        w(f'CreateProcess failed: {C.get_last_error()}'); return
    k.DebugSetProcessKillOnExit(False)
    hp = pi.hp
    w(f'== {time.strftime("%H:%M:%S")} pid {pi.pid} pokes {[(hex(x), hex(y)) for x, y in pokes]}')

    def rd(ad, n):
        b = C.create_string_buffer(n); r = C.c_size_t()
        k.ReadProcessMemory(hp, C.c_void_p(ad), b, n, C.byref(r)); return b.raw[:r.value]

    def rd32(ad): return int.from_bytes(rd(ad, 4).ljust(4, b'\0'), 'little')

    def wr(ad, data):
        old = W.DWORD(); r = C.c_size_t()
        k.VirtualProtectEx(hp, C.c_void_p(ad), len(data), 0x40, C.byref(old))
        k.WriteProcessMemory(hp, C.c_void_p(ad), data, len(data), C.byref(r))
        k.VirtualProtectEx(hp, C.c_void_p(ad), len(data), old.value, C.byref(old))
        k.FlushInstructionCache(hp, C.c_void_p(ad), len(data))

    orig = {}          # address -> original byte
    kind = {}          # address -> 'site' | name of the method
    rearm = {}         # tid -> address
    def arm(ad, kd):
        if ad in orig: kind[ad] = kd; return
        b = rd(ad, 1)
        if b and b != b'\xcc': orig[ad] = b; kind[ad] = kd; wr(ad, b'\xcc'); ever.add(ad)
    def disarm(ad):
        if ad in orig: wr(ad, orig.pop(ad)); kind.pop(ad, None)

    phase = 0          # 0 waiting for F11, 1 looking for the device, 3 recording, 4 done, 5 detaching
    dev = None; nbegin = 0; armed_meth = {}; npres = [0]; ever = set()
    st = {'rt0': 0, 'vp': (0, 0), 'ps': 0, 'vs': 0, 'ds': 0}; rs = {}
    run = None          # (key, count, triangles)
    totals = collections.Counter()
    def flush_run():
        nonlocal run
        if run:
            key, n, p = run
            w(f'    draw x{n:<4} tri {p:<7} cull {key[0]:<4} vp {key[1][0]}x{key[1][1]} rt {key[2]:x} ds {key[3]:x} ps {key[4]:x} vs {key[5]:x}', False)
            totals[(key[1], key[0])] += p
            run = None
    def callers(sp, n=6):
        """Probable return addresses in the program (96 words of the stack are scanned, the bytes before must be a call)."""
        out = []; blk = rd(sp, 384)
        for i in range(0, len(blk) - 3, 4):
            x = int.from_bytes(blk[i:i + 4], 'little')
            if 0x401000 <= x < 0x85a000:
                pre = rd(x - 6, 6)
                if len(pre) == 6 and (pre[1] == 0xe8 or (pre[4] == 0xff and 0xd0 <= pre[5] <= 0xd7)
                                      or (pre[3] == 0xff and (pre[4] >> 3) & 7 == 2) or (pre[0] == 0xff and (pre[1] >> 3) & 7 == 2)):
                    out.append(x)
                    if len(out) >= n: break
        return out
    def event(name, c):
        nonlocal run, nbegin, phase
        sp = c.Esp; arg = lambda i: rd32(sp + 4 + 4 * i)   # i=0: this
        if arg(0) != dev: return
        if name in ('DrawIndexedPrimitive', 'DrawPrimitive'):
            prims = arg(6) if name == 'DrawIndexedPrimitive' else arg(3)
            key = (CULL.get(rs.get(22), str(rs.get(22))), st['vp'], st['rt0'], st['ds'], st['ps'], st['vs'])
            if run and run[0] == key: run = (key, run[1] + 1, run[2] + prims)
            else: flush_run(); run = (key, 1, prims)
            return
        if name == 'SetPixelShader': st['ps'] = arg(1); return
        if name == 'SetVertexShader': st['vs'] = arg(1); return
        if name == 'SetRenderState':
            s, v = arg(1), arg(2)
            if s in RS and rs.get(s) != v:
                flush_run(); rs[s] = v
                vv = f'{f32(v):g}' if s in FLOATRS else (CULL.get(v, v) if s == 22 else f'{v:#x}')
                w(f'  RS {RS[s]} = {vv}' + (' <- ' + ' '.join(f'{x:x}' for x in callers(sp)) if s == 22 else ''), False)
            else: rs[s] = v
            return
        flush_run()
        if name == 'SetViewport':
            p = arg(1); x, y, ww, hh = struct.unpack('<4I', rd(p, 16)); st['vp'] = (ww, hh)
            w(f'  SetViewport {x},{y} {ww}x{hh}', False)
        elif name == 'SetRenderTarget':
            if arg(1) == 0: st['rt0'] = arg(2)
            w(f'  SetRenderTarget[{arg(1)}] = {arg(2):x}', False)
        elif name == 'SetDepthStencil':
            st['ds'] = arg(1); w(f'  SetDepthStencil = {arg(1):x}', False)
        elif name == 'Clear':
            w(f'  Clear flags {arg(3):x} color {arg(4):08x} z {f32(arg(5)):g}', False)
        elif name == 'Present':
            npres[0] += 1
            w(f'== Present {npres[0]}' + (' (start of frame 1)' if npres[0] == 1 else ''))
            if npres[0] > frames: phase = 4
        elif name == 'BeginScene':
            nbegin += 1; w(f'  BeginScene {nbegin}', False)
            if nbegin > 40 * frames: w('== 40 BeginScene per frame without Present: stopped'); phase = 4
        else:
            w(f'  {name}', False)

    ev = C.create_string_buffer(256)
    t0 = time.time(); code = 0; poked = False
    u.GetAsyncKeyState(VK_F11)
    while True:
        if time.time() > limit: w('time limit reached'); break
        if phase == 0:
            if u.GetAsyncKeyState(VK_F11) & 0x8000:
                h = u.GetForegroundWindow(); fp = W.DWORD(); u.GetWindowThreadProcessId(h, C.byref(fp))
                if fp.value == pi.pid:
                    for s_ in DRAWSITES:
                        b = rd(s_, 2)
                        if b[:1] == b'\xff' and 0xd0 <= b[1] <= 0xd7: arm(s_, 'site')
                    phase = 1; w(f'{time.time() - t0:7.1f}s F11: looking for the device ({len(orig)} sites)')
        if phase == 4:
            flush_run()
            for ad in list(orig): disarm(ad)
            w('== end of the recording')
            tot = collections.defaultdict(collections.Counter)
            for (vp, cu), p in totals.items(): tot[vp][cu] += p
            for vp, cc in sorted(tot.items(), key=lambda x: -sum(x[1].values())):
                w(f'total vp {vp[0]}x{vp[1]}: ' + ', '.join(f'{cu} {p} tri' for cu, p in cc.most_common()))
            phase = 5
        if not k.WaitForDebugEvent(ev, 50): continue
        code, p, t = C.cast(ev, C.POINTER(W.DWORD))[0:3]
        cont = DBG_CONTINUE
        if code == 3 and not poked:
            poked = True
            for ad, v in pokes:
                o = rd(ad, 1); wr(ad, bytes([v])); w(f'poke {ad:#x}: {o.hex()} -> {v:02x} (read back {rd(ad, 1).hex()})')
        elif code == 1:
            xc = C.cast(C.addressof(ev) + 16, C.POINTER(W.DWORD))[0]
            addr = C.cast(C.addressof(ev) + 32, C.POINTER(C.c_uint64))[0]
            if xc in BP and addr in orig:
                ht = k.OpenThread(0x1FFFFF, False, t)
                c = CTX(); c.flags = 0x10007; k.Wow64GetThreadContext(ht, C.byref(c))
                kd = kind[addr]
                if kd == 'site' and phase == 1:
                    this = rd32(c.Esp); vt = rd32(this); fn = rd32(vt + 0x148)
                    if fn and not (0x400000 <= fn < 0xa00000):
                        dev = this
                        for s_ in DRAWSITES:
                            if s_ != addr: disarm(s_)
                        for off, nm in METH.items():
                            fa = rd32(vt + off); arm(fa, nm); armed_meth[nm] = fa
                        w(f'device {dev:x} vtable {vt:x}: ' + ' '.join(f'{n}={a_:x}' for n, a_ in armed_meth.items()))
                        phase = 3
                elif kd != 'site' and phase == 3:
                    event(kd, c)
                wr(addr, orig[addr])
                c.Eip = addr; c.EFlags |= 0x100
                k.Wow64SetThreadContext(ht, C.byref(c)); k.CloseHandle(ht)
                rearm[t] = addr
                if kd == 'site' and phase >= 2: orig.pop(addr, None); kind.pop(addr, None); rearm.pop(t)
            elif xc in SS and t in rearm:
                ad = rearm.pop(t)
                if ad in orig and phase in (1, 2, 3): wr(ad, b'\xcc')
                elif ad in orig: wr(ad, orig.pop(ad)); kind.pop(ad, None)
            elif xc in BP and addr in ever:          # int3 already removed, hit by another thread: run the instruction again
                ht = k.OpenThread(0x1FFFFF, False, t)
                c = CTX(); c.flags = 0x10007; k.Wow64GetThreadContext(ht, C.byref(c))
                c.Eip = addr; k.Wow64SetThreadContext(ht, C.byref(c)); k.CloseHandle(ht)
            elif xc in BP or xc in SS:
                pass
            else:
                cont = DBG_NOT_HANDLED
        elif code == 5:
            w(f'end of the process, code {C.cast(C.addressof(ev) + 16, C.POINTER(W.DWORD))[0]:#x}'); break
        k.ContinueDebugEvent(p, t, cont)
        if phase == 5 and not rearm:
            k.DebugActiveProcessStop(pi.pid); w('detached (the game goes on)'); break
    if code != 5 and phase != 5:
        for ad, b in list(orig.items()): wr(ad, b)
        k.DebugActiveProcessStop(pi.pid); w('detached')
    if made:
        try: os.remove(appid)
        except OSError: pass


if __name__ == '__main__':
    main()
