"""Animações: desafio, problemas, ajustes, surpresa, regulador e aprovado."""
import json, math, os, random, subprocess as sp, sys
from PIL import Image, ImageDraw, ImageFont
from tempos import marcas, VC
D=os.path.dirname(os.path.abspath(__file__)); M=os.path.dirname(VC)+'/material_video_completo'
N='/usr/share/fonts/google-noto/'
def f(s,w='Bold'): return ImageFont.truetype(N+f'NotoSans-{w}.ttf',s)
BG=(11,16,21); CARD=(24,33,41); VERDE=(60,220,120); AMAR=(255,196,60); VERM=(255,90,90); CINZA=(120,132,145); BR=(240,244,248); AZUL=(90,170,255)
def k(t,ini,d=0.45):
    x=min(1,max(0,(t-ini)/d)); return x*x*(3-2*x)
def tx(g,xy,s,tam,cor=BR,w='Bold',anc='mm'): g.text(xy,s,font=f(tam,w),fill=cor,anchor=anc)
def card(g,cx,cy,w,h,cor): g.rounded_rectangle([cx-w/2,cy-h/2,cx+w/2,cy+h/2],20,fill=CARD,outline=cor,width=4)
def tela(): img=Image.new('RGB',(1920,1080),BG); return img,ImageDraw.Draw(img)
def nota(g,s='ilustração'): tx(g,(1890,1055),s,24,CINZA,'Regular','rm')

# ---------- desafio: começa em "O cérebro" (16,7 s do bloco) ----------
INI_DES=16.7
def desafio(t):
    t+=INI_DES; img,g=tela()
    if t<34.6:
        tx(g,(960,80),'O cérebro do Max' if t<25.6 else 'Não era só girar dois motores',60)
        itens=[(330,280,'Sensores ópticos','enxergam a linha',29.1,VERDE),(330,540,'Sensores de luz','esperam o sinal',31.4,AMAR),
               (330,800,'Microfone','ouve as palmas',33.5,AZUL),(1590,280,'Motor esquerdo','pela ponte H',26.6,VERM),
               (1590,540,'Motor direito','pela ponte H',27.1,VERM),(1590,800,'Alto-falante','conta com apitos',33.9,AZUL)]
        for x,y,nome,sub,ti,cor in itens:
            a=k(t,ti)
            if a<=0: continue
            xa,xb=(x+230,760) if x<960 else (1160,x-230)
            ya,yb=(y,540+(y-540)*0.45) if x<960 else (540+(y-540)*0.45,y)
            g.line([xa,ya,xa+(xb-xa)*a,ya+(yb-ya)*a],fill=cor,width=6)
            p=(t*0.9)%1
            if a==1: px,py=xa+(xb-xa)*p,ya+(yb-ya)*p; g.ellipse([px-10,py-10,px+10,py+10],fill=BR)
            card(g,x,y,460*a,150*a,cor)
            if a==1: tx(g,(x,y-26),nome,40); tx(g,(x,y+32),sub,30,CINZA,'Regular')
        e=k(t,19.6)
        for i in range(7):
            y=360+i*60; g.rectangle([700,y-8,760,y+8],fill=CINZA); g.rectangle([1160,y-8,1220,y+8],fill=CINZA)
        g.rounded_rectangle([760,310,1160,770],24,fill=(28,28,32),outline=VERDE,width=6)
        tx(g,(960,500),'PIC16F627A' if e>0 else 'PIC',58)
        if t>=22.4: tx(g,(960,590),'programado em Assembly',26,CINZA,'Regular')
    else:
        tx(g,(960,80),'E cumprir um percurso em etapas',60)
        pts={'A':(360,820),'B':(960,300),'C':(1560,820)}
        cam=[pts['A'],(380,420),pts['B'],(1540,420),pts['C'],pts['A']]
        g.line(cam,fill=(60,70,80),width=34,joint='curve')
        a=k(t,34.7,4.4)
        lens=[math.dist(p,q) for p,q in zip(cam,cam[1:])]; resta=a*sum(lens); feito=[cam[0]]; pos=cam[0]
        for p,q,l in zip(cam,cam[1:],lens):
            if resta>=l: feito.append(q); pos=q; resta-=l
            else: pos=(p[0]+(q[0]-p[0])*resta/l,p[1]+(q[1]-p[1])*resta/l); feito.append(pos); break
        g.line(feito,fill=VERDE,width=16,joint='curve')
        g.ellipse([pos[0]-30,pos[1]-30,pos[0]+30,pos[1]+30],fill=(214,112,40),outline=BR,width=5)
        for n,(x,y) in pts.items():
            g.ellipse([x-48,y-48,x+48,y+48],outline=AMAR,width=7,fill=CARD); tx(g,(x,y),n,50,AMAR)
        tx(g,(960,610),f'passo {min(17,int(a*17.99))}',90); tx(g,(960,700),'18 passos, de 0 a 17',34,CINZA,'Regular')
        if t>=37.4:
            g.rounded_rectangle([660,880,1260,1010],24,fill=CARD,outline=VERDE,width=5); tx(g,(960,945),'Assim nasceu o Max',48,VERDE)
        nota(g,'trajeto esquemático')
    return img

