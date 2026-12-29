import numpy as np,subprocess as sp
ff='ffmpeg'
x=np.frombuffer(sp.check_output([ff,'-v','error','-i','audio/sms-baya.wav','-af','asetrate=44400,aresample=48000:filter_size=64:cutoff=0.96,atempo=1.081081081,highpass=f=78,equalizer=f=430:t=q:w=1:g=0.6,equalizer=f=3400:t=q:w=1:g=-1.2,treble=g=-4.5:f=5500,apad=whole_len=867600,atrim=end_sample=867600','-f','f32le','-']),dtype='<f4')
N=1536
hop=N//4
win=np.hanning(N+1)[:-1]
a=np.pad(x,(N,N))
z=np.fft.rfft(np.lib.stride_tricks.sliding_window_view(a,N)[::hop]*win)
hz=np.fft.rfftfreq(N,1/48000)
p=abs(z)**2*2/(N*N*.375)
def db(b):return 10*np.log10(p[:,b].sum(1)+1e-14)
s=db((hz>4700)&(hz<13500))
v=db((hz>100)&(hz<3900))
deess=np.minimum(7,np.maximum(0,(s+32)*.65))*np.clip((s-v+12)/12,0,1)
deess=np.convolve(deess,[.08,.22,.4,.22,.08],'same')
noise=3.0*np.clip((-db(hz>0)-28)/15,0,1)
gain=(deess[:,None]+noise[:,None]+1.0)*np.clip((hz-3400)/1900,0,1)+np.clip((hz-11000)/5500,0,1)*16
y=np.zeros(len(a))
for i,frame in enumerate(np.fft.irfft(z*10**(-gain/20))):
 y[i*hop:i*hop+N]+=frame*win/1.5
out=y[N:N+len(x)]
sp.run([ff,'-v','error','-n','-f','f32le','-ar','48000','-ac','1','-i','-','-af','acompressor=threshold=0.16:ratio=1.65:attack=10:release=100:makeup=1.11,alimiter=limit=0.75:level=0:latency=1','-codec:a','libmp3lame','-b:a','256k','-metadata','title=КиберКвест — код из СМС · Baya 25','-metadata','artist=Silero · Baya · ИИ-озвучка','voices/KiberKvest-SMS-Baya-25-Soft.mp3'],input=out.astype('<f4').tobytes(),check=True)
