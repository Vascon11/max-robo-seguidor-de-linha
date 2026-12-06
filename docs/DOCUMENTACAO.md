# Projeto A3 — Robô "Max": documentação do que foi feito

UC Microprocessadores e Microcontroladores (Prática). Escrito em 02/12/2026; seção de vídeo e canal atualizada em 06/12/2026.

## 1. Resultado

- **Projeto aprovado** pelo professor em 02/12/2026 (a última volta contou). Segundo o relato do grupo, o professor
  se impressionou e disse que ninguém tinha conseguido terminar com tudo funcionando (microfone, alto-falante,
  motores etc.).
- Depois da apresentação o **regulador de tensão queimou**. O Jingle Bells do final não chegou a ser ouvido.

## 2. O robô

- **PIC16F627A** (o chip marcado como 628A responde como 627A; 1024 palavras), Assembly, `gpasm`, PICkit 3.
- 2 sensores ópticos CNY70, 2 sensores de luz, microfone, alto-falante (oscilador CD4011), 2 pontes H
  (BD135 + BC548), 2 motores DC, bateria de 9 V separada para a ponte H.

| Pino do PIC | Função |
|---|---|
| RA0 (17) / RA1 (18) | óptico direito / esquerdo (preto = 0, branco = 1) |
| RA2 (1) | microfone |
| RA3 (2) / RA4 (3) | sensores de luz (0 = com luz) |
| RB0, RB1 | motor direito (RB0 = frente) |
| RB2, RB3 | motor esquerdo (RB2 = frente) |
| RB4 | alto-falante (pull-down de 100 kΩ) |
| MCLR (4) | reset (10 kΩ ao +5 V + botão ao GND) |

Pinagem, trajeto e materiais: `LEIA-ME.md`. Hardware em detalhe: `vault/`.

## 3. Linha do tempo

| Data | O que aconteceu |
|---|---|
| 31/08 – 21/09 | Compras e montagem da fonte. |
| 24/09 – 14/10 | Sensor de luz como "cérebro" no topo; placas reagrupadas; microfone redesenhado; ópticos em placa própria virada para o chão. |
| 18/10 | Motor esquerdo falhando: havia um BD136 (PNP) no lugar de um BD135. Alto-falante mudo por solda ruim; resistor de 100 kΩ no RB4. |
| 25/10 | Microfone: LED ficava aceso até o som seguinte. Canal óptico com defeito. |
| 04/11 | Gravação no Linux (MPLAB X 6.20 + gputils). |
| 25/11 | Código completo do professor gravado; passo 0 (luz) funcionando. |
| 26–28/11 | Teste com ESP32 (só o seguimento de linha foi portado; não foi usado no final). Ré do motor esquerdo: solda no 4-B e depois Q5. |
| 29/11 | Ópticos: faltava o GND dos resistores na placa dos CNY70. |
| 30/11 | Descoberto que o PIC é 16F627A (`-P16F627A`). |
| 01/12 | Dois PICs: seguidor de linha (PWM, 120/255) e código completo. Pista A4, relatório. |
| 02/12 | Testes em aula, ajustes no código completo, aprovação, vídeo. |

## 4. Programas finais

### PIC 1 — `firmware/seguir_linha_para.hex` (demonstração de seguir linha)
- Preto/preto: frente. Um lado no branco: para o motor daquele lado. Branco/branco por 60 ms: para até o reset.
- PWM por TMR0 (~1 kHz), `DUTY` = 120 (~47 %). Oscilador interno, reset ligado.
- É o código do vídeo de prévia.

### PIC 2 — `firmware/professor_pdf/professor_final_v3.hex` (percurso completo)
Base: código do professor ("Robô seguidor de Linha Completo.pdf", transcrito em `professor.asm`), adaptado.
Cristal 4 MHz, reset ligado.

