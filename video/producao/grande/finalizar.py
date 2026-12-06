"""Etapa 3: zoom e movimento, efeitos sonoros, e export final com ffmpeg."""
import json, os, re, subprocess as sp, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
G=os.path.dirname(os.path.abspath(__file__)); VC=os.path.dirname(G); A=VC+'/animacoes'; T=G+'/trechos_final'
os.makedirs(T,exist_ok=True)
def run(*a): sp.run([str(x) for x in a],check=True)
# reaproveita a lista de planos do corte cru
src=open(G+'/montar_cru.py').read()
ns={'__file__':G+'/montar_cru.py'}; exec(src[:src.index('# imagem do código')],ns)
B,M,codigo_antigo=ns['B'],ns['M'],ns['codigo']
marcas={m[0]:(m[1],m[2]) for m in json.load(open(G+'/marcas.json'))}

# código em duas colunas, inteiro
asm=open(M+'/codigo/seguir_linha_para.asm').read()
linhas=asm[asm.index('\nLOOP'):asm.index('; ---------- fim do percurso')].strip('\n').split('\n')
img=Image.new('RGB',(1920,1080),(11,16,21)); g=ImageDraw.Draw(img); mono=ImageFont.truetype('/usr/share/fonts/google-noto/NotoSansMono-Regular.ttf',20)
meio=(len(linhas)+1)//2; passo=min(30,1020//meio)
for i,l in enumerate(linhas):
    g.text((40+(i//meio)*950,30+(i%meio)*passo),l[:76],font=mono,fill=(215,245,224))
codigo=T+'/codigo.png'; img.save(codigo)

def tam(p): im=Image.open(p); return im.size
def preparar(p):
    png=f"{T}/img_{re.sub(r'[^A-Za-z0-9]+','_',os.path.basename(p))}.png"
    corte=next((['-crop',x,'+repage'] for k,x in (('modelo 3D','760x700+390+380'),('editor','1180x640+300+295')) if k in p),[])
    run('magick',p,'-auto-orient',*corte,'-background','white','-flatten',png); return png
def fundo(j,larg,sai):
    return f'[{j}:v]fps=30,split[a{j}][b{j}];[a{j}]scale={larg}:1080:force_original_aspect_ratio=increase,crop={larg}:1080,boxblur=30:2,eq=brightness=-0.3[g{j}];[b{j}]scale={larg}:1080:force_original_aspect_ratio=decrease[f{j}];[g{j}][f{j}]overlay=(W-w)/2:(H-h)/2,setsar=1[{sai}]'
segs=[]; conta=[0,0]
def plano(itens,nf):
    k=conta[0]; conta[0]+=1; entradas=[]; filtros=[]; larg=1920//len(itens); tem_video=False
    for j,it in enumerate(itens):
        p,ss=it if isinstance(it,tuple) else (it,0)
        orig=p
        if p.endswith('.mp4'): entradas+=['-stream_loop','-1','-ss',str(ss),'-i',p]; tem_video=True
        else:
            p=codigo if p==codigo_antigo else preparar(p); entradas+=['-loop','1','-framerate','30','-i',p]
        esquema='/esquemas/' in orig or 'Print' in orig or orig==codigo_antigo
        if 'assembly' in orig:  # painel vertical: vídeo à esquerda, lógica à direita
            filtros.append(f'color=c=0x0b1015:s=1920x1080:r=30[c{j}];[{j}:v]fps=30,split[t{j}][u{j}];[t{j}]crop=1080:940:0:0,scale=930:-2[l{j}];[u{j}]crop=1080:980:0:940,scale=950:-2[r{j}];[c{j}][l{j}]overlay=10:(H-h)/2:shortest=1[m{j}];[m{j}][r{j}]overlay=955:(H-h)/2:shortest=1,setsar=1[x{j}]')
        elif len(itens)>1 and not esquema:
            filtros.append(f'[{j}:v]fps=30,scale={larg}:1080:force_original_aspect_ratio=increase,crop={larg}:1080,setsar=1[x{j}]')
        elif len(itens)==1 and not tem_video and not esquema and tam(p)[0]>tam(p)[1]:
            filtros.append(f'[{j}:v]fps=30,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1[x{j}]')
        else: filtros.append(fundo(j,larg,f'x{j}'))
    junta=''.join(f'[x{j}]' for j in range(len(itens)))+(f'hstack=inputs={len(itens)}[h]' if len(itens)>1 else 'null[h]')
    if tem_video: mov='[h]null[o]'
    else:  # zoom lento, alternando aproximar e afastar
        forca=0.04 if any('/esquemas/' in str(i) or str(i)==codigo_antigo for i in itens) else 0.10
        z=f'1+{forca}*on/{nf}' if conta[1]%2==0 else f'1+{forca}*(1-on/{nf})'; conta[1]+=1
        mov=f"[h]scale=3840:2160,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30[o]"
    out=f'{T}/v{k:03}.mp4'
    run('ffmpeg','-v','error','-y',*entradas,'-filter_complex',';'.join(filtros+[junta,mov]),'-map','[o]','-an','-frames:v',nf,'-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p',out)
    segs.append(out)
for nome,fl,planos in B:
    ini,fim=marcas[nome]; fa,fb=round(ini*30),round(fim*30); q=len(planos)
    for i,pl in enumerate(planos):
        nf=round(fa+(fb-fa)*(i+1)/q)-round(fa+(fb-fa)*i/q)
        itens=pl if isinstance(pl,list) else [pl]
        if len(itens)>1 and all(isinstance(x,str) and '/esquemas/' in x for x in itens):  # um esquema por vez
            for j,x in enumerate(itens): plano([x],round(nf*(j+1)/len(itens))-round(nf*j/len(itens)))
        else: plano(itens,nf)
print('planos',len(segs),flush=True)

# ---------- efeitos sonoros sintetizados ----------
SR=48000; total=marcas['Encerramento'][1]; fx=np.zeros(int(total*SR)+SR); rng=np.random.default_rng(3)
def tt(d): return np.arange(int(d*SR))/SR
def por(t,x,v):
    i=int(t*SR); x=x[:len(fx)-i]; fx[i:i+len(x)]+=x*v
erro=lambda: np.sign(np.sin(2*np.pi*140*tt(.32)))*(((tt(.32)%.16)<.12))*np.exp(-tt(.32)*3)
clique=lambda: np.sin(2*np.pi*1800*tt(.05))*np.exp(-tt(.05)*90)
pop=lambda: np.sin(2*np.pi*np.cumsum(300+2500*tt(.09))/SR)*np.exp(-tt(.09)*35)
def whoosh():
    x=tt(.5); n=np.convolve(rng.uniform(-1,1,len(x)),np.ones(14)/14,'same'); return n*np.sin(np.pi*x/.5)**2*2
def estalo():
    x=tt(1.4); return rng.uniform(-1,1,len(x))*(np.exp(-x*25)+0.18*np.exp(-x*2)*(rng.random(len(x))>0.97)*4)
def impacto():
    x=tt(.9); return np.sin(2*np.pi*np.cumsum(45+90*np.exp(-x*18))/SR)*np.exp(-x*5)+rng.uniform(-1,1,len(x))*np.exp(-x*30)*0.4
plan=json.load(open(A+'/plano.json'))
inicio={n:a/30 for n,(a,_) in plan.items()}; inicio['codigo']=marcas['Código explicado'][0]
for n in ('desafio','problemas','codigo','ajustes','regulador'): por(max(0,inicio[n]-0.25),whoosh(),0.18)
d0=inicio['desafio']-16.7
for t in (19.6,26.6,27.1,29.1,31.4,33.5,33.9): por(d0+t,pop(),0.25)
por(d0+37.4,impacto(),0.3)
p0=inicio['problemas']
for t in (0.1,8.9,13.0,16.7,25.7): por(p0+t,erro(),0.13)
for i in range(4): por(p0+21.0+i*0.7,pop(),0.2)
cod=open(A+'/codigo.py').read(); c={'__file__':A+'/codigo.py'}; exec(cod[:cod.index('if len(sys.argv)>1')],c)
ant=None
for i in range(int(c['T_SENS']*30),int(c['T_PWM']*30)):
    e=c['estado'](i/30)
    if ant is not None and e!=ant: por(inicio['codigo']+i/30,clique(),0.22)
    ant=e
por(inicio['surpresa'],estalo(),0.3)
r0=marcas['Regulador'][0]; por(r0+6.3,estalo(),0.35); por(inicio['aprovado'],impacto(),0.55)
por(total-0.9 if False else marcas['Percurso'][0]-0.25,whoosh(),0.2)
fx=np.clip(fx,-1,1)
with wave.open(G+'/efeitos.wav','wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((fx*32767).astype('<i2').tobytes())

# ---------- montagem final ----------
open(T+'/lista.txt','w').write(''.join(f"file '{s}'\n" for s in segs))
base=T+'/base.mp4'; run('ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',T+'/lista.txt','-c','copy',base)
anims=[(f'{A}/codigo.mp4',round(marcas['Código explicado'][0]*30)/30)]+[(f'{A}/{n}.mp4',a/30) for n,(a,_) in plan.items()]
ent=['-i',base]; filt=[]; ult='0:v'
for i,(p,t) in enumerate(anims,1):
    ent+=['-i',p]; d=float(sp.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
    filt.append(f"[{i}:v]setpts=PTS-STARTPTS+{t:.4f}/TB[a{i}];[{ult}][a{i}]overlay=eof_action=pass:enable='between(t,{t-0.001:.4f},{t+d-0.001:.4f})'[o{i}]"); ult=f'o{i}'
n=len(anims)+1
ent+=['-i',G+'/voz_montada.wav','-i',G+'/trilha_abaixada.wav','-i',G+'/efeitos.wav']
filt.append(f'[{n}:a]aformat=channel_layouts=stereo[v];[{n+1}:a]aformat=channel_layouts=stereo[m];[{n+2}:a]aformat=channel_layouts=stereo[e];[v][m][e]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.89:level=false[som]')
saida=G+'/max_grande_final_v1.mp4'
comum=['ffmpeg','-v','error','-y',*ent,'-filter_complex',';'.join(filt),'-map',f'[{ult}]','-map','[som]','-c:a','aac','-b:a','192k','-pix_fmt','yuv420p','-t',f'{total:.3f}']
if sp.run(comum+['-c:v','h264_nvenc','-preset','p5','-cq','21','-b:v','0',saida]).returncode:
    print('sem NVENC, usando processador'); run(*comum,'-c:v','libx264','-preset','fast','-crf','20',saida)
else: print('codificado na placa de vídeo')
print('pronto')
