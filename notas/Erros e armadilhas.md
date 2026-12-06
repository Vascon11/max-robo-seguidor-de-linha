---
tags: [licoes, importante]
---
# Erros e armadilhas

Lista do que já quase deu errado. **Leia antes de soldar.**

## Nos esquemas do professor
- [[Módulo Controle|27 nF no cristal]] → é **27 pF** (datasheet, tabela 14-2)
- [[Módulo Alto-falante|"4011 funciona igual à 7400"]] → funciona, mas a **pinagem é outra**
- [[Módulo Sensores ópticos|capacitor de 100 nF]] aparece na lista de materiais e não no desenho

## Nas compras
- 74HC14 **SMD** não entra em placa perfurada; precisa ser DIP (serve 7404, 7414, 40106)
- Resistores parecidos, só muda a terceira faixa:

| Valor | Faixas |
|---|---|
| 470 Ω | amarelo violeta **marrom** |
| 4k7 | amarelo violeta **vermelho** |
| 47 kΩ | amarelo violeta **laranja** |
| 470 kΩ | amarelo violeta **amarelo** |

## Nas placas
- **Pinagens diferentes**: BC548 é C, B, E; BD135 é E, C, B
- **Conector em cima do CI**: um conector caiu sobre o corpo do 74HC14 no layout do microfone —
  impossível de montar. Pego só olhando a imagem.
- **Push-button no trilho de GND**: dois pinos do botão de reset caíram sobre o GND.
  Se o par interno fosse o outro, o **MCLR ficaria preso no terra e o PIC nunca sairia do reset**.
  Solução: usar os dois pinos **na diagonal**, que é o par chaveado em qualquer botão 6×6.
- **Polaridade**: eletrolítico, LEDs e os dois 1N4148 do microfone (estão em sentidos opostos)

## No arranjo das placas
- **Microfone junto do alto-falante**: o amplificador do microfone é sensível a milivolts e o
  alto-falante puxa pulsos de 46 mA pelo mesmo GND. O robô corre o risco de **ouvir o próprio bipe
  e contar como palma** — e sair andando no meio da contagem. Por isso o alto-falante foi para a
  placa dos [[Módulo Driver dos motores|atuadores]] e o microfone ficou com os outros sensores.
  Em 03/10 os dois voltaram para a mesma placa (Som), mas cada um com conector e terra próprios,
  em pontas opostas, e os terras só se encontram na fonte. Se o robô contar o bipe como palma,
  o programa deve ignorar o RA2 enquanto bipa e por uns 200 ms depois.
- **GND separado dentro da placa dos atuadores**: o terra do alto-falante não encosta no terra dos
  motores; ele volta pelo cabo até a fonte. Corrente de motor passando pelo terra do áudio é ruído certo.

## Na ferramenta
- A [[Editor de placas|conferência elétrica]] lia trilha de solda como se ligasse só as pontas.
  Trilha encosta em **todos os furos** do caminho; fio isolado só nas pontas.
- O modelo 3D ficou preto porque o endereço da biblioteca dava 404. Ver [[Montagem mecânica]].

## Tabela de cores dos resistores
![[Tabela Código de Cores.jpg]]
