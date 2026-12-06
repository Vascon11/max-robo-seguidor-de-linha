"""Rock instrumental original, sintetizado (guitarra Karplus-Strong, baixo e bateria)."""
import numpy as np, wave, os
SR=44100; DUR=19.32; BPM=140; B=60/BPM
rng=np.random.default_rng(7); N=int(DUR*SR)
gL=np.zeros(N); gR=np.zeros(N); bass=np.zeros(N); drum=np.zeros(N)
def add(buf,t,x,v=1.0):
    i=int(t*SR)
    if i>=N: return
    x=x[:N-i]; buf[i:i+len(x)]+=x*v
def corda(f,d):
    p=int(SR/f); n=int(d*SR); out=np.empty(n+p); out[:p]=rng.uniform(-1,1,p)
    for i in range(p,n+p): out[i]=0.498*(out[i-p]+out[i-p+1 if p>1 else i-p])
    out=out[:n]; r=int(0.008*SR); out[-r:]*=np.linspace(1,0,r); return out
def power(f,d,abafado):
    x=corda(f,d)+corda(f*1.4983,d)+corda(f*2,d)*0.7
    if abafado: x*=np.exp(-np.arange(len(x))/(SR*0.09))
    return x
def nota(m): return 440*2**((m-69)/12)
E2,G2,A2,C3,D3=40,43,45,48,50
# riff de 1 compasso: 8 colcheias (semitom, abafado, duracao em colcheias)
riffA=[(E2,1,1),(E2,1,1),(G2,0,1),(E2,1,1),(E2,1,1),(A2,0,1),(G2,0,2)]
riffB=[(E2,1,1),(E2,1,1),(G2,0,1),(E2,1,1),(C3,0,2),(D3,0,2)]
comp=4*B; t=0; k=0
total=int(DUR//comp)
while k<total:
    pos=t
    for m,ab,d in (riffB if k%2 else riffA):
        dd=d*B/2
        add(gL,pos,power(nota(m),dd,ab)); add(gR,pos+0.012,power(nota(m)*1.003,dd,ab))
        if k>=1:
            tt=np.arange(int(dd*SR))/SR
            w=np.sin(2*np.pi*nota(m-12)*tt)+0.35*np.sin(4*np.pi*nota(m-12)*tt)
            w*=np.minimum(1,tt*200)*np.minimum(1,(dd-tt)*80); add(bass,pos,w)
        pos+=dd
    t+=comp; k+=1
# acorde final
add(gL,t,power(nota(E2),DUR-t,0)); add(gR,t+0.012,power(nota(E2)*1.003,DUR-t,0))
def kick():
    tt=np.arange(int(0.22*SR))/SR; f=50+110*np.exp(-tt*35); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*14)
def snare():
    tt=np.arange(int(0.2*SR))/SR; n=rng.uniform(-1,1,len(tt))
    return (n*0.8*np.exp(-tt*22)+np.sin(2*np.pi*190*tt)*np.exp(-tt*28))
def hat(d=0.05,k_=90):
    tt=np.arange(int(d*SR))/SR; n=rng.uniform(-1,1,len(tt)+2); return np.diff(n,2)/4*np.exp(-tt*k_)
fim=t
for i in range(int(round(fim/(B/2)))):
    tp=i*B/2; beat=i%8
    add(drum,tp,hat(),0.28)
    if i>=8 or beat%2==0:
        if beat in (0,4,5): add(drum,tp,kick(),1.0)
        if beat in (2,6): add(drum,tp,snare(),0.75)
for q in range(4): add(drum,comp-B+q*B/4,snare(),0.35+0.12*q)
add(drum,comp,hat(1.2,3.5),0.5); add(drum,fim,kick(),1.0); add(drum,fim,hat(1.5,2.5),0.6)
def lp(x,n): return np.convolve(x,np.ones(n)/n,'same')
def hp(x,n): return x-lp(x,n)
def dist(x): x=hp(x,400); x=x/np.max(np.abs(x)); return lp(lp(np.tanh(x*14),7),5)
L=dist(gL)*0.34+bass*0.22+drum*0.42; R=dist(gR)*0.34+bass*0.22+drum*0.42
m=np.stack([L,R],1); m=np.tanh(m*1.2); m/=np.max(np.abs(m)); m*=0.89
fi=int(1.2*SR); m[-fi:]*=np.linspace(1,0,fi)[:,None]
with wave.open(os.path.dirname(os.path.abspath(__file__))+'/rock_original.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m*32767).astype('<i2').tobytes())
