---
tags: [projeto-a3, comportamento]
---
# Trajeto e os 18 passos

O robô sai do ponto **A**, vai até **B**, segue até **C** e volta para **A**.
Cada faixa branca é um passo. Em todo passo ≥ 1 ele **para** e emite **N bipes**
(N = número do passo, 1 s ligado / 1 s desligado). Depois disso:

| Passo | Para voltar a andar | Extra |
|---|---|---|
| 0 | luz nos dois olhos | largada |
| 1 | 1 palma | |
| 2 | 2 palmas | |
| 3 | luz nos dois olhos | |
| 4, 5 | segue direto | |
| 6 | segue direto | **meia-volta**, de frente |
| 7 | 1 palma | |
| 8 | luz nos dois olhos | depois **vira à esquerda** |
| 9, 10 | segue direto | |
| 11 | segue direto | **meia-volta**, de frente |
| 12 | 1 palma | |
| 13 | luz nos dois olhos | depois **vira à esquerda** |
| 14 | 1 palma | |
| 15 | 2 palmas | |
| 16 | 3 palmas | |
| 17 | — | fim |

## O que isso exige de cada módulo
- **Contar palmas** → [[Módulo Microfone]] precisa gerar um pulso limpo por palma
- **Detectar luz** → [[Módulo Sensor de luz]] com os dois olhos concordando
- **Contar bipes** → [[Módulo Alto-falante]], um bipe por segundo
- **Meia-volta de frente** → [[Módulo Driver dos motores]] precisa girar os motores em sentidos opostos

> [!tip] Para o Assembly
> Essa tabela é praticamente a máquina de estados do programa.
> Vale transformar em uma tabela na memória do PIC, com um índice de passo.
