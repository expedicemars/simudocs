/*
  Rover – program pro ESP32-S3 (vzorové řešení pro EMMC, účastníkům ho nedávejte)

  Ovládání přes MQTT podle návodu Rover, kapitola Ovládání:
    <PREFIX>/cmd     příjem příkazů FORWARD, BACKWARD, LEFT, RIGHT, STOP
    <PREFIX>/online  "online" po připojení, "offline" jako poslední vůle (obojí retained)
    <PREFIX>/state   co rover právě dělá, stejná slova jako příkazy (retained)

  H-můstky BTS7960B (R_EN, L_EN a VCC na 3,3 V):
    GPIO4 = RPWM levého, GPIO5 = LPWM levého, GPIO6 = RPWM pravého, GPIO7 = LPWM pravého

  Ochrana powerbanky (max. 3 A):
    - PWM 20 kHz (proud vyhladí indukčnost vinutí, omezení střídy pak snižuje i špičkový proud),
    - strop střídy MAX_DUTY_PCT,
    - plynulý rozjezd i změna směru přes nulu za RAMP_MS.
  Bezpečnost: když 1 s nepřijde žádný příkaz, nebo se ztratí spojení, rover zastaví.

  Knihovna: PubSubClient (Nick O'Leary). Deska: ESP32S3 Dev Module, jádro esp32 3.x.
*/
#include <WiFi.h>
#include <PubSubClient.h>

// SIMULACE 1 = Wokwi: WiFi Wokwi-GUEST a veřejný MQTT server (viz README.md).
#ifndef SIMULACE
#define SIMULACE 0
#endif

#if SIMULACE
const char *WIFI_SSID = "Wokwi-GUEST";
const char *WIFI_PASS = "";
const char *MQTT_HOST = "broker.hivemq.com";
const uint16_t MQTT_PORT = 1883;
const char *MQTT_USER = "";
const char *MQTT_PASS = "";
const char *PREFIX = "emmc-sim/rover";   // na veřejném serveru změňte na něco vlastního
#else
// Skutečné údaje WiFi lze dát do souboru wifi_local.h vedle programu (není v gitu), např.:
//   #define CFG_WIFI_SSID "nazev site"
//   #define CFG_WIFI_PASS "heslo"
#if __has_include("wifi_local.h")
#include "wifi_local.h"
#endif
#ifndef CFG_WIFI_SSID
#define CFG_WIFI_SSID "MarsBase"         // TODO skutečná WiFi
#endif
#ifndef CFG_WIFI_PASS
#define CFG_WIFI_PASS "Mars-wifi-2026"   // TODO
#endif
#ifndef CFG_MQTT_USER
#define CFG_MQTT_USER "rover"            // server 10.20.0.11 zatím pouští i bez přihlášení
#endif
#ifndef CFG_MQTT_PASS
#define CFG_MQTT_PASS "Mars-2026"
#endif
const char *WIFI_SSID = CFG_WIFI_SSID;
const char *WIFI_PASS = CFG_WIFI_PASS;
const char *MQTT_HOST = "10.20.0.11";
const uint16_t MQTT_PORT = 1883;
const char *MQTT_USER = CFG_MQTT_USER;
const char *MQTT_PASS = CFG_MQTT_PASS;
const char *PREFIX = "rover";
#endif

// ---- piny a PWM ----
const uint8_t PIN_L_RPWM = 4, PIN_L_LPWM = 5, PIN_R_RPWM = 6, PIN_R_LPWM = 7;
const uint32_t PWM_FREQ = 20000;   // Hz
const uint8_t PWM_BITS = 10;       // 0–1023
const int PWM_TOP = (1 << PWM_BITS) - 1;
const int MAX_DUTY_PCT = 70;       // jízda rovně / couvání
const int TURN_DUTY_PCT = 60;      // otáčení na místě
const uint32_t RAMP_MS = 250;      // 0 -> plná rychlost
const uint32_t CMD_TIMEOUT_MS = 1000;

const int DUTY_MAX = PWM_TOP * MAX_DUTY_PCT / 100;
const int DUTY_TURN = PWM_TOP * TURN_DUTY_PCT / 100;

WiFiClient net;
PubSubClient mqtt(net);
String tCmd, tOnline, tState, clientId;

int target[2] = {0, 0};    // požadovaná střída: [0] = levá strana, [1] = pravá; záporná = dozadu
int current[2] = {0, 0};   // skutečná střída (mění se po rampě)
String command = "STOP";   // poslední provedený příkaz
uint32_t lastCmdMs = 0;

// ---------------------------------------------------------------- motory

void writeSide(int side, int duty) {
  uint8_t fwd = side == 0 ? PIN_L_RPWM : PIN_R_RPWM;
  uint8_t rev = side == 0 ? PIN_L_LPWM : PIN_R_LPWM;
  // nikdy oba polomůstky najednou: nejdřív vypnout ten, který nemá běžet
  if (duty > 0) {
    ledcWrite(rev, 0);
    ledcWrite(fwd, duty);
  } else if (duty < 0) {
    ledcWrite(fwd, 0);
    ledcWrite(rev, -duty);
  } else {
    ledcWrite(fwd, 0);
    ledcWrite(rev, 0);
  }
}

// Rampa: střída se mění postupně, změna směru vždy projde přes nulu.
void rampStep() {
  static uint32_t last = 0;
  uint32_t now = millis();
  if (now - last < 5) return;
  last = now;
  const int step = max(1, (int)(DUTY_MAX * 5 / RAMP_MS));
  for (int s = 0; s < 2; s++) {
    int d = target[s] - current[s];
    if (d == 0) continue;
    current[s] += constrain(d, -step, step);
    writeSide(s, current[s]);
  }
}

