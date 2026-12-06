"""Animação do Max percorrendo os 18 passos da Figura 1 do enunciado (Projeto A3.pdf)."""
import json, math, os, subprocess as sp, sys
from PIL import Image, ImageDraw, ImageFont
D=os.path.dirname(os.path.abspath(__file__)); VC=os.path.dirname(D)
marca=next(m for m in json.load(open(VC+'/grande/marcas.json')) if m[0]=='Versão completa')
DUR=217.9-marca[1]; FPS=30; NF=round(217.9*FPS)-round(marca[1]*FPS)
N='/usr/share/fonts/google-noto/'
def f(s,w='Bold'): return ImageFont.truetype(N+f'NotoSans-{w}.ttf',s)
BG=(11,16,21); CARD=(24,33,41); VERDE=(60,220,120); AMAR=(255,196,60); CINZA=(120,132,145); BR=(240,244,248); VERM=(255,90,90)
COR=lambda n:(255,192,0) if n<=6 else (0,176,240) if n<=11 else (146,208,80)
OFF=43.0
def P(x,y): return (40+x*1.04, 190+(y-30)*1.04)       # coordenadas da figura -> tela
YB,YT,XS=557,221,669                                      # linha de baixo, linha de cima, haste
# --- percurso da frente do robô: (x,y,rumo) e passos (numero, ponto) ---
def arco(ang0,ang1,n=18):
    return [(569+100*math.cos(math.radians(a)),320-100*math.sin(math.radians(a))) for a in [ang0+(ang1-ang0)*i/n for i in range(n+1)]]
# trechos: lista de ('mv',(x,y)) anda; ('pt',passo) para; ('tn',graus) gira no lugar
R=[('at',(1665,YB),180),('pt',0),('mv',(1340,YB)),('pt',1),('mv',(1015,YB)),('pt',2),('mv',(692,YB)),('pt',3),('mv',(648,YB)),('pt',4),
   ('mv',(330,YB)),('pt',5),('mv',(170,YB)),('pt',6),('tn',180),
   ('mv',(330,YB)),('pt',7),('mv',(648,YB)),('pt',8),('mv',(XS+OFF,YB)),('tn',90),('pt',9),('mv',(XS,320))]
R+=[('mv',p) for p in arco(0,90)[1:]]+[('mv',(330,YT)),('pt',10),('mv',(170,YT)),('pt',11),('tn',180),
    ('mv',(330,YT)),('pt',12),('mv',(569,YT))]+[('mv',p) for p in arco(90,0)[1:]]+[('mv',(XS,534)),('pt',13),('mv',(XS,YB+OFF)),('tn',90),
    ('pt',14),('mv',(1015,YB)),('pt',15),('mv',(1340,YB)),('pt',16),('mv',(1660,YB)),('pt',17)]
ACAO={0:['LUZ'],1:['PALMA'],2:['PALMA2'],3:['LUZ'],4:[],5:[],6:['VOLTA'],7:['PALMA'],8:['LUZ','ESQ'],9:[],10:[],11:['VOLTA'],12:['PALMA'],13:['LUZ','ESQ'],14:['PALMA'],15:['PALMA2'],16:['PALMA3'],17:['FIM']}
ROT={'LUZ':'espera luz nos dois olhos','PALMA':'espera 1 palma','PALMA2':'espera 2 palmas','PALMA3':'espera 3 palmas','VOLTA':'meia-volta, de frente','ESQ':'conversão à esquerda','FIM':'fim do percurso'}
# --- linha do tempo: cada item vira (t0,t1,tipo,...) ---
DW,TW=0.36,0.34; INTRO=1.0; TFIM=DUR-0.6
dist=0; px=None
for it in R:
    if it[0]=='at': px=it[1]
    elif it[0]=='mv': dist+=math.dist(px,it[1]); px=it[1]
