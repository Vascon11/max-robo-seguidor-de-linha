"""Corte cru da versão grande (1920x1080): voz cortada, colagens e trilha."""
import json, os, re, subprocess as sp
D=os.path.dirname(os.path.abspath(__file__)); VC=os.path.dirname(D); V=os.path.dirname(VC); M=V+'/material_video_completo'; T=D+'/trechos'
def run(*a): sp.run([str(x) for x in a],check=True)
tr=json.load(open(VC+'/transcricao.json'))

def falas(audio, de=0, ate=999, tirar=()):
    """intervalos falados, sem pausas longas"""
    ws=[w for s in tr[audio] for w in s['palavras'] if w[0]>=de-0.05 and w[1]<=ate+0.05 and not any(a<=(w[0]+w[1])/2<=b for a,b in tirar)]
    out=[]
    for a,b,_ in ws:
        if out and a-out[-1][1]<0.7 and not any(out[-1][1]<=(x+y)/2<=a for x,y in tirar): out[-1][1]=b
        else: out.append([a,b])
    return [(audio,max(0,a-0.12),b+0.18) for a,b in out]

# trecho repetido do 21.38.04: fica a segunda leitura
rep=[s['ini'] for s in tr['21.38.04'] if s['texto'].startswith('Não passava')]
tirar38=[(rep[0]-0.05,rep[-1]-0.05)] if len(rep)>1 else []
# "um microprocessador," no 21.31.07
tirar31=[]
w31=[w for s in tr['21.31.07'] for w in s['palavras']]
for i,w in enumerate(w31):
    if 'microprocessador,' in w[2] and i and w31[i-1][2].strip()=='um': tirar31=[(w31[i-1][0],w[1])]
print('cortes:',tirar38,tirar31)

F=M+'/filmagens/'; P=M+'/fotos/'; E_=M+'/esquemas/'
chao=F+'2026-11-25_robo_no_chao.mp4'; placa=F+'2026-11-28_placa_e_fiacao.mp4'; pista30=F+'2026-11-30_robo_na_pista.mp4'
solda=F+'2026-11-30_solda_em_aula.mp4'; linha=F+'2026-12-02_seguindo_a_linha_aprovado.mp4'; painel=V+'/previa_linkedin_max_assembly.mp4'
frente=P+'max_frente.jpg'; mpista=P+'max_pista.jpg'; sup=P+'max_superior.jpg'; turma=P+'2026-11-30_turma_em_aula.jpeg'
banc=P+'2026-11-19_bancada_protoboard.jpeg'; fios=P+'2026-11-25_ligando_fios.jpeg'; pk=P+'placas_e_pickit.jpg'; chassi=P+'chassi_pontes_h.jpg'
cima=P+'Foto - chassi com motores (cima).jpg'; lado=P+'Foto - chassi com motores (lateral).jpg'; fluz=P+'Foto - fonte e sensor de luz.jpg'
fcomp=P+'Foto - fonte montada (componentes).jpg'; fsolda=P+'Foto - fonte montada (solda).jpg'; ponte=P+'Foto - ponte H na protoboard.jpg'
editor=P+'Print - editor, placa dos sensores 36x36.png'; m3d=P+'Print - modelo 3D montado.png'
ctrl=E_+'Módulo_Controle.jpg'; fonte=E_+'Circuito_Fonte_Driver_Motor.jpg'; mic=E_+'Microfone.jpg'; opt=E_+'Sensores_Ópticos.jpg'; luz=E_+'Sensor_Luz.png'; falante=E_+'Auto_Falante.png'
codigo=T+'/codigo.png'
v=lambda p,ini=0:(p,ini)
# blocos: (nome, falas, planos). Plano com lista = colagem lado a lado
B=[
('Abertura', falas('21.25.12'), [v(linha,0),[frente,mpista,sup],v(painel,3),[v(solda,5),v(placa,2),v(chao,0)]]),
('Surpresa', falas('21.29.12'), [fcomp]),
('O desafio', falas('21.31.07',tirar=tirar31), [turma,[frente,sup,mpista],ctrl,v(linha,4),pk,[opt,luz,mic],v(pista30,0),frente]),
('Hardware', falas('21.32.02'), [[m3d],editor,[lado,cima],ponte,v(solda,10),[fsolda,fcomp],v(placa,0),fluz]),
('Problemas', falas('21.32.51'), [banc,fonte,fios,opt,falante,v(chao,2),chassi,[v(placa,10),v(solda,30)],v(placa,16)]),
('Programação', falas('21.35.11'), [codigo,pk,fios,codigo,banc,v(linha,0),painel and v(painel,0)]),
('Código explicado', falas('21.53.46',ate=40.7), [v(painel,0),opt,v(painel,6),codigo,v(linha,6),v(painel,10),codigo]),
('Versão completa', falas('21.36.48'), [[luz,mic,falante],codigo,pk,v(pista30,8)]),
('Ajustes', falas('21.53.46',de=45.9,ate=56.1), [codigo,v(chao,6)]),
('Testes', falas('21.38.04',tirar=tirar38), [v(pista30,0),v(chao,0),[mpista,v(chao,4),sup],codigo,v(pista30,12),turma,v(linha,2),v(pista30,18),fios]),
('Com o professor', falas('21.38.41'), [turma,[turma,banc,fios]]),
('O grande teste', falas('21.39.18'), [mpista,frente,v(linha,8),v(pista30,20),v(painel,8)]),
('Percurso', 'original', [v(linha,0)]),
('Regulador', falas('21.42.31'), [v(linha,12),fcomp,fsolda,fonte,turma,frente]),
('Encerramento', falas('21.46.30'), [sup,editor,m3d,fcomp,[codigo,ctrl],turma,frente,v(linha,0),[frente,mpista,sup]]),
]

