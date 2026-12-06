---
tags: [modulo, hardware, atuador]
---
# Módulo Alto-falante

Figura 8. Gera o bipe que o robô emite a cada passo. Comandado por RB4.

Três portas NAND da **CD4011** formam um oscilador: a primeira é a chave
(só oscila quando RB4 manda), as outras duas bufferizam. O **trimpot de 10 kΩ**
com o capacitor de 47 nF ajusta a frequência — o esquema mira 600 Hz.
A saída vai ao BC548 que chaveia o alto-falante de 8 Ω pelo resistor de 100 Ω.

> [!danger] CD4011 não tem a pinagem da 7400
> O professor disse que "funciona igual", e funciona, mas as saídas mudam de lugar:
> na **CD4011** são os pinos 3, 4, 10 e 11; na **7400** são 3, 6, 8 e 11.
> Quem copiar o desenho da 7400 liga errado.

Portas usadas: 1-2→3, 5-6→4, 8-9→10. A que sobra tem as entradas (12 e 13) no GND.

## Desvio do esquema do professor: AR6 (100 kΩ, RB4 → GND)
> [!important] Única peça que não está na Figura 8
> A entrada do CD4011 que vem do RB4 não tem pull-down no esquema. Com o RB4 solto, a porta fica numa
> tensão intermediária e o oscilador **apita sozinho**, em outra frequência. Com o RB4 no GND silencia e com ele no +5 V apita,
> o que é o comportamento certo (RB4 em baixo desliga, em alto liga).

Solução montada e testada em protoboard (18/10): **AR6 = 100 kΩ entre o GND e o RB4** do J3.
- Na placa Som: AR6 na linha 36 (AG36 = GND, AH36 = RB4), ligado aos pinos AG35 e AH35 do J3 por duas pontes de solda curtas.
- Corrente com o RB4 em 5 V: 50 µA, desprezível para o PIC. Não passa pelo +5 V nem pelas outras placas, então não precisa de diodo.
- Resultado: RB4 solto = silêncio, RB4 no GND = silêncio, RB4 no +5 V = apito.
- No código: RB4 como saída em 0 logo no início, para não apitar ao ligar.
- O R3 de 100 kΩ do esquema **não** é pull-down: ele faz parte do oscilador (liga a 2ª entrada da porta 1 ao nó RC).
- O trimpot AR7 só muda o tom (frequência), não tem relação com isso.

No [[Editor de placas]] o AR6 aparece com uma caixa verde tracejada.

## Esquema (Figura 8)
![[Auto_Falante.png]]

## CI NAND
![[CI_7400.jpg]]
*Atenção: o nosso é o CD4011, que tem as saídas em outros pinos.*
