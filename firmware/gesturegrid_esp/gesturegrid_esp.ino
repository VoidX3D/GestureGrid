#include <ESP8266WiFi.h>
#include <ESP8266WebServer.h>
#include <DNSServer.h>
#include "dashboard.h"

// ---- change these ----
const char* WIFI_NAME = "GestureGrid";
const char* WIFI_PASS = "snap-light-26";   // 8+ characters
const char* PIN = "2468";
const int N = 4;
const int PINS[N] = {D1, D2, D5, D6};
const bool ACTIVE_LOW[N] = {false, false, false, false};  // true for a relay channel
const int BUZZER = D7;                                    // optional active buzzer

ESP8266WebServer server(80);
DNSServer dns;
bool states[N];
unsigned long lastSwitch[N], lockedUntil = 0, beepUntil = 0;
int wrong = 0;

void drive(int i) { digitalWrite(PINS[i], (states[i] != ACTIVE_LOW[i]) ? HIGH : LOW); }

void setState(int i, bool on) {
  if (on == states[i] || millis() - lastSwitch[i] < 500) return;
  states[i] = on; lastSwitch[i] = millis(); drive(i);
  digitalWrite(BUZZER, HIGH); beepUntil = millis() + 60;
}

bool allowed() {
  if (millis() < lockedUntil) { server.send(429, "text/plain", "locked"); return false; }
  if (server.header("X-Pin") == PIN) { wrong = 0; return true; }
  if (server.header("X-Pin").length() && ++wrong >= 5) { lockedUntil = millis() + 30000; wrong = 0; }
  server.send(401, "text/plain", "wrong pin");
  return false;
}

void status() {
  String j = "{\"states\":[";
  for (int i = 0; i < N; i++) { if (i) j += ","; j += states[i] ? "1" : "0"; }
  server.send(200, "application/json", j + "],\"activeClients\":" + WiFi.softAPgetStationNum() + "}");
}

void setup() {
  for (int i = 0; i < N; i++) { drive(i); pinMode(PINS[i], OUTPUT); }
  pinMode(BUZZER, OUTPUT);
  WiFi.mode(WIFI_AP);
  WiFi.softAP(WIFI_NAME, WIFI_PASS, 1, false, 8);
  dns.start(53, "*", WiFi.softAPIP());
  server.collectHeaders("X-Pin");
  server.on("/api/status", HTTP_GET, []() { if (allowed()) status(); });
  server.on("/api/toggle", HTTP_POST, []() {
    if (!allowed()) return;
    String c = server.arg("ch");
    if (c.length() == 1 && c[0] >= '0' && c[0] < '0' + N) setState(c.toInt(), !states[c.toInt()]);
    status();
  });
  server.on("/api/all", HTTP_POST, []() {
    if (!allowed()) return;
    for (int i = 0; i < N; i++) setState(i, server.arg("on") == "1");
    status();
  });
  server.onNotFound([]() { server.send_P(200, "text/html; charset=utf-8", PAGE); });
  server.begin();
}

void loop() {
  dns.processNextRequest();
  server.handleClient();
  if (millis() > beepUntil) digitalWrite(BUZZER, LOW);
}
