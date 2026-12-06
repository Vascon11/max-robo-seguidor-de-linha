---
tags: [mecanica, montagem]
link: https://claude.ai/artifact/1acfi1NRykktvPWPUpyBdD
---
# Montagem mecânica

## Chassi
Placa de acrílico 2WD, uns 100 × 200 mm, com rasgos para os motores, furo da roda guia
na frente e fileiras de furos para fixação.

## O nosso chassi (30/09)
Motores com as rodas nos rasgos do meio, roda boba giratória numa ponta e 4 parafusos
longos com porca como colunas.

![[Foto - chassi com motores (cima).jpg]]
![[Foto - chassi com motores (lateral).jpg]]

> [!warning] Fios dos motores
> Os fios estão soldados direto nos terminais e são finos (um deles é fio rígido verde).
> Prender com cola quente ou fita antes de montar os andares: é o ponto que mais quebra com vibração.

## Empilhamento (com os 24 espaçadores de 25,4 mm)
```
cérebro   sensor de luz (4×6) — sobre pininhos, LEDs de olhos
nível 2   som (36×36) — microfone e alto-falante
nível 1   pontes H + ópticos (36×36)
chassi    fonte + PIC (4×6), motores, bateria, roda guia
embaixo   CNY70 olhando para o chão
```
Altura total ≈ 80 mm — 40 mm mais baixo que na versão de 4 placas, o que ajuda nas curvas.

## Modelo 3D

![[Print - modelo 3D montado.png]]

Página interativa com o robô montado, incluindo vista explodida.

> [!tip] Divisão que evita dor de cabeça
> Corrente alta (motores) numa placa, sinais fracos (sensores) em outra.
> É o que evita o robô "enlouquecer" quando o motor liga.

## Cabeamento
A placa dos sensores sai por **um conector único de 8 pinos**:
+5V · GND · RA0 · RA1 · RA2 · RA3 · RA4 · GND.
O RA3 e o RA4 vêm do cérebro: o cabo de 4 pinos dele (+5V, GND, RA3, RA4) desce até o **J2**
da placa dos sensores e só atravessa até o J1. Assim o PIC continua recebendo um cabo só.
A dos atuadores tem os conectores de potência (V_MOTOR, GND e os dois motores), as entradas
RB0 a RB3 e um conector próprio de 3 pinos para o alto-falante (+5V, GND, RB4).

> [!tip] Regra do chicote
> **Força pela esquerda, sinais pela direita.** Os cabos precisam de pelo menos 3 cm de distância:
> a 1 cm o motor induz 330 mV no cabo do sensor óptico, o bastante para o robô ver faixa que não existe.
> Ver [[Simulação e testes]].
A ordem bate com o conector J1 do [[Módulo Controle]], então o cabo é ponta a ponta.
Os dois GND, um em cada ponta, servem de retorno e de proteção se o cabo entrar invertido.

## Modelo 3D

![[Print - modelo 3D montado.png]]

<iframe src="anexos/robo-3d.html" width="100%" height="460" style="border:1px solid #2c3831;border-radius:10px"></iframe>

Se o quadro acima aparecer vazio, abra o arquivo direto no navegador:
[[anexos/robo-3d.html|robo-3d.html]] · online: https://claude.ai/artifact/1acfi1NRykktvPWPUpyBdD

Arraste para girar, role para aproximar e use o controle "Separar as camadas" para ver a ordem da montagem.
