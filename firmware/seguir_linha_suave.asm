; ------------------------------------------------------------
; Seguidor de linha preta com CURVA SUAVE - PIC16F628A/627A
; VERSÃO EXPERIMENTAL: ainda não testada no robô.
; A versão que funcionou é seguir_linha_para.asm.
;
; Liga e já começa:
;   ESQ    DIR
;  preto  preto   -> dois motores em DUTY_FORA
;  preto  BRANCO  -> motor ESQUERDO mais lento (DUTY_DENTRO): vira à esquerda
;  BRANCO preto   -> motor DIREITO mais lento (DUTY_DENTRO): vira à direita
;  BRANCO BRANCO  -> mantém a manobra; passado TEMPO_FIM, desliga e PARA
;
; O branco/branco precisa durar TEMPO_FIM ms seguidos para parar de vez,
; assim uma piscada dos dois sensores numa curva não encerra o percurso.
;
; Pinos: RA0 (pino 17) = óptico direito, RA1 (pino 18) = óptico esquerdo
;        preto = 0 V, branco = 5 V
;        RB0/RB1 = motor direito (RB0 frente), RB2/RB3 = motor esquerdo (RB2 frente)
;
; Clock: oscilador interno 4 MHz, MCLR LIGADO (botão reset no pino 4 reinicia o programa; não depende do cristal
; nem do 10k do pino 4).
;
; AJUSTES:
;   DUTY_FORA    velocidade na reta e do motor de fora na curva (0-255).
;   DUTY_DENTRO  motor de dentro na curva. Menor = curva mais fechada;
;                0 = igual à versão original (motor parado).
;                Se o robô sair da fita na curva, baixar (80 -> 60 -> 0).
;   TEMPO_FIM  ms de branco/branco para encerrar (1-255).
; ------------------------------------------------------------
        LIST    P=16F628A
        #INCLUDE <P16F628A.INC>

        __CONFIG _INTOSC_OSC_NOCLKOUT & _WDT_OFF & _PWRTE_ON & _MCLRE_ON & _BOREN_OFF & _LVP_OFF & _CP_OFF

DUTY_FORA   EQU     D'120'
DUTY_DENTRO EQU     D'80'
TEMPO_FIM   EQU     D'60'

        CBLOCK  0x20
            MASC
            DUTY_DIR            ; duty do motor direito (RB0)
            DUTY_ESQ            ; duty do motor esquerdo (RB2)
            TEMP                ; monta o PORTB antes de escrever
            CONT_FIM            ; ms seguidos em branco/branco
        ENDC

        ORG     0x000
        GOTO    INICIO

INICIO
        MOVLW   0x07
        MOVWF   CMCON           ; comparadores desligados (RA0-RA3 digitais)
        BSF     STATUS, RP0
        MOVLW   B'00011111'
        MOVWF   TRISA           ; RA0-RA4 entradas
        CLRF    TRISB           ; PORTB saída
        MOVLW   B'11000001'     ; TMR0 pelo clock, prescaler 1:4 -> estoura a cada ~1 ms
        MOVWF   OPTION_REG
        BCF     STATUS, RP0
        CLRF    PORTB
        CLRF    CONT_FIM
        CLRF    DUTY_DIR
        CLRF    DUTY_ESQ
        CLRF    TMR0
        BCF     INTCON, T0IF

LOOP
; ---------- lê os ópticos ----------
        MOVF    PORTA, W
        ANDLW   B'00000011'
        MOVWF   MASC

        MOVF    MASC, F
        BTFSC   STATUS, Z               ; 00 = preto/preto
        GOTO    FRENTE
        MOVLW   B'00000001'
        XORWF   MASC, W
        BTFSC   STATUS, Z               ; 01 = direito no branco
        GOTO    PARA_ESQ
        MOVLW   B'00000010'
        XORWF   MASC, W
        BTFSC   STATUS, Z               ; 10 = esquerdo no branco
        GOTO    PARA_DIR
        GOTO    BRANCO_BRANCO           ; 11

FRENTE
        MOVLW   DUTY_FORA
        MOVWF   DUTY_DIR
        MOVWF   DUTY_ESQ
        GOTO    GUARDA
PARA_ESQ                                ; vira à esquerda: esquerdo é o de dentro
        MOVLW   DUTY_FORA
        MOVWF   DUTY_DIR
        MOVLW   DUTY_DENTRO
        MOVWF   DUTY_ESQ
        GOTO    GUARDA
PARA_DIR                                ; vira à direita: direito é o de dentro
        MOVLW   DUTY_DENTRO
        MOVWF   DUTY_DIR
        MOVLW   DUTY_FORA
        MOVWF   DUTY_ESQ
GUARDA
        CLRF    CONT_FIM                ; saiu do branco/branco: zera a contagem
        GOTO    PWM

BRANCO_BRANCO                           ; mantém a manobra e conta o tempo
        BTFSS   INTCON, T0IF
        GOTO    PWM
        BCF     INTCON, T0IF            ; só limpa depois de contar (não perde estouros)
        INCF    CONT_FIM, F
        MOVLW   TEMPO_FIM
        SUBWF   CONT_FIM, W             ; C=1 se CONT_FIM >= TEMPO_FIM
        BTFSC   STATUS, C
        GOTO    FIM

; ---------- PWM: cada motor fica ligado enquanto TMR0 < seu duty ----------
PWM
        CLRF    TEMP
        MOVF    DUTY_DIR, W
        SUBWF   TMR0, W                 ; C=0 se TMR0 < DUTY_DIR
        BTFSS   STATUS, C
        BSF     TEMP, 0                 ; RB0: motor direito para frente
        MOVF    DUTY_ESQ, W
        SUBWF   TMR0, W
        BTFSS   STATUS, C
        BSF     TEMP, 2                 ; RB2: motor esquerdo para frente
        MOVF    TEMP, W
        MOVWF   PORTB
        GOTO    LOOP

; ---------- fim do percurso: motores desligados para sempre ----------
FIM
        CLRF    PORTB
        SLEEP
        GOTO    FIM

        END
