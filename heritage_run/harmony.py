from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import find_peaks
sr,data=wavfile.read(Path(__file__).parent.parent/'film_ref/audio/ref.wav')
a=data.mean(1)/32768
for k in range(30):
 v=a[40000*k:40000*(k+1)]
 p=np.abs(np.fft.rfft(v*np.hanning(len(v)),sr*4))
 peaks=find_peaks(p,distance=21)[0]
 def seq(lo,hi):
  def tag(i):
   n=round(69+12*np.log2(i/(4*440)))
   return 'C C# D D# E F F# G G# A A# B'.split()[n%12]+str(n//12-1)
  return ' '.join(f'{tag(i)}({i/4:5.1f})' for i in sorted(peaks[(lo*4<peaks)&(peaks<hi*4)],key=lambda x:-p[x])[:3])
 print(k,round(k*25/30,2),round(np.std(v),3),seq(30,180),seq(180,1100))

