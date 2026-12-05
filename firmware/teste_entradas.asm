; ------------------------------------------------------------
; Teste de entradas -> saídas (PIC16F628A, DIP18)
; Aplicou 5 V na entrada, a saída correspondente vai a 1 (5 V).
; Tirou os 5 V, a saída volta a 0.
;
;   Entrada          Saída
;   pino 17 (RA0) -> pino 9 (RB3)
;   pino 18 (RA1) -> pino 8 (RB2)
;
; Use um resistor de ~10k de pull-down (entrada -> GND), senão o
; pino fica flutuando quando você tira o jumper dos 5 V.
; Clock: oscilador interno 4 MHz, MCLR desligado por configuração.
; ------------------------------------------------------------
        LIST    P=16F628A
        #INCLUDE <P16F628A.INC>

        __CONFIG _INTOSC_OSC_NOCLKOUT & _WDT_OFF & _PWRTE_ON & _MCLRE_OFF & _BOREN_OFF & _LVP_OFF & _CP_OFF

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
        ; RA0 (pino 17) -> RB3 (pino 9)
        BTFSC   PORTA, 0
        BSF     PORTB, 3
        BTFSS   PORTA, 0
        BCF     PORTB, 3

        ; RA1 (pino 18) -> RB2 (pino 8)
        BTFSC   PORTA, 1
        BSF     PORTB, 2
        BTFSS   PORTA, 1
        BCF     PORTB, 2

        GOTO    LOOP

        END
