import json
S='/mnt/dados/Documentos/faculdade/Projeto_A3_Robo/video'
L=[]
def c(i,**p): L.append(json.dumps({"id":i,"params":p},ensure_ascii=False))
c("file.newSequence",name="Previa",width=1080,height=1920,fps=30,fromItem=1)
c("sequence.settings",width=1080,height=1920,fps=30)
c("timeline.place",item=1,track="V1",seconds=0)
c("clip.fillFrame")
c("timeline.setTrack",track="A1",muted=True)
def txt(t,start,dur,y,size,track):
    c("graphics.newText",text=t,seconds=dur,size=size,font="Inter",fontStyle="Bold",position=[540,y],track=track,time=int(start*254016000000))
    c("graphics.set",props={"align":"center","position":[540,y],"fill_color":"#ffffff","background":True,"shadow":True})
txt("Max: robô seguidor de linha",0,4.5,230,66,1)
txt("PIC16F627A · Assembly",0,4.5,340,54,2)
txt("2 sensores ópticos CNY70",5,4.5,1640,60,1)
txt("Ponte H e PWM nos motores",10,5,1640,60,1)
txt("Prévia",15.8,3.8,230,84,1)
txt("Vídeo completo em breve",15.8,3.8,360,60,2)
c("file.exportMedia",path=S+"/export_com_trilha.mp4",format="h264",wait=True)
open(S+'/montagem.jsonl','w').write('\n'.join(L)+'\n')
