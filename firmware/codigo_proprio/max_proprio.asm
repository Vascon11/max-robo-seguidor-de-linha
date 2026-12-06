;==============================================================================
; Robo seguidor de linha "Max" - Projeto A3
; Microcontrolador: PIC16F627A (compativel com o 16F628A deste programa)
; Cristal: XT 4 MHz (1 ciclo de instrucao = 1 us)
;
; Versao propria (nao baseada no codigo do professor).
;
; Mapa de E/S:
;   RA0 = optico direito  (preto = 0, branco = 1)
;   RA1 = optico esquerdo (preto = 0, branco = 1)
;   RA2 = microfone       (palma = MUDANCA de nivel: o modulo trava em alto ate o proximo som)
;   RA3 = sensor de luz 1 (luz = 0)
;   RA4 = sensor de luz 2 (luz = 0)
;   RB0/RB1 = motor direito (RB0=1,RB1=0 frente | RB0=0,RB1=1 re)
;   RB2/RB3 = motor esquerdo (RB2=1,RB3=0 frente | RB2=0,RB3=1 re)
;   RB4 = alto-falante (1 liga o oscilador)
;   Combinacao 00 e 11 param o motor; 11 e proibido (nao usado aqui).
;
; Ideia geral:
;   1. Espera luz nos dois olhos (passo 0 = partida).
;   2. Segue a faixa preta. Ao encontrar faixa branca (os dois opticos
;      brancos) para, incrementa o contador de passo e executa a acao
;      do passo, lida de uma TABELA de codigos de acao (1 byte por passo).
;   3. Passo 17 (fim): emite 17 sons e para para sempre.
;
; Velocidade: sem PWM, motores em tensao cheia. A constante abaixo fica
; reservada para uma futura implementacao de PWM.
;==============================================================================

    LIST    P=16F628A
    INCLUDE "p16f628a.inc"
    ; Todas as variaveis ficam no banco 0 (0x20-0x7F) e o banco 0 e o
    ; banco de trabalho do programa; a mensagem 1302 do gpasm e esperada.
    ERRORLEVEL -1302

    __CONFIG _CP_OFF & _CPD_OFF & _LVP_OFF & _BODEN_OFF & _MCLRE_ON & _PWRTE_ON & _WDT_OFF & _XT_OSC

;------------------------------------------------------------------------------
; Constantes de ajuste (calibrar na pista real)
;------------------------------------------------------------------------------
VELOCIDADE          EQU     .100        ; reservado para PWM (0-100%). Nao usado: tensao cheia.
MEIA_VOLTA_TEMPO_10MS EQU   .50         ; tempo minimo do giro (50 x 10 ms = 0,5 s) antes de procurar a linha
CONV_TEMPO_10MS     EQU     .50         ; idem para a conversao a esquerda (0,5 s)
DEBOUNCE_LUZ_MS     EQU     .20         ; luz precisa estar presente por 20 ms seguidos

; Padroes dos motores (4 bits baixos de PORTB)
MOT_PARA            EQU     0x00        ; 00 = parado
MOT_FRENTE_AMBOS    EQU     0x05        ; RB0=1 e RB2=1 (frente nos dois)
MOT_SO_DIR          EQU     0x01        ; so o direito anda (esquerdo parado) -> curva a esquerda
MOT_SO_ESQ          EQU     0x04        ; so o esquerdo anda (direito parado) -> curva a direita
MOT_GIRO_DIR        EQU     0x06        ; giro no eixo p/ direita: esquerdo frente (RB2=1), direito re (RB1=1)

; Bits da tabela de passos (byte "codigo")
ACAO_PALMAS_MASK    EQU     0x0F        ; bits 0-3: numero de palmas a esperar (0 = nenhuma)
ACAO_LUZ            EQU     4           ; bit 4: esperar luz nos dois olhos
ACAO_MEIA_VOLTA     EQU     5           ; bit 5: meia-volta (pivo, sem re)
ACAO_CONV_ESQ       EQU     6           ; bit 6: conversao a esquerda
ACAO_FIM            EQU     7           ; bit 7: fim do programa (passo 17)

;------------------------------------------------------------------------------
; Variaveis (banco 0)
;------------------------------------------------------------------------------
    CBLOCK  0x20
        d1              ; contador do atraso de 1 ms
        d2              ; contador do atraso de 10 ms
        d3              ; contador do atraso de 1 s
        passo           ; passo atual (0 a 17)
        codigo          ; byte de acao lido da tabela
        palmas          ; palmas restantes a esperar
        n_beeps         ; quantidade de sons a emitir
        sensores        ; leitura estavel dos opticos (bit0 = dir, bit1 = esq)
        amostra         ; amostra para o debounce
        na_faixa        ; bit0 = 1 enquanto o robo ainda esta cruzando a faixa branca
        tmp             ; temporario (motores_set)
        cont            ; contador generico (debounce, espera)
        ref_mic         ; nivel de referencia de RA2 (bit 2) para detectar palma
    ENDC

