"""Lists the libraries imported by the game program, with the functions of the sound and input ones.
Needs pefile. Program read: the environment variable WOTS3_EXE, otherwise WayOfTheSamurai3.exe in the current folder."""
import os
import pefile
pe=pefile.PE(os.environ.get('WOTS3_EXE','WayOfTheSamurai3.exe'))
for d in pe.DIRECTORY_ENTRY_IMPORT:
    n=d.dll.decode()
    if any(k in n.lower() for k in('xaudio','x3d','dsound','xinput','ole32','winmm','mmdev','dinput')):
        print(n,[ (hex(i.address),i.name.decode() if i.name else i.ordinal) for i in d.imports])
print([d.dll.decode() for d in pe.DIRECTORY_ENTRY_IMPORT])
