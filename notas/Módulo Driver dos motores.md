---
tags: [modulo, hardware, potencia]
---
# Módulo Driver dos motores

Figura 7. Duas **pontes H**, uma por motor. É a parte de potência do robô.

Cada braço é um par Darlington em cima (BC548 + BD135) e outro embaixo,
com um resistor de 1 kΩ puxando o nó do braço para o V_MOTOR.

| entrada do PIC | o que acontece |
|---|---|
| 0 V | Darlington de baixo cortado → o 1 kΩ liga o de cima → aquele lado vai ao positivo |
| 5 V | Darlington de baixo conduz → derruba o nó → desliga o de cima → aquele lado vai ao terra |

Com os dois braços: 00 e 11 param o motor, 01 e 10 giram para cada lado.

## Peças por placa
4 BD135 · 4 BC548 · 2 resistores 1 kΩ · 2 de 4k7 · 2 diodos 1N4007 · 3 conectores

> [!warning] Calor e curto
> Os BD135 esquentam: ficam nas bordas, sem encostar um no outro.
> E **não force as duas entradas do mesmo motor em 1** durante testes manuais:
> é o jeito clássico de curtar a fonte.

> [!bug] BD136 no lugar de BD135 (18/10)
> O Q3 da ponte esquerda era um **BD136 (PNP)**: mesmo corpo e mesma pinagem do BD135, mas não conduz nesse circuito.
> Sintoma: um sentido do motor não gira e o 11 gira para um lado só (o braço fica preso no positivo).
> Teste de diodo (placa desligada, vermelha na base, preta no emissor): o BD135 certo conduz ≈0,6–0,7 V; o BD136 dá OL.
> **Leia a inscrição de cada BD13x antes de soldar.**

Pinagem: BD135 é **E, C, B**; BC548 é **C, B, E**. Diferentes. Ver [[Erros e armadilhas]].

As duas pontes cabem juntas numa placa de 36×36 — ver [[Montagem mecânica]].

## Esquema (Figura 7)
![[Circuito_Fonte_Driver_Motor.jpg]]
*A ponte H é a parte de baixo; em cima fica o [[Módulo Fonte]].*

## Pinagens (são diferentes!)
![[Transistor BD135.jpg]]
![[Transistor BC548.jpg]]
![[Diodo 1N4007.jpg]]
