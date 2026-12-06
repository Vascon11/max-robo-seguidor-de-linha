; ------------------------------------------------------------
; Seguidor de linha preta com correção temporizada - PIC16F628A/627A
;
; Liga o robô e ele já começa (sem esperar o sensor de luz).
;
;  Óptico ESQ  Óptico DIR   O que faz
;    preto       preto      dois motores para frente
;    preto       BRANCO     PARA o motor ESQUERDO por TEMPO_CURVA ms
;                           (só o direito gira -> vira p/ esquerda,
;                            volta para cima da linha)
;    BRANCO      preto      PARA o motor DIREITO por TEMPO_CURVA ms
;                           (só o esquerdo gira -> vira p/ direita)
;    BRANCO      BRANCO     perdeu a linha: continua a última manobra
;
; Durante a correção os sensores são ignorados. Quando o tempo acaba,
; ele lê de novo; se ainda estiver fora, corrige mais uma vez.
;
; Pinos (iguais ao código do professor):
;   RA0 (pino 17) = óptico direito   RA1 (pino 18) = óptico esquerdo
;   RB0/RB1 = motor direito (RB0 = frente)
;   RB2/RB3 = motor esquerdo (RB2 = frente)
;
; ===== AJUSTES =====
;   DUTY         velocidade em linha reta (0-255, 255 = 100 %)
;   DUTY_CURVA   velocidade do motor que gira na curva
;   TEMPO_CURVA  quanto tempo (ms, 1-255) um motor fica parado
;   INVERTE      0 se preto = 0 V e branco = 5 V nos pinos 17/18
;                B'00000011' se for o contrário (preto = 5 V)
;
; Clock: oscilador interno 4 MHz, MCLR desligado (não precisa de
; cristal nem do 10k no pino 4).
; ------------------------------------------------------------
        LIST    P=16F628A
        #INCLUDE <P16F628A.INC>

        __CONFIG _INTOSC_OSC_NOCLKOUT & _WDT_OFF & _PWRTE_ON & _MCLRE_OFF & _BOREN_OFF & _LVP_OFF & _CP_OFF

DUTY        EQU     D'180'      ; ~70 %  (12 V -> ~5,5 V médios no motor)
DUTY_CURVA  EQU     D'200'      ; ~78 %  um motor só precisa de mais força
TEMPO_CURVA EQU     D'120'      ; ms com um motor parado
INVERTE     EQU     B'00000000'

        CBLOCK  0x20
            MASC
            SAIDA               ; bits de PORTB da manobra atual
            DUTY_ATUAL
            TEMPO               ; ms restantes da correção (0 = livre)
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
        MOVLW   B'11000001'     ; TMR0 pelo clock, prescaler 1:4 -> estoura a cada ~1 ms
        MOVWF   OPTION_REG
        BCF     STATUS, RP0     ; banco 0
        CLRF    PORTB
        CLRF    TEMPO
        MOVLW   B'00000101'     ; começa indo para frente
        MOVWF   SAIDA
        MOVLW   DUTY
        MOVWF   DUTY_ATUAL
        CLRF    TMR0
        BCF     INTCON, T0IF

LOOP
; ---------- PWM: motores ligados enquanto TMR0 < DUTY_ATUAL ----------
        MOVF    DUTY_ATUAL, W
        SUBWF   TMR0, W         ; C=1 se TMR0 >= DUTY_ATUAL
        BTFSC   STATUS, C
        GOTO    PWM_DESL
        MOVF    SAIDA, W
        MOVWF   PORTB
        GOTO    CONTA_MS
PWM_DESL
        CLRF    PORTB

; ---------- a cada estouro do TMR0 (~1 ms) desconta o tempo ----------
CONTA_MS
        BTFSS   INTCON, T0IF
        GOTO    VERIFICA
        BCF     INTCON, T0IF
        MOVF    TEMPO, F
        BTFSS   STATUS, Z
        DECF    TEMPO, F

VERIFICA
        MOVF    TEMPO, F
        BTFSS   STATUS, Z       ; ainda corrigindo? não lê sensores
        GOTO    LOOP

; ---------- lê os ópticos ----------
        MOVF    PORTA, W
        ANDLW   B'00000011'
        XORLW   INVERTE
        MOVWF   MASC

        MOVF    MASC, F
        BTFSC   STATUS, Z       ; 00 = preto/preto
        GOTO    FRENTE
        MOVLW   B'00000001'
        XORWF   MASC, W
        BTFSC   STATUS, Z       ; 01 = direito no BRANCO
        GOTO    PARA_ESQ
        MOVLW   B'00000010'
        XORWF   MASC, W
        BTFSC   STATUS, Z       ; 10 = esquerdo no BRANCO
        GOTO    PARA_DIR
        GOTO    LOOP            ; 11 = branco/branco: mantém a manobra

FRENTE
        MOVLW   B'00000101'     ; RB0 + RB2: dois motores frente
        MOVWF   SAIDA
        MOVLW   DUTY
        MOVWF   DUTY_ATUAL
        GOTO    LOOP

PARA_ESQ                        ; motor esquerdo parado, direito gira
        MOVLW   B'00000001'     ; só RB0
        MOVWF   SAIDA
        GOTO    INICIA_CURVA

PARA_DIR                        ; motor direito parado, esquerdo gira
        MOVLW   B'00000100'     ; só RB2
        MOVWF   SAIDA

INICIA_CURVA
        MOVLW   DUTY_CURVA
        MOVWF   DUTY_ATUAL
        MOVLW   TEMPO_CURVA
        MOVWF   TEMPO
        GOTO    LOOP

        END
