"""Teste da fonte do robô A3: bateria 9 V -> 7805 -> 5 V.

Verifica quatro coisas que decidem se a fonte aguenta:
  1. consumo de cada módulo no trilho de +5 V
  2. calor dissipado no 7805 (ele queima em silêncio)
  3. até onde a bateria pode cair antes do regulador largar a saída (dropout)
  4. quanto tempo a bateria dura, com e sem os motores
"""

VIN_NOVA = 9.0        # bateria 9V alcalina nova
VOUT = 5.0
DROPOUT = 2.0         # 7805 comum precisa de Vin >= Vout + 2 V com carga
IQ = 0.005            # corrente de repouso do próprio 7805 (5 mA típico)
RTH_SEM_DISSIPADOR = 65.0   # °C/W, TO-220 ao ar livre
RTH_COM_DISSIPADOR = 12.0   # °C/W, com dissipador pequeno
AMBIENTE = 30.0

# ---------- 1. consumo no +5 V ----------
consumo = [
    ("PIC16F628A a 4 MHz",                 0.002),
    ("LED da fonte (R1 330R)",              0.0094),
    ("2 LEDs infravermelhos dos CNY70",     0.034),
    ("2 fototransistores dos CNY70",        0.002),
    ("Sensor de luz: 2 LEDs indicadores",   0.0128),
    ("Sensor de luz: 4 transistores",       0.006),
    ("Microfone: 2 estágios + 74HC14",      0.003),
    ("Alto-falante: CD4011 em repouso",     0.001),
    ("Repouso do próprio 7805",             IQ),
]
pico_bipe = 5.0 / (100 + 8)     # BC548 saturado: 5 V sobre R5 100R + alto-falante 8R

total = sum(c for _, c in consumo)
total_bipe = total + pico_bipe

print("1. CONSUMO NO TRILHO DE +5 V")
for nome, i in consumo:
    print(f"   {nome:<38} {i*1000:6.1f} mA")
print(f"   {'-'*38} {'-'*9}")
print(f"   {'em repouso':<38} {total*1000:6.1f} mA")
print(f"   {'durante o bipe (pico)':<38} {total_bipe*1000:6.1f} mA")

# ---------- 2. calor no 7805 ----------
print("\n2. CALOR NO 7805 (ele converte a sobra em calor)")
for rotulo, corrente in (("repouso", total), ("bipando", total_bipe)):
    p = (VIN_NOVA - VOUT) * corrente
    t_sem = AMBIENTE + p * RTH_SEM_DISSIPADOR
    t_com = AMBIENTE + p * RTH_COM_DISSIPADOR
    print(f"   {rotulo:<10} P = (9,0 - 5,0) x {corrente*1000:5.1f} mA = {p:5.3f} W")
    print(f"              sem dissipador: {t_sem:5.1f} °C   com dissipador: {t_com:5.1f} °C")

# ---------- 3. dropout: até onde a bateria pode cair ----------
vmin = VOUT + DROPOUT
print("\n3. DROPOUT — o 7805 só segura 5 V enquanto a bateria estiver acima de "
      f"{vmin:.1f} V")
for v in (9.0, 8.0, 7.5, 7.0, 6.5, 6.0):
    if v >= vmin:
        saida, situacao = VOUT, "regulando, 5,00 V firmes"
    else:
        saida = max(0.0, v - DROPOUT)
        situacao = "FORA DE REGULAÇÃO: a saída acompanha a bateria"
    print(f"   bateria {v:4.1f} V -> saída {saida:4.2f} V   {situacao}")

# ---------- 4. autonomia ----------
print("\n4. AUTONOMIA DA BATERIA 9 V")
# alcalina 9V (6LR61): ~550 mAh a 10 mA, mas cai muito com corrente alta
for rotulo, corrente, capacidade in (
        ("só a eletrônica (sem motores)", total, 0.400),
        ("eletrônica + 2 motores andando", total + 0.300, 0.250),
        ("motores travados (robô preso)", total + 1.200, 0.150)):
    horas = capacidade / corrente
    print(f"   {rotulo:<32} {corrente*1000:6.0f} mA -> {horas*60:5.0f} min")

# ---------- 5. o caminho do V_MOTOR ----------
print("\n5. V_MOTOR (sai antes do 7805, pelo diodo D3)")
for corrente, queda in ((0.1, 0.75), (0.3, 0.90), (0.6, 1.00), (1.2, 1.10)):
    print(f"   {corrente*1000:5.0f} mA no D3 -> queda de {queda:.2f} V -> "
          f"V_MOTOR = {VIN_NOVA - queda:.2f} V"
          + ("   << acima do 1 A nominal do 1N4007" if corrente > 1.0 else ""))