| Mudança | Como ficou | Por quê |
|---|---|---|
| PWM por interrupção do Timer2 | `T2CON` = 0x05 (~1 kHz) | velocidade controlada |
| Duas velocidades | `DUTY_LINHA` = 120 na linha; `DUTY` = 145 nas manobras | bateria fraca; mais força nas manobras |
| Sensor de luz | basta **um** dos dois (passos 0, 3, 8, 13) | exigir os dois travava o robô |
| Meia volta (passos 6 e 11) | giro pulsado (~65 ms anda, ~65 ms para) | girava rápido demais |
| Passo 8 | após a luz, só passa do bloco preto do cruzamento | o giro precisava vir depois |
| Passo 9 | 9 apitos e **depois** gira no lugar até os 2 no preto (mín. `TEMPO_ESQ` = 6 × 65 ms) | ordem certa no cruzamento |
| Passo 13 | passa do bloco e gira no lugar, na mesma chamada | mesma manobra |
| Final (passo 17) | ritmo de Jingle Bells depois dos apitos | pedido do grupo |

O microfone (`PALMA_BATIDA`) é a rotina original do professor: funcionou no teste, **não houve correção em código**.

## 5. Percurso no código final

| Passo | Apitos | Ação |
|---|---|---|
| 0 | — | espera luz; segue até a faixa preta |
| 1 / 2 | 1 / 2 | espera 1 / 2 palmas |
| 3 | 3 | espera luz |
| 4, 5 | 4, 5 | segue |
| 6 | 6 | meia volta |
| 7 | 7 | 1 palma |
| 8 | 8 | luz; passa do bloco preto |
| 9 | 9 | gira no cruzamento |
| 10 | 10 | segue |
| 11 | 11 | meia volta |
| 12 | 12 | 1 palma |
| 13 | 13 | luz; passa do bloco e gira |
| 14 / 15 / 16 | 14 / 15 / 16 | 1 / 2 / 3 palmas |
| 17 | 17 | fim + música; na faixa seguinte, zerinho |

## 6. Problemas e soluções de 02/12

| Problema | Causa / hipótese | Solução |
|---|---|---|
| Saía sempre na mesma curva (seguir linha) | não confirmada | tentamos 105: mal andou; voltamos a 120 |
| Código completo apitava e não andava | PWM em ~3,9 kHz (erro da primeira adaptação) | PWM em ~1 kHz: andou |
| Só partia com os dois sensores de luz | lógica original | um sensor basta |
| Meia volta rápida demais | giro contínuo | giro pulsado |
| Errava a conversão no cruzamento | girava cedo e para o lado errado nesta pista | passar o bloco, apitar o passo 9 e só então girar |
| Robô fraco | bateria acabando | `DUTY` de manobra 145 |
| Regulador de tensão queimou | não investigada | pendente |

## 7. Observações importantes

- **Sentido da conversão:** o enunciado pede conversão **à esquerda** nos passos 8 e 13. No código final o giro é no
  sentido contrário ao da primeira versão (motor esquerdo para frente, direito para trás, ou seja, para a direita),
  porque foi o que funcionou na pista usada.
- O enunciado pede luz **nos dois olhos**; o código final aceita um.
- **v2 × v3:** a `professor_final_v2` foi a primeira a completar o percurso. A `v3` (giro depois do passo 9 e
  música) foi gravada e verificada em seguida; a música nunca foi ouvida.
- `DUTY` = 145 foi ajustado com bateria fraca; com bateria nova, testar 120.

## 8. Situação dos arquivos

| Arquivo | Situação |
|---|---|
| `seguir_linha_para.hex` | **final do PIC 1** |
| `professor_pdf/professor_final_v3.hex` | **final do PIC 2** |
| `seguir_linha_para_105.hex` | testado e descartado (mal andava) |
| `seguir_linha_para_112.hex`, `seguir_linha_2vel.hex` | nunca gravados |
| `professor_pdf/professor_pwm_1luz.hex` | falhou (3,9 kHz) |
| `professor_pdf/professor_1luz.hex` | nunca gravado |
| `professor_pdf/professor_pwm_1luz_1khz` → `final_1luz` → `giro_lento` → `esquerda` → `bloco` → `v2` | versões intermediárias, gravadas em sequência |
| `codigo_proprio/max_proprio.hex` | código escrito a partir do enunciado; sem teste no robô confirmado |

Gravar: ver `firmware/LEIA-ME.md` (`-TPPK3 -P16F627A -M -Y -W4.5`).

