# Firmware do robô Max (PIC16F627A) — documentação dos códigos

> **Atualização 02/12/2026:** a tabela "O que está gravado" e o texto sobre `professor_pwm` abaixo são de 01/12 e
> estão superados (o `professor_pwm` em 3,9 kHz não movia o robô). Versões finais: PIC 1 = `seguir_linha_para.hex`,
> PIC 2 = `professor_pdf/professor_final_v3.hex`. Ver [`../DOCUMENTACAO.md`](../DOCUMENTACAO.md).

Atualizado em 01/12/2026. Todos os programas são em Assembly, montados com `gpasm` (gputils).
O chip real é o **PIC16F627A** (1024 palavras); o código é escrito com `P16F628A.INC`, que é compatível.

## O que está gravado em cada PIC (01/12/2026)

| PIC | Arquivo gravado | O que faz |
|---|---|---|
| **PIC 1** | `seguir_linha_para.hex` | Seguidor de linha simples: segue a fita, para no branco/branco. Oscilador interno, reset ligado, duty 120. |
| **PIC 2** | `professor_pdf/professor_pwm.hex` | Programa completo do professor (18 passos) com PWM nos motores, duty 120. |

Pinagem comum: RA0 = óptico direito, RA1 = óptico esquerdo (preto = 0 V, branco = 5 V);
RB0/RB1 = motor direito (RB0 = frente); RB2/RB3 = motor esquerdo (RB2 = frente);
RB4 = alto-falante; RA2 = microfone; RA3/RA4 = sensores de luz.

## Programas principais

### `seguir_linha_para.asm` (PIC 1)
- **Lógica:** preto/preto = dois motores para frente; um lado branco = para o motor daquele
  lado até voltar ao preto; branco/branco por `TEMPO_FIM` ms (60) = desliga e para até o reset.
- **Clock:** INTOSC 4 MHz, `_MCLRE_ON` (o botão de reset do pino 4 reinicia o programa; precisa do
  pull-up de 10 kΩ ao +5 V).
- **Velocidade:** `DUTY` (linha 34), 0–255. PWM por polling do TMR0. Hoje 120 (~47 %).
  Com 9,4 V na ponte H, 120 dá ~3,7 V médios nos motores de 3–6 V.
- **Histórico:** 180 → 120 em 01/12 (bateria de 9 V própria para a ponte H); MCLR desligado → ligado.

### `professor_pdf/professor_pwm.asm` (PIC 2)
- Cópia de `professor.asm` (fiel ao PDF do o professor) com **PWM por interrupção do Timer2**.
- Os 18 passos (som, luz, palmas, giros) não mudaram. As 36 instruções `bsf/bcf PORTB,0..3`
  (motores) agora escrevem no registrador `MOTOR`; a interrupção (vetor 0x04) copia `MOTOR`
  para `PORTB` só na parte "ligada" do ciclo. O alto-falante (RB4) continua direto no `PORTB`.
- **Velocidade:** `DUTY EQU D'120'` no topo. Ciclo ≈ 255 µs (≈ 3,9 kHz), Timer2 sem prescaler.
- **Clock:** cristal XT 4 MHz, `_MCLRE_ON`. 402 palavras.
- Passo 0: espera luz nos dois olhos. Na pista sem faixas brancas ele não passa do passo 0.
- Não foi testado com o robô andando (só montado, gravado e verificado).

### `professor_pdf/professor.asm`
Transcrição fiel do PDF "Robô seguidor de Linha Completo" (366 palavras, motores em tensão cheia,
`TRISA = 0x1F`). Original, sem PWM. `completo_prof.asm` é a primeira transcrição (só quebras de
linha diferentes).

## Outras versões do seguidor de linha
| Arquivo | Diferença |
|---|---|
| `seguir_linha.asm` | Primeira versão: só a lógica do SEGUE_FAIXA, sem PWM. |
| `seguir_linha_12v.asm` | PWM (duty 180) para bateria de 12 V com diodos antes da ponte H. |
| `seguir_linha_tempo.asm` | PWM + correção temporizada (120 ms) + flag `INVERTE` (preto/branco). |
| `professor_simples/*.asm` | Código "simples" do professor: `simples_original` (fiel ao PDF, TRISA 0x03), `simples_adaptado` (TRISA 0x1F), `simples_intosc` (oscilador interno, sem cristal). |

## Testes de bancada
| Arquivo | Para quê |
|---|---|
| `led_pisca.asm` / `led_pisca_semmclr.asm` | Pisca LED em RB0; testa gravação e (o segundo) funciona sem MCLR. |
| `teste_led_professor.asm` | Teste do professor (Teste_Led.pdf): acende RB0; precisa do cristal. |
| `teste_entradas.asm` | RA0 → RB3, RA1 → RB2: isola os pinos 17 e 18. |
| `girar.asm` | Testa os motores com o "zerinho". |
| `esp32/` | Sketches (MicroPython/Arduino) para trocar o PIC por um ESP32; só o seguimento de linha foi portado. |

## Como montar e gravar
```bash
# montar (gera .hex, .lst, .cod ao lado do .asm)
gpasm arquivo.asm

# gravar com PICkit 3 (rodar de dentro da pasta do ipecmd)
cd /mnt/dados/microchip/mplabx/v6.20/mplab_platform/mplab_ipe
./ipecmd.sh -TPPK3 -P16F627A -F/caminho/arquivo.hex -M -Y -W4.5
```
- Use **`-P16F627A`** (com `-P16F628A` dá "Invalid Device ID 0x1040").
- **`-W4.5`**: o PICkit alimenta o alvo com 4,5 V. Com `-W` (5 V) o VDD medido cai para 4,75 V
  e a conexão é recusada.
- Se o PICkit travar: `usbreset 04d8:900a`.
- Tire o PICkit da placa antes de ligar a bateria do robô.
