import numpy as np,subprocess as sp,sys
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
ff='ffmpeg'
sr=48000
T=20
N=sr*T
fx=np.zeros(N)
voice=np.frombuffer(sp.check_output([ff,'-v','error','-i','voices/KiberKvest-SMS-Baya-25-Soft.mp3','-ac','1','-ar','48000','-f','f32le','-']),dtype='<f4')
assert len(voice)==867600
dry=np.zeros(N)
cut=round(14.86*sr)
dry[sr:sr+cut]=voice[:cut]
i=round(1.9*sr)+cut
dry[i:i+len(voice)-cut]=voice[cut:]
marks=[0,30,85,114,160,190,220,250,278,340,374,418,457,484,513,551,600]
times=np.array(marks)/30
def put(track,start,x):
 i=round(start*sr)
 track[i:i+len(x)]+=x

def tone(at,f,d,g,tail=5,end=None,attack=.004):
    t=np.arange(round(d*sr))/sr
    phase=2*np.pi*(f*t+((end or f)-f)*t*t/(2*d))
    env=np.minimum(1,t/attack)*np.exp(-tail*t/d)*np.minimum(1,(d-t)/.02)
    put(fx,at,g*env*(np.sin(phase)+.12*np.sin(phase*2.002)))
def air(at,d,g,lo,hi,kind):
    t=np.arange(round(d*sr))/sr
    noise=np.random.default_rng(round(at*sr)).standard_normal(len(t))
    freq=np.fft.rfftfreq(len(t),1/sr)
    filt=(1-np.exp(-(freq/lo)**4))*np.exp(-(freq/hi)**4)
    x=np.fft.irfft(np.fft.rfft(noise)*filt,n=len(t))
    env=(np.exp(-7*t/d)*np.minimum(t/.001,1) if kind=='hit' else np.sin(np.pi*t/d)**2)
    put(fx,at,g*env*x/np.std(x))

for at,f,h in [(.05,660,.153),(times[1],740,.091),(times[2],880,.099),(times[3],988,.109)]:
 tone(at,f,.24,h,5)
 tone(at+.069,f*1.5,.29,h*.68,5.2)
 tone(at,f/2,.095,h*.58,4.8,f*.42)
for i in range(4):
 at=times[4+i]
 air(at,.065,.044,1300,6200,'hit')
 tone(at,1360+95*i,.097,.098,5,930+60*i,.001)
 for dt,g in [(0,.14),(.17,.067)]:
  tone(at+dt,141,.22,g,4,56)
  tone(at+dt,282,.119,g*.35,5,112)
at=times[8]
for t in [at-.55,at-.33]:
 tone(t,1510,.068,.085,5,1150,.001)
air(at-.31,.31,.035,310,3700,'sweep')
air(at,.21,.08,90,4900,'hit')
air(at+.034,.29,.069,110,1350,'hit')
tone(at,192,.27,.325,4.8,43,.001)
tone(at+.015,91,.36,.19,5.9,41,.002)
tone(at+.006,495,.114,.094,6,171,.001)
for i,f in enumerate((523.25,659.26,783.99)):
 at=times[9+i]
 tone(at,f,.32,.107,5.2)
 tone(at+.014,2*f,.13,.025,6)
 tone(at,f*.5,.21,.081,4.7)
for i,f in enumerate((523.25,659.26,783.99,1046.5)):
 tone(times[12]+.065*i,f,.54,.083,4.7)
air(times[13]-.09,.247,.028,600,3900,'sweep')
for at in times[14]+np.array([.01,.105,.215,.315,.435]):
 air(at,.051,.024,900,5200,'hit')
 tone(at,737,.044,.049,5,325,.001)
for i,f in enumerate((659.26,783.99,1046.5)):
 tone(times[15]+.02+i*.158,f,.61,.094,4.8)
 tone(times[15]+.02+i*.158,f/2,.62,.067,5)
mix=dry+fx
print('voice, effects, mix peaks',np.max(abs(dry)),np.max(abs(fx)),np.max(abs(mix)),flush=True)
assert np.max(abs(mix))<.96
tmp='audio/baya-synced.wav'
def wavefile(n,x):
    import wave
    with wave.open(n,'wb') as w:
        w.setparams((1,2,sr,0,'NONE','NONE'))
        w.writeframes((np.clip(x,-1,1)*32767).round().astype('<i2').tobytes())

wavefile(tmp,mix)
read=sp.Popen([ff,'-loglevel','error','-i','reels-01-nikomu-ne-nazyvai-kod.mp4','-an','-vf','select=not(mod(n\\,31))','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
write=sp.Popen([ff,'-n','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',tmp,'-c:v','libx264','-preset','veryfast','-threads','4','-crf','15','-pix_fmt','yuv420p','-c:a','aac','-b:a','224k','-ac','2','-af','pan=stereo|c0=c0|c1=c0','-metadata:s:a:0','language=rus','-metadata','title=КиберКвест — Никому не называй код','-metadata:s:a:0','handler_name=Silero Baya · ИИ-озвучка и эффекты','-movflags','+faststart','KiberKvest-SMS-Baya-25-Soft.mp4'],stdin=sp.PIPE)
font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',26)
titlefont=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',38)
for k in range(16):
 im=Image.frombytes('RGB',(1080,1920),read.stdout.read(1080*1920*3))
 d=ImageDraw.Draw(im)
 if k==0:
  d.rounded_rectangle((183,1085,897,1176),radius=36,fill='#111d35')
  d.text((540,1130),'20 секунд цифровой безопасности',font=titlefont,anchor='mm',fill='#ffda56')
 for sec in range(marks[k]//30,(marks[k+1]-1)//30+1):
  d.rounded_rectangle((883,45,1013,101),radius=24,fill='#101b33')
  d.text((948,72),'00:%02d'%sec,anchor='mm',fill='#47daf8',font=font)
  block=im.tobytes()
  for j in range(max(marks[k],sec*30),min(marks[k+1],sec*30+30)):
   write.stdin.write(block)
write.stdin.close()
if write.wait() or read.wait():
 raise RuntimeError('FFmpeg failed')
print(Path('KiberKvest-SMS-Baya-25-Soft.mp4').stat().st_size)
