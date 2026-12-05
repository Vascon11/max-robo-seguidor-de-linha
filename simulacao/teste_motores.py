"""Quanta tensão chega nos motores, com a bateria atual e com as alternativas.

Caminho da corrente (Figura 7): bateria -> [diodos] -> BD135 de cima (seguidor de emissor, perde 2 x Vbe)
-> motor -> BD135 de baixo saturado (perde ~1 V) -> GND. Estimativas de bancada, não medidas:
motor DC 3-6 V com caixa de redução, resistência de armadura ~7 ohm, ~0,25 A por motor andando em pista.
Consumos e quedas dos diodos vêm do teste_fonte.py.
"""

R_MOTOR = 7.0          # ohm, armadura de um motor pequeno de caixa de redução (suposição)
I_MOTOR = 0.25         # A por motor andando em pista (suposição)
I_ELETRONICA = 0.075   # A, o robô inteiro em repouso (teste_fonte.py), sai da bateria dos 5 V
QUEDA_ALTO = 1.5       # V: 2 x Vbe do Darlington de cima, mais um pouco do 1k
QUEDA_BAIXO = 0.95     # V: Vbe do BD135 + Vce(sat) do BC548 no Darlington de baixo
V_NOMINAL = 6.0        # V, tensão nominal máxima dos motores (3-6 V)
DROPOUT = 2.0          # 7805

QUEDA_1N4007 = [(0.1, 0.75), (0.3, 0.90), (0.6, 1.00), (1.2, 1.10)]    # (A, V), do teste_fonte.py

def diodo(i):
    pts = QUEDA_1N4007
    if i <= pts[0][0]: return pts[0][1]
    for (i0, v0), (i1, v1) in zip(pts, pts[1:]):
        if i <= i1: return v0 + (v1 - v0) * (i - i0) / (i1 - i0)
    return pts[-1][1]

def motor(voc, rint, n_motores, n_diodos, compartilha_eletronica, com_d3=False):
    """tensão nos terminais de UM motor e velocidade relativa (1,0 = o motor em 6 V no mesmo torque)"""
    i = n_motores * I_MOTOR + (I_ELETRONICA if compartilha_eletronica else 0.0)
    vbat = voc - rint * i
    ndiodos = n_diodos + (1 if com_d3 else 0)
    # as correntes dos motores passam pelos diodos; a da eletrônica sai antes deles
    v_motor = vbat - ndiodos * diodo(n_motores * I_MOTOR)
    v_term = v_motor - QUEDA_ALTO - QUEDA_BAIXO
    rpm = (v_term - I_MOTOR * R_MOTOR) / (V_NOMINAL - I_MOTOR * R_MOTOR)
    rail = 5.0 if vbat >= 5.0 + DROPOUT else max(0.0, vbat - DROPOUT)
    return vbat, v_term, rpm, rail

BAT = {"9V nova": (9.3, 2.0), "9V meio gasta": (8.4, 8.0),
       "6 AA (9 V)": (9.3, 0.9), "4 AA (6 V)": (6.2, 0.6)}

CASOS = [
    ("HOJE: 1 bateria 9V p/ tudo, motores pelo D3", "9V nova", 0, True, True),
    ("HOJE, bateria meio gasta",                     "9V meio gasta", 0, True, True),
    ("2ª bateria 9V nova, direto no V_MOTOR",        "9V nova", 0, False, False),
    ("2ª 9V nova + 2 diodos 1N4007 em série",        "9V nova", 2, False, False),
    ("2ª 9V meio gasta + 2 diodos",                  "9V meio gasta", 2, False, False),
    ("6 pilhas AA, direto",                          "6 AA (9 V)", 0, False, False),
    ("6 pilhas AA + 2 diodos",                       "6 AA (9 V)", 2, False, False),
    ("4 pilhas AA, direto",                          "4 AA (6 V)", 0, False, False),
]

for n_mot in (1, 2):
    print(f"\n=== {n_mot} motor(es) andando ({n_mot * I_MOTOR * 1000:.0f} mA) ===")
    print(f"{'caso':<46}{'bateria':>9}{'motor':>8}{'veloc.':>8}{'+5 V':>7}")
    for nome, bat, nd, shared, d3 in CASOS:
        voc, rint = BAT[bat]
        vbat, vt, rpm, rail = motor(voc, rint, n_mot, nd, shared, d3)
        aviso = "   << 5 V caiu!" if shared and rail < 4.99 else ""
        # o +5 V só sofre quando a eletrônica divide a bateria com os motores
        v5 = f"{rail:6.2f}V" if shared else "   (sep.)"
        vel = f"{max(rpm, 0) * 100:7.0f}%" if rpm > 0.02 else "  parado"
        print(f"{nome:<46}{vbat:8.2f}V{max(vt, 0):7.2f}V{vel}{v5}{aviso}")

print("\nvelocidade: 100% = o motor ligado direto em 6 V, mesmo torque. Passa de 100% = acima do nominal.")
