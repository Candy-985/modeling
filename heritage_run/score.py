"""中山纪念中学 · 51.7667 秒配乐。使用用户提供的《深职大.mp4》及本地合成风声。
运行 python -X utf8 score.py 可重建 sound.wav。命令行可附参考视频路径。
程序用整数采样点对齐，原曲每小节为 80,000 个样本。开头 5 秒与收尾保持原音轨。
"""
from pathlib import Path
import numpy as np
from scipy import signal,io
import sys, subprocess

ROOT=Path(__file__).resolve().parent
SRC=Path(r'E:\B.视频与照片集\AI视频\纪中建模\深职大.mp4')
RATE=48000
FPS=30
SPF=RATE//FPS
BAR=SPF*50
N=1553*SPF
OUT=ROOT/'sound.wav'

def rms(x):return float(np.sqrt(np.mean(x*x)))
def db(value):return round(20*np.log10(max(value,1e-12)),3)
def smooth(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)

def source():
    video=Path(sys.argv[1]) if len(sys.argv)>1 else SRC
    if video.exists():
        pcm=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-i',str(video),'-map','0:a:0','-t','25.1','-ac','2','-ar','48000','-f','s16le','-'])
        stereo=np.frombuffer(pcm,dtype='<i2').reshape(-1,2)
    else:
        fs,stereo=io.wavfile.read(ROOT.parent/'film_ref'/'audio'/'ref.wav')
        assert fs==RATE and stereo.dtype==np.int16
    assert stereo.shape==(753*SPF,2)
    return stereo.astype('float64')/32768.

def arrange(src):
    # 5→13 小节同相的八小节乐句延长两次，接缝两端同调，原副歌和余音完整。
    y=np.concatenate((src[:13*BAR],src[5*BAR:13*BAR],src[5*BAR:]))
    assert y.shape==(N,2)
    for frame in (650,1050):
        cut=frame*SPF
        offset=np.arange(-5500,4900)
        left=src[13*BAR+offset];right=src[5*BAR+offset]
        correlation=float(np.corrcoef(left.ravel(),right.ravel())[0,1])
        a=(.5-.5*np.cos(np.linspace(0,np.pi,len(left))))[:,None]
        # Related sources need an amplitude crossfade, not an uncorrelated +3 dB sum.
        y[cut+offset]=left*(1-a)+right*a
        print('交叠帧',frame,'原始相关系数',round(correlation,4),'增益变化 dB',round(db(rms(right))-db(rms(left)),3))
        assert correlation>.95
    return y

def shape_middle(music):
    # Two mild, short lifts in tone keep the two passes distinct and retain the kick.
    start,end=640*SPF,1160*SPF
    section=music[start:end];fr=np.arange(start,end)/SPF
    def band(lo,hi):
        return signal.sosfiltfilt(signal.butter(2,[lo,hi],btype='bandpass',fs=RATE,output='sos'),section,axis=0)
    lift=smooth((fr-652)/36)*smooth((850-fr)/45)
    ease=smooth((fr-860)/58)*smooth((1050-fr)/16)
    bright=band(1150,7400)
    air=band(3300,14200)
    section+=(.053*lift[:,None])*bright-(.18*ease[:,None])*air
    side=(section[:,0]-section[:,1])*.5
    section+=np.column_stack((side,-side))*(.127*lift[:,None]-.13*ease[:,None])
    section*=10**((.17*lift[:,None]-.57*ease[:,None])/20)
    del bright,air

def wind(target,frame,seconds,amplitude,direction,seed):
    """合成短促的左右掠风，按靠近、通过、离开三个阶段塑造风声及频谱。"""
    rng=np.random.default_rng(seed)
    length=round(seconds*RATE)
    head=round(length*.56)
    t=(np.arange(length)-head)/RATE
    start=frame*SPF-head; stop=start+length
    assert start>=150*SPF and stop<N-120*SPF
    env=np.exp(-(t/np.where(t<0,seconds*.258,seconds*.193))**2)
    env*=smooth(np.arange(length)/1100)*smooth(np.arange(length)[::-1]/1300)
    peak=np.exp(-(t/(seconds*.105))**2)
    def layer(low,high):
        noise=rng.standard_normal(length)
        wave=signal.sosfilt(signal.butter(2,[low,high],btype='bandpass',fs=RATE,output='sos'),noise)
        return wave/rms(wave)
    body=layer(115,540)*.56+layer(410,1340)*.43+layer(1680,5400)*(.126+.185*peak)
    center=np.sqrt(1+np.tanh(t*11)*direction*.48)
    opposite=np.sqrt(1-np.tanh(t*11)*direction*.48)
    stereo=np.column_stack((body*center+.18*layer(380,2100),body*opposite+.18*layer(380,2100)))
    fx=stereo*env[:,None]*amplitude
    mid=slice(head-3600,head+3600)
    print('掠风帧',frame,'效果相对配乐 dB',db(rms(fx[mid])/rms(target[start:stop][mid])))
    target[start:stop]+=fx

def main():
    src=source()
    y=arrange(src);shape_middle(y)
    wind(y,160,.535,.024,-1,7201)
    wind(y,650,1.14,.028,1,7202)
    wind(y,1125,.726,.024,-1,7203)
    assert np.max(np.abs(y))<.89 and np.isfinite(y).all()
    pcm=np.rint(y*32768).astype('<i2')
    io.wavfile.write(OUT,RATE,pcm)
    fs,z=io.wavfile.read(OUT)
    assert fs==RATE and z.shape==(2484800,2)
    assert np.array_equal(pcm,z)
    assert np.array_equal(z[:150*SPF],src[:150*SPF]*32768)
    assert np.array_equal(z[-400*SPF:],src[-400*SPF:]*32768)
    print('输出',OUT,'采样率',fs,'每声道样本',len(z),'时长',len(z)/fs)
    print('峰值 dBFS',db(np.abs(y).max()),'RMS dBFS',db(rms(y)),'左右声道相关系数',round(float(np.corrcoef(y.T)[0,1]),4))
    print('开头150帧、结尾400帧均与原解码音轨逐样本一致')
    for f in (650,1050):
        cut=f*SPF
        piece=y[cut-7200:cut+7200]
        click=np.max(np.abs(np.diff(piece,axis=0)))
        peakstep=np.max(np.abs(y[cut]-y[cut-1]))
        print('接缝帧',f,'瞬时采样差',round(float(peakstep),5),'邻近最大差',round(float(click),5))
        assert peakstep<click and np.abs(db(rms(piece[:7200]))-db(rms(piece[7200:])))<4
if __name__=='__main__':
    main()