;==============================================================================
; PROGRAMA PRINCIPAL
;==============================================================================
    ORG     0x0000
    goto    inicio

    ORG     0x0004
    goto    inicio          ; sem interrupcoes: vetor de seguranca

inicio:
    call    inicializa
    call    esperar_luz     ; passo 0: partida com luz nos dois olhos
    bsf     na_faixa,0      ; o robo esta sobre a faixa de partida
    clrf    passo

laco_principal:
    call    seguir_linha    ; anda ate encontrar uma faixa branca nova (para)
    incf    passo,f         ; esta faixa e o passo seguinte
    call    executa_passo   ; sons + acao do passo
    goto    laco_principal

;------------------------------------------------------------------------------
; inicializa: configura portas, comparadores e zera saidas
;------------------------------------------------------------------------------
inicializa:
    BANKSEL CMCON
    movlw   0x07            ; comparadores desligados (RA0..RA3 digitais)
    movwf   CMCON
    BANKSEL TRISA
    movlw   0x1F            ; RA0..RA4 entradas
    movwf   TRISA
    movlw   0x00            ; RB0..RB7 saidas
    movwf   TRISB
    BANKSEL PORTA
    clrf    PORTA
    clrf    PORTB           ; motores parados, alto-falante desligado
    clrf    PCLATH
    return

;------------------------------------------------------------------------------
; motores_set: W = padrao dos 4 bits baixos (MOT_...). Mantem RB4..RB7.
;------------------------------------------------------------------------------
motores_set:
    movwf   tmp
    movlw   0xF0
    andwf   PORTB,f         ; zera RB0..RB3, preserva o resto
    movf    tmp,w
    iorwf   PORTB,f         ; aplica o novo padrao
    return

;------------------------------------------------------------------------------
; Atrasos (aprox. com clock de 4 MHz)
;   delay_1ms  ~ 1 ms
;   delay_10ms ~ 10 ms
;   delay_1s   ~ 1 s
;------------------------------------------------------------------------------
delay_1ms:
    movlw   .249
    movwf   d1
d1_laco:
    nop
    decfsz  d1,f
    goto    d1_laco
    return

delay_10ms:
    movlw   .10
    movwf   d2
d10_laco:
    call    delay_1ms
    decfsz  d2,f
    goto    d10_laco
    return

delay_1s:
    movlw   .100
    movwf   d3
d1s_laco:
    call    delay_10ms
    decfsz  d3,f
    goto    d1s_laco
    return

;------------------------------------------------------------------------------
; le_sensores_opticos: le RA1:RA0 com debounce (duas leituras iguais,
; separadas por 1 ms). Retorna W = 0..3 (bit0 = direito, bit1 = esquerdo).
;------------------------------------------------------------------------------
le_sensores_opticos:
    movf    PORTA,w
    andlw   0x03
    movwf   amostra
    call    delay_1ms
    movf    PORTA,w
    andlw   0x03
    subwf   amostra,w       ; W = amostra - nova leitura
    btfss   STATUS,Z
    goto    le_sensores_opticos     ; leituras diferentes: repete
    movf    amostra,w
    return

;------------------------------------------------------------------------------
; esperar_luz: retorna quando RA3 e RA4 ficam em 0 (luz) por DEBOUNCE_LUZ_MS
;------------------------------------------------------------------------------
esperar_luz:
    movlw   DEBOUNCE_LUZ_MS
    movwf   cont
el_confirma:
    movf    PORTA,w
    andlw   0x18            ; bits RA3 e RA4
    btfss   STATUS,Z        ; Z=1 => ambos em 0 (luz)
    goto    esperar_luz     ; sem luz: recomeca a contagem
    call    delay_1ms
    decfsz  cont,f
    goto    el_confirma
    return