# imagem do código
os.makedirs(T,exist_ok=True)
asm=open(M+'/codigo/seguir_linha_para.asm').read()
corpo=asm[asm.index('\nLOOP'):asm.index('BRANCO_BRANCO                           ; mantém')]
fonte_mono=sp.run(['fc-match','-f','%{file}','monospace'],capture_output=True,text=True).stdout
open(T+'/codigo.txt','w').write(corpo.strip('\n'))
run('magick','-size','1920x1080','xc:#0b1015','-font',fonte_mono,'-pointsize','27','-fill','#d7f5e0','-annotate','+330+60','@'+T+'/codigo.txt',codigo)

# voz
partes=[]; linha_t=[]; t=0.0; n=0
def sil(d):
    global n,t
    f=f'{T}/a{n:03}.wav'; n+=1; run('ffmpeg','-v','error','-y','-f','lavfi','-i','anullsrc=r=48000:cl=mono','-t',f'{d:.3f}',f); partes.append(f); t+=d
for nome,fl,planos in B:
    ini=t
    if fl=='original':
        f=f'{T}/a{n:03}.wav'; n+=1; run('ffmpeg','-v','error','-y','-i',linha,'-vn','-ac','1','-ar','48000','-af','apad','-t','19.6',f); partes.append(f); t+=19.6
    else:
        for audio,a,b in fl:
            f=f'{T}/a{n:03}.wav'; n+=1; d=b-a
            run('ffmpeg','-v','error','-y','-ss',f'{a:.3f}','-i',f'{VC}/voz_limpa/{audio}.wav','-af',f'apad,afade=in:d=0.03,afade=out:st={d-0.05:.3f}:d=0.05','-t',f'{d:.3f}','-ar','48000','-ac','1',f); partes.append(f); t+=d
            sil(0.15)
        sil(0.6)
    linha_t.append((nome,ini,t,planos,fl=='original'))
open(T+'/voz.txt','w').write(''.join(f"file '{p}'\n" for p in partes))
run('ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',T+'/voz.txt','-c:a','pcm_s16le',D+'/voz_montada.wav')
total=t

# trilha: rock original, abaixado sob a voz
r=open(V+'/rock.py').read()
r=r.replace('DUR=19.32',f'DUR={total:.2f}').replace('m*=0.89','m*=0.7').replace("'/rock_original.wav'","'/trilha_base.wav'")
open(D+'/rock_longo.py','w').write(r); run(V+'/../../.venv/bin/python' if os.path.exists(V+'/../../.venv/bin/python') else 'python3',D+'/rock_longo.py')
run('ffmpeg','-v','error','-y','-i',D+'/trilha_base.wav','-i',D+'/voz_montada.wav','-filter_complex',
    '[0:a]volume=0.22[m];[1:a]aformat=channel_layouts=stereo[k];[m][k]sidechaincompress=threshold=0.02:ratio=8:attack=40:release=600[o]','-map','[o]',D+'/trilha_abaixada.wav')

