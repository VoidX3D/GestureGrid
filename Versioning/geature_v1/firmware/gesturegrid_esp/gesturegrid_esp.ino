#include <ESP8266WiFi.h>
#include <ESP8266WebServer.h>
#include <DNSServer.h>
#include "dashboard.h"

// ---- change these ----
const char* WIFI_NAME = "GestureGrid";
const char* WIFI_PASS = "ESPSmartHome";   // 8+ characters
const char* PIN = "2468";
const int OUT_PIN = D1;
const bool ACTIVE_LOW = false;
const unsigned long MIN_SWITCH_MS = 0;

ESP8266WebServer server(80);
DNSServer dns;
bool lightOn = false;
unsigned long lastSwitch = 0, lockedUntil = 0;
int wrong = 0;

void drive() { digitalWrite(OUT_PIN, (lightOn != ACTIVE_LOW) ? HIGH : LOW); }

bool allowed() {
  if (millis() < lockedUntil) { server.send(429, "text/plain", "locked"); return false; }
  if (server.header("X-Pin") == PIN) { wrong = 0; return true; }
  if (server.header("X-Pin").length() && ++wrong >= 5) { lockedUntil = millis() + 30000; wrong = 0; }
  server.send(401, "text/plain", "wrong pin");
  return false;
}

void status() {
  server.send(200, "application/json", String("{\"connected\":true,\"lightOn\":") +
    (lightOn ? "true" : "false") + ",\"activeClients\":" + WiFi.softAPgetStationNum() + "}");
}

void command(bool on) {
  if (on != lightOn && millis() - lastSwitch >= MIN_SWITCH_MS) {
    lightOn = on; lastSwitch = millis(); drive();
  }
  status();
}

void setup() {
  drive();                       // set OFF level before enabling the pin
  pinMode(OUT_PIN, OUTPUT);
  WiFi.mode(WIFI_AP);
  WiFi.softAP(WIFI_NAME, WIFI_PASS, 1, false, 8);
  dns.start(53, "*", WiFi.softAPIP());
  server.collectHeaders("X-Pin");
  server.on("/api/status", HTTP_GET, []() { if (allowed()) status(); });
  server.on("/api/light/on", HTTP_POST, []() { if (allowed()) command(true); });
  server.on("/api/light/off", HTTP_POST, []() { if (allowed()) command(false); });
  server.on("/api/light/toggle", HTTP_POST, []() { if (allowed()) command(!lightOn); });
  server.onNotFound([]() { server.send_P(200, "text/html; charset=utf-8", PAGE); });
  server.begin();
}

void loop() { dns.processNextRequest(); server.handleClient(); }
