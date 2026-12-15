import numpy as np,scipy.signal as s,scipy.io.wavfile as w
r,X=w.read('ref.wav')
x=X.mean(1)/32768; print(np.std(x),np.corrcoef(X.T))
for name,band in [('all',(0,21000)),('low',(20,130)),('mid',(130,1400)),('hi',(1400,21000))]:
 f,t,z=s.stft(x,r,nperseg=2048,noverlap=2048-240)
 z=np.abs(z[(f>=band[0])&(f<band[1])])
 e=(z**2).sum(0)**.5
 onset=np.maximum(0,np.diff(np.log(1+2000*z),axis=1)).mean(0)
 onset=np.convolve(onset,np.ones(5)/5,'same')
 ac=s.correlate(onset-onset.mean(),onset-onset.mean(),mode='full')[len(onset)-1:];ac/=ac[0]
 lag=s.find_peaks(ac[:500],distance=8)[0]
 print(name,'AC',[(round(l*.005,3),round(60/l/.005,1),round(ac[l],2)) for l in sorted(lag,key=lambda i:-ac[i])[:10]])
 peaks=s.find_peaks(onset,distance=28,prominence=.4*onset.std())[0]
 print('peaks',' '.join(f'{t[p]:.3f}/{round(onset[p]/onset.std(),1)}' for p in peaks if onset[p]>onset.std()*1.95))
 print('rms',' '.join(f'{np.mean(e[i:i+100])*100:.1f}' for i in range(0,len(e),100)))
