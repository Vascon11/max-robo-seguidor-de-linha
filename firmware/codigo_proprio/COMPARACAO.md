# Comparação: programa próprio (`max_proprio.asm`) x programa do professor (`professor_pdf/professor.asm`)

## Status do que foi feito

- O programa próprio foi escrito **antes** de abrir o código do professor (a ordem foi: ler o enunciado, escrever `max_proprio.asm`, montar, só depois ler `professor.asm`).
- Depois da leitura do professor, a meia-volta e a conversão à esquerda foram **alterados** (ver seção "Mudanças feitas depois de ler o professor"). Isso está registrado aqui por honestidade.
- **Nada foi testado em hardware, nem em simulador.** Só houve montagem com gpasm (0 erros, 0 avisos). Nenhum comando de gravação (ipecmd/PICkit) foi executado.
- O arquivo do professor **não** foi montado nesta pasta. A contagem de palavras dele veio do `professor_pdf/professor.lst` que já existia.

## Tabela comparativa

| Aspecto | Programa próprio (`max_proprio.asm`) | Programa do professor (`professor.asm`) |
|---|---|---|
| Estrutura geral | Laço principal: `seguir_linha` -> `passo++` -> `executa_passo`. Ações comuns em sub-rotinas reutilizáveis (beep, palmas, luz, giro, conversão). | Laço único `SEGUE_FAIXA` com cadeia de comparações. Cada passo tem uma sub-rotina `PASSO_N` própria, quase toda com o mesmo código repetido (parar, som, ação). |
| Como conta os passos | Contador `passo` (0..17) incrementado a cada faixa branca nova. Flag `na_faixa` evita contar duas vezes a mesma faixa. | `CONT_FAIXA` incrementado a cada entrada em "branco-branco". Não há flag; a contagem depende de `SEGUE_CAMINHO` sair da faixa antes do próximo teste. |
| Despacho do passo | Tabela de 18 bytes (`retlw`) indexada por `addwf PCL`, com bits de ação (nº de palmas, luz, meia-volta, conversão, fim). Um único `executa_passo` interpreta a tabela. | Cadeia linear de 17 pares `movlw/xorwf/btfsc` (~51 instruções por faixa). Ações escritas à mão em cada `PASSO_N`. |
| Número de sons | Sempre igual ao número do passo (`n_beeps = passo`). | Valor escrito em `CONT_SOM` em cada `PASSO_N` (também igual ao número do passo). |
| Seguir a linha | Lê `RA1:RA0` com debounce (duas leituras iguais separadas por 1 ms). `00` frente; `01` curva à esquerda (só motor direito anda); `10` curva à direita; `11` faixa. | Lê `PORTA & 3` sem debounce e aplica a mesma lógica (`00`, `01`, `10`, `11`). Mesma tabela de decisão. |
| Detecção de faixa branca | `11` com `na_faixa=0` -> para e retorna. `na_faixa` só é limpa quando os dois sensores voltam a preto (`00`). | `11` -> chama o passo. A saída de `SEGUE_CAMINHO` (um sensor ver preto) é que prepara a próxima detecção. |
| Palma (microfone) | `esperar_palma`: espera RA2 subir, confirma 5 ms em nível alto, espera descer, depois 100 ms de folga. Contagem com `palmas`. | `PALMA_BATIDA`: espera RA2 subir e depois descer. **Sem debounce e sem folga.** |
| Luz (sensores de luz) | `esperar_luz`: exige RA3 e RA4 em 0 por 20 ms seguidos; se falhar, recomeça. | `LEITURA_LUZ`: compara `RA4:RA3` com 00 em loop, sem tempo de confirmação. |
| Meia-volta (passos 6 e 11) | Giro no eixo (esquerdo para frente, direito para ré) por 0,5 s mínimos e depois até **os dois** ópticos verem preto. | `GIRO_360_GRAUS`: giro no eixo (mesmo sentido) até os dois ópticos verem preto, sem tempo mínimo. |
| Conversão à esquerda (passos 8 e 13) | Após a luz, segue reto até algum óptico ver preto; para; só o motor direito anda por 0,5 s; depois gira até os dois ópticos verem preto. | Após a luz, `SEGUE_CAMINHO` (até algum óptico ver preto); depois `GIRA_ESQUERDA`: só o motor direito anda **até os dois ópticos verem branco**. |
| Sons (1 s ligado / 1 s desligado) | `beep_n`, 1 s por meio-ciclo, com `delay_1s` por laço de `nop` (aprox. 1 s, sem TMR0). | `LIG_DES_FALANTE_1S` com `DELAY_1S` usando TMR0 (prescaler 1:256, 15 estouros). Temporização mais precisa. |
| Passo 17 (fim) | Toca 17 sons e entra em `goto $` com motores e alto-falante desligados. | Toca 17 sons, retorna sem mover, e **o robô continua em "faixa branca"**. Isso faz o `CONT_FAIXA` chegar a 18 e entrar no `ZERINHO` (giro para um lado e para o outro, infinito). |
| Tensão / PWM | Motores em tensão cheia. Constante `VELOCIDADE` (100) reservada e comentada, sem uso. | Motores em tensão cheia. Existe também `professor_pwm.asm` no diretório do professor, que não foi lido. |
| Configuração | `XT`, `WDT off`, `MCLRE on`, `LVP off`, `PWRTE on`, `BOREN off`, `CP off`. | Igual, na mesma combinação. |
| Tamanho | **216 palavras** (gpasm, arquivo de 1024 disponível no 627A) | **366 palavras** (`professor_pdf/professor.lst`) |
| Comentários | Português, em cada sub-rotina. | Português, com comentários em cada linha de ação. |

