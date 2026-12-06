---
tags: [modulo, hardware]
status: montado
---
# Módulo Fonte

Figura 2 do PDF. **Já montado** (foto de 21/09).

Bateria 9 V → chave → **7805** → +5 V, com LED indicador.
O **D3 (1N4007)** sai antes do regulador e entrega o **V_MOTOR** para a ponte H.

## Peças
1 chave · 1 regulador 7805 · 1 capacitor 100 nF · 1 resistor 330 Ω · 1 LED vermelho ·
1 bateria 9 V com clip · 1 diodo 1N4007

## Na placa (layout compacto, canto direito)
J1 bateria em H1/I1 · S1 em N2/N3 · D3 em J3→J4 · U1 7805 em K5/L5/M5 ·
C1 em I7/K7 · R1 em M8/M9 · LED1 em M11/M12 · J2 saída em I14/J14/K14

Trilhas: linha 2 é o 9 V chaveado, coluna I é o GND, M5–M8 é o +5 V.

## Medido na simulação
LED com **9,4 mA** e 1,90 V. Ver [[Simulação e testes]].

Ligações: [[Módulo Controle]], [[Módulo Driver dos motores]] e todos os sensores.

## Esquema (Figura 2)
![[Circuito_Fonte_Driver_Motor.jpg]]
*A fonte é a faixa de cima; o resto é o [[Módulo Driver dos motores]].*

## A nossa, montada
![[Foto - fonte montada (componentes).jpg]]
*Lado dos componentes: bateria entrando em cima, 7805 em pé com a aba de metal, capacitor vermelho, resistor e LED descendo pela direita.*

![[Foto - fonte montada (solda).jpg]]
*Lado da solda, com as pontes curtas.*

## Pinagem do 7805
![[Regulador 7805.jpg]]
