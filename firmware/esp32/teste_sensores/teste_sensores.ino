// Teste dos sensores ópticos no ESP32 (só leitura, motores desligados)
// GPIO34 = óptico direito, GPIO35 = óptico esquerdo (saída dividida para 3,3 V)
// Imprime a tensão no pino e o valor lido: 0 = preto, 1 = branco
const int OPT_DIR = 34, OPT_ESQ = 35;
const int MOT[4] = {25, 26, 27, 33};   // ponte H: mantidas em 0

void setup() {
  Serial.begin(115200);
  pinMode(OPT_DIR, INPUT);
  pinMode(OPT_ESQ, INPUT);
  for (int i = 0; i < 4; i++) { pinMode(MOT[i], OUTPUT); digitalWrite(MOT[i], 0); }
  Serial.println("Teste dos sensores: dir = GPIO34, esq = GPIO35");
}

void loop() {
  int mvD = analogReadMilliVolts(OPT_DIR);
  int mvE = analogReadMilliVolts(OPT_ESQ);
  Serial.printf("dir: %4d mV (%d)   esq: %4d mV (%d)\n",
                mvD, digitalRead(OPT_DIR), mvE, digitalRead(OPT_ESQ));
  delay(300);
}
