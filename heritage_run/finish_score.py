"""65.1 seconds, acoustic bells, wind and a filtered bridge over the two inscriptions."""
import numpy as np
from scipy import signal
import score
from scipy.io import wavfile
from pathlib import Path
d=Path(__file__).parent
fs=48000;spf=1600;N=1953
src=score.source()
y=np.concatenate((src[:13*score.BAR],*[src[5*score.BAR:13*score.BAR]]*2,src[5*score.BAR:]))
assert len(y)==spf*N
for f in (650,1050,1450):
 sample=f*spf
 off=np.arange(-5500,4900);a=(.5-.5*np.cos(np.linspace(0,np.pi,len(off))))[:,None]
 y[sample+off]=(1-a)*src[13*score.BAR+off]+a*src[5*score.BAR+off]
score.shape_middle(y)
score.N=spf*N
for f,t,v,k in [(160,.55,.032,-1),(328,.92,.022,1),(646,1.22,.04,1),(734,.55,.03,-1),(821,.673,.024,1),(930,.92,.029,-1),(1125,.765,.034,-1),(1266,.574,.023,1),(1550,1.3,.037,1),(1664,1.38,.023,-1)]:
 score.wind(y,f,t,v,k,883+f)
smooth=score.smooth
def filterpass(a,b,c,e,freq,amount,lift):
 region=y[a*spf:e*spf]
 u=np.arange(len(region))/spf+a
 w=smooth((u-a)/(b-a))*smooth((e-u)/(e-c))
 filtered=signal.sosfiltfilt(signal.butter(3,[105,freq],btype='bandpass',fs=fs,output='sos'),region,axis=0)
 region *= (1-amount*w[:,None])
 region += filtered*lift*w[:,None]
filterpass(445,491,527,551,5800,.26,.17)
filterpass(1153,1190,1484,1550,2280,.795,.49)
def bell(fr,freq,level,dur=2.85,pan=.0):
 length=min(round(dur*fs),len(y)-int(fr*spf));t=np.arange(length)/fs
 for c in (0,1):
  hit=np.zeros(length)
  for i,(p,m,h) in enumerate([(1,.75,.8),(2.001,.39,1.12),(2.986,.146,1.85),(4.18,.047,2.6),(5.46,.066,3.6),(.499,.12,.94),(6.004,.032,2.2)]):
   hz=freq*(p+(-1)**c*.00047)
   hit+=m*np.sin(t*(2*np.pi*hz)+.5*i)*np.exp(-h*t)*(.87+.13*np.cos(1.31*i*t))
  hit=hit*smooth(t/.007)*smooth((length/fs-t)/.28)
  v=hit.copy()
  for delay,amp in [(.065,.132),(.117,.094),(.229,.073),(.415,.036),(.539,.025)]:
   step=int((delay+.015*c)*fs)
   if step<len(t):v[step:]+=amp*hit[:-step]
  off=int(fr*spf)
  y[off:off+length,c]+=v*smooth((length/fs-t)/.15)*level*(1+pan*(2*c-1))
for fr,hz,amp in [(250,168,.067),(1199,298.7,.061),(1224,398.5,.038),(1249,448,.042),(1299,336,.063),(1336.5,503.1,.043),(1349,532.9,.032),(1399,448,.041),(1424,672,.034),(1449,336,.049),(1474,448,.044),(1499,504,.053),(1524,672,.045),(1875,266.5,.048)]:
 bell(fr,hz,amp,4.1 if fr in (250,1875) else 2.72,(-1)**int(fr//25)*.17)
peak=float(abs(y).max())
if peak>.88:y*=.88/peak
for f in (650,1050,1450):
 off=f*spf
 print(f,'jump',np.max(abs(y[off]-y[off-1])),'peak near',np.max(abs(np.diff(y[off-4800:off+4800],axis=0))))
assert np.isfinite(y).all()
print(len(y),len(y)/fs,'peak',np.max(abs(y)),'RMS',np.std(y))
wavfile.write(d/'mix.wav',fs,np.rint(y*32767).astype('<i2'))

