"""Animação do bloco 'Código explicado' (1920x1080, 30 fps), sincronizada com a voz."""
import json, math, os, subprocess as sp, sys
from PIL import Image, ImageDraw, ImageFont
D=os.path.dirname(os.path.abspath(__file__)); VC=os.path.dirname(D)
marca=next(m for m in json.load(open(VC+'/grande/marcas.json')) if m[0]=='Código explicado')
DUR=marca[2]-marca[1]; FPS=30; NF=round(marca[2]*FPS)-round(marca[1]*FPS)
N='/usr/share/fonts/google-noto/'
f=lambda s,w='Bold':ImageFont.truetype(N+f'NotoSans-{w}.ttf',s)
mono=lambda s:ImageFont.truetype(N+'NotoSansMono-Regular.ttf',s)
BG=(11,16,21); CARD=(24,33,41); VERDE=(60,220,120); AMAR=(255,196,60); VERM=(255,90,90); CINZA=(120,132,145); BR=(240,244,248)
# tempos da narração (s, relativos ao bloco)
T_PIC,T_SENS,T_PRETO,T_DIR,T_MOTOR,T_OUTRO,T_REBOLA,T_FIM,T_PWM=0.0,3.76,10.22,12.78,17.06,20.9,22.99,24.61,29.81
T_METADE,T_NOME=34.25,38.45

def suave(a,b,t):
    x=min(1,max(0,(t-a[0])/(b[0]-a[0]))); x=x*x*(3-2*x); return a[1]+(b[1]-a[1])*x
def chave(t,ks):
    if t<=ks[0][0]: return ks[0][1]
    for a,b in zip(ks,ks[1:]):
        if t<=b[0]: return suave(a,b,t)
    return ks[-1][1]
# deslocamento da fita em relação ao robô (negativo = fita à esquerda = robô escapando para a direita)
def fita(t):
    if t>=T_REBOLA and t<T_FIM: return 52*math.sin((t-T_REBOLA)*2*math.pi/0.8)*min(1,(T_FIM-t)/0.3)
    return chave(t,[(12.9,0),(15.0,-62),(17.8,-62),(19.8,0),(20.9,0),(21.5,62),(22.0,62),(22.8,0)])
def angulo(t):
    if t>=T_REBOLA and t<T_FIM: return 9*math.cos((t-T_REBOLA)*2*math.pi/0.8)
    return chave(t,[(12.9,0),(15.0,13),(17.4,13),(19.8,-3),(20.6,0),(21.5,-13),(22.0,-13),(22.9,0)])
def fim_linha(t):  # y em que a fita termina (acima disso é branco)
    if t>=T_PWM: return -900
    return chave(t,[(T_FIM,-900),(T_FIM+1.6,640)])
def andado(t):     # quanto o robô andou (para a textura do chão)
    return 220*min(t,T_FIM+1.7)+220*max(0,t-T_PWM)

CX,CY=480,640; LARG=150; SX=45; SY=-170
def estado(t):
    off=fita(t); acaba=fim_linha(t)
    acima = CY+SY < acaba
    e = 1 if acima or not (off-LARG/2 <= -SX <= off+LARG/2) else 0
    d = 1 if acima or not (off-LARG/2 <=  SX <= off+LARG/2) else 0
    return e,d   # 1 = branco

def texto(g,xy,s,fonte,cor=BR,anc='mm'): g.text(xy,s,font=fonte,fill=cor,anchor=anc)

