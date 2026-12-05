"""Ponto de operação DC das placas do robô A3, com a placa ligada em 5 V.

Análise nodal modificada + Newton-Raphson. Capacitor fica aberto no DC,
que é exatamente o que interessa aqui: a polarização em repouso.
"""
import numpy as np

VT = 0.025852


class Ckt:
    def __init__(self):
        self.nodes = {"0": 0}
        self.el = []

    def n(self, name):
        if name not in self.nodes:
            self.nodes[name] = len(self.nodes)
        return self.nodes[name]

    def R(self, a, b, val): self.el.append(("R", self.n(a), self.n(b), val))
    def V(self, a, b, val): self.el.append(("V", self.n(a), self.n(b), val))
    def I(self, a, b, val): self.el.append(("I", self.n(a), self.n(b), val))
    def D(self, a, k, Is=2.5e-9, nf=1.8, vmax=0.95): self.el.append(("D", self.n(a), self.n(k), Is, nf, vmax))
    def Q(self, c, b, e, Is=1e-14, bf=250, br=3): self.el.append(("Q", self.n(c), self.n(b), self.n(e), Is, bf, br))

    def solve(self):
        vs = [e for e in self.el if e[0] == "V"]
        N, M = len(self.nodes) - 1, len(vs)
        x = np.zeros(N + M)
        ex = lambda v: np.exp(min(v, 0.95) / VT)

        for it in range(500):
            A = np.zeros((N + M, N + M)); z = np.zeros(N + M)
            v = lambda i: 0.0 if i == 0 else x[i - 1]

            def G(i, j, g):
                if i: A[i-1, i-1] += g
                if j: A[j-1, j-1] += g
                if i and j: A[i-1, j-1] -= g; A[j-1, i-1] -= g

            def cross(i, j, g):          # corrente que sai de i proporcional a v(j)
                if i and j: A[i-1, j-1] += g

            def src(i, j, cur):          # fonte de corrente de i para j
                if i: z[i-1] -= cur
                if j: z[j-1] += cur

            for e in self.el:
                if e[0] == "R": G(e[1], e[2], 1.0 / e[3])
                elif e[0] == "I": src(e[1], e[2], e[3])
                elif e[0] == "D":
                    _, a, k, Is, nf, vmax = e
                    vd = min(v(a) - v(k), vmax)
                    g = Is / (nf * VT) * np.exp(vd / (nf * VT)) + 1e-12
                    i0 = Is * (np.exp(vd / (nf * VT)) - 1)
                    G(a, k, g); src(a, k, i0 - g * vd)
                elif e[0] == "Q":
                    _, c, b, en, Is, bf, br = e
                    vbe, vbc = min(v(b) - v(en), 0.95), min(v(b) - v(c), 0.95)
                    If, Ir = Is * (ex(vbe) - 1), Is * (ex(vbc) - 1)
                    gf, gr = Is / VT * ex(vbe) + 1e-12, Is / VT * ex(vbc) + 1e-12
                    ic = If - Ir * (1 + 1.0 / br)
                    ib = If / bf + Ir / br
                    grr = gr * (1 + 1.0 / br)
                    # ic = gf*vbe - grr*vbc + Ieq_c ; ib = gf/bf*vbe + gr/br*vbc + Ieq_b
                    ieq_c = ic - gf * vbe + grr * vbc
                    ieq_b = ib - gf / bf * vbe - gr / br * vbc
                    for (i, coef) in ((c, 1.0), (en, -1.0)):
                        cross(i, b, coef * (gf - grr)); cross(i, en, -coef * gf); cross(i, c, coef * grr)
                    for (i, coef) in ((b, 1.0), (en, -1.0)):
                        cross(i, b, coef * (gf / bf + gr / br)); cross(i, en, -coef * gf / bf); cross(i, c, -coef * gr / br)
                    src(c, en, ieq_c); src(b, en, ieq_b)

            for k2, e in enumerate(vs):
                i, j, val = e[1], e[2], e[3]
                r = N + k2
                if i: A[r, i-1] += 1; A[i-1, r] += 1
                if j: A[r, j-1] -= 1; A[j-1, r] -= 1
                z[r] = val

            xn = np.linalg.solve(A, z)
            step = xn - x
            big = np.max(np.abs(step)) if len(step) else 0
            if big < 1e-10:
                x = xn; break
            x = x + (step * (0.3 / big) if big > 0.3 else step)
        self.x = x
        return {nm: (0.0 if i == 0 else x[i-1]) for nm, i in self.nodes.items()}


def mostra(titulo, volts, extras=()):
    print("\n" + titulo)
    for nm in sorted(volts):
        if nm != "0":
            print(f"   {nm:<10} {volts[nm]:7.3f} V")
    for t in extras:
        print("   " + t)