nturn=sum(1 for i in R if i[0]=='tn'); npt=sum(1 for i in R if i[0]=='pt')
VEL=dist/max(1,(TFIM-INTRO-npt*DW-nturn*TW))
ev=[]; t=INTRO; pos=R[0][1]; rumo=R[0][2]
dv=lambda ang:(math.cos(math.radians(ang)),-math.sin(math.radians(ang)))
for it in R[1:]:
    if it[0]=='mv':
        d=math.dist(pos,it[1]); dt=d/VEL; ang=math.degrees(math.atan2(-(it[1][1]-pos[1]),it[1][0]-pos[0]))
        ev.append(('mv',t,t+dt,pos,it[1],ang if d>0.5 else rumo)); t+=dt; pos=it[1]; rumo=ang if d>0.5 else rumo
    elif it[0]=='pt': ev.append(('pt',t,t+DW,it[1])); t+=DW
    elif it[0]=='tn':
        alvo=rumo+it[1]; c=(pos[0]-dv(rumo)[0]*OFF,pos[1]-dv(rumo)[1]*OFF)
        ev.append(('tn',t,t+TW,rumo,alvo,c)); t+=TW; rumo=alvo; pos=(c[0]+dv(alvo)[0]*OFF,c[1]+dv(alvo)[1]*OFF)
def estado(tt):
    pos=R[0][1]; rumo=R[0][2]; passo=None; visit=set()
    for e in ev:
        if e[0]=='mv':
            if tt>=e[2]: pos=e[4]; rumo=e[5]
            elif tt>=e[1]: k=(tt-e[1])/(e[2]-e[1]); return (e[3][0]+(e[4][0]-e[3][0])*k,e[3][1]+(e[4][1]-e[3][1])*k),e[5],passo,0,visit
            else: break
        elif e[0]=='pt':
            if tt>=e[1]: visit.add(e[3]); passo=e[3]
            if e[1]<=tt<e[2]: return pos,rumo,e[3],(tt-e[1])/(e[2]-e[1]),visit
        else:
            c=e[5]; fim=(c[0]+dv(e[4])[0]*OFF,c[1]+dv(e[4])[1]*OFF)
            if tt>=e[2]: pos=fim; rumo=e[4]
            elif tt>=e[1]:
                k=(tt-e[1])/(e[2]-e[1]); k=k*k*(3-2*k); r=e[3]+(e[4]-e[3])*k
                return (c[0]+dv(r)[0]*OFF,c[1]+dv(r)[1]*OFF),r,passo,0,visit
            else: break
    return pos,rumo,passo,0,visit
def tx(g,xy,s,tam,cor=BR,w='Bold',anc='mm'): g.text(xy,s,font=f(tam,w),fill=cor,anchor=anc)

def pista(img,g):
    g.rounded_rectangle([20,150,1900,860],24,fill=(232,234,230))
    L=lambda x0,y0,x1,y1:g.rectangle([min(P(x0,y0)[0],P(x1,y1)[0]),min(P(x0,y0)[1],P(x1,y1)[1]),max(P(x0,y0)[0],P(x1,y1)[0]),max(P(x0,y0)[1],P(x1,y1)[1])],fill=(18,18,20))
    h=17
    for a,b in ((170,322),(338,640),(657,683),(702,1006),(1026,1330),(1350,1652)): L(a,YB-h,b,YB+h)
    for a,b in ((170,322),(338,548)): L(a,YT-h,b,YT+h)
    L(XS-14,320,XS+14,520)
    pts=[P(569+(100+14)*math.cos(math.radians(a)),320-(100+14)*math.sin(math.radians(a))) for a in range(0,91,6)]+[P(569+(100-14)*math.cos(math.radians(a)),320-(100-14)*math.sin(math.radians(a))) for a in range(90,-1,-6)]
    g.polygon(pts,fill=(18,18,20))
    for n,(x,y) in {'A':(1745,YB),'B':(105,YB),'C':(105,YT)}.items():
        X,Y=P(x,y); g.rectangle([X-28,Y-28,X+28,Y+28],fill={'A':(200,30,30),'B':(170,20,20),'C':(112,48,160)}[n]); tx(g,(X,Y),n,34,BR)
BADGE={0:(1660,YB+88),1:(1340,YB+88),2:(1015,YB+88),3:(715,YB+88),4:(622,YB+88),5:(330,YB+88),6:(170,YB+88),
       7:(330,YB-88),8:(600,YB-88),9:(760,425),13:(775,YB-88),14:(785,YB+88),15:(1015,YB-88),16:(1340,YB-88),17:(1660,YB-88),
       10:(330,YT+88),11:(170,YT+88),12:(330,YT-88)}