def cena_pista(img,t,e,d,me,md):
    p=Image.new('RGB',(900,900),(232,234,230)); g=ImageDraw.Draw(p)
    x=450+fita(t); acaba=fim_linha(t)-90
    g.rectangle([x-LARG/2,max(-5,acaba),x+LARG/2,905],fill=(22,22,24))
    for k in range(-1,8):  # marcas laterais que correm, para dar sensação de movimento
        y=(k*140+andado(t))%1120-100
        for xx in (60,840): g.rectangle([xx-5,y,xx+5,y+40],fill=(200,203,198))
    # robô em camada própria para girar
    r=Image.new('RGBA',(600,600),(0,0,0,0)); h=ImageDraw.Draw(r); c=300
    h.rounded_rectangle([c-120,c-190,c+120,c+150],36,fill=(214,112,40,235),outline=(120,60,20),width=5)
    for lado,m in ((-1,me),(1,md)):
        xa=c+lado*165
        h.rounded_rectangle([xa-34,c-5,xa+34,c+145],18,fill=(35,35,38),outline=VERDE if m else VERM,width=9)
        if m:
            for k in range(4):
                y=c+8+(k*34-andado(t)*0.6)%128
                h.rectangle([xa-22,y,xa+22,y+8],fill=(95,98,104))
    for lado,v in ((-1,e),(1,d)):
        xa=c+lado*SX; ya=c+SY
        h.ellipse([xa-27,ya-27,xa+27,ya+27],fill=(250,250,250) if v else (20,20,22),outline=AMAR,width=8)
    h.rectangle([c-55,c-40,c+55,c+60],fill=(30,30,34)); texto(h,(c,c+10),'PIC',f(40))
    r=r.rotate(-angulo(t),resample=Image.BICUBIC,center=(c,c+70))
    p.paste(r,(450-300,CY-90-300),r)
    img.paste(p,(30,150))
    g=ImageDraw.Draw(img)
    g.rounded_rectangle([300,1004,660,1042],10,fill=BG)
    texto(g,(480,1036),'visão de cima (ilustração)',f(24,'Regular'),CINZA,'mb')

def caixa(g,x,y,w,h,titulo,valor,cor):
    g.rounded_rectangle([x,y,x+w,y+h],18,fill=CARD,outline=cor,width=4)
    texto(g,(x+w/2,y+30),titulo,f(26,'Regular'),CINZA); texto(g,(x+w/2,y+h-38),valor,f(38),cor)

CODIGO={
 'FRENTE':['FRENTE','   MOVLW  B\'00000101\'   ; RB0 + RB2','   GOTO   GUARDA'],
 'PARA_ESQ':['PARA_ESQ','   MOVLW  B\'00000001\'   ; só motor direito','   GOTO   GUARDA'],
 'PARA_DIR':['PARA_DIR','   MOVLW  B\'00000100\'   ; só motor esquerdo'],
}
def cena_codigo(g,ativo,y=700):
    g.rounded_rectangle([990,y,1890,y+340],18,fill=(16,22,29))
    yy=y+22
    for nome,linhas in CODIGO.items():
        on=nome==ativo
        if on: g.rounded_rectangle([1005,yy-6,1875,yy+len(linhas)*33+6],10,fill=(70,58,18))
        for s in linhas:
            texto(g,(1030,yy),s,mono(26),BR if on else CINZA,'la'); yy+=33
        yy+=14

def pwm(g,t):
    texto(g,(1440,200),'PWM: liga e desliga muito rápido',f(40),BR)
    x0,x1,yb,ya=1010,1870,520,330; per=215; duty=120/256
    des=(t*90)%per; pts=[]; x=x0-des
    while x<x1:
        for a,b in ((x,yb),(x,ya),(x+per*duty,ya),(x+per*duty,yb)): pts.append((min(x1,max(x0,a)),b))
        x+=per
    g.line(pts,fill=VERDE,width=7)
    texto(g,(x0,ya-34),'ligado',f(28),VERDE,'lm'); texto(g,(x0,yb+34),'desligado',f(28),CINZA,'lm')
    if t>=T_METADE:
        g.rounded_rectangle([1060,610,1820,654],22,fill=CARD)
        g.rounded_rectangle([1060,610,1060+760*duty*min(1,(t-T_METADE)/1.2),654],22,fill=VERDE)
        texto(g,(1440,695),'ligado cerca de 47% do tempo (120 de 256)',f(32),BR)
    if t>=29.81+1.5: texto(g,(1440,760),'quase mil vezes por segundo',f(32,'Regular'),AMAR)
    texto(g,(1440,850),'MOVLW  DUTY        ; DUTY = 120',mono(28),BR)
    texto(g,(1440,890),'SUBWF  TMR0, W      ; já passou?',mono(28),CINZA)