;------------------------------------------------------------------------------
; esperar_palma: espera UMA palma.
; DEFEITO CONHECIDO DO MODULO DO MICROFONE: depois de um som, a saida (RA2)
; fica no nivel alto ate chegar OUTRO som (trava). Por isso NAO da para
; esperar "sobe e desce": cada palma INVERTE o nivel de RA2. Aqui uma palma
; e qualquer MUDANCA de nivel em relacao ao nivel que RA2 tinha quando a
; rotina comecou (referencia). Debounce de 5 ms e folga de 100 ms para o eco.
; Funciona tambem se o modulo voltar sozinho ao normal (pulso que sobe e desce),
; desde que as palmas sejam dadas com folga maior que o pulso.
;------------------------------------------------------------------------------
esperar_palma:
    movlw   0x04            ; mascara de RA2
    andwf   PORTA,w
    movwf   ref_mic         ; referencia = nivel atual do microfone
ep_espera:
    movlw   0x04
    andwf   PORTA,w
    xorwf   ref_mic,w
    btfsc   STATUS,Z        ; igual a referencia?
    goto    ep_espera       ; sim: continua esperando
    movlw   .5
    movwf   cont
ep_confirma:
    call    delay_1ms
    movlw   0x04
    andwf   PORTA,w
    xorwf   ref_mic,w
    btfsc   STATUS,Z
    goto    ep_espera       ; ruido: voltou ao nivel anterior
    decfsz  cont,f
    goto    ep_confirma
    movlw   .10             ; 100 ms de folga (10 x 10 ms) para o eco da palma
    movwf   cont
ep_folga:
    call    delay_10ms
    decfsz  cont,f
    goto    ep_folga
    return

;------------------------------------------------------------------------------
; esperar_palmas: espera 'palmas' palmas (variavel preenchida antes)
;------------------------------------------------------------------------------
esperar_palmas:
    call    esperar_palma
    decfsz  palmas,f
    goto    esperar_palmas
    return

;------------------------------------------------------------------------------
; seguir_linha: segue a faixa preta. Retorna (motores parados) quando ambos
; os opticos veem branco pela primeira vez, ou seja, ao chegar numa faixa.
;   sensores = 00 (ambos preto)  -> frente
;   sensores = 01 (direito branco) -> o robo saiu para a direita: curva a esquerda
;   sensores = 10 (esquerdo branco) -> curva a direita
;   sensores = 11 (ambos branco)  -> faixa branca (passo)
;------------------------------------------------------------------------------
seguir_linha:
    call    le_sensores_opticos
    movwf   sensores
    xorlw   0x03            ; Z = 1 se ambos brancos
    btfsc   STATUS,Z
    goto    sl_faixa

    movf    sensores,w
    btfsc   STATUS,Z        ; sensores == 00 ?
    goto    sl_centro
    xorlw   0x01            ; sensores == 01 ?
    btfsc   STATUS,Z
    goto    sl_curva_esq
    goto    sl_curva_dir    ; sensores == 10

sl_centro:
    bcf     na_faixa,0      ; saiu da faixa: a proxima faixa conta como nova
    movlw   MOT_FRENTE_AMBOS
    call    motores_set
    goto    seguir_linha

sl_curva_esq:
    movlw   MOT_SO_DIR
    call    motores_set
    goto    seguir_linha

sl_curva_dir:
    movlw   MOT_SO_ESQ
    call    motores_set
    goto    seguir_linha

sl_faixa:
    btfsc   na_faixa,0      ; ainda cruzando a mesma faixa? continua
    goto    sl_atravessa
    movlw   MOT_PARA        ; faixa nova: para o robo
    call    motores_set
    bsf     na_faixa,0
    return

sl_atravessa:
    movlw   MOT_FRENTE_AMBOS
    call    motores_set
    goto    seguir_linha

;------------------------------------------------------------------------------
; conversao_esquerda (passos 8 e 13, depois da luz):
;   1) segue reto ate algum optico ver preto (sai da faixa branca);
;   2) para, e so o motor direito anda (curva a esquerda) por um tempo
;      minimo para sair da linha atual;
;   3) gira ate os dois opticos verem preto (nova linha).
;------------------------------------------------------------------------------
conversao_esquerda:
    movlw   MOT_FRENTE_AMBOS
    call    motores_set
cv_avanca:
    call    le_sensores_opticos
    xorlw   0x03            ; Z = 1 enquanto ainda estiver na faixa branca
    btfsc   STATUS,Z
    goto    cv_avanca
    movlw   MOT_SO_DIR      ; so o direito anda -> gira para a esquerda
    call    motores_set
    movlw   CONV_TEMPO_10MS
    movwf   cont
cv_tempo:
    call    delay_10ms
    decfsz  cont,f
    goto    cv_tempo
cv_busca:
    call    le_sensores_opticos
    btfss   STATUS,Z        ; Z = 1 => ambos em preto (W=0): achou a linha
    goto    cv_busca
    movlw   MOT_PARA
    call    motores_set
    bcf     na_faixa,0
    return

