"""Thumbnail, foto de perfil e banner do canal (Max, robô seguidor de linha)."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D=os.path.dirname(os.path.abspath(__file__)); F=D+'/../material_video_completo/fotos/'
BLACK_F='/usr/share/fonts/rsms-inter-fonts/Inter-Black.ttf'; BOLD_F='/usr/share/fonts/rsms-inter-fonts/Inter-Bold.ttf'; MED_F='/usr/share/fonts/rsms-inter-fonts/Inter-Medium.ttf'
BG=(11,16,21); VERDE=(55,214,122); AMBAR=(255,196,0); AZUL=(0,176,240); LARANJA=(237,125,49); BRANCO=(245,247,250)
def fonte(p,s): return ImageFont.truetype(p,s)
def fundo(w,h):
    im=Image.new('RGB',(w,h),BG); d=ImageDraw.Draw(im)
    for y in range(h):  # gradiente suave
        k=y/h; d.line([(0,y),(w,y)],fill=(int(11+10*k),int(16+14*k),int(21+20*k)))
    return im
def robo(arq,caixa,saida,raio=0):
    im=Image.open(F+arq).convert('RGB').crop(caixa).resize(saida,Image.LANCZOS)
    if raio:
        m=Image.new('L',saida,0); ImageDraw.Draw(m).rounded_rectangle([0,0,saida[0]-1,saida[1]-1],raio,fill=255); im.putalpha(m)
    return im
def brilho(base,xy,r,cor,alfa=110):
    g=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(g); d.ellipse([xy[0]-r,xy[1]-r,xy[0]+r,xy[1]+r],fill=cor+(alfa,))
    g=g.filter(ImageFilter.GaussianBlur(r/2.2)); base.paste(g,(0,0),g)
def pilula(d,x,y,txt,f,cor_fundo,cor_txt,px=26,py=12):
    w=d.textlength(txt,font=f); h=f.size
    d.rounded_rectangle([x,y,x+w+2*px,y+h+2*py+6],radius=(h+2*py)//2+3,fill=cor_fundo); d.text((x+px,y+py),txt,font=f,fill=cor_txt); return w+2*px
def linha_pista(d,x0,x1,y,esp,gaps=()):
    d.rectangle([x0,y-esp//2,x1,y+esp//2],fill=(0,0,0))
    for g in gaps: d.rectangle([g,y-esp//2-2,g+esp//2,y+esp//2+2],fill=(BG[0]+6,BG[1]+8,BG[2]+10))
def numeros(d,pts,f):
    cores=[AMBAR]*7+[AZUL]*5+[(146,208,80)]*6
    for i,(x,y) in enumerate(pts):
        c=cores[i%18]; d.rounded_rectangle([x,y,x+f.size*1.5,y+f.size*1.4],6,fill=c,outline=(0,0,0),width=3)
        t=str(i%18); w=d.textlength(t,font=f); d.text((x+f.size*0.75-w/2,y+f.size*0.1),t,font=f,fill=(0,0,0) if c!=AZUL else (255,255,255))
# ---------------- thumbnail 1280x720 ----------------
W,H=1280,720; im=fundo(W,H).convert('RGBA'); brilho(im,(330,380),330,VERDE,70); d=ImageDraw.Draw(im)
linha_pista(d,0,W,640,34,gaps=(180,520,900))
foto=robo('max_frente.jpg',(10,210,890,1150),(540,576),raio=40)
sombra=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sombra).rounded_rectangle([46,66,606,650],40,fill=(0,0,0,170)); sombra=sombra.filter(ImageFilter.GaussianBlur(18)); im.alpha_composite(sombra)
borda=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(borda).rounded_rectangle([34,34,34+560+0,34+596],44,fill=VERDE+(255,)); im.alpha_composite(borda)
im.alpha_composite(foto,(44,44)); d=ImageDraw.Draw(im)
x=640
pilula(d,x,70,'PROJETO DE FACULDADE',fonte(BOLD_F,30),AMBAR,(0,0,0))
d.text((x-6,128),'MAX',font=fonte(BLACK_F,250),fill=BRANCO)
d.text((x,392),'ROBÔ SEGUIDOR',font=fonte(BLACK_F,70),fill=VERDE)
d.text((x,472),'DE LINHA',font=fonte(BLACK_F,70),fill=VERDE)
pilula(d,x,566,'100% EM ASSEMBLY',fonte(BLACK_F,40),(255,255,255),(0,0,0),px=28,py=14)
im.convert('RGB').save(D+'/thumbnail_youtube_1280x720.png')
# ---------------- foto de perfil 800x800 ----------------
S=800; im=fundo(S,S).convert('RGBA'); brilho(im,(400,400),360,VERDE,95); d=ImageDraw.Draw(im)
r=robo('max_frente.jpg',(30,250,870,1090),(660,660)).convert('RGBA')
m=Image.new('L',(660,660),0); ImageDraw.Draw(m).ellipse([0,0,659,659],fill=255); r.putalpha(m)
d.ellipse([60,60,740,740],fill=VERDE); im.alpha_composite(r,(70,70))
im.convert('RGB').save(D+'/foto_perfil_800x800.png')
# ---------------- banner 2560x1440 (área segura 1546x423 no centro) ----------------
W,H=2560,1440; im=fundo(W,H).convert('RGBA'); brilho(im,(1100,720),520,VERDE,55); d=ImageDraw.Draw(im)
# trajeto em T ao fundo, bem discreto (Figura 1 do enunciado)
pista=(24,32,40)
d.rectangle([0,1120,W,1120+54],fill=pista); d.rectangle([1500,540,1500+54,1120],fill=pista)
d.rectangle([0,500,1500,500+54],fill=pista)
for g in (240,760,1900): d.rectangle([g,1100,g+50,1200],fill=BG)
numeros_pts=[(2310,1235),(1930,1235),(1560,1235),(1470,1235),(1370,1235),(780,1235),(250,1235),(260,1000),(1560,430),(250,380),(760,380)]
f=fonte(BLACK_F,34)
cores=[AMBAR]*7+[AZUL]*2+[(146,208,80)]*2
for (x,y),c,t in zip(numeros_pts,cores,['0','1','2','3','4','5','6','7','9','11','10']):
    d.rounded_rectangle([x,y,x+64,y+56],8,fill=tuple(int(v*0.55) for v in c)); w=d.textlength(t,font=f); d.text((x+32-w/2,y+8),t,font=f,fill=(10,14,18))
# área segura: texto à esquerda, robô à direita
x0=530; y0=522
pilula(d,x0,y0,'PROJETO DE FACULDADE',fonte(BOLD_F,32),AMBAR,(0,0,0))
d.text((x0-8,y0+44),'MAX',font=fonte(BLACK_F,210),fill=BRANCO)
d.text((x0+4,y0+262),'Robô seguidor de linha',font=fonte(BOLD_F,54),fill=VERDE)
d.text((x0+4,y0+332),'PIC16F627A · Assembly · Eletrônica · Robótica',font=fonte(MED_F,30),fill=(200,210,220))
foto=robo('max_frente.jpg',(10,210,890,1150),(330,352),raio=34)
d.rounded_rectangle([1696,540,1696+338,540+360],40,fill=VERDE); im.alpha_composite(foto,(1700,544))
im.convert('RGB').save(D+'/banner_youtube_2560x1440.png')
# prévia: banner com a área segura marcada
pv=im.convert('RGB').copy(); dd=ImageDraw.Draw(pv); dd.rectangle([507,508,2053,932],outline=(255,0,0),width=4); pv.resize((1280,720)).save(D+'/_previa_banner_area_segura.png')
print('ok')
