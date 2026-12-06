"""Gera a previa com painel da logica do robo (sensores, PIC, motores e Assembly).
Estado ESTIMADO pela posicao da fita a frente do robo no video; e uma ilustracao,
nao uma captura do PIC."""
import cv2, numpy as np, subprocess, math, os
from PIL import Image, ImageDraw, ImageFont
S=os.path.dirname(os.path.abspath(__file__))
SRC=S+'/original_seguir_linha_2026-12-02.mp4'
OUT=S+'/previa_linkedin_max_assembly.mp4'
W,H,VH=1080,1920,940
cap=cv2.VideoCapture(SRC); fps=cap.get(cv2.CAP_PROP_FPS) or 30
frames=[]
while True:
    ok,f=cap.read()
    if not ok: break
    frames.append(f)
N=len(frames)
# ---- rastreio ----
# giro do robo em relacao a mesa = rotacao (pontos do robo) - rotacao (pontos do fundo)
def centro(mask):
    n,lab,st,ct=cv2.connectedComponentsWithStats(mask)
    if n<2: return None,0
    i=1+np.argmax(st[1:,cv2.CC_STAT_AREA]); return ct[i],st[i,cv2.CC_STAT_AREA]
def rot(g0,g1,mask):
    p=cv2.goodFeaturesToTrack(g0,400,0.005,5,mask=mask)
    if p is None or len(p)<6: return None
    q,st,_=cv2.calcOpticalFlowPyrLK(g0,g1,p,None,winSize=(31,31),maxLevel=4)
    ok=st[:,0]==1
    if ok.sum()<6: return None
    M,_=cv2.estimateAffinePartial2D(p[ok],q[ok],ransacReprojThreshold=2)
    return None if M is None else math.degrees(math.atan2(M[1,0],M[0,0]))
