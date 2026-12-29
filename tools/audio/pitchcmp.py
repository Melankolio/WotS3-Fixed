# Measures the pitch difference between a recording and a reference sound, by comparing their spectra (80 to 5000 Hz,
# logarithmic scale). The last lines test the ratios of a 44.1 / 48 kHz mix-up (2^0.1222 = 48000 / 44100).
# Usage: python pitchcmp.py RECORDING REFERENCE   (needs numpy and soundfile)
import sys
import numpy as np, soundfile as sf
rec,fr=sf.read(sys.argv[1]); ref,fs=sf.read(sys.argv[2])
print('rec',fr,rec.shape,'ref',fs,ref.shape)
m=lambda x: x.mean(1) if x.ndim>1 else x
rec,ref=m(rec),m(ref)
def logspec(x,sr,N=16384,hop=4096):
    w=np.hanning(N); S=np.zeros(N//2+1)
    for i in range(0,len(x)-N,hop): S+=np.abs(np.fft.rfft(x[i:i+N]*w))
    f=np.fft.rfftfreq(N,1/sr)
    lf=np.linspace(np.log2(80),np.log2(5000),6000)   # 6000 points over 5.97 octaves, about 1.2 cents each
    v=np.interp(2**lf,f,S); v=np.log(v+1e-9); v-=v.mean(); return lf,v
lf,a=logspec(rec,fr); _,b=logspec(ref,fs)
step=lf[1]-lf[0]; best=None
for s in range(-300,301):
    c=np.dot(a[max(0,s):len(a)+min(0,s)], b[max(0,-s):len(b)+min(0,-s)])
    if best is None or c>best[0]: best=(c,s)
shift=best[1]*step   # octaves: rec freq = ref freq * 2^(shift)
print('shift %+.2f semitones, ratio rec/ref = %.4f'%(shift*12, 2**shift))
for s in (-0.1222,0,0.1222):
    k=int(round(s/step)); c=np.dot(a[max(0,k):len(a)+min(0,k)], b[max(0,-k):len(b)+min(0,-k)])
    print('test ratio %.4f corr %.1f'%(2**s,c))