## Mudanças feitas depois de ler o professor

Eu mesmo mudei duas partes do meu código depois de ler o do professor. Isso é mudança de rumo informada pela leitura, e não uma escolha independente:

1. **Meia-volta:** a primeira versão fazia o giro com uma roda parada. Isso tirava o robô da faixa, e a análise (advisor) apontou o problema. Passei a usar o giro no eixo com tempo mínimo e busca de "dois pretos", que é a mesma ideia do professor, mas com o tempo mínimo.
2. **Conversão à esquerda:** a versão inicial girava já sobre a faixa branca. O enunciado diz "procederá o caminho… em seguida conversão à esquerda", então passei a avançar até o preto antes de girar, e a girar até os dois ópticos verem preto. Com isso, o meu passo 8 e o do professor ficaram parecidos no início, mas o critério de parada do giro é diferente (ver tabela).

Em ambos os casos o enunciado diz "sem marcha ré". O giro no eixo usa uma roda em ré. Eu e o professor fazemos a mesma coisa aqui, o que é um **ponto de divergência com o texto do PDF** (ver abaixo).

## Riscos e pontos fracos

### Programa próprio
- Não foi testado. A geometria da conversão (passos 8 e 13) e o tempo de 0,5 s dos giros são chutes que precisam de calibração na pista.
- **Atualizado em 01/12:** o módulo do microfone tem um defeito: depois de um som a saída fica em nível alto até chegar outro som. `esperar_palma` agora conta qualquer *mudança* de nível de RA2 em relação ao nível de referência (lido ao entrar), em vez de esperar "sobe e desce". Sem timeout: se o ruído do ambiente alternar o nível, uma palma falsa é contada. Se o módulo voltar ao normal (pulso que sobe e desce), a descida do pulso pode contar como palma extra se vier depois da folga de 100 ms.
- O professor usa "sobe e desce" (`PALMA_BATIDA`): com esse defeito do microfone ele só avança ao receber um segundo som.
- O debounce do óptico (duas leituras com 1 ms de intervalo) é curto. Ruído de transição de mais de 1 ms passa.
- Não há proteção contra "11" falso: uma curva fechada em que o robô perde a linha também dá "11" e conta como faixa.
- Sem PWM, os motores andam em tensão cheia.

