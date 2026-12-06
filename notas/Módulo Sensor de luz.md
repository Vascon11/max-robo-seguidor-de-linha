---
tags: [modulo, hardware, sensor]
---
# Módulo Sensor de luz

Figura 6. Os dois "olhos" que dão a partida e liberam os passos 3, 8 e 13.

Cada olho é um **par diferencial**: dois BC548 dividindo o mesmo resistor de 10 Ω
no emissor. Quem tiver a base mais alta conduz.
- base do Q2 = referência fixa (divisor 3k3 / 3k3)
- base do Q1 = medida do fototransistor **PT334-6C** com o trimpot de 100 kΩ
- o trimpot é o que **calibra o ponto de disparo** para a luz do ambiente

## Simulação em 5 V
| | nó do foto | saída |
|---|---|---|
| escuro | 1,40 V | 4,48 V → lê 1 |
| com luz | 0,06 V | 0,12 V → lê 0 |

O LED indicador acende com 6,4 mA quando detecta luz, o que ajuda muito a calibrar.

> [!bug] Bloqueio atual
> Faltam os **6 resistores de 3k3** (vieram 330 Ω por engano) e os
> **2 trimpots de 100 kΩ**. Sem eles este módulo não sai do papel.
> Ver [[Inventário de componentes]].

## Esquema (Figura 6)
![[Sensor_Luz.png]]

## Fototransistor e LED
![[pt334-6c (Fototransistor).jpg]]
![[Led.jpg]]