# imagens
def preparar(p):
    if p.endswith('.mp4'): return p
    png=f"{T}/img_{re.sub(r'[^A-Za-z0-9]+','_',os.path.basename(p))}.png"
    corte=next((['-crop',g,'+repage'] for k,g in (('modelo 3D','760x700+390+380'),('editor','1180x640+300+295')) if k in p),[])
    if p!=codigo: run('magick',p,'-auto-orient',*corte,'-background','white','-flatten',png); return png
    return p
def tam(p):
    o=sp.run(['magick','identify','-format','%w %h',p],capture_output=True,text=True).stdout.split(); return int(o[0]),int(o[1])
segs=[]; k=0; marcas=[]
for nome,ini,fim,planos,orig in linha_t:
    marcas.append((nome,ini,fim))
    fa,fb=round(ini*30),round(fim*30); q=len(planos)
    for i,pl in enumerate(planos):
        nf=round(fa+(fb-fa)*(i+1)/q)-round(fa+(fb-fa)*i/q)
        itens=pl if isinstance(pl,list) else [pl]
        entradas=[]; filtros=[]; larg=1920//len(itens)
        for j,it in enumerate(itens):
            p,ss=it if isinstance(it,tuple) else (it,0)
            if p.endswith('.mp4'): entradas+=['-stream_loop','-1','-ss',str(ss),'-i',p]
            else: p=preparar(p); entradas+=['-loop','1','-framerate','30','-i',p]
            esquema=('/esquemas/' in (it if isinstance(it,str) else '')) or 'img_Print' in p or p==codigo
            deitado=not p.endswith('.mp4') and tam(p)[0]>tam(p)[1]
            if len(itens)>1 and not esquema:
                filtros.append(f'[{j}:v]fps=30,scale={larg}:1080:force_original_aspect_ratio=increase,crop={larg}:1080,setsar=1[x{j}]')
            elif len(itens)==1 and deitado and not esquema:
                filtros.append(f'[{j}:v]fps=30,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1[x{j}]')
            else:
                filtros.append(f'[{j}:v]fps=30,split[a{j}][b{j}];[a{j}]scale={larg}:1080:force_original_aspect_ratio=increase,crop={larg}:1080,boxblur=30:2,eq=brightness=-0.3[g{j}];[b{j}]scale={larg}:1080:force_original_aspect_ratio=decrease[f{j}];[g{j}][f{j}]overlay=(W-w)/2:(H-h)/2,setsar=1[x{j}]')
        fim_f=';'.join(filtros)+';'+''.join(f'[x{j}]' for j in range(len(itens)))+(f'hstack=inputs={len(itens)}[o]' if len(itens)>1 else 'null[o]')
        out=f'{T}/v{k:03}.mp4'; k+=1
        run('ffmpeg','-v','error','-y',*entradas,'-filter_complex',fim_f,'-map','[o]','-an','-frames:v',nf,'-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p',out)
        segs.append((out,nf))
json.dump(marcas,open(D+'/marcas.json','w'),ensure_ascii=False)

def fc(*a): return sp.run(['flatpak','run','--command=filmcraft-cli','ai.storyteller.filmcraft',*a],check=True,capture_output=True,text=True).stdout
proj=D+'/max_grande.fcproj'
fc('exec','file.newSequence','name=Max grande - cru','width=1920','height=1080','fps=30','--save-as',proj)
out=fc('--project',proj,'--save','exec','file.import',json.dumps({"paths":[s for s,_ in segs]+[D+'/voz_montada.wav',D+'/trilha_abaixada.wav']}))
itens=json.loads(out[out.index('{'):])['items']
L=[]
def c(i,**p): L.append(json.dumps({"id":i,"params":p},ensure_ascii=False))
c("sequence.settings",width=1920,height=1080,fps=30)
f=0
for i,(s,nf) in enumerate(segs):
    c("timeline.place",item=itens[i],track="V1",seconds=f/30); f+=nf
c("timeline.place",item=itens[-2],audioTrack="A1",seconds=0)
c("timeline.place",item=itens[-1],audioTrack="A2",seconds=0)
c("file.exportMedia",path=D+"/max_grande_cru.mp4",format="h264",wait=True)
open(D+'/montagem.jsonl','w').write('\n'.join(L)+'\n')
fc('--project',proj,'--save','run',D+'/montagem.jsonl')
for nome,a,b in marcas: print(f'{int(a//60)}:{int(a%60):02}-{int(b//60)}:{int(b%60):02} {nome}')
print('total',total,'planos',len(segs))
