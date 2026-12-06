---
tags: [ferramenta]
link: https://claude.ai/artifact/9dVbrw5NLKfZ4agrtCFWC3
---
# Editor de placas

O método por trás dela está em [[Planejamento das placas]].

![[Print - editor, placa dos sensores 36x36.png]]

Ferramenta feita para este projeto: posiciona os componentes nos furos da placa
perfurada, desenha fios e trilhas, e **confere se a ligação bate com o esquema**.

## O que faz
- Placas de **14×20** (4×6 cm) e **36×36**, com colunas A–N ou A–AJ
- Peças com footprint real: DIP, TO-92, TO-126, TO-220, trimpot, CNY70, axiais
- **Fio por cima** (isolado, liga só as pontas) e **ponte de solda por baixo**
  (liga todos os furos do caminho)
- Vista **"lado da solda"**, espelhada, que é como se vê na hora de soldar
- Status por peça: tenho / falta comprar / chegando / conferir
- **Conferência elétrica**: monta a lista de ligações real e compara com o esquema

## Placas prontas
| Placa | Ligações conferidas |
|---|---|
| Fonte + controle (4×6 cm) | 19 |
| Pontes H + sensores ópticos (36×36) | 32 |
| Som — microfone + alto-falante (36×36) | 29 |
| Cérebro — sensor de luz (4×6, topo) | 16 |
| Protoboard · teste do PIC (LED em RB0) | 5 |

A última é o circuito mínimo para testar a gravação (04/11): PIC, 100 nF, 10k no MCLR,
330 Ω e LED em RB0, sem cristal (o `firmware/led_pisca.asm` usa o oscilador interno).

> [!note] O que a conferência garante
> Que a placa está fiel ao esquema **como eu o li**. Se a leitura do esquema estiver
> errada, os dois erram juntos. Ela pega o erro mais comum, que é transpor
> esquema → placa.

## Abrir
Arquivo local: [[anexos/placas-robo-a3.html|placas-robo-a3.html]] · online: https://claude.ai/artifact/9dVbrw5NLKfZ4agrtCFWC3
