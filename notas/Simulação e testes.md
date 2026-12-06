---
tags: [ferramenta, validacao]
---
# Simulação e testes

## Conferência elétrica (dentro do [[Editor de placas]])
Monta os nós a partir dos furos, trilhas e fios, e compara com a lista do esquema.
Testada de propósito: apagamos um fio e arrastamos um resistor — acusou as duas peças certas.

## Simulador DC próprio
Arquivo `simulacao_dc.py` — análise nodal modificada com Newton-Raphson.
Modelos: resistor, fonte, diodo exponencial, **NPN Ebers-Moll**. Capacitor fica aberto,
que é justamente o ponto de operação em repouso.

Resultados em `python3 simulacao_dc.py`:
- [[Módulo Fonte]]: LED com 9,4 mA
- [[Módulo Sensores ópticos]]: 4,80 V no branco, 0,09 V no preto
- [[Módulo Sensor de luz]]: 4,48 V no escuro, 0,12 V na luz
- [[Módulo Microfone]]: polarização dos dois estágios e os 2,50 V na entrada do CI

## Teste da fonte (`teste_fonte.py`)
Com a bateria de 9 V e o 7805:
- consumo de **75 mA em repouso** e **122 mA durante o bipe** (o maior gasto são os 34 mA dos LEDs dos CNY70)
- o 7805 dissipa 0,3 a 0,5 W e chega a **50–62 °C sem dissipador**
- **dropout**: abaixo de 7 V na bateria a saída cai junto, e o robô começa a errar em vez de parar
- autonomia: 5 h só com a eletrônica, **40 min com os motores**, 7 min se travar

> [!warning] Bateria 9 V não move motor
> A recomendação é um suporte de 4 pilhas AA só para o V_MOTOR, com o GND comum.

## Teste do chicote (`teste_cabos.py`)
As 16 ligações entre as placas, com 25 cm cada:
- maior queda: **16 mV** no cabo do V_MOTOR com 1,2 A — desprezível, desde que o fio seja AWG 22
- o PIC comanda a ponte H com **33× de folga** (0,77 mA por entrada, limite de 25 mA)
- ruído do motor no cabo do sensor óptico: **330 mV a 1 cm**, 99 mV a 3 cm, 20 mV a 10 cm

## O que ainda falta simular
O comportamento no tempo: a palma passando pelos capacitores, o C5 de 22 µF
carregando e segurando a saída. Opções:
1. **Pedir os arquivos do Multisim ao professor** — os esquemas foram desenhados nele
2. **Proteus** ou **SimulIDE** — rodam o PIC com o Assembly de vocês
3. **Falstad** — online, bom para a parte analógica

Ver [[Referências]].
