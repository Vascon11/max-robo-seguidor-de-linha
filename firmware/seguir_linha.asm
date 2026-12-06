; ------------------------------------------------------------
; Seguidor de linha preta - PIC16F628A/627A
; Lógica do SEGUE_FAIXA do programa do o professor (Classroom 20/11),
; sem passos, palmas, luz nem alto-falante: só segue a fita.
;
; RA0 = óptico direito, RA1 = óptico esquerdo (preto = 0, branco = 1)
; RB0/RB1 = motor direito  (RB0=1,RB1=0 frente)
; RB2/RB3 = motor esquerdo (RB2=1,RB3=0 frente)
;
;  RA1 RA0
;   0   0  preto/preto  -> dois motores (frente)
;   0   1  esquerdo no preto  -> só motor direito  (vira à esquerda)
;   1   0  direito no preto   -> só motor esquerdo (vira à direita)
;   1   1  branco/branco -> mantém o que estava fazendo
;
; Clock: oscilador interno 4 MHz. MCLR desligado por configuração
; (_MCLRE_OFF), então o PIC roda mesmo sem o resistor de 10k no pino 4.
; ------------------------------------------------------------
        LIST    P=16F628A
        #INCLUDE <P16F628A.INC>

        __CONFIG _INTOSC_OSC_NOCLKOUT & _WDT_OFF & _PWRTE_ON & _MCLRE_OFF & _BOREN_OFF & _LVP_OFF & _CP_OFF

        CBLOCK  0x20
            MASC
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
        BCF     STATUS, RP0     ; banco 0
        CLRF    PORTB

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
        GOTO    LOOP            ; 11 = branco/branco: mantém

FRENTE
        MOVLW   B'00000101'     ; RB0 e RB2
        MOVWF   PORTB
        GOTO    LOOP

VIRA_ESQ
        MOVLW   B'00000001'     ; só RB0 (motor direito)
        MOVWF   PORTB
        GOTO    LOOP

VIRA_DIR
        MOVLW   B'00000100'     ; só RB2 (motor esquerdo)
        MOVWF   PORTB
        GOTO    LOOP

        END
