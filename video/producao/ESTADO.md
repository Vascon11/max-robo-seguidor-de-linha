# Vídeo do Max: onde paramos (05/12/2026)

## Arquivos principais
- `grande/max_grande_final_v1.mp4`: versão atual (6:32, 1920x1080), com animações, zoom e efeitos.
- `grande/max_grande_cru.mp4` e `grande/max_grande_anim.mp4`: etapas anteriores.
- `max_completo_v1.mp4`: curta antiga de 90 s, só com legendas, SEM a voz.
- `voz/` originais, `voz_limpa/` sem ruído, `transcricao.txt` / `.json`.

## Como refazer (rodar de dentro de `video_completo/`, nesta ordem)
1. `.venv-voz/bin/python transcrever.py` (só se mudar a voz)
2. `python3 grande/montar_cru.py`: cortes da voz, planos, trilha, `marcas.json`.
   Ele cria `max_grande.fcproj`: renomear o antigo antes de rodar de novo.
3. `python3 animacoes/codigo.py` e `python3 animacoes/outras.py`
4. `python3 grande/finalizar.py`: zoom, efeitos e export com ffmpeg (~14 min).
   Sobrescreve `max_grande_final_v1.mp4`: mudar o nome da saída para v2.
5. Ajustar o volume depois (o passo 4 não faz):
   `ffmpeg -i v.mp4 -c:v copy -af loudnorm=I=-15:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 192k saida.mp4`

Se um áudio mudar de duração, os tempos escritos à mão nas animações e nos efeitos precisam ser revistos.

O `max_grande_anim.fcproj` (FilmCraft) tem as animações, mas não o zoom nem os efeitos.

## Pendências
- [ ] Ajustes do usuário depois de assistir a v1 (ainda não informados).
- [ ] GitHub: a voz promete o link; confirmar se o repositório está público ou cortar a frase.
- [ ] Conferir de ouvido: "BD136 / BD135", "marcha a ré", "os dois motores no branco" (seria "sensores").
- [ ] Conferir o som original do trecho 5:05–5:25 (clipe de 02/12; pode não ser a volta completa).
- [ ] Ok das pessoas que aparecem.
- [ ] Créditos (sete nomes na capa do relatório).
- [ ] Imagens que faltam: 7805 queimado de verdade, closes das placas, vídeo da volta completa.
- [ ] Curta de 90 s com a voz, vertical, para LinkedIn e Instagram.
- [ ] Relatório desatualizado (é anterior à aprovação).

## 06/12/2026: novos materiais e projeto para editar junto
- Projeto de edição: `video/video_completo/max_edicao_junto.fcproj` (sequência 1920x1080, 30 fps). Tem a v1 na linha do tempo e, no bin: `Max_video_completo.mp4` (107 s, edição do usuário), `novos/take_completou_precisa_cortes.mp4` (6:00), `novos/take_falhou_virar_esquerda.mp4` (2:28) e `novos/take_falhou_180.mp4` (3:42). O `video/video_completo.fcproj` é do usuário e não foi tocado.
- O enunciado oficial é `Projeto A3.pdf` (Figura 1: trajeto em T, A à direita, B à esquerda, C no ramo de cima; passos 0 a 17). A animação do trajeto do vídeo foi desenhada errada (triângulo): refazer com a Figura 1.
- O PDF diz PIC16F628A (o chip real é 627A) e não fala em "obstáculos" (a voz diz "enfrentando alguns obstáculos").
