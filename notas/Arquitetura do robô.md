---
tags: [projeto-a3, arquitetura]
---
# Arquitetura do robô

> [!important] Divisão final: 3 placas (decidida em 22/09)
> 1. **Fonte + controle** (4×6 cm): fonte 7805 e o PIC16F628A, deitada no chassi
> 2. **Pontes H + ópticos** (36×36): as duas pontes H e os sensores ópticos (reagrupada em 03/10)
> 3. **Som** (36×36): microfone e alto-falante, com terras separados (reagrupada em 03/10)
> 4. **Cérebro** (4×6 cm, no topo): [[Módulo Sensor de luz]], com os LEDs como olhos (desde 30/09)
>
> A divisão é por **tipo de sinal**: de um lado o que tem corrente alta e faz ruído,
> do outro o que tem sinal fraco. Ver [[Erros e armadilhas]] para o motivo.

```
bateria 9V ──▶ [[Módulo Fonte]] ──┬── +5V ──▶ tudo
                                  └── V_MOTOR ──▶ [[Módulo Driver dos motores]]

entradas do PIC                         saídas do PIC
RA0/RA1 ◀── [[Módulo Sensores ópticos]]  RB0..RB3 ──▶ [[Módulo Driver dos motores]]
RA2     ◀── [[Módulo Microfone]]         RB4       ──▶ [[Módulo Alto-falante]]
RA3/RA4 ◀── [[Módulo Sensor de luz]]
```

## Mapa de pinos do PIC16F628A
| Pino | Função |
|---|---|
| 17 RA0 / 18 RA1 | sensores ópticos direito e esquerdo |
| 1 RA2 | microfone |
| 2 RA3 / 3 RA4 | sensores de luz direito e esquerdo |
| 6 RB0 / 7 RB1 | motor direito |
| 8 RB2 / 9 RB3 | motor esquerdo |
| 10 RB4 | alto-falante |
| 4 MCLR | reset: 10k para +5V e botão para GND |
| 16 OSC1 / 15 OSC2 | cristal 4 MHz com 2 × 27 pF |
| 14 VDD / 5 VSS | +5 V e GND |

> [!warning] Duas tensões no robô
> O **+5 V** alimenta a lógica e os sensores. O **V_MOTOR** sai direto da bateria,
> antes do 7805, e só alimenta a ponte H. Misturar as duas é o caminho mais curto
> para o PIC resetar sozinho toda vez que o motor liga. Ver [[Erros e armadilhas]].