# ---------- problemas ----------
def miniatura(caminho,w,h):
    im=Image.open(caminho).convert('RGB'); r=min(w/im.width,h/im.height)
    im=im.resize((int(im.width*r),int(im.height*r))); base=Image.new('RGB',(w,h),(255,255,255)); base.paste(im,((w-im.width)//2,(h-im.height)//2)); return base
ESQ={n:miniatura(M+'/esquemas/'+a,1100,520) for n,a in (('gnd','Sensores_Ópticos.jpg'),('som','Auto_Falante.png'),('ponte','Circuito_Fonte_Driver_Motor.jpg'))}
def transistor(g,x,y,nome,cor,marca):
    g.rounded_rectangle([x-130,y-170,x+130,y+120],18,fill=(35,35,40),outline=cor,width=7)
    g.ellipse([x-38,y-140,x+38,y-64],fill=(150,155,162))
    for dx in (-75,0,75): g.rectangle([x+dx-11,y+120,x+dx+11,y+280],fill=(170,175,182))
    tx(g,(x,y+20),nome,58); tx(g,(x,y+360),marca,44,cor)
def problemas(t):
    img,g=tela()
    def topo(n,titulo,sub):
        tx(g,(960,80),f'Problema {n}: {titulo}',58,AMAR); tx(g,(960,155),sub,36,CINZA,'Regular')
    if t<8.9:
        topo(1,'o transistor era outro','motor esquerdo')
        transistor(g,640,500,'BD136',VERM,'PNP: o que estava')
        if t>=3.7: transistor(g,1280,500,'BD135',VERDE,'NPN: o certo')
        nota(g)
    elif t<13.0:
        topo(2,'faltava o GND','placa dos sensores ópticos'); img.paste(ESQ['gnd'],(410,300))
        if int(t*3)%2: g.ellipse([890,640,1030,780],outline=VERM,width=12)
        tx(g,(960,900),'sem o terra, a saída do sensor fica flutuando',44)
    elif t<16.7:
        topo(3,'solda ruim','alto-falante mudo'); img.paste(ESQ['som'],(410,300)); tx(g,(960,900),'resolvido ressoldando',44,VERDE)
    elif t<19.0:
        topo(4,'a marcha a ré','motor esquerdo'); img.paste(ESQ['ponte'],(410,300)); tx(g,(960,900),'primeiro a solda, depois o transistor Q5',44)
    elif t<27.2:
        tx(g,(960,170),'Tudo parecia montado certo...',64)
        for i,s in enumerate(['transistor ✓','ligações ✓','solda ✓','código ✓']):
            if t>=21.0+i*0.7: card(g,960,350+i*130,640,100,VERDE); tx(g,(960,350+i*130),s.replace(' ✓','  OK'),44,VERDE)
        if t>=25.7: g.rounded_rectangle([560,890,1360,1020],20,fill=(80,20,20),outline=VERM,width=6); tx(g,(960,955),'...e não funcionava',56,BR)
    else:
        a=k(t,27.2,0.6)
        tx(g,(960,430),'Muitas vezes o erro não estava no código',56)
        if t>=30.0: tx(g,(960,590),'estava num detalhe minúsculo',70,AMAR); tx(g,(960,700),'do hardware',70,AMAR)
    return img

# ---------- ajustes ----------
def ajustes(t):
    img,g=tela()
    if t<5.8:
        tx(g,(960,90),'Ajuste na pista: um sensor de luz basta',58)
        for x,lit,nome in ((660,t>=4.1,'olho esquerdo'),(1260,False,'olho direito')):
            g.ellipse([x-170,370,x+170,710],fill=(255,230,120) if lit else (45,52,60),outline=BR,width=8)
            tx(g,(x,790),nome,40,CINZA,'Regular')
        if t>=4.6: tx(g,(960,930),'antes: os dois  ·  depois: qualquer um',48,VERDE)
    else:
        tx(g,(960,90),'Meia-volta aos soquinhos',62,AMAR)
        u=t-5.8; ciclo=0.7; n=int(u/ciclo); anda=(u%ciclo)<ciclo/2
        ang=min(180,n*30+min(1,(u%ciclo)/(ciclo/2))*30)
        r=Image.new('RGBA',(600,600),(0,0,0,0)); h=ImageDraw.Draw(r)
        for x in (95,445): h.rounded_rectangle([x,300,x+60,470],18,fill=(35,35,38),outline=VERDE if anda and ang<180 else VERM,width=9)
        h.rounded_rectangle([170,140,430,470],40,fill=(214,112,40),outline=(120,60,20),width=6)
        for x in (255,345): h.ellipse([x-30,155,x+30,215],fill=(20,20,22),outline=AMAR,width=8)
        r=r.rotate(-ang,resample=Image.BICUBIC,center=(300,320)); img.paste(r,(660,220),r); g=ImageDraw.Draw(img)
        tx(g,(960,900),'anda' if anda and ang<180 else 'para',64,VERDE if anda and ang<180 else VERM)
        tx(g,(960,985),'no robô: cerca de 65 ms anda, 65 ms para (aqui, bem mais lento)',32,CINZA,'Regular')
    return img

# ---------- 7805 ----------
def chip7805(g,img,queimado,tf):
    g.rounded_rectangle([780,210,1140,420],20,fill=(175,180,188)); g.ellipse([925,250,995,320],fill=BG)
    g.rounded_rectangle([780,380,1140,720],14,fill=(32,32,36),outline=VERM if queimado else CINZA,width=6)
    tx(g,(960,520),'7805',100); tx(g,(960,620),'regulador de 5 V',34,CINZA,'Regular')
    for x in (850,960,1070): g.rectangle([x-18,720,x+18,920],fill=(175,180,188))
    if not queimado: return img
    base=img.convert('RGBA'); rnd=random.Random(5)
    for i in range(36):
        x0=rnd.uniform(-110,110)
        if i/36>=tf*0.45: continue
        fase=(tf*0.45+i/36)%1; x=960+x0+math.sin(fase*6+i)*50*fase; y=205-fase*190; r=16+fase*48
        c=Image.new('RGBA',base.size,(0,0,0,0)); ImageDraw.Draw(c).ellipse([x-r,y-r,x+r,y+r],fill=(220,224,230,int(80*(1-fase))))
        base.alpha_composite(c)
    return base.convert('RGB')
def surpresa(t):
    img,g=tela(); img=chip7805(g,img,True,1.5+t); g=ImageDraw.Draw(img); nota(g); return img
def regulador(t):  # começa em 2,7 s do bloco ("exatamente depois...")
    t+=2.7; img,g=tela()
    img=chip7805(g,img,t>=6.3,max(0,t-6.3)); g=ImageDraw.Draw(img)
    tx(g,(960,995),'Depois de completar o percurso...' if t<6.3 else '...o regulador queimou',62,BR if t<6.3 else VERM)
    nota(g); return img
def aprovado(t):
    img,g=tela(); a=k(t,0,0.35); s=int(150-40*a)
    g.rounded_rectangle([960-640,540-250,960+640,540+250],40,outline=VERDE,width=14)
    tx(g,(960,455),'PROJETO',s,VERDE); tx(g,(960,625),'APROVADO',s,VERDE); return img

def b(nome): return marcas[nome]
CENAS={ # nome: (função, início no vídeo, duração)
 'desafio':(desafio,b('O desafio')[0]+INI_DES,b('O desafio')[1]-b('O desafio')[0]-INI_DES),
 'surpresa':(surpresa,b('Surpresa')[0],b('Surpresa')[1]-b('Surpresa')[0]),
 'problemas':(problemas,b('Problemas')[0],b('Problemas')[1]-b('Problemas')[0]),
 'ajustes':(ajustes,b('Ajustes')[0],b('Ajustes')[1]-b('Ajustes')[0]),
 'regulador':(regulador,b('Regulador')[0]+2.7,8.3),
 'aprovado':(aprovado,b('Regulador')[0]+16.2,3.0),
}
if __name__=='__main__':
    if sys.argv[1:2]==['amostra']:
        am=[('desafio',16),('desafio',21),('surpresa',1),('problemas',5),('problemas',11),('problemas',24),('ajustes',5),('ajustes',8),('regulador',6),('aprovado',2)]
        folha=Image.new('RGB',(1920,540*5))
        for i,(n,t) in enumerate(am): folha.paste(CENAS[n][0](t).resize((960,540)),((i%2)*960,(i//2)*540))
        folha.save(sys.argv[2]); sys.exit()
    plano={}
    for nome,(fn,ini,dur) in CENAS.items():
        a=round(ini*30); n=round((ini+dur)*30)-a; plano[nome]=(a,n)
        p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',f'{D}/{nome}.mp4'],stdin=sp.PIPE)
        for i in range(n): p.stdin.write(fn(i/30).tobytes())
        p.stdin.close()
        if p.wait(): sys.exit(1)
    json.dump(plano,open(D+'/plano.json','w')); print(plano)