;------------------------------------------------------------------------------
; girar_meia_volta: giro no proprio eixo (esquerdo para frente, direito para
; re, ou seja, uma roda em re). Gira por um tempo minimo para sair da faixa
; branca e depois para assim que algum optico ver preto (a linha de volta).
; ATENCAO: o enunciado diz "sem marcha re"; este giro usa uma roda em re.
;------------------------------------------------------------------------------
girar_meia_volta:
    movlw   MOT_GIRO_DIR
    call    motores_set
    movlw   MEIA_VOLTA_TEMPO_10MS
    movwf   cont
gmv_tempo:
    call    delay_10ms      ; tempo minimo para o robo sair da faixa branca
    decfsz  cont,f
    goto    gmv_tempo
gmv_busca:
    call    le_sensores_opticos     ; Z = 1 quando W = 0 (ambos em preto)
    btfss   STATUS,Z
    goto    gmv_busca
    movlw   MOT_PARA        ; achou a linha de volta (os dois opticos em preto)
    call    motores_set
    bcf     na_faixa,0
    return

;------------------------------------------------------------------------------
; beep_n: emite n_beeps sons, cada um com 1 s ligado e 1 s desligado.
;------------------------------------------------------------------------------
beep_n:
    movf    n_beeps,f
    btfsc   STATUS,Z
    return
bn_laco:
    bsf     PORTB,4         ; alto-falante ligado
    call    delay_1s
    bcf     PORTB,4         ; alto-falante desligado
    call    delay_1s
    decfsz  n_beeps,f
    goto    bn_laco
    return

;------------------------------------------------------------------------------
; executa_passo: sons (= numero do passo) + acao definida na tabela
;------------------------------------------------------------------------------
executa_passo:
    movf    passo,w
    movwf   n_beeps
    call    beep_n

    call    ler_tabela_passo    ; W = byte de acao do passo atual
    movwf   codigo

    btfsc   codigo,ACAO_FIM
    goto    fim_programa

    movlw   ACAO_PALMAS_MASK
    andwf   codigo,w
    btfsc   STATUS,Z        ; nenhuma palma a esperar?
    goto    ep_sem_palmas
    movwf   palmas
    call    esperar_palmas
ep_sem_palmas:

    btfsc   codigo,ACAO_LUZ
    call    esperar_luz

    btfsc   codigo,ACAO_MEIA_VOLTA
    call    girar_meia_volta

    btfsc   codigo,ACAO_CONV_ESQ
    call    conversao_esquerda
    return

fim_programa:
    movlw   MOT_PARA
    call    motores_set
    bcf     PORTB,4
fim_laco:
    goto    fim_laco

;------------------------------------------------------------------------------
; ler_tabela_passo: W = codigo do passo 'passo' (0..17). A tabela fica na
; pagina 0x0300 (PCLATH = 0x03 durante o salto computado, depois zera).
;------------------------------------------------------------------------------
ler_tabela_passo:
    movlw   HIGH tabela_passos
    movwf   PCLATH
    movf    passo,w
    call    tabela_passos
    clrf    PCLATH
    return

;------------------------------------------------------------------------------
; Tabela de passos. Um retlw por passo (indice = numero do passo).
;   0x01..0x0F = nº de palmas;  0x10 = espera luz;  0x20 = meia-volta;
;   0x40 = conversao a esquerda;  0x80 = fim.
; Passo 0 (partida) nao executa acao (a espera de luz da partida e feita
; em 'inicio').
;------------------------------------------------------------------------------
    ORG     0x0300
tabela_passos:
    addwf   PCL,f
    retlw   0x00            ; 0  partida (nao usado aqui)
    retlw   0x01            ; 1  1 palma
    retlw   0x02            ; 2  2 palmas
    retlw   0x10            ; 3  luz nos dois olhos
    retlw   0x00            ; 4  so sons
    retlw   0x00            ; 5  so sons
    retlw   0x20            ; 6  meia-volta (giro no eixo)
    retlw   0x01            ; 7  1 palma
    retlw   0x50            ; 8  luz + conversao a esquerda
    retlw   0x00            ; 9  so sons
    retlw   0x00            ; 10 so sons
    retlw   0x20            ; 11 meia-volta (giro no eixo)
    retlw   0x01            ; 12 1 palma
    retlw   0x50            ; 13 luz + conversao a esquerda
    retlw   0x01            ; 14 1 palma
    retlw   0x02            ; 15 2 palmas
    retlw   0x03            ; 16 3 palmas
    retlw   0x80            ; 17 fim

    END
