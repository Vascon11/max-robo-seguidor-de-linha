---
tags: [modulo, hardware, sensor]
---
# Módulo Sensores ópticos

Figura 4. Dois **CNY70** leem a faixa preta e entregam RA0 e RA1.

Cada CNY70 tem um LED infravermelho e um fototransistor no mesmo corpo:
- LED: anodo no +5 V, catodo no resistor de **220 Ω** e daí ao GND
- Fototransistor: coletor no +5 V, emissor no resistor de saída (**10 kΩ**, trocado do 47 kΩ do esquema em 15/11 a pedido do professor: o sensor estava pouco sensível); a saída sai desse ponto

**Branco reflete** → conduz → saída alta. **Preto absorve** → corta → saída baixa.

## Simulação em 5 V
| | LED IR | saída |
|---|---|---|
| faixa branca | 17,0 mA | 4,80 V → lê 1 |
| faixa preta | 17,0 mA | 0,09 V → lê 0 |

Quase 5 V de separação: nível lógico limpo, sem zona cinzenta.

> [!tip] Altura importa
> Os CNY70 têm que ficar virados para o chão, a **3 a 5 mm** da pista.
> Muito longe e o contraste some; encostado e o sensor satura.

Layout: os dois sensores em cima (B1/C2 e D1/E2) e os quatro resistores logo abaixo, em pé.
O capacitor de 100 nF que a lista pede não existe no esquema — decidimos não usar.

## Esquema (Figura 4)
![[Sensores_Ópticos.jpg]]

## Ligação do CNY70
![[Ligação CNY70.jpg]]
*Confira esta imagem antes de soldar: os 4 pinos não são óbvios.*

> [!note] 47 kΩ → 10 kΩ (15/11)
> Com 47 kΩ o preto ainda reflete corrente suficiente para a saída ficar alta (sensor "preso" em 1). Com 10 kΩ o preto cai abaixo do limiar e o branco, que reflete muito mais, continua alto. Medir RA0/RA1 sobre branco e preto depois de montar. As simulações da tabela acima foram feitas com 47 kΩ.

> [!warning] Medição no robô montado (29/11)
> Pinos 17 (RA0) e 18 (RA1) do PIC com resistor de 10 kΩ: **branco = 1,8 V**, **preto = 0,03 V**.
> 1,8 V é baixo demais para o PIC ler "1": as entradas RA0/RA1 são Schmitt trigger e precisam de ≥ 0,8·VDD ≈ 4 V para garantir nível alto.
> Por isso ele lê quase sempre "preto/preto" e anda reto. Correção proposta: subir o resistor do emissor para **33 kΩ** (ou 47 kΩ), já que o preto (0,03 V → ~3 µA) continua bem baixo, e/ou baixar os sensores para 3–5 mm do chão.

> [!note] Atualização 29/11 — LED IR provavelmente apagado
> O LED IR dos CNY70 não apareceu na câmera do celular. Os 1,8 V no branco vinham da luz ambiente. Com uma lanterna: 4,8 V. Com um LED verde externo ao lado: **branco 4,8 V, preto 1,4 V** (o preto alto provavelmente é luz do LED indo direto ao fototransistor).
> **Não trocar o 10 kΩ por enquanto**: primeiro medir a tensão no 220 Ω (≈3,7 V = LED aceso; 0 V = LED invertido/aberto ou sem +5 V).

> [!success] Causa encontrada (29/11)
> O GND dos resistores da placa dos ópticos **não estava ligado**. Sem ele, a saída do sensor (10 kΩ) ficava flutuando (o robô só andava ao encostar o multímetro no RA0) e, se o 220 Ω do LED também ia para esse GND, o LED IR nunca acendia (não aparecia na câmera, branco só 1,8 V com luz ambiente).
> Depois de ligar o GND: tirar o LED verde externo e medir F5/F4 de novo (branco > 4 V, preto < 1 V).
