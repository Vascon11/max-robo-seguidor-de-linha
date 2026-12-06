# Max: robô estrategista seguidor de linha

**Relatório do Projeto A3** · Universidade São Judas Tadeu · São Paulo, 2026
Grupo de 7 alunos · Disciplina: Microprocessadores e Microcontroladores (Prática)
<!-- TODO(autor): conferir o nome da disciplina e do professor; o relatório .docx antigo trazia "Sistemas Digitais". -->

## Resumo

O Max é um robô que segue uma faixa preta de 40 mm e executa uma ação em cada uma das 18 faixas brancas do trajeto
(passos 0 a 17): esperar luz, emitir bipes, contar palmas, fazer meia-volta e virar. Usa um **PIC16F627A** programado em
**Assembly**, três tipos de sensor (ópticos de reflexão, fototransistores de luz e microfone), um alto-falante como saída e duas pontes H discretas montadas em placa perfurada.

**Resultado:** o projeto foi **aprovado em 02/12/2026**. Na apresentação o robô completou o percurso com todos os módulos
funcionando (microfone, alto-falante, motores, luz). Depois da apresentação o regulador de tensão 7805 queimou; a causa não
foi investigada. O relatório anterior (01/12) dizia que o robô ainda não completava o seguimento de linha: este
documento substitui aquele estado.

## 1. Objetivo e enunciado

O robô sai do ponto **A**, vai até **B**, segue até **C** e retorna a **A** pela faixa preta (trajeto em T, Figura 1 do
enunciado). Em cada faixa branca ele **para**, emite N bipes (N = número do passo; 1 s ligado, 1 s desligado) e só então
continua, conforme a tabela.

| Passo | Para voltar a andar | Extra |
|---|---|---|
| 0 | luz nos olhos | largada |
| 1 / 2 | 1 / 2 palmas | |
| 3 | luz | |
| 4, 5 | segue direto | |
| 6 | segue direto | meia-volta |
| 7 | 1 palma | |
| 8 | luz | depois vira à esquerda |
| 9, 10 | segue direto | |
| 11 | segue direto | meia-volta |
| 12 | 1 palma | |
| 13 | luz | depois vira à esquerda |
| 14 / 15 / 16 | 1 / 2 / 3 palmas | |
| 17 | fim | música e parada |

## 2. Hardware

### 2.1 Arquitetura

Quatro placas perfuradas sobre um chassi de acrílico com dois motores DC:

1. **Fonte + controle** (4×6 cm): 7805 e PIC.
2. **Pontes H + sensores ópticos**.
3. **Som**: microfone e alto-falante, com conectores e terras separados, que só se encontram na fonte.
4. **Cérebro** (4×6 cm, no topo): sensores de luz, com os dois LEDs virados para a frente como "olhos".

A divisão é por tipo de sinal: corrente alta e ruído de um lado, sinais fracos do outro. Há duas tensões: **+5 V**
(lógica e sensores, pelo 7805) e **V_MOTOR**, que sai da bateria antes do regulador. No dia da apresentação as pontes H
usaram uma bateria de 9 V própria. Detalhes em [`notas/Arquitetura do robô.md`](notas/Arquitetura%20do%20robô.md).

### 2.2 Pinagem

| Pino do PIC | Função |
|---|---|
| RA0 / RA1 | óptico direito / esquerdo (preto = 0, branco = 1) |
| RA2 | microfone |
| RA3 / RA4 | sensores de luz (0 = com luz) |
| RB0, RB1 | motor direito (RB0 = frente) |
| RB2, RB3 | motor esquerdo (RB2 = frente) |
| RB4 | alto-falante (pull-down de 100 kΩ) |
| MCLR | reset: 10 kΩ ao +5 V e botão ao GND |
| OSC1/OSC2 | cristal de 4 MHz com 2 × 27 pF |

### 2.3 Módulos

