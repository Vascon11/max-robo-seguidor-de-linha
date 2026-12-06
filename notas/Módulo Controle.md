---
tags: [modulo, hardware, pic]
status: aguardando o PIC
---
# Módulo Controle

Figura 3. O cérebro: **PIC16F628A** com cristal de 4 MHz e botão de reset.

## Peças
1 PIC16F628A · 1 soquete DIP-18 · 1 cristal 4 MHz · 2 capacitores 27 pF ·
1 capacitor 100 nF · 1 resistor 10 kΩ · 1 push-button

> [!danger] Soquete, sempre
> O PIC **não pode ser soldado direto na placa**. Ele sai e volta toda vez que o
> programa for regravado no PICkit 3.

> [!warning] 27 pF, não 27 nF
> O esquema do professor diz 27 nF. O datasheet do PIC pede **15 a 30 pF** para
> cristal de 4 MHz (tabela 14-2). O certo é 27 pF, que foi o que compramos.

## Na placa
U1 em C9–K9 (pinos 18 a 10) e C12–K12 (pinos 1 a 9) · Y1 em E4/G4 ·
C2 e C3 em C5/E5 e G5/I5 · C1 em A6/A8 · R1 em B7→B10 · SW1 em A17 e C19 ·
J1 sensores em A18–E18 · J2 atuadores em I18–M18 · J3 alimentação em M2/M3

Existe também a variante [[Montagem mecânica|fonte + controle na mesma placa]].

## Esquema (Figura 3)
![[Módulo_Controle.jpg]]

## Pinagem do PIC16F628A
![[PIC 16F628A.jpg]]

## Cristal e botão
![[Cristal de Quartzo 4MHZ.jpg]]
![[Botão Push Button.jpg]]

## Conectores colados no PIC (15/11)
Na placa "Fonte + controle" os conectores ficam encostados no soquete e ligam por uma gota de solda no furo vizinho, sem jumper. Divididos pelo destino do cabo:
- **J4** RA0, RA1 → ópticos · **J5** RA2, RA3, RA4 → Som J1 · **J6** RB0–RB3 → pontes H · **J7** RB4 → alto-falante.
Ver o aviso sobre tirar o PIC e sobre a largura do soquete em [[Erros e armadilhas]].
