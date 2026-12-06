; ------------------------------------------------------------
; Teste dos motores: o robô gira no lugar ("zerinho") - PIC16F628A/627A
; Baseado no ZERINHO do programa do o professor (20/11).
; Montar com MPASM (MPLAB 8.92) ou gpasm (gputils)
; Clock: oscilador interno 4 MHz (INTOSC), funciona com ou sem cristal
;
; RB0/RB1 = motor direito   (RB0=1,RB1=0 frente | RB0=0,RB1=1 trás)
; RB2/RB3 = motor esquerdo  (RB2=1,RB3=0 frente | RB2=0,RB3=1 trás)
; Sequência: anti-horário 3 s, parado 1 s, horário 3 s, parado 1 s...
; Parar 1 s entre os giros poupa as pontes H e os motores.
; ------------------------------------------------------------
        LIST    P=16F628A
        #INCLUDE <P16F628A.INC>

        __CONFIG _INTOSC_OSC_NOCLKOUT & _WDT_OFF & _PWRTE_ON & _MCLRE_ON & _BOREN_OFF & _LVP_OFF & _CP_OFF

        CBLOCK  0x20
            CONT1
            CONT2
            CONT3
            VEZES
        ENDC

        ORG     0x000
        GOTO    INICIO

INICIO
        MOVLW   0x07
        MOVWF   CMCON           ; desliga comparadores (RA0-RA3 digitais)
        BSF     STATUS, RP0     ; banco 1
        MOVLW   B'00011111'
        MOVWF   TRISA           ; RA0-RA4 entradas
        MOVLW   B'00000000'
        MOVWF   TRISB           ; PORTB todo como saída
        BCF     STATUS, RP0     ; banco 0
        CLRF    PORTB

LOOP
        ; anti-horário: direito pra frente, esquerdo pra trás
        MOVLW   B'00001001'     ; RB3=1, RB0=1
        MOVWF   PORTB
        CALL    ESPERA_3S

        CLRF    PORTB           ; parado
        CALL    ATRASO_1S

        ; horário: direito pra trás, esquerdo pra frente
        MOVLW   B'00000110'     ; RB2=1, RB1=1
        MOVWF   PORTB
        CALL    ESPERA_3S

        CLRF    PORTB           ; parado
        CALL    ATRASO_1S
        GOTO    LOOP

ESPERA_3S
        MOVLW   D'3'
        MOVWF   VEZES
E1      CALL    ATRASO_1S
        DECFSZ  VEZES, F
        GOTO    E1
        RETURN

; atraso de ~1 s a 4 MHz (1 us por ciclo de máquina)
ATRASO_1S
        MOVLW   D'6'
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