def quadro(t):
    img=Image.new('RGB',(1920,1080),BG); g=ImageDraw.Draw(img)
    if t<T_SENS:
        k=min(1,t/0.6); s=int(300*k)+1
        for i in range(6):
            y=540-175+i*70
            g.rectangle([960-s-70,y-9,960-s,y+9],fill=CINZA); g.rectangle([960+s,y-9,960+s+70,y+9],fill=CINZA)
        g.rounded_rectangle([960-s,540-int(220*k),960+s,540+int(220*k)],20,fill=(28,28,32),outline=VERDE,width=6)
        if k==1:
            texto(g,(960,500),'PIC16F627A',f(74)); texto(g,(960,590),'o cérebro do Max · Assembly',f(34,'Regular'),CINZA)
        return img
    e,d=estado(t)
    me,md=1,1
    if t>=T_PWM: me=md=1
    elif e and d: me=md=0 if t>T_FIM+1.5 else 1
    elif d: me=0
    elif e: md=0
    cena_pista(img,t,e,d,me,md); g=ImageDraw.Draw(img)
    if t<T_PRETO: titulo,cor='Dois sensores olham para o chão',BR
    elif t<T_DIR: titulo,cor='Preto + preto: segue em frente',VERDE
    elif t<T_MOTOR: titulo,cor='Direito viu branco: escapando para a direita',AMAR
    elif t<T_OUTRO: titulo,cor='Motor esquerdo para e ele volta',AMAR
    elif t<T_REBOLA: titulo,cor='Do outro lado, a mesma coisa',AMAR
    elif t<T_FIM: titulo,cor='Por isso ele anda rebolando',AMAR
    elif t<T_PWM: titulo,cor='Branco + branco: fim da linha, para',VERM
    else: titulo,cor='Para não correr demais...' if t<T_NOME else 'Isso se chama PWM',BR
    texto(g,(960,75),titulo,f(60),cor)
    if t>=T_PWM: pwm(g,t); return img
    txt=lambda v:'BRANCO' if v else 'PRETO'
    caixa(g,990,180,430,130,'Sensor esquerdo · RA1',txt(e),AMAR if e else VERDE)
    caixa(g,1460,180,430,130,'Sensor direito · RA0',txt(d),AMAR if d else VERDE)
    g.rounded_rectangle([1290,370,1590,480],16,fill=(28,28,32),outline=VERDE,width=4); texto(g,(1440,425),'PIC',f(54))
    for xa,ya,xb,yb in ((1205,310,1330,370),(1675,310,1550,370),(1330,480,1205,540),(1550,480,1675,540)):
        g.line([xa,ya,xb,yb],fill=CINZA,width=5)
        p=(t*1.6)%1; px,py=xa+(xb-xa)*p,ya+(yb-ya)*p; g.ellipse([px-8,py-8,px+8,py+8],fill=VERDE)
    caixa(g,990,540,430,130,'Motor esquerdo · RB2','GIRANDO' if me else 'PARADO',VERDE if me else VERM)
    caixa(g,1460,540,430,130,'Motor direito · RB0','GIRANDO' if md else 'PARADO',VERDE if md else VERM)
    if t>=T_PRETO: cena_codigo(g,{(0,0):'FRENTE',(0,1):'PARA_ESQ',(1,0):'PARA_DIR'}.get((e,d)))
    return img

if len(sys.argv)>1:  # só alguns quadros, para conferir
    ts=[float(a) for a in sys.argv[2:]]
    folha=Image.new('RGB',(1920,540*((len(ts)+1)//2)))
    for i,t in enumerate(ts): folha.paste(quadro(t).resize((960,540)),((i%2)*960,(i//2)*540))
    folha.save(sys.argv[1])
else:
    p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r',str(FPS),'-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',D+'/codigo.mp4'],stdin=sp.PIPE)
    for i in range(NF): p.stdin.write(quadro(i/FPS).tobytes())
    p.stdin.close(); sys.exit(p.wait())
