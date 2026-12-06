; ------------------------------------------------------------
; Seguidor de linha preta com PWM nos motores - PIC16F628A/627A
; Adaptado para bateria de 12 V (11,6 V) com 3 diodos antes da ponte H:
;   V_MOT ~ 9,5 V na ponte H e ~ 7,5 a 8 V nos motores (estimado),
;   mas os motores são de 3 a 6 V. O PIC liga e desliga os motores
;   rápido (PWM ~1 kHz) para a tensão MÉDIA cair para ~5,5 V.
;
; AJUSTE: DUTY (0 a 255). 255 = sempre ligado, 128 = 50 %.
;   motor com ~8 V ligado e DUTY = D'180' (70 %)  -> ~5,6 V médios.
;   Meça a tensão nos terminais do motor (multímetro em DC): se passar
;   de 6 V, diminua o DUTY; se o motor não vence o atrito, aumente.
;
; Lógica do SEGUE_FAIXA do o professor (Classroom 20/11):
;  RA1 RA0
;   0   0  preto/preto  -> dois motores (frente)
;   0   1  esquerdo no preto  -> só motor direito  (vira à esquerda)
;   1   0  direito no preto   -> só motor esquerdo (vira à direita)
;   1   1  branco/branco -> mantém o que estava fazendo
; RA0 = óptico direito, RA1 = óptico esquerdo (preto = 0, branco = 1)
; RB0/RB1 = motor direito, RB2/RB3 = motor esquerdo
;
; Clock: oscilador interno 4 MHz. MCLR desligado por configuração
; (_MCLRE_OFF): roda sem o 10k do pino 4 e sem cristal.
; ------------------------------------------------------------
        LIST    P=16F628A
        #INCLUDE <P16F628A.INC>

        __CONFIG _INTOSC_OSC_NOCLKOUT & _WDT_OFF & _PWRTE_ON & _MCLRE_OFF & _BOREN_OFF & _LVP_OFF & _CP_OFF

DUTY    EQU     D'180'          ; <<< ajuste aqui (0 a 255)

        CBLOCK  0x20
            MASC
            SAIDA
        ENDC

        ORG     0x000
        GOTO    INICIO

INICIO
        MOVLW   0x07
        MOVWF   CMCON           ; comparadores desligados (RA0-RA3 digitais)
        BSF     STATUS, RP0     ; banco 1
        MOVLW   B'00011111'
        MOVWF   TRISA           ; RA0-RA4 entradas
        CLRF    TRISB           ; PORTB todo saída
        MOVLW   B'11000001'     ; TMR0 pelo clock, prescaler 1:4 (período PWM ~1 ms)
        MOVWF   OPTION_REG
        BCF     STATUS, RP0     ; banco 0
        CLRF    PORTB
        MOVLW   B'00000101'     ; começa indo para frente
        MOVWF   SAIDA

LOOP
        MOVF    PORTA, W
        ANDLW   B'00000011'
        MOVWF   MASC
        MOVF    MASC, F
        BTFSC   STATUS, Z       ; 00 = preto/preto
        GOTO    FRENTE
        MOVLW   B'00000001'
        XORWF   MASC, W
        BTFSC   STATUS, Z       ; 01 = esquerdo no preto
        GOTO    VIRA_ESQ
        MOVLW   B'00000010'
        XORWF   MASC, W
        BTFSC   STATUS, Z       ; 10 = direito no preto
        GOTO    VIRA_DIR
        GOTO    PWM             ; 11 = branco/branco: mantém SAIDA

FRENTE
        MOVLW   B'00000101'     ; RB0 e RB2
        MOVWF   SAIDA
        GOTO    PWM

VIRA_ESQ
        MOVLW   B'00000001'     ; só RB0 (motor direito)
        MOVWF   SAIDA
        GOTO    PWM

VIRA_DIR
        MOVLW   B'00000100'     ; só RB2 (motor esquerdo)
        MOVWF   SAIDA

; PWM: ligado enquanto TMR0 < DUTY, desligado no resto do ciclo
PWM
        MOVLW   DUTY
        SUBWF   TMR0, W         ; W = TMR0 - DUTY ; C=1 se TMR0 >= DUTY
        BTFSC   STATUS, C
        GOTO    DESLIGA
        MOVF    SAIDA, W
        MOVWF   PORTB
        GOTO    LOOP
DESLIGA
        CLRF    PORTB
        GOTO    LOOP

        END