## 9. Vídeo e canal

### 9.1 Prévia de 02/12 (pasta `video/`)
- `previa_linkedin_max_assembly.mp4`: prévia com painel de sensores, motores e Assembly (1080×1920, 19 s, sem áudio).
  O painel é uma **animação ilustrativa**: o estado é estimado pelo giro do robô no vídeo, não capturado do PIC.
  Gerado por `painel_assembly.py` (usa o `.venv` da pasta `faculdade`, com OpenCV).
- `previa_linkedin_max.mp4`: versão simples com legendas (projeto FilmCraft `previa.fcproj`).

### 9.2 Vídeo completo (06/12) — pasta `video/video_completo/`
A edição foi feita no **jade** (`ssh jade.local`, mesmo caminho); os arquivos finais estão lá, não no notebook.

| Arquivo | Uso | Formato | Duração | Tamanho |
|---|---|---|---|---|
| `max_video_final_v3_2026-12-06.mp4` | YouTube | 1920×1080 | 7:57 | 696 MB |
| `max_video_vertical_completo_v2_2026-12-06.mp4` | LinkedIn | 1080×1920, legendas queimadas | 7:57 | 365 MB |
| `max_vertical_curto_90s_2026-12-06.mp4` | Instagram Reels | 1080×1920, legendas grandes | 1:26 | — |

- Áudio dos dois: −15,4 LUFS, pico −0,4 dBFS (normalizado com `loudnorm`). Fanfarra de vitória em 5:02,7.
- A voz foi gravada pelo grupo, limpa com `deep-filter` e transcrita (`transcricao.txt`); a trilha e as animações
  (código, percurso pela Figura 1, tentativas, problemas, regulador, aprovação) são geradas por scripts em
  `grande/` e `animacoes/`. Receita completa para refazer em `video_completo/ESTADO.md`.
- Corte curto para o Reels: `max_vertical_curto_90s_2026-12-06.mp4` (1080×1920, 86 s, legendas grandes e a voz do
  grupo), −15,2 LUFS, pico −2,6 dBFS; fanfarra de vitória em 1:04,5 ("ele conseguiu"). Só o áudio foi medido; o arquivo
  ainda não foi assistido. Projeto: `vertical/max_vertical_90s.fcproj`. Não serve para Stories (corta em 60 s).
- Os três exports antigos com áudio alto foram apagados do jade em 06/12. Restam só os três arquivos acima;
  `max_completo_v1.mp4` (antigo, sem voz) ficou onde estava.
- As animações do percurso seguem o trajeto em T da Figura 1 do enunciado (a primeira versão estava errada).

### 9.3 Arte do canal — pasta `video/canal/`
| Arquivo | Tamanho |
|---|---|
| `thumbnail_youtube_1280x720.png` | 1280×720 |
| `foto_perfil_800x800.png` | 800×800 (corte em círculo, já centralizada) |
| `banner_youtube_2560x1440.png` | 2560×1440 |
| `_previa_banner_area_segura.png` | só conferência da área segura, não subir |

Gerados por `criar.py`. Texto do banner: "MAX · Robô seguidor de linha · PIC16F627A · Assembly · Eletrônica · Robótica".

### 9.4 Cuidados na publicação
- Confirmar o ok das pessoas que aparecem e dar os créditos.
- No GitHub público não entram nomes/RAs, rostos ou vozes de terceiros nem material do professor
  (ver repositórios `max-robo-seguidor-de-linha`, público, e `Max`, privado).
- O Reels aceita até 3 min (o corte de 86 s serve); Stories corta em 60 s, então precisaria de outro corte.

## 10. Pendências

- [ ] Trocar o 7805. Com o PIC fora, conferir curto e medir 5 V na saída antes de recolocar.
- [ ] Atualizar o relatório (`Relatorio_Projeto_A3_Robo.docx`, ainda de 01/12) com estes resultados e exportar o PDF
      no ONLYOFFICE; conferir o nome do professor na capa.
- [ ] Publicar os vídeos (YouTube, LinkedIn) e subir thumbnail, foto de perfil e banner.
- [x] Vídeo completo explicando o projeto (06/12).
