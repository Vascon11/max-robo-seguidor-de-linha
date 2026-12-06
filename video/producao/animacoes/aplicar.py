"""Põe as animações em V2 de uma cópia do projeto e exporta."""
import json, os, subprocess as sp
D=os.path.dirname(os.path.abspath(__file__)); G=os.path.dirname(D)+'/grande'
def fc(*a):
    return sp.run(['flatpak','run','--command=filmcraft-cli','ai.storyteller.filmcraft',*a],check=True,capture_output=True,text=True).stdout
P=G+'/max_grande_anim.fcproj'; plano=json.load(open(D+'/plano.json'))
nomes=list(plano)
out=fc('--project',P,'--save','exec','file.import',json.dumps({"paths":[f'{D}/{n}.mp4' for n in nomes]}))
ids=json.loads(out[out.index('{'):])['items']
for n,i in zip(nomes,ids):
    fc('--project',P,'--save','exec','timeline.place',json.dumps({"item":i,"track":"V2","seconds":plano[n][0]/30}))
fc('--project',P,'--save','exec','file.exportMedia',json.dumps({"path":G+'/max_grande_anim.mp4',"format":"h264","wait":True}))
v=sp.run(['ffprobe','-v','error','-show_entries','format=duration:stream=codec_type','-of','csv=p=0',G+'/max_grande_anim.mp4'],capture_output=True,text=True).stdout
print('exportado',v)