### Programa do professor
- **Provável contagem dupla no passo 8 e no 13.** `GIRA_ESQUERDA` termina exatamente quando `PORTA & 3 == 11` (dois ópticos brancos). Logo depois, `PASSO_8` retorna, e `SEGUE_FAIXA` lê `11` de novo, chama `FAIXA_BRANCA_BRANCA` e incrementa `CONT_FAIXA` para 9 imediatamente. Pelo código lido, o passo 9 executaria sem o robô andar, e a numeração ficaria deslocada em uma unidade até o fim. Não confirmado em hardware; vale verificar na bancada.
- **Passo 18 "zerinho" não existe no PDF.** O código trata `CONT_FAIXA == 18` como um giro infinito. O PDF termina no passo 17, com sons e fim.
- `DELAY_1S` com TMR0 e `GIRO_360_GRAUS` sem tempo mínimo podem parar cedo, se o robô começar sobre a faixa com um sensor já em preto.
- Palmas e luz sem debounce: qualquer ruído do microfone ou transição do óptico vira evento.
- Nos passos sem `SEGUE_CAMINHO` (17), o robô fica parado sobre a faixa, o que causa o problema do `ZERINHO`.
- Mesmo risco de travar sem timeout no `PALMA_BATIDA`.

## Diferenças de comportamento (resumo)

- **Passo 17:** o próprio fica parado e desligado; o do professor faz o zerinho infinito (fora do PDF).
- **Conversão 8 e 13:** o próprio anda até o preto e depois gira até os dois pretos (com tempo mínimo); o do professor gira até os dois brancos, o que provavelmente causa a contagem dupla.
- **Meia-volta 6 e 11:** parecidos; o próprio tem tempo mínimo de 0,5 s.
- **Debounce:** o próprio tem em óptico, luz e palma; o do professor não tem.
- **Temporização:** o professor usa TMR0 (mais exato); o próprio usa laços (aprox. 1 s, não calibrado).
- **Tamanho:** 216 palavras contra 366. A diferença vem principalmente da tabela no lugar da cadeia de comparações e das sub-rotinas `PASSO_N` repetidas.

## Veredito

**O programa faz essencialmente a mesma coisa em nível de algoritmo** (seguir faixa preta com dois ópticos, parar nas faixas brancas, contar passos, tocar N sons, esperar palma ou luz, meia-volta, conversão a esquerda nos passos 8 e 13, fim no 17), **mas a implementação é bem diferente**: outra organização (tabela x cadeia de comparações), tratamento de ruído, critérios de parada dos giros, temporização e, principalmente, o comportamento do fim e da conversão. O código do professor parece ter um problema de contagem nos passos 8 e 13 e um passo 18 que não consta no enunciado. Ainda assim, nenhum dos dois foi testado, então a comparação de comportamento real é só analítica.

## Divergências e dúvidas no enunciado (`Projeto A3.pdf`)

1. **Microcontrolador:** o PDF diz PIC16F628A. O chip de fato é PIC16F627A (memória do projeto). O código usa `LIST P=16F628A`, que é compatível.
2. **Passo 1:** diz "som de 1 segundo" sem dizer o tempo desligado. Assumi 1 s ligado e 1 s desligado, como no restante do enunciado e na instrução do projeto.
3. **Passos 4 e 5:** não dizem "procederá o caminho", ao contrário dos passos 9 e 10. Assumi que seguem em frente, como no professor.
4. **Passos 15 e 16:** "dois barulhos de uma palma" e "três barulhos de uma palma" foram lidos como 2 e 3 palmas.
5. **"Sem marcha ré" (passos 6 e 11):** o texto diz "de frente e não de marcha ré". O giro no eixo usa uma roda em ré. Ambos os programas fazem isso, então é um ponto em aberto para o professor esclarecer.
6. **Passo 17:** diz só "sons", sem dizer onde o robô para. A introdução fala em retornar à origem (ponto A). Assumi que para ali.
7. **Passo 18:** o PDF não tem passo 18, mas o código do professor tem.
8. **Figura 6:** chama o sensor de luz de "infravermelho". Não é divergência com o hardware, só terminologia.
9. **Conversão à esquerda:** o PDF não diz em qual critério a curva termina (ao encontrar a linha, ao sair da faixa etc.). Foi a principal fonte de ambiguidade.
