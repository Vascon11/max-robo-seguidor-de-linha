"""Simulação de UM canal do sensor óptico (CNY70) em vários jeitos de ligar.

Responde: por que o sensor "funciona" com os resistores sem GND, por que
dá 4,9 V o tempo todo, e por que um canal da placa nunca dá sinal.

Modelo do CNY70:
  - LED IR: diodo (anodo no +5 V, catodo -> R 220 -> "terra dos resistores")
  - Fototransistor: BJT NPN (coletor no +5 V, emissor = saída -> R 10k -> "terra")
    A luz vira corrente de base:  Ib = k * I_LED  (reflexo do próprio LED)
                                   + I_amb       (luz ambiente da sala)
    branco reflete muito (k alto), preto quase nada (k baixo).
  - Pino do PIC: entrada de alta impedância (~50 MΩ para o GND).
  - Multímetro: 10 MΩ entre a ponta vermelha e o GND.

Rodar:  python3 sim_sensor_optico.py
"""
import pathlib

# reaproveita o solver (classe Ckt) do simulacao_dc.py sem rodar os testes dele
src = pathlib.Path(__file__).with_name("simulacao_dc.py").read_text()
exec(src.split("# ---------- 1.")[0])

K_BRANCO = 2.5e-4   # 17 mA no LED -> ~4 uA de base -> ~1 mA no coletor
K_PRETO = 2.5e-6    # preto reflete ~100x menos
I_AMB = 20e-9       # luz ambiente que entra no sensor (pequena)


def canal(r220_gnd, r10k_gnd, comum_ligado, curto_saida, multimetro, k):
    """Retorna (tensão na saída, corrente no LED)."""
    iph = I_AMB
    for _ in range(4):                      # LED -> luz -> fototransistor (itera)
        c = Ckt()
        c.V("vcc", "0", 5.0)
        # terra dos resistores: o GND de verdade ou um nó solto
        t220 = "0" if r220_gnd else "solto"
        t10k = "0" if r10k_gnd else ("solto" if comum_ligado else "solto10k")
        c.R("vcc", "a", 0.001)
        c.D("a", "k", Is=5e-13, nf=2.0, vmax=1.8)        # LED IR
        c.R("k", t220, 220)
        c.Q("vcc", "b", "out", Is=1e-14, bf=250, br=3)   # fototransistor
        c.I("vcc", "b", iph)                              # luz -> corrente de base
        c.R("out", t10k, 10_000)
        c.R("out", "0", 50e6)                             # entrada do PIC
        if multimetro:
            c.R("out", "0", 10e6)
        if curto_saida:
            c.R("out", "0", 0.1)                          # ponte de solda saída->GND
        for no in ("solto", "solto10k"):                  # nó solto: só fuga minúscula
            c.R(no, "0", 1e12)
        v = c.solve()
        i_led = (v["k"] - v.get(t220, 0.0)) / 220
        iph = k * max(i_led, 0) + I_AMB
    return v["out"], i_led


def leitura(vout):
    if vout >= 4.0:
        return "1 (branco)"
    if vout <= 1.0:
        return "0 (preto)"
    return "?? zona cinzenta"


CASOS = [
    ("A. Certo: 220 e 10k no GND", dict(r220_gnd=True, r10k_gnd=True, comum_ligado=False, curto_saida=False)),
    ("B. 220 no GND, 10k SEM GND", dict(r220_gnd=True, r10k_gnd=False, comum_ligado=False, curto_saida=False)),
    ("C. Nada no GND, resistores ligados entre si (protoboard)", dict(r220_gnd=False, r10k_gnd=False, comum_ligado=True, curto_saida=False)),
    ("D. 10k no GND, 220 SEM GND (LED apagado)", dict(r220_gnd=False, r10k_gnd=True, comum_ligado=False, curto_saida=False)),
    ("E. Certo, mas saída em curto com o GND (placa, defeito de 25/10)", dict(r220_gnd=True, r10k_gnd=True, comum_ligado=False, curto_saida=True)),
]

for nome, cfg in CASOS:
    print(f"\n{nome}")
    print(f"   {'':8} {'multímetro':>10} {'LED IR':>9} {'saída':>8}   o PIC lê")
    for cor, k in (("branco", K_BRANCO), ("preto", K_PRETO)):
        for mm in (False, True):
            vout, iled = canal(multimetro=mm, k=k, **cfg)
            print(f"   {cor:8} {'encostado' if mm else 'sem':>10} {iled*1000:7.2f}mA {vout:7.2f} V   {leitura(vout)}")
