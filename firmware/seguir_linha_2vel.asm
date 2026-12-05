; ------------------------------------------------------------
; Seguidor de linha preta - PIC16F628A/627A
;
; Liga e já começa:
;   ESQ    DIR
;  preto  preto   -> dois motores para frente
;  preto  BRANCO  -> motor ESQUERDO parado (só o direito gira)
;                    até o direito voltar ao preto
;  BRANCO preto   -> motor DIREITO parado (só o esquerdo gira)
;                    até o esquerdo voltar ao preto
;  BRANCO BRANCO  -> desliga os motores e o programa PARA
;                    (só volta desligando e ligando o robô, ou no reset)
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
;   VERSÃO DE DUAS VELOCIDADES: DUTY_RETA e DUTY_CURVA (abaixo)
;   substituem o antigo DUTY.
;   DUTY       velocidade (0-255). 255 = tensão cheia. Com a bateria de
;              12 V, 180 (~70 %) protege os motores de 3-6 V.
;   TEMPO_FIM  ms de branco/branco para encerrar (1-255).
; ------------------------------------------------------------
        LIST    P=16F628A
        #INCLUDE <P16F628A.INC>

        __CONFIG _INTOSC_OSC_NOCLKOUT & _WDT_OFF & _PWRTE_ON & _MCLRE_ON & _BOREN_OFF & _LVP_OFF & _CP_OFF

DUTY_RETA   EQU     D'114'          ; velocidade com os dois motores (reta)
DUTY_CURVA  EQU     D'130'          ; velocidade com um motor só (curva)
TEMPO_FIM   EQU     D'60'

        CBLOCK  0x20
            MASC
            SAIDA               ; bits de PORTB da manobra atual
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
        CLRF    SAIDA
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
        MOVLW   B'00000101'             ; RB0 + RB2
        GOTO    GUARDA
PARA_ESQ
        MOVLW   B'00000001'             ; só RB0 (motor direito)
        GOTO    GUARDA
PARA_DIR
        MOVLW   B'00000100'             ; só RB2 (motor esquerdo)
GUARDA
        MOVWF   SAIDA
        CLRF    CONT_FIM                ; saiu do branco/branco: zera a contagem
        GOTO    PWM

BRANCO_BRANCO                           ; mantém a manobra e conta o tempo
        BTFSS   INTCON, T0IF
        GOTO    PWM
        INCF    CONT_FIM, F
        MOVLW   TEMPO_FIM
        SUBWF   CONT_FIM, W             ; C=1 se CONT_FIM >= TEMPO_FIM
        BTFSC   STATUS, C
        GOTO    FIM

; ---------- PWM: motores ligados enquanto TMR0 < DUTY ----------
PWM
        BCF     INTCON, T0IF
        MOVF    SAIDA, W
        XORLW   B'00000101'             ; Z=1 se os dois motores (reta)
        BTFSS   STATUS, Z
        GOTO    PWM_CURVA
        MOVLW   DUTY_RETA
        GOTO    PWM_COMPARA
PWM_CURVA
        MOVLW   DUTY_CURVA
PWM_COMPARA
        SUBWF   TMR0, W                 ; C=1 se TMR0 >= duty escolhido
        BTFSC   STATUS, C
        GOTO    DESLIGA
        MOVF    SAIDA, W
        MOVWF   PORTB
        GOTO    LOOP
DESLIGA
        CLRF    PORTB
        GOTO    LOOP

; ---------- fim do percurso: motores desligados para sempre ----------
FIM
        CLRF    PORTB
        SLEEP
        GOTO    FIM

        END