# ---------- 1. Fonte: LED indicador ----------
c = Ckt(); c.V("vcc", "0", 5.0); c.R("vcc", "a", 330); c.D("a", "0", Is=1e-18, nf=2.0, vmax=2.4)
v = c.solve()
i_led = (5 - v["a"]) / 330
mostra("FONTE — LED indicador (R1 330R)", v, [f"corrente no LED = {i_led*1000:.1f} mA (faixa boa: 5 a 20 mA)"])

# ---------- 2. Sensores ópticos ----------
for cenario, iph in (("faixa BRANCA (reflete)", 1.2e-3), ("faixa PRETA (absorve)", 2e-6)):
    c = Ckt(); c.V("vcc", "0", 5.0)
    c.R("vcc", "led", 0.001); c.D("led", "r220", Is=5e-13, nf=2.0, vmax=1.8); c.R("r220", "0", 220)   # LED do CNY70
    c.I("vcc", "out", iph); c.R("out", "0", 47000)                                          # fototransistor
    v = c.solve()
    i_ir = v["r220"] / 220
    vout = min(v["out"], 4.8)
    nivel = "ALTO (o PIC lê 1)" if vout > 2.0 else "BAIXO (o PIC lê 0)"
    mostra(f"SENSOR ÓPTICO — {cenario}", {"LED_IR": v["led"], "saida_RA": vout},
           [f"corrente no LED infravermelho = {i_ir*1000:.1f} mA",
            f"tensão na saída = {vout:.2f} V -> {nivel}"])

# ---------- 3. Microfone: polarização em repouso ----------
c = Ckt(); c.V("vcc", "0", 5.0)
c.R("vcc", "mic", 47000); c.R("mic", "0", 6800)          # R1 + cápsula de eletreto (~6k8 equivalente)
c.R("vcc", "c1", 10000)                                  # R4
c.R("c1", "b1", 1_000_000)                               # R3 (realimentação de base)
c.Q("c1", "b1", "0")                                     # Q1
c.R("c1", "w", 2500); c.R("w", "0", 2500)                # R5 trimpot no meio do curso
c.R("vcc", "c2", 3900)                                   # R7
c.R("c2", "b2", 2_200_000)                               # R6
c.Q("c2", "b2", "0")                                     # Q2
c.R("vcc", "x", 1_000_000); c.R("x", "0", 1_000_000)     # R9 / R8
c.R("x", "d2a", 470000); c.D("d2a", "u1c_in", Is=2.5e-9) # R10 + D2 (entrada do CI é alta impedância)
c.R("u1c_in", "0", 1e9)
c.R("vcc", "y", 47000)                                   # R11
c.R("y", "0", 1e9)
v = c.solve()
ic1 = (5 - v["c1"]) / 10000 - v["c1"] / 5000
ic2 = (5 - v["c2"]) / 3900
mostra("MICROFONE — polarização em repouso (sem som)", v,
       [f"corrente de coletor Q1 ~ {ic1*1000:.2f} mA",
        f"corrente de coletor Q2 ~ {ic2*1000:.2f} mA",
        f"entrada do 74HC14 (divisor R9/R8) = {v['x']:.2f} V"])

# ---------- 4. Sensor de luz (metade esquerda) ----------
for cenario, iph, pot in (("ESCURO", 1e-9, 50000), ("LUZ na cara do sensor", 5e-6, 50000)):
    c = Ckt(); c.V("vcc", "0", 5.0)
    c.R("vcc", "a", pot)                 # R1 como reostato (metade do curso)
    c.Q("a", "pb", "0"); c.I("0", "pb", iph)   # fototransistor: a luz vira corrente de base
    c.R("a", "b1", 10000)                # R2
    c.R("vcc", "cb", 3300)               # R3
    c.Q("cb", "b1", "ce")                # Q1
    c.R("cb", "d", 3300); c.R("d", "0", 3300)   # R5 / R6
    c.Q("out", "d", "ce")                # Q2
    c.R("ce", "0", 10)                   # R4
    c.R("vcc", "led", 470); c.D("led", "out", Is=1e-18, nf=2.0, vmax=2.4)  # R7 + LED1
    v = c.solve()
    nivel = "ALTO (PIC lê 1)" if v["out"] > 2.0 else "BAIXO (PIC lê 0)"
    i_led = (5 - v["led"]) / 470
    mostra(f"SENSOR DE LUZ — {cenario}",
           {"no_do_foto": v["a"], "base_Q1": v["b1"], "coletor_Q1": v["cb"], "base_Q2": v["d"], "saida_RA": v["out"]},
           [f"LED indicador: {i_led*1000:.1f} mA", f"saída = {v['out']:.2f} V -> {nivel}"])