def badges(g,passo,visit):
    for n,(x,y) in BADGE.items():
        X,Y=P(x,y); ativo=n==passo; v=n in visit; s=30 if ativo else 22
        cor=COR(n)
        g.rounded_rectangle([X-s,Y-s,X+s,Y+s],8,fill=cor if (ativo or v) else (205,207,203),outline=(40,40,44) if ativo else None,width=4)
        tx(g,(X,Y),str(n),(40 if ativo else 30),(20,20,22) if (ativo or v) else (130,134,130))
def robo(img,pos,rumo):
    X,Y=P(*pos); r=Image.new('RGBA',(220,220),(0,0,0,0)); h=ImageDraw.Draw(r); c=110   # desenhado apontando para cima
    h.rounded_rectangle([c-42,c-48,c+42,c+60],14,fill=(214,112,40,255),outline=(120,60,20),width=4)
    for dx in (-52,52): h.rounded_rectangle([c+dx-10,c-6,c+dx+10,c+52],6,fill=(35,35,38))
    for dx in (-17,17): h.ellipse([c+dx-8,c-60,c+dx+8,c-44],fill=(255,196,60))
    h.rectangle([c-14,c-8,c+14,c+18],fill=(30,30,34))
    r=r.rotate(rumo-90,resample=Image.BICUBIC,center=(c,c))
    rad=math.radians(rumo); cx=X-math.cos(rad)*46; cy=Y+math.sin(rad)*46    # a frente do robô fica no ponto do percurso
    img.paste(r,(int(cx-c),int(cy-c)),r)
def pilula(g,x,y,txt,cor,ativo=True):
    w=int(g.textlength(txt,font=f(30)))+50
    g.rounded_rectangle([x,y,x+w,y+60],30,fill=cor if ativo else (30,38,46),outline=cor,width=3); tx(g,(x+w/2,y+30),txt,30,(15,18,22) if ativo else CINZA); return w+16
def quadro(tt):
    img=Image.new('RGB',(1920,1080),BG); g=ImageDraw.Draw(img)
    pos,rumo,passo,k,visit=estado(tt)
    tx(g,(960,70),'O percurso: 18 passos' if passo is None else f'Passo {passo}',56,AMAR if passo is not None else BR)
    pista(img,g); badges(g,passo,visit); robo(img,pos,rumo); g=ImageDraw.Draw(img)
    # rodapé: o que o robô faz neste passo
    if passo is not None:
        x=140; y=910
        if passo>0:
            n=passo; w=pilula(g,x,y,f'{n} apito' + ('s' if n>1 else ''),(255,196,60)); x+=w
            for i in range(min(n,17)):   # bolinhas dos apitos, acendem conforme o passo
                on=i<=int(k*n*1.0)
                g.ellipse([x+i*26,y+22,x+i*26+16,y+38],fill=(255,196,60) if on else (60,66,74))
            x+=min(n,17)*26+30
        for a in ACAO[passo]: x+=pilula(g,x,y,ROT[a],{'LUZ':(255,230,120),'ESQ':(90,170,255),'VOLTA':(90,170,255),'FIM':VERDE}.get(a,VERDE))
        tx(g,(960,1030),'ilustração: no robô, cada apito dura 1 s ligado e 1 s desligado',24,CINZA,'Regular')
    else: tx(g,(960,950),'palmas, luz, apitos e manobras, nesta ordem (Figura 1 do enunciado)',34,CINZA,'Regular')
    return img
if len(sys.argv)>1:
    ts=[float(a) for a in sys.argv[2:]]; folha=Image.new('RGB',(1920,540*((len(ts)+1)//2)))
    for i,t in enumerate(ts): folha.paste(quadro(t).resize((960,540)),((i%2)*960,(i//2)*540))
    folha.save(sys.argv[1])
else:
    p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r',str(FPS),'-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',D+'/percurso_curto.mp4'],stdin=sp.PIPE)
    for i in range(NF): p.stdin.write(quadro(i/FPS).tobytes())
    p.stdin.close(); sys.exit(p.wait())
