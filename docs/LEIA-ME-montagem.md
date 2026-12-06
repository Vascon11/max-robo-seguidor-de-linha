# Projeto A3 — Robô Estrategista Seguidor de Linha

**UC:** Microprocessadores e Microcontroladores (Prática) — Vila Leopoldina · o professor
**Classroom:** código `5ltupem5`
**Entrega no Classroom:** 02/12, 19:00 · **Apresentação:** Expo São Judas, 30/11 a 04/12
**Peso:** A3 = 40 pts (A1 30 + A2 30 + A3 40; aprovação ≥ 70 e 75% de frequência)
**Grupo:** até 7 alunos

Robô seguidor de linha com **PIC 16F628A**, programado em **Assembly** no **MPLAB IDE v8.92**
e gravado com o **PICkit 3**. A programação só começa depois de todos os módulos montados.

## Conteúdo da pasta

| Pasta / arquivo | O que tem |
|---|---|
| `Projeto A3.pdf` | Descritivo oficial: trajeto, os 18 passos, esquemas (Fig. 2–8), lista de materiais e fotos de referência (Fig. 9–73) |
| `esquemas/` | Esquemáticos de cada módulo (Multisim) |
| `componentes/` | Pinagem / ligação de cada componente na protoboard |
| `datasheets/` | Datasheet do PIC16F628A |
| `aulas/` | Slides das aulas 01 (12/08) e 02 (19/08) |

O MPLAB IDE 8.92 (`MPLAB_IDE_8_92.zip`, Windows) está no mural do Classroom, no aviso de 20/08 — não foi baixado.
Os links do AliExpress para comprar o CNY70 e o PICkit 3 também estão no mural.

## Módulos e cronograma de montagem

| Aula | Módulo | Figura | Esquema |
|---|---|---|---|
| 26/08 | Energia (fonte 9 V → 7805 → 5 V) | 2 | `esquemas/Circuito_Fonte_Driver_Motor.jpg` |
| 26/08 | Atuadores dos motores (2 pontes H: BD135 + BC548) | 7 | `esquemas/Circuito_Fonte_Driver_Motor.jpg` |
| 02/09 | Atuador do alto-falante (oscilador NAND 7400/4011 + BC548) | 8 | `esquemas/Auto_Falante.png` |
| 02/09 | Sensor de luz (fototransistores PT334-6C, 2 “olhos”) | 6 | `esquemas/Sensor_Luz.png` |
| 09/09 | Sensor do microfone (eletreto + 2×BC548 + 7404/7414) | 5 | `esquemas/Microfone.jpg` |
| 16/09 | Sensores ópticos de linha (2×CNY70) | 4 | `esquemas/Sensores_Ópticos.jpg` |
| 16/09 | Controle (PIC16F628A, cristal 4 MHz, reset) | 3 | `esquemas/Módulo_Controle.jpg` |

Observações do professor:
- No esquema do microfone o eletreto aparece como potenciômetro só para simular; na montagem real usa-se a cápsula de eletreto.
- 7404 e 7414 servem igualmente (inversoras). 4011 e 7400 servem igualmente (NAND), mas a pinagem é diferente.
- O “buzzer” do esquema do alto-falante é o alto-falante de 8 Ω da lista.
- Resistores podem ser de 1/4 W.

## Mapa de pinos do PIC16F628A

| Pino | Função | Tipo |
|---|---|---|
| RA0 (17) | Sensor óptico de reflexão — direito | entrada |
| RA1 (18) | Sensor óptico de reflexão — esquerdo | entrada |
| RA2 (1) | Sensor do microfone (palma) | entrada |
| RA3 (2) | Sensor de luz — direito | entrada |
| RA4 (3) | Sensor de luz — esquerdo | entrada |
| RB0 (6) | Motor direito (M_DIR) | saída |
| RB1 (7) | Motor direito (M_DIR) | saída |
| RB2 (8) | Motor esquerdo (M_ESQ) | saída |
| RB3 (9) | Motor esquerdo (M_ESQ) | saída |
| RB4 (10) | Alto-falante | saída |
| MCLR (4) | Reset (10 kΩ para VCC + push-button para GND) | — |
| OSC1/OSC2 (16/15) | Cristal 4 MHz com 2×27 pF para GND (o esquema diz 27 nF, mas é pF) | — |
| VDD (14) / VSS (5) | +5 V (100 nF de desacoplamento) / GND | — |