cys=[];giro=[];cant=np.array([239.,425.]);g0=None;falhas=0
for f in frames:
    hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV)
    om=cv2.morphologyEx(cv2.inRange(hsv,(3,110,60),(20,255,255)),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    oc,oa=centro(om)
    if oc is not None and oa>2000: cant=oc
    cys.append(cant[1])
    g1=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
    if g0 is not None:
        robo=np.zeros_like(g1); cv2.circle(robo,(int(cant[0]),int(cant[1])),110,255,-1)
        fundo=np.full_like(g1,255); cv2.circle(fundo,(int(cant[0]),int(cant[1])),215,0,-1)
        r=rot(g0,g1,robo); c=rot(g0,g1,fundo)
        if r is None or c is None: falhas+=1; giro.append(giro[-1] if giro else 0.0)
        else: giro.append((r-c)*fps)      # graus/s; positivo = virando a direita
    g0=g1
giro=[giro[0]]+giro
def media(a,n): return np.convolve(np.pad(np.array(a,float),(n,n),'edge'),np.ones(2*n+1)/(2*n+1),'valid')
def mediana(a,n):
    p=np.pad(np.array(a,float),(n,n),'edge'); return np.array([np.median(p[i:i+2*n+1]) for i in range(len(a))])
giro=media(mediana(giro,3),3); cys=media(mediana(cys,12),10)
print('falhas',falhas,'giro percentis',np.percentile(giro,[5,25,50,75,95]).round(1))
print('graus acumulados por 2 s',[int(giro[int(t*fps):int((t+2)*fps)].sum()/fps) for t in range(0,19,2)])
T=18
estado=['F' if abs(v)<T else ('D' if v>0 else 'E') for v in giro]
print({e:estado.count(e) for e in 'FED'},N,fps)
# ---- desenho ----
def font(sz,mono=False,bold=True):
    if mono: p='/usr/share/fonts/liberation-mono-fonts/LiberationMono-%s.ttf'%('Bold' if bold else 'Regular')
    else: p=subprocess.check_output(['fc-match','-f','%{file}','sans:bold' if bold else 'sans']).decode()
    return ImageFont.truetype(p,sz)
F_T,F_N,F_P,F_C,F_S,F_TIT,F_SUB=font(34),font(27),font(22),font(22,True),font(21,False,False),font(62),font(42)
BG=(13,17,23);BOX=(30,37,48);ON=(63,214,120);DIM=(110,118,129);WHITE=(235,238,242);AMB=(255,204,64)
CODE=[('LOOP',"LOOP      MOVF  PORTA, W        ; lê os sensores"),
('l1',  "          ANDLW B'00000011'"),
('l2',  "          MOVWF MASC"),
('z',   "          MOVF  MASC, F"),
('t00', "          BTFSC STATUS, Z       ; preto/preto?"),
('g00', "          GOTO  FRENTE"),
('m1',  "          MOVLW B'00000001'"),
('x1',  "          XORWF MASC, W"),
('t01', "          BTFSC STATUS, Z       ; direito no branco?"),
('g01', "          GOTO  PARA_ESQ"),
('m2',  "          MOVLW B'00000010'"),
('x2',  "          XORWF MASC, W"),
('t10', "          BTFSC STATUS, Z       ; esquerdo no branco?"),
('g10', "          GOTO  PARA_DIR"),
('F0',  "FRENTE    MOVLW B'00000101'     ; 2 motores"),
('Fg',  "          GOTO  GUARDA"),
('E0',  "PARA_ESQ  MOVLW B'00000001'     ; só o direito"),
('Eg',  "          GOTO  GUARDA"),
('D0',  "PARA_DIR  MOVLW B'00000100'     ; só o esquerdo"),
('s',   "GUARDA    MOVWF SAIDA"),
('p',   "PWM       MOVLW DUTY            ; 120/255"),
('p1',  "          SUBWF TMR0, W"),
('p2',  "          BTFSC STATUS, C"),
('p3',  "          GOTO  DESLIGA         ; fase desligada"),
('p4',  "          MOVF  SAIDA, W"),
('o',   "          MOVWF PORTB           ; aciona motores")]
BASE=['LOOP','l1','l2','z','t00']
FIM=['s','p','p1','p2','p4','o']
PATH={'F':BASE+['g00','F0','Fg']+FIM,
      'E':BASE+['m1','x1','t01','g01','E0','Eg']+FIM,
      'D':BASE+['m1','x1','t01','m2','x2','t10','g10','D0']+FIM}
NOME={'F':('SEGUE EM FRENTE','FRENTE'),'E':('CORRIGE À ESQUERDA','PARA_ESQ'),'D':('CORRIGE À DIREITA','PARA_DIR')}
def painel(i,e):
    im=Image.new('RGB',(W,H-VH),BG); g=ImageDraw.Draw(im)
    g.line([(0,0),(W,0)],fill=ON,width=4)
    g.text((40,22),'LÓGICA DO MAX · PIC16F627A',font=F_T,fill=WHITE)
    g.text((W-40,26),NOME[e][0],font=F_N,fill=AMB,anchor='ra')
    sens={'RA1':e!='D','RA0':e!='E'}   # True = vê preto (na fita)
    mot={'ESQ':e in 'FD','DIR':e in 'FE'}
    ys=(130,240)
    nos_s=[('Sensor ESQ · RA1',sens['RA1']),('Sensor DIR · RA0',sens['RA0'])]
    nos_m=[('Motor ESQ · RB2',mot['ESQ']),('Motor DIR · RB0',mot['DIR'])]
    def liga(a,b,on):
        g.line([a,b],fill=(52,110,80) if on else (40,46,58),width=4)
        if on:
            for q in range(3):
                t=(i*0.04+q/3)%1
                x=a[0]+(b[0]-a[0])*t;y=a[1]+(b[1]-a[1])*t
                g.ellipse([x-6,y-6,x+6,y+6],fill=ON)
    for y,(_,on) in zip(ys,nos_s): liga((330,y),(450,y),True)
    for y,(_,on) in zip(ys,nos_m): liga((630,y),(750,y),on)
    # chip do PIC (18 pinos)
    for k in range(9):
        py=100+k*21
        g.rectangle([436,py,450,py+9],fill=DIM); g.rectangle([630,py,644,py+9],fill=DIM)
    g.rounded_rectangle([450,88,630,297],10,fill=BOX,outline=ON,width=3)
    g.pieslice([522,70,558,106],0,180,fill=BG,outline=ON)
    g.text((540,175),'PIC',font=F_T,fill=WHITE,anchor='mm')
    g.text((540,215),'16F627A',font=F_N,fill=WHITE,anchor='mm')
    for y,(n,on) in zip(ys,nos_s):
        g.rounded_rectangle([40,y-42,330,y+42],14,fill=BOX,outline=ON if on else DIM,width=3)
        g.text((185,y-14),n,font=F_P,fill=WHITE,anchor='mm')
        g.text((185,y+18),'PRETO (0)' if on else 'BRANCO (1)',font=F_N,fill=ON if on else AMB,anchor='mm')
    for y,(n,on) in zip(ys,nos_m):
        g.rounded_rectangle([750,y-42,1040,y+42],14,fill=BOX,outline=ON if on else DIM,width=3)
        g.text((895,y-14),n,font=F_P,fill=WHITE,anchor='mm')
        g.text((895,y+18),'GIRANDO' if on else 'PARADO',font=F_N,fill=ON if on else DIM,anchor='mm')
    top=340; lh=23
    g.rounded_rectangle([24,top,W-24,top+len(CODE)*lh+16],16,fill=(22,27,34))
    path=PATH[e]; cur=path[(i//2)%len(path)]
    for n,(key,txt) in enumerate(CODE):
        y=top+8+n*lh
        if key==cur: g.rectangle([34,y-1,W-34,y+lh-2],fill=(120,95,20))
        elif key in path: g.rectangle([34,y-1,W-34,y+lh-2],fill=(28,62,46))
        if key==cur: g.text((44,y),'>',font=F_C,fill=AMB)
        g.text((80,y),txt,font=F_C,fill=WHITE if key in path else DIM)
    g.text((W/2,H-VH-18),'Assembly real do projeto (trecho) · animação ilustrativa, sincronizada a partir do vídeo',font=F_S,fill=DIM,anchor='mm')
    return im
def tarja(g,y,t,f):
    b=g.textbbox((W/2,y),t,font=f,anchor='mm')
    g.rounded_rectangle([b[0]-20,b[1]-12,b[2]+20,b[3]+12],12,fill=(13,17,23))
    g.text((W/2,y),t,font=f,fill=WHITE,anchor='mm')
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-',
    '-an','-c:v','libx264','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
esc=W/frames[0].shape[1]
for i,f in enumerate(frames):
    big=cv2.resize(f,(W,int(round(f.shape[0]*esc))),interpolation=cv2.INTER_LANCZOS4)
    y0=int(np.clip(cys[i]*esc-VH/2,0,big.shape[0]-VH))
    im=Image.new('RGB',(W,H),BG)
    im.paste(Image.fromarray(cv2.cvtColor(big[y0:y0+VH],cv2.COLOR_BGR2RGB)),(0,0))
    im.paste(painel(i,estado[i]),(0,VH))
    g=ImageDraw.Draw(im); t=i/fps
    if t<4.5: tarja(g,80,'Max: robô seguidor de linha',F_TIT); tarja(g,170,'PIC16F627A · Assembly',F_SUB)
    if t>=N/fps-3.8: tarja(g,80,'Prévia',F_TIT); tarja(g,170,'Vídeo completo em breve',F_SUB)
    ff.stdin.write(im.tobytes())
ff.stdin.close(); print('ffmpeg',ff.wait())
