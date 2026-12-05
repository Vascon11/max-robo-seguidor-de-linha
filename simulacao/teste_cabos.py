"""Teste das ligações entre as placas do robô A3.

As placas são quatro: fonte+PIC (4x6 cm), motores, visão e áudio.
Entre elas vão cabos. Este teste verifica, para cada cabo:
  - a corrente que ele carrega
  - a queda de tensão no fio (fio fino + corrente alta = tensão perdida)
  - se a fonte do sinal consegue empurrar a entrada do outro lado
  - o risco de captar ruído do motor
"""

# resistência do cobre, ohm por metro
AWG = {22: 0.0530, 24: 0.0842, 26: 0.1339, 28: 0.2126}
COMPRIMENTO = 0.25          # 25 cm entre placas, com folga para o chassi


def queda(corrente, awg, metros=COMPRIMENTO):
    r = AWG[awg] * metros
    return r, r * corrente


# nome, de -> para, corrente típica (A), corrente de pico (A), bitola sugerida
cabos = [
    ("+5 V",        "fonte J2.2", "visão J1.1",   0.055, 0.055, 24),
    ("GND",         "fonte J2.1", "visão J1.2",   0.055, 0.055, 24),
    ("RA0 óptico D","visão J1.3", "fonte J4.1",   0.000, 0.000, 26),
    ("RA1 óptico E","visão J1.4", "fonte J4.2",   0.000, 0.000, 26),
    ("RA3 luz D",   "visão J1.5", "fonte J5.2",   0.000, 0.000, 26),
    ("RA4 luz E",   "visão J1.6", "fonte J5.3",   0.000, 0.000, 26),
    ("+5 V",        "fonte J2.2", "áudio J1.1",   0.004, 0.050, 24),
    ("GND",         "fonte J2.1", "áudio J1.2",   0.004, 0.050, 24),
    ("RA2 microfone","áudio J1.3","fonte J5.1",   0.000, 0.000, 26),
    ("RB4 bipe",    "fonte J7.1", "áudio J1.4",   0.000, 0.000, 26),
    ("V_MOTOR",     "fonte J2.3", "motores J1.1", 0.300, 1.200, 22),
    ("GND motores", "fonte J2.1", "motores J1.2", 0.300, 1.200, 22),
    ("RB2",         "fonte J6.3", "motores J3.1", 0.0008, 0.0008, 26),
    ("RB3",         "fonte J6.4", "motores J3.2", 0.0008, 0.0008, 26),
    ("RB0",         "fonte J6.1", "motores J6.1", 0.0008, 0.0008, 26),
    ("RB1",         "fonte J6.2", "motores J6.2", 0.0008, 0.0008, 26),
]

print("CHICOTE — 25 cm por cabo\n")
print(f"{'sinal':<15}{'de':<14}{'para':<15}{'AWG':>4}{'R fio':>9}{'queda pico':>12}")
print("-" * 70)
alerta = []
for nome, a, b, i_tip, i_pico, awg in cabos:
    r, v = queda(i_pico, awg)
    marca = ""
    if v > 0.10:
        marca = "  <<"
        alerta.append((nome, v, awg))
    print(f"{nome:<15}{a:<14}{b:<15}{awg:>4}{r*1000:>7.1f} mΩ{v*1000:>9.0f} mV{marca}")

print("\nQuedas acima de 100 mV:", ", ".join(f"{n} ({v*1000:.0f} mV)" for n, v, _ in alerta) or "nenhuma")

# --- o PIC consegue comandar a ponte H? ---
print("\nSAÍDA DO PIC -> ENTRADA DA PONTE H")
vbe_bc, vbe_bd, r_base = 0.7, 0.7, 4700
ib = (5.0 - vbe_bc - vbe_bd) / r_base
print(f"   corrente de base = (5,0 - 0,7 - 0,7) / 4k7 = {ib*1000:.2f} mA por entrada")
print(f"   4 entradas ligadas ao mesmo tempo = {ib*4*1000:.1f} mA")
print(f"   limite do PIC: 25 mA por pino e 200 mA no total -> folga de "
      f"{25/(ib*1000):.0f}x por pino")
ganho_darlington = 250 * 40
print(f"   ganho do par BC548+BD135 ≈ {ganho_darlington} -> satura com folga "
      f"(bastariam {0.6/ganho_darlington*1e6:.0f} µA para 600 mA de motor)")

# --- as entradas do PIC enxergam o sinal dos sensores? ---
print("\nSENSOR -> ENTRADA DO PIC (pelo cabo)")
for nome, r_fonte in (("óptico (emissor sobre 47k)", 47000),
                      ("luz (coletor do Q2)", 3300),
                      ("microfone (saída do 74HC14)", 100)):
    cap_cabo = 100e-12 * COMPRIMENTO / 0.25      # ~100 pF em 25 cm de fio solto
    t = 2.2 * r_fonte * cap_cabo                  # subida de 10% a 90%
    print(f"   {nome:<30} Z = {r_fonte/1000:5.1f} kΩ -> tempo de subida {t*1e6:6.2f} µs")
print("   (o PIC lê em microssegundos; qualquer um desses tempos é rápido o bastante)")

# --- ruído: o cabo do motor induzindo no cabo do sensor ---
print("\nRUÍDO DO MOTOR NO CABO DO SENSOR")
for dist_cm, acopl in ((1, 0.05), (3, 0.015), (10, 0.003)):
    for r_fonte, quem in ((47000, "óptico 47k"), (3300, "luz 3k3")):
        # estimativa: pico de 8 V no chaveamento do motor, atenuado pelo acoplamento
        v_ruido = 8.0 * acopl * (r_fonte / (r_fonte + 10000))
        risco = "ALTO" if v_ruido > 0.8 else ("médio" if v_ruido > 0.3 else "baixo")
        print(f"   cabos a {dist_cm:2d} cm, sensor {quem:<12} ruído ≈ {v_ruido*1000:5.0f} mV  ({risco})")
