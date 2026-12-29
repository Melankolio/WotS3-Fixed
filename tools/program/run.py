"""Disassembles ranges of the game program: python run.py VA:LENGTH [VA:LENGTH...], both in hexadecimal (588390:50).
Program read: see x86dis.py."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import x86dis
for a in sys.argv[1:]:
    x,n=a.split(':'); x86dis.rng(int(x,16),int(n,16))
