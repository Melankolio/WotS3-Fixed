"""crashcatch.py: attaches to the running game (32-bit program on 64-bit Windows) and notes each exception.

python crashcatch.py LOG [--exe WayOfTheSamurai3.exe]   (64-bit Python, no library)
Waits for the process, attaches to it as a debugger, then for each exception
(except breakpoints, C++ exceptions 0xE06D7363 and thread names) writes to
LOG: code, EIP, registers, 64 words of the stack (those that fall in .text
are marked with *: probable return addresses). Changes nothing in the game;
each noted exception is handed back to the game. Detaches after 40 exceptions.
"""
import ctypes as C, ctypes.wintypes as W, sys, time, subprocess

k = C.WinDLL('kernel32', use_last_error=True)
k.OpenThread.restype = W.HANDLE
k.OpenProcess.restype = W.HANDLE
k.ContinueDebugEvent.argtypes = [W.DWORD, W.DWORD, W.DWORD]
k.ReadProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t, C.POINTER(C.c_size_t)]
k.Wow64GetThreadContext.argtypes = [W.HANDLE, C.c_void_p]
k.CloseHandle.argtypes = [W.HANDLE]
DBG_CONTINUE, DBG_NOT_HANDLED = 0x10002, 0x80010001
SKIP = {0x80000003, 0x4000001F, 0x80000004, 0x4000001E, 0xE06D7363, 0x406D1388}


class CTX(C.Structure):  # WOW64_CONTEXT
    _fields_ = [('flags', W.DWORD), ('dr', W.DWORD * 6), ('fs', C.c_byte * 112),
                ('seg', W.DWORD * 4),
                ('Edi', W.DWORD), ('Esi', W.DWORD), ('Ebx', W.DWORD), ('Edx', W.DWORD),
                ('Ecx', W.DWORD), ('Eax', W.DWORD), ('Ebp', W.DWORD), ('Eip', W.DWORD),
                ('Cs', W.DWORD), ('EFlags', W.DWORD), ('Esp', W.DWORD), ('Ss', W.DWORD),
                ('ext', C.c_byte * 512)]


def pid_of(exe):
    out = subprocess.run(['tasklist', '/FI', f'IMAGENAME eq {exe}', '/FO', 'CSV', '/NH'],
                         capture_output=True, text=True).stdout
    for l in out.splitlines():
        p = l.split('","')
        if len(p) > 1 and p[0].strip('"').lower() == exe.lower():
            return int(p[1])


def rd(hp, a, n):
    b = C.create_string_buffer(n)
    r = C.c_size_t()
    ok = k.ReadProcessMemory(hp, C.c_void_p(a), b, n, C.byref(r))
    return b.raw[:r.value] if ok else b''


def main():
    log = open(sys.argv[1], 'a', encoding='utf-8')
    exe = sys.argv[sys.argv.index('--exe') + 1] if '--exe' in sys.argv else 'WayOfTheSamurai3.exe'

    def w(s):
        log.write(s + '\n'); log.flush(); print(s, flush=True)

    w(f'== {time.strftime("%Y-%m-%d %H:%M:%S")} waiting for {exe}')
    while not (pid := pid_of(exe)):
        time.sleep(1)
    time.sleep(3)
    if not k.DebugActiveProcess(pid):
        w(f'DebugActiveProcess failed: {C.get_last_error()}'); return
    k.DebugSetProcessKillOnExit(False)
    hp = k.OpenProcess(0x1F0FFF, False, pid)
    w(f'attached to pid {pid}')
    ev = C.create_string_buffer(256)
    n = 0
    while True:
        if not k.WaitForDebugEvent(ev, 1000):
            continue
        code, p, t = C.cast(ev, C.POINTER(W.DWORD))[0:3]
        cont = DBG_CONTINUE
        if code == 1:  # exception
            ex = C.cast(C.addressof(ev) + 16, C.POINTER(W.DWORD))
            xc = ex[0]
            addr = C.cast(C.addressof(ev) + 32, C.POINTER(C.c_uint64))[0]
            npar = ex[6]
            pars = list(C.cast(C.addressof(ev) + 48, C.POINTER(C.c_uint64))[0:min(npar, 4)])
            first = C.cast(C.addressof(ev) + 16 + 152, C.POINTER(W.DWORD))[0]
            if xc not in SKIP:
                cont = DBG_NOT_HANDLED
                n += 1
                ht = k.OpenThread(0x1FFFFF, False, t)
                c = CTX(); c.flags = 0x10007
                k.Wow64GetThreadContext(ht, C.byref(c))
                k.CloseHandle(ht)
                w(f'-- exception {xc:08x} {"1st" if first else "2nd"} chance at {addr:08x} '
                  f'tid {t} params {[hex(x) for x in pars]}')
                w(' '.join(f'{r}={getattr(c, r):08x}' for r in
                           ('Eax', 'Ebx', 'Ecx', 'Edx', 'Esi', 'Edi', 'Ebp', 'Esp', 'Eip')))
                st = rd(hp, c.Esp, 256)
                ws = [int.from_bytes(st[i:i + 4], 'little') for i in range(0, len(st) - 3, 4)]
                w('stack: ' + ' '.join(f'{x:08x}{"*" if 0x401000 <= x < 0x85a000 else ""}' for x in ws))
                code_b = rd(hp, c.Eip - 16, 32)
                w('code [eip-16]: ' + code_b.hex())
                if n >= 40:
                    w('40 exceptions: logging stopped')
        elif code == 5:  # end of the process
            w('end of the process'); break
        k.ContinueDebugEvent(p, t, cont)
        if n >= 40:
            break
    k.DebugActiveProcessStop(pid)
    w('detached')


if __name__ == '__main__':
    main()
