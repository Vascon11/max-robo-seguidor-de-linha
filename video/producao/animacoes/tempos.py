"""Converte os tempos das palavras dos áudios para tempos dentro de cada bloco do vídeo."""
import json, os
VC=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tr=json.load(open(VC+'/transcricao.json')); marcas={m[0]:(m[1],m[2]) for m in json.load(open(VC+'/grande/marcas.json'))}
BLOCOS={'Surpresa':('21.29.12',0,999,[]),'O desafio':('21.31.07',0,999,[(19.79,20.75)]),'Problemas':('21.32.51',0,999,[]),
 'Ajustes':('21.53.46',45.9,56.1,[]),'Regulador':('21.42.31',0,999,[])}
def palavras(bloco):
    audio,de,ate,tirar=BLOCOS[bloco]
    ws=[w for s in tr[audio] for w in s['palavras'] if w[0]>=de-0.05 and w[1]<=ate+0.05 and not any(a<=(w[0]+w[1])/2<=b for a,b in tirar)]
    grupos=[]
    for w in ws:
        g=grupos[-1] if grupos else None
        if g and w[0]-g[-1][1]<0.7 and not any(g[-1][1]<=(x+y)/2<=w[0] for x,y in tirar): g.append(w)
        else: grupos.append([w])
    t=0; out=[]
    for g in grupos:
        a,b=max(0,g[0][0]-0.12),g[-1][1]+0.18
        out+=[(t+w[0]-a,w[2].strip()) for w in g]; t+=b-a+0.15
    return out
