// Seguidor de linha no ESP32 - lógica do código simples do o professor, com PWM nos motores
// Ópticos (saída dividida para 3,3 V): preto = 0, branco = 1
//   OPT_DIR = GPIO34 (era RA0)   OPT_ESQ = GPIO35 (era RA1)
// Motor direito = GPIO25 / GPIO26 ; motor esquerdo = GPIO27 / GPIO33
// Só usa o sentido "frente" (entrada 1) de cada motor.
// DUTY: 0 a 255. Com ~8 V nos motores, 180 (~70%) dá ~5,5 V médios. Ajuste se precisar.
const int OPT_DIR = 34, OPT_ESQ = 35;
const int MD1 = 25, MD2 = 26, ME1 = 27, ME2 = 33;
const int DUTY = 180;

void motores(bool dir, bool esq) {
  analogWrite(MD2, 0);
  analogWrite(ME2, 0);
  analogWrite(MD1, dir ? DUTY : 0);
  analogWrite(ME1, esq ? DUTY : 0);
}

void setup() {
  pinMode(OPT_DIR, INPUT);
  pinMode(OPT_ESQ, INPUT);
  motores(false, false);
  Serial.begin(115200);
  delay(3000);   // 3 s para soltar o robô
}

void loop() {
  int d = digitalRead(OPT_DIR);   // 0 = preto, 1 = branco
  int e = digitalRead(OPT_ESQ);
  if (d == 0 && e == 0)      motores(true,  true);   // preto/preto: frente
  else if (d == 1 && e == 0) motores(true,  false);  // só o direito liga (vira à esquerda)
  else if (d == 0 && e == 1) motores(false, true);   // só o esquerdo liga (vira à direita)
  else                       motores(false, false);  // branco/branco: para
}