## Trajeto e ações (Figura 1 do PDF)

Faixa preta de 40 mm; cada faixa branca transversal é um “passo”. Sai de **A**, vai até **B** (seta laranja),
segue até **C** (seta azul) e volta para **A** (seta verde). Em todo passo ≥ 1 o robô **para** e emite
**N bipes** (N = número do passo; 1 s ligado / 1 s desligado), depois:

| Passo | Bipes | Para seguir… | Extra |
|---|---|---|---|
| 0 | — | luz nos dois olhos | largada (parado sobre a faixa branca) |
| 1 | 1 (1 s) | 1 palma | |
| 2 | 2 | 2 palmas | |
| 3 | 3 | luz nos dois olhos | |
| 4 | 4 | segue direto | |
| 5 | 5 | segue direto | |
| 6 | 6 | segue direto | **meia-volta** (de frente, sem marcha à ré) |
| 7 | 7 | 1 palma | |
| 8 | 8 | luz nos dois olhos | depois **vira à esquerda** |
| 9 | 9 | segue direto | |
| 10 | 10 | segue direto | |
| 11 | 11 | segue direto | **meia-volta** (de frente, sem marcha à ré) |
| 12 | 12 | 1 palma | |
| 13 | 13 | luz nos dois olhos | depois **vira à esquerda** |
| 14 | 14 | 1 palma | |
| 15 | 15 | 2 palmas | |
| 16 | 16 | 3 palmas | |
| 17 | 17 | — | fim |

## Lista de materiais (do descritivo)

**Energia (Fig. 2):** 1 chave on/off · 1 regulador 7805 · 1 cap. cerâmico 100 nF · 1 resistor 330 Ω · 1 LED vermelho 5 mm · 1 bateria 9 V · 1 clip de bateria 9 V

**Controle (Fig. 3):** 1 PIC16F628A · 1 cristal 4 MHz · 1 cap. 100 nF · 2 cap. 27 nF · 1 resistor 10 kΩ · 1 push-button

**Sensores ópticos (Fig. 4):** 2 CNY70 · 2 resistores 10 kΩ (era 47 kΩ, trocado a pedido do professor) · 2 resistores 220 Ω · 1 cap. 100 nF

**Microfone (Fig. 5):** 1 microfone de eletreto · 2× 47 kΩ · 1× 10 kΩ · 1× 3k9 · 3× 1 MΩ · 2× 2M2 · 1× 470 kΩ · 1 trimpot 4k7 · 2 cap. 22 nF · 2 cap. 100 nF · 1 eletrolítico 22 µF/16 V · 2 BC548 · 2 diodos 1N4148 · 1 CI 74HC14 ou 7404

**Sensor de luz (Fig. 6):** 2 trimpots 100 kΩ · 6× 3k3 · 2× 10 kΩ · 2× 470 Ω · 2× 10 Ω · 4 BC548 · 2 LEDs vermelhos · 2 fototransistores PT334-6C

**Motores (Fig. 7):** 20 diodos 1N4007 (ou 1N4004/1N4006) · 4× 1 kΩ · 4× 4k7 · 8 BC548 · 8 BD135 · 2 motores DC 3–6 V com caixa de redução

**Alto-falante (Fig. 8):** 1× 100 kΩ · 2× 10 kΩ · 1× 100 Ω · 1 trimpot 10 kΩ · 1 cap. 100 nF · 1 cap. 47 nF · 1 BC548 · 1 CI 4011 ou 7400 · 1 alto-falante 8 Ω

**Diversos:** gravador PICkit 3 · roda guia · 2 rodas para os motores · chassi · 4 barras roscadas com porcas · 8 tiras de protoboard · muitos jumpers macho/macho · fio AWG 22 · estanho e ferro de solda · tubo termorretrátil

## Organização final das placas (reagrupada em 03/10)