void publishState() {
  if (mqtt.connected()) mqtt.publish(tState.c_str(), command.c_str(), true);
}

void setCommand(const String &cmd, const char *why) {
  if (cmd == "FORWARD")       { target[0] = DUTY_MAX;   target[1] = DUTY_MAX; }
  else if (cmd == "BACKWARD") { target[0] = -DUTY_MAX;  target[1] = -DUTY_MAX; }
  else if (cmd == "LEFT")     { target[0] = -DUTY_TURN; target[1] = DUTY_TURN; }
  else if (cmd == "RIGHT")    { target[0] = DUTY_TURN;  target[1] = -DUTY_TURN; }
  else                        { target[0] = 0;          target[1] = 0; }
  if (cmd != command) {
    command = cmd;
    Serial.printf("[%7lu] pohyb: %s (%s)\n", millis(), cmd.c_str(), why);
    publishState();
  }
}

// ---------------------------------------------------------------- MQTT

void onMessage(char *topic, byte *payload, unsigned int len) {
  if (tCmd != topic) {
    Serial.printf("zpráva na cizím tématu %s – ignoruji\n", topic);
    return;
  }
  String msg;
  msg.reserve(len);
  for (unsigned int i = 0; i < len; i++) msg += (char)payload[i];
  msg.trim();
  if (msg != "FORWARD" && msg != "BACKWARD" && msg != "LEFT" && msg != "RIGHT" && msg != "STOP") {
    Serial.printf("neznámý příkaz „%s“ – ignoruji\n", msg.c_str());
    return;
  }
  lastCmdMs = millis();
  setCommand(msg, "MQTT");
}

bool mqttConnect() {
  Serial.printf("MQTT: připojuji k %s:%u jako %s… ", MQTT_HOST, MQTT_PORT, clientId.c_str());
  const char *user = strlen(MQTT_USER) ? MQTT_USER : nullptr;
  const char *pass = strlen(MQTT_USER) ? MQTT_PASS : nullptr;
  // poslední vůle: když se rover nečekaně odpojí, server pošle "offline"
  if (!mqtt.connect(clientId.c_str(), user, pass, tOnline.c_str(), 1, true, "offline")) {
    Serial.printf("chyba %d\n", mqtt.state());
    return false;
  }
  Serial.println("OK");
  mqtt.publish(tOnline.c_str(), "online", true);
  mqtt.subscribe(tCmd.c_str(), 0);
  publishState();
  return true;
}

// Udržuje WiFi a MQTT spojení; dokud spojení není, rover stojí.
void keepConnected() {
  static uint32_t lastTry = 0;
  if (WiFi.status() != WL_CONNECTED) {
    setCommand("STOP", "WiFi odpojena");
    if (millis() - lastTry > 5000) {
      lastTry = millis();
      Serial.printf("WiFi: připojuji k „%s“…\n", WIFI_SSID);
      WiFi.disconnect();
      WiFi.begin(WIFI_SSID, WIFI_PASS);
    }
    return;
  }
  if (!mqtt.connected()) {
    setCommand("STOP", "MQTT odpojeno");
    if (millis() - lastTry > 2000) {
      lastTry = millis();
      mqttConnect();
    }
    return;
  }
  mqtt.loop();
}

// ---------------------------------------------------------------- start

void setup() {
  Serial.begin(115200);
#if ARDUINO_USB_CDC_ON_BOOT
  // Výpis přes USB nesmí čekat: když je deska v USB, ale nikdo výpis nečte, program by se při každém
  // výpisu zastavil a příkazy z MQTT by se nahromadily a provedly najednou se zpožděním.
  Serial.setTxTimeoutMs(0);
#endif
  delay(200);
  Serial.println("\nRover ESP32-S3");

  for (uint8_t pin : {PIN_L_RPWM, PIN_L_LPWM, PIN_R_RPWM, PIN_R_LPWM}) {
    ledcAttach(pin, PWM_FREQ, PWM_BITS);
    ledcWrite(pin, 0);
  }

  tCmd = String(PREFIX) + "/cmd";
  tOnline = String(PREFIX) + "/online";
  tState = String(PREFIX) + "/state";
  uint64_t mac = ESP.getEfuseMac();
  clientId = "rover-esp32-" + String((uint32_t)(mac >> 24) & 0xFFFFFF, HEX);

  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.setSleep(false);      // bez úsporného režimu WiFi, jinak příkazy chodí se zpožděním několika sekund
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  Serial.printf("WiFi: připojuji k „%s“…\n", WIFI_SSID);

  mqtt.setServer(MQTT_HOST, MQTT_PORT);
  mqtt.setCallback(onMessage);
  mqtt.setKeepAlive(15);     // odpojení rozpozná server do ~22 s a pošle "offline"
  mqtt.setSocketTimeout(3);
}

void loop() {
  static bool wifiWasUp = false;
  bool up = WiFi.status() == WL_CONNECTED;
  if (up && !wifiWasUp) Serial.printf("WiFi: připojeno, IP %s\n", WiFi.localIP().toString().c_str());
  wifiWasUp = up;

  keepConnected();

  // pojistka: bez příkazu déle než 1 s zastavit (ovladač posílá držený příkaz každých 200 ms)
  if (command != "STOP" && millis() - lastCmdMs > CMD_TIMEOUT_MS) {
    Serial.println("1 s bez příkazu – STOP");
    setCommand("STOP", "pojistka 1 s");
  }
  rampStep();

  // stav posílat i pravidelně: ovladač vidí čerstvé hlášení a spojení se serverem zůstává aktivní
  static uint32_t lastState = 0;
  if (millis() - lastState > 5000) {
    lastState = millis();
    publishState();
  }
}
