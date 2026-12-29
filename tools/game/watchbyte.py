"""watchbyte.py: who writes to a given address of the game? Hardware write breakpoint (DR0) on the running game.

python -I watchbyte.py ADDR [HEX_VALUE] [seconds=20] [hits=8]   (64-bit Python, no library; game running)
Attaches, writes HEX_VALUE (1 byte, '-' for none) to ADDR if given, sets DR0 = ADDR (write, 1 byte) on all threads
(and on new ones), then notes for each write: thread, EIP (next instruction), value, probable return addresses.
Detaches after HITS writes or when the time is up (DR set back to 0). The game pauses when it loses the focus: keep
it in the foreground.
"""
import ctypes as C, ctypes.wintypes as W, sys, time, subprocess

k = C.WinDLL('kernel32', use_last_error=True)
k.OpenThread.restype = W.HANDLE
k.ContinueDebugEvent.argtypes = [W.DWORD, W.DWORD, W.DWORD]
k.ReadProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t, C.POINTER(C.c_size_t)]
k.WriteProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t, C.POINTER(C.c_size_t)]
k.Wow64GetThreadContext.argtypes = [W.HANDLE, C.c_void_p]
k.Wow64SetThreadContext.argtypes = [W.HANDLE, C.c_void_p]
k.CloseHandle.argtypes = [W.HANDLE]
k.OpenProcess.restype = W.HANDLE
DBG_CONTINUE, DBG_NOT_HANDLED = 0x10002, 0x80010001


class CTX(C.Structure):  # WOW64_CONTEXT
    _fields_ = [('flags', W.DWORD), ('dr', W.DWORD * 6), ('fs', C.c_byte * 112), ('seg', W.DWORD * 4),
                ('Edi', W.DWORD), ('Esi', W.DWORD), ('Ebx', W.DWORD), ('Edx', W.DWORD), ('Ecx', W.DWORD), ('Eax', W.DWORD),
                ('Ebp', W.DWORD), ('Eip', W.DWORD), ('Cs', W.DWORD), ('EFlags', W.DWORD), ('Esp', W.DWORD), ('Ss', W.DWORD),
                ('ext', C.c_byte * 512)]


def pid_of(exe='WayOfTheSamurai3.exe'):
    out = subprocess.run(['tasklist', '/FI', f'IMAGENAME eq {exe}', '/FO', 'CSV', '/NH'], capture_output=True, text=True).stdout
    for l in out.splitlines():
        p = l.split('","')
        if len(p) > 1 and p[0].strip('"').lower() == exe.lower(): return int(p[1])


def main():
    addr = int(sys.argv[1], 16)
    val = int(sys.argv[2], 16) if len(sys.argv) > 2 and sys.argv[2] != '-' else None
    dur = float(sys.argv[3]) if len(sys.argv) > 3 else 20
    maxhits = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    pid = pid_of()
    if not pid: print('game not found'); return
    if not k.DebugActiveProcess(pid): print(f'DebugActiveProcess failed {C.get_last_error()}'); return
    k.DebugSetProcessKillOnExit(False)
    hp = k.OpenProcess(0x1F0FFF, False, pid)

    def rd(a, n):
        b = C.create_string_buffer(n); r = C.c_size_t()
        k.ReadProcessMemory(hp, C.c_void_p(a), b, n, C.byref(r)); return b.raw[:r.value]

    def setdr(t, on):
        h = k.OpenThread(0x1FFFFF, False, t); k.SuspendThread(h)
        c = CTX(); c.flags = 0x10010; k.Wow64GetThreadContext(h, C.byref(c))   # CONTEXT_DEBUG_REGISTERS
        c.dr[0] = addr if on else 0
        c.dr[5] = (c.dr[5] & ~0xF0003) | ((0x1 | (0b01 << 16)) if on else 0)   # L0, R/W0 = write, LEN0 = 1
        k.Wow64SetThreadContext(h, C.byref(c)); k.ResumeThread(h); k.CloseHandle(h)

    threads = set(); hits = 0; t0 = time.time(); ev = C.create_string_buffer(256); done = False
    while True:
        if not k.WaitForDebugEvent(ev, 100):
            if time.time() - t0 > dur: print('time limit reached'); break
            continue
        code, p, t = C.cast(ev, C.POINTER(W.DWORD))[0:3]
        cont = DBG_CONTINUE
        if code in (2, 3):                     # new thread / process (first event: existing threads)
            threads.add(t); setdr(t, True)
        elif code == 4: threads.discard(t)
        elif code == 1:
            xc = C.cast(C.addressof(ev) + 16, C.POINTER(W.DWORD))[0]
            if xc == 0x80000003 and val is not None and not done:   # int3 of the attachment: all threads are known
                b = C.create_string_buffer(bytes([val])); r = C.c_size_t()
                print(f'{addr:#x}: {rd(addr, 1).hex()} -> {val:02x}')
                k.WriteProcessMemory(hp, C.c_void_p(addr), b, 1, C.byref(r)); done = True
            elif xc in (0x80000004, 0x4000001E):
                h = k.OpenThread(0x1FFFFF, False, t)
                c = CTX(); c.flags = 0x10017; k.Wow64GetThreadContext(h, C.byref(c))
                if c.dr[4] & 1:
                    hits += 1
                    st = rd(c.Esp, 256); rets = []
                    for i in range(0, len(st) - 3, 4):
                        x = int.from_bytes(st[i:i + 4], 'little')
                        if 0x401000 <= x < 0x85a000 and rd(x - 5, 1) == b'\xe8': rets.append(f'{x:x}')
                    print(f'{time.time() - t0:6.1f}s thread {t} EIP {c.Eip:x} value {rd(addr, 1).hex()} returns {" ".join(rets[:6])}', flush=True)
                    c.dr[4] = 0; k.Wow64SetThreadContext(h, C.byref(c))
                k.CloseHandle(h)
            elif xc not in (0x80000003, 0x4000001F):
                cont = DBG_NOT_HANDLED
        elif code == 5: print('end of the process'); break
        k.ContinueDebugEvent(p, t, cont)
        if hits >= maxhits or time.time() - t0 > dur: break
    for t in threads:
        try: setdr(t, False)
        except Exception: pass
    k.DebugActiveProcessStop(pid); print(f'detached ({hits} writes)')


if __name__ == '__main__':
    main()
