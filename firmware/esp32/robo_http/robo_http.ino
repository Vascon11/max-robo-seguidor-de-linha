// Robô seguidor de linha no ESP32 com API HTTP (para testar por requisições) + atualização por Wi-Fi (OTA).
// Ópticos: GPIO34 (direito) e GPIO35 (esquerdo), saída dividida para 3,3 V: preto = 0, branco = 1
// Motor direito = GPIO25/26, motor esquerdo = GPIO27/33 (entrada 1 = frente, entrada 2 = trás)
//
// Endpoints (GET):
//   /status                                   estado, IP, sinal Wi-Fi, tempo ligado
//   /sensores                                 tensão (mV) e valor (0/1) dos dois ópticos
//   /motor?d1=1&d2=0&e1=0&e2=0&ms=1000&duty=180   liga as entradas por 'ms' (máx. 3000) e para sozinho
//   /seguir?ms=10000&duty=180                 segue a linha por 'ms' (máx. 60000) e para sozinho
//   /parar                                    para tudo
// Segurança: todo comando tem prazo e o robô para sozinho; não há senha na API (use só em rede de confiança).
#include <WiFi.h>
#include <WebServer.h>
#include <ESPmDNS.h>
#include <ArduinoOTA.h>
#include "wifi_config.h"

const int OPT_DIR = 34, OPT_ESQ = 35;
const int MD1 = 25, MD2 = 26, ME1 = 27, ME2 = 33;

enum Modo { PARADO, MANUAL, SEGUIR };
Modo modo = PARADO;
unsigned long fimMs = 0;
int duty = 180;
WebServer server(80);

void pwm(int d1, int d2, int e1, int e2) {
  analogWrite(MD1, d1); analogWrite(MD2, d2);
  analogWrite(ME1, e1); analogWrite(ME2, e2);
}
void parar() { modo = PARADO; pwm(0, 0, 0, 0); }

int argInt(const char* nome, int padrao, int minimo, int maximo) {
  if (!server.hasArg(nome)) return padrao;
  return constrain(server.arg(nome).toInt(), minimo, maximo);
}

void hStatus() {
  const char* nomes[] = {"parado", "manual", "seguir"};
  String j = "{\"modo\":\"" + String(nomes[modo]) + "\",\"duty\":" + duty +
             ",\"ip\":\"" + WiFi.localIP().toString() + "\",\"rssi\":" + WiFi.RSSI() +
             ",\"uptime_s\":" + (millis() / 1000) + "}";
  server.send(200, "application/json", j);
}

void hSensores() {
  // lê o digital ANTES do analógico e devolve o pino ao modo digital (analogRead muda a função do pino)
  int dd = digitalRead(OPT_DIR), de = digitalRead(OPT_ESQ);
  int mvd = analogReadMilliVolts(OPT_DIR), mve = analogReadMilliVolts(OPT_ESQ);
  pinMode(OPT_DIR, INPUT); pinMode(OPT_ESQ, INPUT);
  String j = "{\"dir_mv\":" + String(mvd) + ",\"dir\":" + dd +
             ",\"esq_mv\":" + String(mve) + ",\"esq\":" + de + "}";
  server.send(200, "application/json", j);
}

void hMotor() {
  duty = argInt("duty", 180, 0, 255);
  int ms = argInt("ms", 1000, 100, 3000);
  int d1 = argInt("d1", 0, 0, 1), d2 = argInt("d2", 0, 0, 1);
  int e1 = argInt("e1", 0, 0, 1), e2 = argInt("e2", 0, 0, 1);
  pwm(d1 * duty, d2 * duty, e1 * duty, e2 * duty);
  modo = MANUAL; fimMs = millis() + ms;
  server.send(200, "application/json", "{\"ok\":true,\"ms\":" + String(ms) + ",\"duty\":" + duty + "}");
}

void hSeguir() {
  duty = argInt("duty", 180, 0, 255);
  int ms = argInt("ms", 10000, 500, 60000);
  modo = SEGUIR; fimMs = millis() + ms;
  server.send(200, "application/json", "{\"ok\":true,\"ms\":" + String(ms) + ",\"duty\":" + duty + "}");
}

void hParar() { parar(); server.send(200, "application/json", "{\"ok\":true}"); }

void setup() {
  Serial.begin(115200);
  pinMode(OPT_DIR, INPUT); pinMode(OPT_ESQ, INPUT);
  parar();

  WiFi.mode(WIFI_STA);
  WiFi.setHostname("robo-a3");
  WiFi.begin(WIFI_SSID, WIFI_SENHA);
  for (int i = 0; i < 40 && WiFi.status() != WL_CONNECTED; i++) delay(500);
  if (WiFi.status() == WL_CONNECTED) {
    Serial.print("Wi-Fi conectado. IP: "); Serial.println(WiFi.localIP());
  } else {
    WiFi.mode(WIFI_AP);
    WiFi.softAP("robo-a3", AP_SENHA);
    Serial.print("Wi-Fi falhou. Rede propria 'robo-a3'. IP: "); Serial.println(WiFi.softAPIP());
  }
  MDNS.begin("robo-a3");

  ArduinoOTA.setHostname("robo-a3");
  ArduinoOTA.setPassword(OTA_SENHA);
  ArduinoOTA.onStart([]() { parar(); });
  ArduinoOTA.begin();

  server.on("/status", hStatus);
  server.on("/sensores", hSensores);
  server.on("/motor", hMotor);
  server.on("/seguir", hSeguir);
  server.on("/parar", hParar);
  server.begin();
  Serial.println("Servidor HTTP pronto");
}

void loop() {
  ArduinoOTA.handle();
  server.handleClient();
  if (modo != PARADO && (long)(millis() - fimMs) >= 0) parar();   // prazo vencido: para sozinho
  if (modo == SEGUIR) {
    int d = digitalRead(OPT_DIR), e = digitalRead(OPT_ESQ);   // 0 = preto, 1 = branco
    if (d == 0 && e == 0)      pwm(duty, 0, duty, 0);   // preto/preto: frente
    else if (d == 1 && e == 0) pwm(duty, 0, 0, 0);      // só o direito liga (vira à esquerda)
    else if (d == 0 && e == 1) pwm(0, 0, duty, 0);      // só o esquerdo liga (vira à direita)
    else                       pwm(0, 0, 0, 0);         // branco/branco: para
  }
}