| Módulo | Como funciona | Nota |
|---|---|---|
| Fonte | bateria 9 V, chave, 7805, LED indicador; 1N4007 tira o V_MOTOR antes do regulador | [`Módulo Fonte`](notas/Módulo%20Fonte.md) |
| Controle | PIC16F627A, cristal 4 MHz, reset com pull-up | [`Módulo Controle`](notas/Módulo%20Controle.md) |
| Driver dos motores | duas pontes H com BD135 e BC548; cada braço tem uma só entrada | [`Módulo Driver dos motores`](notas/Módulo%20Driver%20dos%20motores.md) |
| Sensores ópticos | dois CNY70 virados para o chão | [`Módulo Sensores ópticos`](notas/Módulo%20Sensores%20ópticos.md) |
| Sensor de luz | par diferencial de BC548 com fototransistor PT334-6C e trimpot de calibração | [`Módulo Sensor de luz`](notas/Módulo%20Sensor%20de%20luz.md) |
| Microfone | eletreto, dois estágios de ganho, 74HC14 (Schmitt trigger) e detector de pulso em RA2 | [`Módulo Microfone`](notas/Módulo%20Microfone.md) |
| Alto-falante | oscilador com CD4011 acionado por RB4 | [`Módulo Alto-falante`](notas/Módulo%20Alto-falante.md) |

Cada módulo foi simulado (simulador DC próprio em [`simulacao/`](simulacao/)) e montado primeiro numa placa
antes de entrar no robô. O editor de placas ([`hardware/placas-robo-a3.html`](hardware/placas-robo-a3.html)) confere
eletricamente cada ligação. O modelo 3D da montagem está em [`hardware/robo-3d.html`](hardware/robo-3d.html).

## 3. Firmware

Assembly para o PIC16F627A, montado com `gpasm` e gravado com PICkit 3 (MPLAB X 6.20, `ipecmd`). O chip é marcado
16F628A, mas responde como **16F627A** (1024 palavras); a gravação precisa de `-P16F627A -W4.5`.

| Programa | Papel | Situação |
|---|---|---|
| `firmware/seguir_linha_para` | PIC 1: segue a linha com PWM (duty 120/255, ~1 kHz) e para no branco | testado no robô, usado no vídeo |
| Percurso completo (PIC 2) | os 18 passos, base no programa do professor, adaptado pelo grupo | **usado na aprovação**; não publicado, ver seção 7 |
| `firmware/max_proprio` | percurso completo escrito pelo grupo a partir do enunciado (223 palavras, sem PWM) | sem teste no robô |
| `firmware/seguir_linha_suave` | curva suave | só simulado |
| `firmware/seguir_linha_para_105` | duty 105 | testado e descartado (mal andava) |
| `firmware/led_pisca*`, `teste_entradas` | testes de bancada | |
| `firmware/esp32/` | seguidor em ESP32 (MicroPython e Arduino), teste de ponte H e sensores | só o seguimento de linha foi portado; não usado no final |

Adaptações feitas no programa do percurso completo:

| Mudança | Por quê |
|---|---|
| PWM por interrupção do Timer2 (~1 kHz) | controlar a velocidade; a primeira versão em ~3,9 kHz fazia o robô apitar sem andar |
| duas velocidades: 120 na linha, 145 nas manobras | bateria fraca |
| basta **um** sensor de luz | exigir os dois travava a largada |
| meia-volta pulsada (~65 ms anda, ~65 ms para) | girava rápido demais |
| passos 8, 9 e 13: passar do bloco preto, apitar e só então girar | errava a conversão no cruzamento |
| música ao final | pedido do grupo |

O microfone usa a rotina original; como o módulo trava em alto até o próximo som, uma palma é qualquer mudança de nível
de RA2. A conversão dos passos 8 e 13 ficou no sentido que funcionou na pista usada, não no pedido pelo enunciado.

## 4. Linha do tempo

| Data | O que aconteceu |
|---|---|
| 31/08 – 21/09 | compras e montagem da fonte |
| 24/09 – 14/10 | sensor de luz como "cérebro"; placas reagrupadas; microfone redesenhado; ópticos virados para o chão |
| 18/10 | motor esquerdo falhando por um BD136 no lugar do BD135; alto-falante mudo por solda ruim |
| 25/10 | microfone com LED aceso até o som seguinte; canal óptico com defeito |
| 04/11 | gravação do PIC no Linux (MPLAB X 6.20 e gputils) |
| 25/11 | programa do percurso gravado; passo 0 (luz) funcionando |
| 26 – 28/11 | teste com ESP32; ré do motor esquerdo com solda fria e depois no Q5 |
| 29/11 | ópticos sem leitura: faltava o GND dos resistores |
| 30/11 | descoberto que o PIC é 16F627A |
| 01/12 | dois PICs gravados; pista A4 impressa |
| 02/12 | testes em aula, ajustes, **aprovação**, vídeo |
| 03 – 06/12 | vídeo completo, cortes verticais, arte do canal, repositório |

