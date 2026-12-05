"""Quanto o +5 V cai conforme as placas vão sendo ligadas, para três estados da bateria de 9 V.

Modelo: bateria = fonte ideal Voc + resistência interna Rint. O 7805 é linear, então a corrente que
o +5 V pede sai inteira da bateria. Enquanto Vbat >= 5 V + dropout, o 7805 segura 5,00 V; abaixo disso
a saída acompanha a bateria (Vsaída = Vbat - dropout). Os motores não entram: este teste é só da eletrônica.
Consumos vêm do teste_fonte.py.
"""

DROPOUT = 2.0      # mesmo valor do teste_fonte.py (7805 comum com carga)
VF_LED = 1.9       # LED vermelho da fonte, em volta de 2 V

# (nome do passo, corrente que ESTE módulo acrescenta em mA). Ordem em que se liga.
passos = [
    ("fonte (LED + repouso do 7805)",   9.4 + 5.0),
    ("PIC",                             2.0),
    ("ópticos (CNY70)",                 34.0 + 2.0),
    ("sensor de luz",                   12.8 + 6.0),
    ("placa Som, alto-falante calado",  3.0 + 1.0),
    ("placa Som, alto-falante apitando", 5.0 / 108 * 1000),   # pico do bipe: 5 V sobre 100R + 8R
]

# estado da bateria: (descrição, tensão sem carga, resistência interna em ohms)
baterias = [
    ("alcalina nova",             9.3,  2.0),
    ("meio gasta",                8.4,  8.0),
    ("fraca (a de 'testar tudo')", 7.9, 25.0),
]

def rail(voc, rint, i_ma):
    vbat = voc - rint * i_ma / 1000
    saida = 5.0 if vbat >= 5.0 + DROPOUT else max(0.0, vbat - DROPOUT)
    return vbat, saida

def led_ma(v5):
    return max(0.0, (v5 - VF_LED) / 330 * 1000)

for nome_bat, voc, rint in baterias:
    print(f"\nBateria {nome_bat}: {voc:.1f} V sem carga, {rint:.0f} ohm interno")
    print(f"  {'ligando, em ordem':<36}{'total':>8}{'bateria':>9}{'+5 V':>7}{'LED':>8}")
    total = 0.0
    for nome, i in passos:
        # o bipe é um pico em cima do repouso: não acumula para o passo seguinte
        pico = nome.endswith("apitando")
        base = total
        corrente = base + i if pico else (total := total + i)
        vbat, v5 = rail(voc, rint, corrente)
        marca = "" if v5 >= 4.99 else ("   << 5 V caiu" if v5 >= 4.5 else "   << ABAIXO DE 4,5 V")
        print(f"  {nome:<36}{corrente:6.0f}mA{vbat:8.2f}V{v5:6.2f}V{led_ma(v5):6.1f}mA{marca}")
