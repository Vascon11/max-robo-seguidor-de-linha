---
tags: [metodo, montagem, importante]
---
# Planejamento das placas

Antes de encostar o ferro de solda, **toda placa é montada na tela**. Nada é improvisado
na bancada: cada componente já tem furo definido, cada fio tem cor e caminho.

## O método, passo a passo

1. **Ler o esquema** do professor e escrever a lista de ligações (quais pinos ficam no mesmo nó)
2. **Posicionar as peças** nos furos, agrupando por estágio do circuito
3. **Puxar as trilhas** por baixo, onde o caminho é reto
4. **Ligar o resto com fio** por cima, com cor por função
5. **Conferir** — a ferramenta compara a placa com a lista de ligações do esquema
6. **Só então soldar**

> [!tip] Por que vale a pena
> Placa perfurada não perdoa: peça no lugar errado significa dessoldar, e dessoldar
> em placa de fibra costuma arrancar a ilha de cobre. Uma hora de planejamento
> economiza uma noite de retrabalho.

## A ferramenta em uso

![[Print - editor, placa dos sensores 36x36.png]]

Acima, a placa **Sensores juntos (36×36)**, com os três módulos de entrada na mesma placa.
O que aparece na tela:

- **Lista das placas, à esquerda**, com o contador de peças posicionadas. `50/50` quer dizer
  que todas as peças daquela placa já têm furo definido.
- **A grade**, com colunas A até AJ e linhas 1 a 36, no passo real de 2,54 mm.
- **Os prefixos nas referências**: `LR3` é o R3 do [[Módulo Sensor de luz]], `MR5` é o R5 do
  [[Módulo Microfone]], `OR1` é o R1 do [[Módulo Sensores ópticos]]. No esquema do professor
  continuam sendo R3, R5 e R1.
- **Cor dos fios por função**: vermelho é +5 V, preto é GND, verde são os sinais que vão
  para o PIC, branco são ligações internas do circuito e amarelo vai do resistor ao LED.
- **As linhas cinza grossas** são pontes de solda por baixo. As finas coloridas são fio por cima.
- **Botão "Lado da solda"**: vira a placa e espelha o desenho, que é exatamente o que se vê
  na hora de soldar. É onde mais se erra sem essa vista.
- **Painel da direita**: cada peça com o furo de início e fim (`LR2 · D5→G5`) e o status
  de compra. `falta comprar` em vermelho marca o que ainda trava a montagem.

Detalhes da ferramenta em [[Editor de placas]]. A validação automática está em [[Simulação e testes]].

## O resultado montado

![[Print - modelo 3D montado.png]]

O robô com o chassi real, os dois motores, a bateria embaixo e os três níveis de placa
sobre os espaçadores de 25,4 mm. Na lista da direita dá para esconder cada parte e ver
o que fica embaixo; o controle "Separar as camadas" abre a montagem no ar.

Esse desenho é o que define **a ordem de montagem**: o que estiver embaixo precisa estar
pronto e testado antes de a placa de cima ser parafusada, porque depois não se alcança mais.

Ver [[Montagem mecânica]] e [[Arquitetura do robô]].
