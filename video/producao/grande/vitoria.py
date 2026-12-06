"""Sting de vitória (fanfarra curta) sintetizado: metais, acorde final, brilho. Saída: audio_projeto/vitoria.wav"""
import numpy as np, wave, os
SR=48000; D=os.path.dirname(os.path.abspath(__file__)); DUR=4.6
n=int(SR*DUR); L=np.zeros(n); R=np.zeros(n)
def brass(f,t0,dur,amp=1.0,pan=0.0):
    N=int(SR*dur); t=np.arange(N)/SR
    ph=2*np.pi*f*t+0.004*np.sin(2*np.pi*5.5*t)           # vibrato leve
    s=sum(np.sin(k*ph)/k**1.15 for k in range(1,12))       # harmônicos de metal
    s+=0.25*np.sign(np.sin(ph))                            # corpo
    a=np.minimum(1,t/0.03); r=np.minimum(1,(dur-t)/min(0.35,dur*0.5)); env=a*r**1.5*(0.82+0.18*np.exp(-t*3))
    # filtro passa-baixa simples que abre no ataque
    y=s*env; k=0.22+0.5*np.exp(-t*6)
    z=np.zeros(N); acc=0
    for i in range(N): acc+=k[i]*(y[i]-acc); z[i]=acc
    i0=int(t0*SR); i1=min(n,i0+N); z=z[:i1-i0]*amp
    L[i0:i1]+=z*(1-pan)/2*1.4; R[i0:i1]+=z*(1+pan)/2*1.4
C4,E4,G4,C5,E5,G5,C6=261.63,329.63,392.0,523.25,659.25,783.99,1046.5
# tá-tá-tá-TÁAA
brass(G4,0.00,0.16,0.8,-0.2); brass(C5,0.18,0.16,0.85,0.2); brass(E5,0.36,0.16,0.9,-0.1); 
for f,p,a in((C4,-0.3,0.7),(G4,0.3,0.65),(C5,-0.1,0.8),(E5,0.1,0.8),(G5,0.0,0.85),(C6,0.0,0.7)): brass(f,0.56,3.6,a,p)
# brilho (sinos) e estouro de confete
rng=np.random.default_rng(3)
for k,tt in enumerate(np.linspace(0.6,2.2,14)):
    f=[1568,2093,2637,3136,2349][k%5]; N=int(SR*0.6); t=np.arange(N)/SR
    s=np.sin(2*np.pi*f*t)*np.exp(-t*7)*0.10; i0=int(tt*SR); L[i0:i0+N]+=s*(0.4+0.6*(k%2)); R[i0:i0+N]+=s*(0.4+0.6*((k+1)%2))
# aplauso: ruído filtrado com pulsos
N=int(SR*3.2); nz=rng.standard_normal(N); b=np.convolve(nz,np.ones(6)/6,'same')-np.convolve(nz,np.ones(60)/60,'same')
t=np.arange(N)/SR; pulsos=(0.5+0.5*np.abs(np.sin(2*np.pi*7.3*t+np.cumsum(rng.standard_normal(N))*0.002)))**2
ap=b*pulsos*np.minimum(1,t/0.3)*np.exp(-np.maximum(0,t-1.8)*1.3)*0.22
i0=int(0.7*SR); L[i0:i0+N]+=ap; R[i0:i0+N]+=np.roll(ap,41)
f=np.minimum(1,(DUR-np.arange(n)/SR)/0.9); L*=f; R*=f
pk=max(abs(L).max(),abs(R).max()); g=10**(-3/20)/pk; L*=g; R*=g
x=np.stack([L,R],1); x=(x*32767).astype('<i2')
w=wave.open(D+'/audio_projeto/vitoria.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes()); w.close()
