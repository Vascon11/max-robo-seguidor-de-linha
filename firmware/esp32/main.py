# Seguidor de linha no ESP32 (MicroPython) - mesma lógica do código simples do o professor
# Ópticos (saída dividida para 3,3 V): preto = 0, branco = 1
#   OPT_DIR = GPIO34 (era RA0)   OPT_ESQ = GPIO35 (era RA1)
# Pontes H (entrada 1 / entrada 2):
#   motor direito  = GPIO25 / GPIO26 (era RB0 / RB1)
#   motor esquerdo = GPIO27 / GPIO33 (era RB2 / RB3)
from machine import Pin
import time

opt_dir = Pin(34, Pin.IN)
opt_esq = Pin(35, Pin.IN)
md1, md2 = Pin(25, Pin.OUT, value=0), Pin(26, Pin.OUT, value=0)
me1, me2 = Pin(27, Pin.OUT, value=0), Pin(33, Pin.OUT, value=0)

def motores(d1, d2, e1, e2):
    md1.value(d1); md2.value(d2)
    me1.value(e1); me2.value(e2)

# 3 s de espera na partida: dá tempo de soltar o robô e de abrir o REPL (Ctrl+C)
print("Seguidor de linha: partindo em 3 s")
time.sleep(3)

ultimo = None
while True:
    d = opt_dir.value()   # 0 = preto, 1 = branco
    e = opt_esq.value()
    if d == 0 and e == 0:
        motores(1, 0, 1, 0)      # preto/preto: dois motores para frente
    elif d == 1 and e == 0:
        motores(1, 0, 0, 0)      # só o motor direito liga (vira à esquerda)
    elif d == 0 and e == 1:
        motores(0, 0, 1, 0)      # só o motor esquerdo liga (vira à direita)
    else:
        motores(0, 0, 0, 0)      # branco/branco: para
    if (d, e) != ultimo:
        ultimo = (d, e)
        print("dir =", d, " esq =", e)
