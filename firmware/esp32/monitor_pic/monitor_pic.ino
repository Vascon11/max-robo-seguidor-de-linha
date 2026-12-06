// Monitor do PIC pelo ESP32 (só leitura, nenhum pino do ESP32 aciona nada).
// Entradas (todas por divisor de tensão 5 V -> 3,3 V):
//   GPIO34 = óptico direito  (RA0)   GPIO35 = óptico esquerdo (RA1)
//   GPIO25 = RB0   GPIO26 = RB1   GPIO27 = RB2   GPIO33 = RB3   (saídas do PIC para a ponte H)
// GET /pic    -> estados 0/1 e tensões em mV
// GET /status -> IP, sinal do Wi-Fi, tempo ligado
#include <WiFi.h>
#include <WebServer.h>
#include <ESPmDNS.h>
#include <ArduinoOTA.h>
#include "wifi_config.h"

const int PINOS[6] = {34, 35, 25, 26, 27, 33};
const char* NOMES[6] = {"ra0", "ra1", "rb0", "rb1", "rb2", "rb3"};
WebServer server(80);

void hPic() {
  int dig[6], mv[6];
  for (int i = 0; i < 6; i++) dig[i] = digitalRead(PINOS[i]);   // digital ANTES do analógico
  for (int i = 0; i < 6; i++) mv[i] = analogReadMilliVolts(PINOS[i]);
  for (int i = 0; i < 6; i++) pinMode(PINOS[i], INPUT);          // volta ao modo digital
  String j = "{";
  for (int i = 0; i < 6; i++) {
    j += "\"" + String(NOMES[i]) + "\":" + dig[i] + ",\"" + NOMES[i] + "_mv\":" + mv[i];
    if (i < 5) j += ",";
  }
  j += "}";
  server.send(200, "application/json", j);
}

void hStatus() {
  server.send(200, "application/json", "{\"firmware\":\"monitor_pic\",\"ip\":\"" + WiFi.localIP().toString() +
              "\",\"rssi\":" + WiFi.RSSI() + ",\"uptime_s\":" + (millis() / 1000) + "}");
}

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < 6; i++) pinMode(PINOS[i], INPUT);
  WiFi.mode(WIFI_STA);
  WiFi.setHostname("robo-a3");
  WiFi.begin(WIFI_SSID, WIFI_SENHA);
  for (int i = 0; i < 40 && WiFi.status() != WL_CONNECTED; i++) delay(500);
  if (WiFi.status() == WL_CONNECTED) { Serial.print("Wi-Fi conectado. IP: "); Serial.println(WiFi.localIP()); }
  else { WiFi.mode(WIFI_AP); WiFi.softAP("robo-a3", AP_SENHA); Serial.print("Rede propria robo-a3. IP: "); Serial.println(WiFi.softAPIP()); }
  MDNS.begin("robo-a3");
  ArduinoOTA.setHostname("robo-a3");
  ArduinoOTA.setPassword(OTA_SENHA);
  ArduinoOTA.begin();
  server.on("/pic", hPic);
  server.on("/status", hStatus);
  server.begin();
  Serial.println("Monitor do PIC pronto");
}

void loop() { ArduinoOTA.handle(); server.handleClient(); }
