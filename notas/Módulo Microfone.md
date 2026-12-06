---
tags: [modulo, hardware, sensor]
---
# Módulo Microfone

Figura 5. O mais complexo: **22 peças**. Detecta palmas e entrega pulsos em RA2.

## Cadeia do sinal
```
eletreto → C1 → Q1 (ganho) → trimpot R5 → C2 → Q2 (ganho) → C4
        → divisor R9/R8 (2,5 V) → 74HC14 → detector com C5 e R11 → RA2
```

## Polarização medida em 5 V
| ponto | tensão |
|---|---|
| base Q1 | 0,605 V |
| coletor Q1 | 1,18 V |
| coletor Q2 | 3,65 V |
| entrada do CI | 2,50 V |

> [!important] Use o 74HC14, não o 7404
> Em repouso a entrada do CI fica em **2,50 V**, que é o limiar exato de um 7404 comum.
> Porta parada no limiar oscila, esquenta e consome à toa. O 74HC14 é Schmitt trigger:
> 2,50 V cai dentro da histerese e a saída fica quieta.

> [!tip] Se ficar surdo
> O coletor do Q1 em 1,18 V é baixo porque o trimpot carrega o coletor.
> Sobe trocando o R3 de 1 MΩ por 1,5 MΩ ou 2,2 MΩ.

Portas usadas do 74HC14: 9→8, 13→12, 1→2 e 11→10. As duas que sobram têm as
entradas aterradas — entrada de CMOS solta oscila.

## Esquema (Figura 5)
![[Microfone.jpg]]

## CI inversor e peças
![[Porta Inversora_CI 7404.jpg]]
![[Transistor BC548.jpg]]
![[Diodo de Sinal_1N4148.png]]
![[Capacitor Eletrolítico (Simbologia).jpg]]
