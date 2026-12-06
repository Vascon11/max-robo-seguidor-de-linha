// Teste da ponte H no ESP32: cada motor 1 s para frente e 1 s para trás, com pausa.
// Rodas FORA DO CHÃO. PWM em ~70% para os motores de 3-6 V não receberem a tensão cheia.
// Motor direito: GPIO25 (entrada 1) / GPIO26 (entrada 2)
// Motor esquerdo: GPIO27 (entrada 1) / GPIO33 (entrada 2)
const int MD1 = 25, MD2 = 26, ME1 = 27, ME2 = 33;
const int DUTY = 180;   // 0 a 255 (180 = ~70%)

void parar() {
  analogWrite(MD1, 0); analogWrite(MD2, 0);
  analogWrite(ME1, 0); analogWrite(ME2, 0);
}

void passo(const char* nome, int pino) {
  Serial.println(nome);
  analogWrite(pino, DUTY);
  delay(1000);
  parar();
  delay(1000);
}

void setup() {
  Serial.begin(115200);
  parar();
  delay(3000);   // tempo para soltar o robô
  Serial.println("Teste da ponte H: cada motor, um sentido de cada vez");
}

void loop() {
  passo("motor DIREITO  - entrada 1 (frente)", MD1);
  passo("motor DIREITO  - entrada 2 (tras)",   MD2);
  passo("motor ESQUERDO - entrada 1 (frente)", ME1);
  passo("motor ESQUERDO - entrada 2 (tras)",   ME2);
  Serial.println("--- fim do ciclo, repete em 3 s ---");
  delay(3000);
}
