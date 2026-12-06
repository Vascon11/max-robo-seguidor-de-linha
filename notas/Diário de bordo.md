---
tags: [diario]
---
# Diário de bordo

## 18/09 — reunir material
Baixamos tudo do Classroom: descritivo da A3, esquemas dos 7 módulos, datasheet do PIC,
slides das aulas e as imagens de pinagem. Organizado em `Projeto_A3_Robo/`.
Primeira leitura do enunciado → [[Trajeto e os 18 passos]].

## 19/09 — o que falta comprar
Cruzamos a lista de materiais com as notas de 31/08.
Achamos os três problemas do pedido da Saravati → [[Compras e notas fiscais]].
Criado o [[Editor de placas]].

## 21/09 — compras e montagem das placas
Duas compras novas (Santa Efigênia e Mult Comercial). A fonte já está montada.
Montamos no editor, uma a uma: [[Módulo Fonte]], [[Módulo Sensores ópticos]],
[[Módulo Microfone]], [[Módulo Sensor de luz]], as duas pontes H,
[[Módulo Alto-falante]] e [[Módulo Controle]].
Adicionamos a **conferência elétrica** e o **simulador DC** → [[Simulação e testes]].
Depois as versões em placa grande (36×36) e o modelo 3D → [[Montagem mecânica]].
O método ficou registrado em [[Planejamento das placas]].

## 22/09 — de 8 placas para 3
Simulamos a fonte com a bateria de 9 V e o chicote entre as placas → [[Simulação e testes]].
Reorganizamos tudo: o PIC foi para a placa da fonte (em pé, ao lado), e o resto virou duas placas
de 36×36 divididas por tipo de sinal. O alto-falante saiu de perto do microfone → [[Erros e armadilhas]].
O 3D e as notas foram atualizados.

## 30/09 — chassi e primeiro teste do sensor de luz
Os dois motores com as rodas estão parafusados no acrílico, com a roda boba (rodízio giratório)
na outra ponta e 4 parafusos longos como colunas para os andares de cima → [[Montagem mecânica]].
A placa da fonte já alimenta a do [[Módulo Sensor de luz]] pelo cabo, com a bateria de 9 V:
o fototransistor fica na ponta de um cabo de jumpers, para testar na mão.
Como o sensor de luz ganhou placa própria, ele **saiu da placa de sensores 36×36**, que ficou só
com ópticos + microfone e um conector J2 para o cabo do cérebro → [[Editor de placas]].

![[Foto - chassi com motores (lateral).jpg]]
![[Foto - fonte e sensor de luz.jpg]]

Primeira **ponte H** (uma só, para um motor) montada na protoboard, com a placa da fonte e a bateria
de 9 V alimentando, para testar o motor antes de soldar → [[Módulo Driver dos motores]].

![[Foto - ponte H na protoboard.jpg]]

## 03/10 — placas reagrupadas
No [[Editor de placas]], as duas placas de 36×36 viraram **pontes H + sensores ópticos** e
**som (microfone + alto-falante)**. Microfone e alto-falante ficam em pontas opostas, com cabos e terras
separados que só se juntam na fonte → [[Erros e armadilhas]]. Conferência: 32/32 e 29/29.

## 18/10 — alto-falante
O alto-falante estava mudo por **solda ruim** do próprio alto-falante; resoldado, funciona como antes.
Com o RB4 solto ele apita sozinho (entrada flutuando do CD4011); acrescentado o **AR6 de 100 kΩ** entre RB4 e GND,
testado na protoboard e adotado como versão final → [[Módulo Alto-falante]]. Desenhado no [[Editor de placas]].
Rubrica da A1 (aviso do o professor, 23/09): 15 pontos de montagem + 15 de funcionamento, só os 6 módulos sem o Controle → [[Projeto A3 - o que é]].

## 18/10 — ponte H: defeito achado
Um sentido do motor esquerdo não girava, e no estado 11 ele girava para um lado só. Com o 9 V injetado e medindo os
pontos da placa, o **Q3** (BD135 de baixo do braço esquerdo, A13–A15) tinha a base em 4,5 V em vez de 0,7 V.
Teste de diodo: conduzia só de A13 para A15 (0,776 V), OL nos outros sentidos = comportamento de **PNP**.
A inscrição no corpo: **BD136** em vez de BD135. Com ele, o braço esquerdo nunca descia ao GND.
**Trocar por um BD135 de verdade** (não há reserva: 8 comprados, 8 usados) → [[Módulo Driver dos motores]].
Antes de montar, ler a inscrição de cada transistor e fazer o teste de diodo base→emissor (vermelha na base).

## 28/11 — ponte H: ré do motor esquerdo consertada
No teste com o ESP32 (27/11), a ré do motor esquerdo não girava. Medindo sem entrada: nó 5-D em 9,46 V, mas a
saída J2.1 (6-G) em 0,17 V, e a base do Q5 (4-B) em 0 V. Era **solda fria/trilha quebrada no 4-B**, provavelmente
pela microretífica. Ressoldado, e a ponte H voltou a funcionar nos dois sentidos. O Q3 não era o culpado desta vez.
Depois da troca para a bateria de 12 V o defeito voltou: sem carga o 6-G dava 8,2 V, mas com o 16-H (ré) em 5 V o
lado da ré funcionava (14-M 1,34 V, 15-N 0,66 V, 10-L 0,66 V) e o 6-G caía a 0 V. Causa provável: a solda refeita no
4-B estava encostando num pino vizinho. Refeita de novo e voltou a funcionar. **Conferir continuidade: 4-B↔5-D apita;
4-B↔3-B e 4-B↔5-B não apitam.** Conferido: continuidade ok e motor esquerdo girando nos dois sentidos.
Parou de novo (intermitente). Um jumper de **5-D a 5-B** (pula o Q5, liga o nó direto na base do Q1) fez a ponte
voltar: o **Q5 (BC548)** ou a ligação dele está com defeito. Trocar o Q5; o jumper é só provisório.

## 02/12 — apresentação: projeto aprovado
O código completo (adaptado do professor) fez o percurso e o professor aprovou. Depois o regulador de tensão queimou.
Ajustes do dia: PWM em ~1 kHz (em 3,9 kHz não andava), um sensor de luz basta, meia volta pulsada, cruzamento
refeito. Detalhes em `DOCUMENTACAO.md`, na raiz do projeto.

## Próximos passos
- [ ] Comprar 1 BD135 (e mais um de reserva) para trocar o Q3
- [ ] Separar os 21 resistores pelas faixas
- [ ] Comprar os 3 trimpots que faltam
- [ ] Reclamar com a Saravati antes de 30/09
- [x] Montar o chassi com motores e roda boba
- [ ] Aliviar a tensão nos fios soldados dos motores (cola quente ou fita)
- [ ] Testar a ponte H na protoboard nas 4 combinações (00, 01, 10, 11) e medir a tensão no motor
- [ ] Montar a placa dos atuadores e a dos sensores
- [ ] Comprar o suporte de 4 pilhas AA para o V_MOTOR
- [ ] Instalar o MPLAB 8.92 e começar o Assembly dos [[Trajeto e os 18 passos|18 passos]]