| Placa | O que leva |
|---|---|
| Fonte + controle (4×6 cm) | fonte 7805 e o PIC16F628A em pé, ao lado |
| Pontes H (36×36) | as duas pontes H (linhas 21–36 livres) |
| Sensores ópticos (4×6, embaixo) | os 2 CNY70 virados para o chão, J1 (+5V, GND, RA0, RA1) com cabo direto à placa do PIC |
| Som (36×36) | microfone e alto-falante, com conector e terra separados (J1 → PIC, J3 só do alto-falante; J2 recebe o cabo do cérebro) |
| Cérebro (4×6 cm, topo) | sensor de luz, com os 2 LEDs como olhos (desde 30/09) |

Em 03/10 o grupo reagrupou: pontes H com os ópticos, microfone com o alto-falante. Para o robô
não ouvir o próprio bipe, o alto-falante ficou na outra ponta da placa e o terra dele não encosta no do
microfone: cada um tem seu cabo e os terras só se encontram na fonte (ligação em estrela). O mesmo vale
para os ópticos, que não dividem o terra com os motores na placa. Chicote: força pela esquerda, sinais pela
direita, com pelo menos 3 cm entre os dois. Testes em `teste_fonte.py` e `teste_cabos.py`.

## Situação das compras (atualizado em 21/09)

Pedidos de 31/08: Saravati nº 207722 e Achei Componentes nº 114427. **Fonte já montada.**
PIC16F628A e PICkit 3 a caminho. Motores e rodas vêm de outro projeto.

**Falta comprar** (depois da compra na Santa Efigênia, 21/09)
- Trimpot 100 kΩ × 2 (sensor de luz)
- Trimpot 10 kΩ × 1 (alto-falante)
- Fio AWG 22, estanho, jumpers macho/macho, roda guia

**A conferir**
- Os 21 resistores da nota de 21/09 saíram sem discriminar valor. Conferir se cobrem: 3k3 × 6, 47k × 4, 10k × 2, 470 Ω × 2, 3k9 × 1, 470k × 1, 2M2 × 2.
- O trimpot comprado é de 5 kΩ (3386) no lugar do 4k7 do microfone: serve, por ser ajustável.

**Compra de 21/09 — Mult Comercial (R$ 48,90)**
espaçador 25,4 mm × 24 (no lugar das barras roscadas) · placa perfurada × 3 (total 13) · "cartelinha 60×40" × 2

**Compra de 21/09 — Santa Efigênia (R$ 40,90)**
soquete torneado 14 pinos × 2 · soquete torneado 18 pinos × 1 · 74HC14P Hitachi × 2 · resistores 1/4 W × 21 ·
trimpot 5k 3386 × 1 · capacitor cerâmico 100 nF × 1 · BC548B × 15 · BD135 × 8 · barra de pinos 1×40 × 2

**Já tínhamos**
10k × 4 · 10R × 2 · 220R × 3 · 100R × 3 · 1k × 6 · 1M × 3 · 100k × 2 · 4k7 × 4 · 330R × 6 (no lugar dos 3k3) ·
100nF × 9 · 27pF × 2 · 22nF × 2 (os "223") · 47nF (o "473") · eletrolítico 22 µF × 1 ·
1N4007 × 20 · diodos de sinal × 2 (os "BAV", no lugar dos 1N4148) · cristal 4 MHz × 1 · CD4011BE × 1 ·
CNY70 × 5 · PT334-6C × 2 · microfone de eletreto × 1 · BC548 × 11 · alto-falante · LEDs · push-button ·
10 placas perfuradas 4×6 cm · chassi · termorretrátil

**Observações**
- Os "transistores cerâmicos 473 e 223" são capacitores: 473 = 47 nF e 223 = 22 nF.
- Os CNY70 sobraram (5 para 2 necessários) e sobram 26 BC548 para 15 necessários.
- Não precisa mais comprar o 74HC14 do Mercado Livre: vieram 2 na compra de 21/09.
- 27 pF está correto para o cristal: o datasheet pede de 15 a 30 pF para 4 MHz. O "27 nF" do esquema é erro de digitação.
- O CD4011 funciona no lugar da 7400, mas a **pinagem é diferente** (saídas nos pinos 3, 4, 10 e 11). Não copie a ligação da 7400.

Documentação em vault do Obsidian: `vault/` (abra a pasta no Obsidian). Modelo 3D: `robo-3d.html`.
Editor das placas: `placas-robo-a3.html` (publicado em https://claude.ai/artifact/9dVbrw5NLKfZ4agrtCFWC3)