## 5. Problemas e soluções

Compras e projeto no papel, montagem, gravação e o dia da apresentação estão no
**[Relatório dos perrengues](RELATORIO_DOS_PERRENGUES.md)**, com a causa confirmada ou, quando não foi, dito que não foi.
Os que mais custaram tempo:

- **Sensores ópticos sem leitura:** as entradas precisam de ~4 V e o sensor entregava 1,8 V; faltava o GND dos resistores.
- **Motor esquerdo:** BD136 (PNP) no lugar de BD135, depois solda fria e transistor intermitente na ré.
- **Chip diferente do marcado:** 16F627A, não 628A; a gravação falhava até usar o dispositivo certo.
- **Apresentação:** PWM em 3,9 kHz, exigência de dois sensores de luz, meia-volta rápida e conversão no cruzamento.
- **Regulador 7805 queimado** depois da apresentação, causa não investigada.

## 6. Resultados

| Verificação | Resultado |
|---|---|
| Módulos individuais (fonte, motores, sensores, microfone, alto-falante) | montados e testados |
| Seguir linha com PWM | funcionou (duty 120) |
| Percurso completo com os 18 passos | **concluído na apresentação de 02/12**, na última volta |
| Jingle Bells do passo 17 | gravado, mas não chegou a ser ouvido |
| Código próprio (`max_proprio`) | sem teste confirmado |
| Duty de manobra 145 | ajustado com bateria fraca; com bateria nova, testar 120 |

## 7. O que não está neste repositório

- O programa do professor e suas versões adaptadas (`professor_*.asm/.hex`, inclusive a final usada na aprovação), por
  ser material do professor. As adaptações estão descritas na seção 3 e em [`docs/DOCUMENTACAO.md`](docs/DOCUMENTACAO.md),
  cujos links para `professor_pdf/` apontam para arquivos não publicados.
- Enunciado, slides e esquemas fornecidos pelo professor.
- Notas fiscais e compras, nomes e RAs do grupo e rostos de terceiros (as fotos e vídeos foram revisados; a foto da turma
  tem os rostos borrados).
- Os vídeos completos (cerca de 700 MB), grandes demais para o GitHub. O link do YouTube entra aqui quando for publicado.

## 8. Vídeos e canal

| Arquivo | Uso | Formato |
|---|---|---|
| vídeo horizontal completo | YouTube | 1920×1080, 7:57 |
| vídeo vertical completo | LinkedIn | 1080×1920, 7:57, legendas queimadas |
| corte curto | Instagram Reels | 1080×1920, 1:26 |

Áudio normalizado em cerca de −15,4 LUFS. Os vídeos curtos e a arte do canal (thumbnail, foto de perfil, banner) estão
em [`videos/`](videos/) e [`canal/`](canal/); os scripts que geram animações, trilha e exportação, em
[`video/`](video/). O painel de Assembly dos vídeos é uma **animação ilustrativa**, não uma leitura do PIC.

## 9. Estrutura do repositório

| Pasta | Conteúdo |
|---|---|
| `firmware/` | Assembly (`.asm`), binários (`.hex`), ESP32 e comparação com o código próprio |
| `hardware/` | editor de placas, modelo 3D, pista A4 |
| `simulacao/` | simulador DC e testes de fonte, cabos, motores e sensores |
| `notas/` | notas de projeto (formato Obsidian): módulos, erros e armadilhas, diário de bordo |
| `docs/` | documentação detalhada e guia de montagem |
| `fotos/`, `videos/` | do nascimento do Max à pista |
| `canal/` | thumbnail, foto de perfil e banner |
| `video/` | scripts de produção do vídeo |

## 10. Lições

1. Conferir o chip real (ID do dispositivo) antes de depurar firmware.
2. Medir tensões nas entradas do PIC: "branco" precisa de ~4 V, não de 1,8 V.
3. Separar terras de potência e de sinal, e juntá-los só na fonte.
4. Testar cada módulo isolado antes de integrar; defeitos de montagem (peça trocada, solda fria) foram a maioria.
5. Bateria fraca muda o comportamento: deixar o duty ajustável e testar com carga nova.
