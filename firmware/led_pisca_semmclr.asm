; ------------------------------------------------------------
; Teste de gravação: pisca um LED em RB0 (pino 6) - PIC16F628A
; Montar com MPASM (MPLAB 8.92) ou gpasm (gputils)
; Clock: oscilador interno 4 MHz (INTOSC), sem cristal
; LED: RB0 -> resistor 330 ohm -> LED -> GND
; ------------------------------------------------------------
        LIST    P=16F628A
        #INCLUDE <P16F628A.INC>

        __CONFIG _INTOSC_OSC_NOCLKOUT & _WDT_OFF & _PWRTE_ON & _MCLRE_OFF & _BOREN_OFF & _LVP_OFF & _CP_OFF

        CBLOCK  0x20
            CONT1
            CONT2
            CONT3
        ENDC

        ORG     0x000
        GOTO    INICIO

INICIO
        MOVLW   0x07
        MOVWF   CMCON           ; desliga comparadores (RA0-RA3 digitais)
        BSF     STATUS, RP0     ; banco 1
        MOVLW   B'00000000'
        MOVWF   TRISB           ; PORTB todo como saída
        BCF     STATUS, RP0     ; banco 0
        CLRF    PORTB

LOOP
        BSF     PORTB, 0        ; acende
        CALL    ATRASO
        BCF     PORTB, 0        ; apaga
        CALL    ATRASO
        GOTO    LOOP

; atraso de ~0,5 s a 4 MHz (1 us por ciclo de máquina)
ATRASO
        MOVLW   D'3'
        MOVWF   CONT1
A1      MOVLW   D'200'
        MOVWF   CONT2
A2      MOVLW   D'250'
        MOVWF   CONT3
A3      DECFSZ  CONT3, F
        GOTO    A3
        DECFSZ  CONT2, F
        GOTO    A2
        DECFSZ  CONT1, F
        GOTO    A1
        RETURN

        END
