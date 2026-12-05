# Relatório dos perrengues do Max

Os problemas que enfrentamos, como achamos a causa e como resolvemos. Onde a causa não foi confirmada, está dito.

## Compras e projeto no papel

| Problema | O que aconteceu | Como resolvemos |
|---|---|---|
| 74HC14 veio em SMD | Não entra em placa perfurada | Compramos a versão DIP |
| Resistores trocados | Os cobrados como 3k3 vieram de 330 Ω | Conferir sempre as faixas de cor |
| Valor do capacitor do cristal | O material indicava 27 nF; o datasheet pede 27 pF | Usamos 27 pF |
| Peça sobre peça no layout | Um conector caiu em cima de um CI | Pego olhando o desenho antes de soldar |
| Botão de reset no trilho de GND | O MCLR podia ficar preso no terra | Usar os pinos do botão na diagonal |
| Microfone perto do alto-falante | Risco de o robô ouvir o próprio bipe como palma | Conectores e terras separados |

## Montagem e hardware

| Problema | Causa | Solução |
|---|---|---|
| Alto-falante mudo | Solda ruim | Ressoldado |
| Alto-falante apitava sozinho | Entrada do CD4011 flutuando | Resistor de 100 kΩ do RB4 ao GND |
| Motor esquerdo só girava num sentido (18/10) | Um BD136 (PNP) no lugar de um BD135 | Identificado com teste de diodo; trocar por um BD135 |
| Ré do motor esquerdo falhando (27 e 28/11) | Solda fria no ponto 4-B e depois intermitência no transistor Q5 | Ressolda e jumper provisório pulando o Q5 |
| Sensores ópticos sem leitura (29/11) | Faltava o GND dos resistores na placa dos sensores | GND ligado |

## Gravação e firmware

| Problema | Causa | Solução |
|---|---|---|
| Gravação falhava | O chip era um PIC16F627A, não 16F628A; a placa de gravação não levava VDD | Gravar como 16F627A |
| PIC não lia "branco" | As entradas RA0/RA1 precisam de cerca de 4 V e o sensor entregava 1,8 V | A medição mostrou o defeito na placa dos sensores |

## Dia da apresentação (02/12)

| Problema | Causa ou hipótese | Solução |
|---|---|---|
| Saía sempre na mesma curva | Não confirmada | Tentamos PWM 105 (mal andou) e voltamos a 120 |
| Código completo apitava e não andava | PWM em cerca de 3,9 kHz | PWM em cerca de 1 kHz |
| Só partia com os dois sensores de luz | Lógica original | Um sensor passou a bastar |
| Meia volta rápida demais | Giro contínuo | Giro pulsado |
| Errava o cruzamento | Girava cedo e para o lado errado nesta pista | Passar do bloco, apitar e só então girar |
| Robô fraco | Bateria acabando | Mais força nas manobras (PWM 145) |

**Resultado: projeto aprovado.** 🎉

## O que ficou em aberto

- **O regulador 7805 queimou** depois da apresentação. Não investigamos a causa.
- A música de Jingle Bells do final nunca foi ouvida.
- **Curva suave** (`firmware/seguir_linha_suave.asm`): nasceu de uma sugestão nos comentários do LinkedIn, para diminuir o "rebolado". Passou só em simulação, **ainda não foi testada no robô**.

## Lições

1. Ler a inscrição de cada transistor e testar antes de soldar.
2. Medir antes de culpar o código: vários "bugs" eram solda ou terra.
3. Conferir qual chip está de fato no soquete.
4. Testar módulo por módulo.
