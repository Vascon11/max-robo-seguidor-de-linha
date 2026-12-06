// Simulador de sensores para testar o PIC: o ESP32 força RA0/RA1 e lê a resposta em RB0 e RB2.
// Saídas (para o PIC):  GPIO26 -> RA0 (óptico direito)   GPIO33 -> RA1 (óptico esquerdo)
//   preto = 0 V, branco = 1 (3,3 V). Quando "liberado", o GPIO fica em alta impedância.
// Entradas (do PIC, por divisor 5,6k em série + 10k ao GND): GPIO25=RB0  GPIO27=RB2  (RB1 e RB3 não são lidos)
// Só leitura (divisor 47k+100k): GPIO34 e GPIO35 mostram a tensão real nos pinos RA0/RA1.
// GET /simular?ra0=0|1&ra1=0|1   força os dois e devolve a resposta do PIC
// GET /liberar                   solta RA0/RA1
// GET /varredura                 testa os 4 casos e compara com o esperado do código do professor
// GET /pic  /status
#include <WiFi.h>
#include <WebServer.h>
#include <ESPmDNS.h>
#include <ArduinoOTA.h>
#include "wifi_config.h"

const int SIM_RA0 = 26, SIM_RA1 = 33;
const int LER_RA0 = 34, LER_RA1 = 35;
const int RB[2] = {25, 27};   // RB0, RB2
WebServer server(80);

void liberar() { pinMode(SIM_RA0, INPUT); pinMode(SIM_RA1, INPUT); }
void forcar(int ra0, int ra1) {
  pinMode(SIM_RA0, OUTPUT); pinMode(SIM_RA1, OUTPUT);
  digitalWrite(SIM_RA0, ra0); digitalWrite(SIM_RA1, ra1);
}
String lerRB() { String s; for (int i = 0; i < 2; i++) s += String(digitalRead(RB[i])); return s; }   // "RB0 RB2"

// esperado do código simples do professor: preto = 0, branco = 1 ; resposta "RB0 RB2"
String esperado(int ra0, int ra1) {
  if (ra0 == 1 && ra1 == 1) return "00";   // branco/branco: para
  if (ra0 == 0 && ra1 == 0) return "11";   // preto/preto: frente
  if (ra0 == 1 && ra1 == 0) return "10";   // RA1 no preto: só motor direito
  return "01";                             // RA0 no preto: só motor esquerdo
}

String caso(int ra0, int ra1) {
  forcar(ra0, ra1);
  delay(300);
  int vd = analogReadMilliVolts(LER_RA0), ve = analogReadMilliVolts(LER_RA1);
  String rb = lerRB(), esp = esperado(ra0, ra1);
  pinMode(LER_RA0, INPUT); pinMode(LER_RA1, INPUT);
  // vd/ve: tensão no pino RA0/RA1 vista pelo divisor (x 1,5 = tensão real aproximada)
  return "{\"ra0\":" + String(ra0) + ",\"ra1\":" + String(ra1) + ",\"ra0_mv_div\":" + vd + ",\"ra1_mv_div\":" + ve +
         ",\"rb\":\"" + rb + "\",\"esperado\":\"" + esp + "\",\"ok\":" + (rb == esp ? "true" : "false") + "}";
}

void hSimular() {
  int ra0 = server.arg("ra0").toInt() ? 1 : 0, ra1 = server.arg("ra1").toInt() ? 1 : 0;
  server.send(200, "application/json", caso(ra0, ra1));
}
void hVarredura() {
  String j = "{\"casos\":[" + caso(1, 1) + "," + caso(0, 0) + "," + caso(1, 0) + "," + caso(0, 1) + "]}";
  liberar();
  server.send(200, "application/json", j);
}
void hLiberar() { liberar(); server.send(200, "application/json", "{\"ok\":true}"); }
void hPic() {
  server.send(200, "application/json", "{\"rb\":\"" + lerRB() + "\",\"ra0_mv_div\":" + analogReadMilliVolts(LER_RA0) +
              ",\"ra1_mv_div\":" + analogReadMilliVolts(LER_RA1) + "}");
  pinMode(LER_RA0, INPUT); pinMode(LER_RA1, INPUT);
}
void hStatus() {
  server.send(200, "application/json", "{\"firmware\":\"simulador_pic\",\"ip\":\"" + WiFi.localIP().toString() +
              "\",\"rssi\":" + WiFi.RSSI() + ",\"uptime_s\":" + (millis() / 1000) + "}");
}

void setup() {
  Serial.begin(115200);
  liberar();
  for (int i = 0; i < 2; i++) pinMode(RB[i], INPUT);
  pinMode(LER_RA0, INPUT); pinMode(LER_RA1, INPUT);
  WiFi.mode(WIFI_STA); WiFi.setHostname("robo-a3"); WiFi.begin(WIFI_SSID, WIFI_SENHA);
  for (int i = 0; i < 40 && WiFi.status() != WL_CONNECTED; i++) delay(500);
  if (WiFi.status() == WL_CONNECTED) { Serial.print("Wi-Fi conectado. IP: "); Serial.println(WiFi.localIP()); }
  else { WiFi.mode(WIFI_AP); WiFi.softAP("robo-a3", AP_SENHA); Serial.print("Rede propria robo-a3. IP: "); Serial.println(WiFi.softAPIP()); }
  MDNS.begin("robo-a3");
  ArduinoOTA.setHostname("robo-a3"); ArduinoOTA.setPassword(OTA_SENHA); ArduinoOTA.begin();
  server.on("/simular", hSimular); server.on("/liberar", hLiberar); server.on("/varredura", hVarredura);
  server.on("/pic", hPic); server.on("/status", hStatus);
  server.begin();
  Serial.println("Simulador do PIC pronto");
}
void loop() { ArduinoOTA.handle(); server.handleClient(); }
