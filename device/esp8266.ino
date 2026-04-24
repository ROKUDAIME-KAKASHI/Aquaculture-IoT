#include <ESP8266WiFi.h>
#include <ESP8266HTTPClient.h>
#include <OneWire.h>
#include <DallasTemperature.h>

// WiFi
const char* ssid = "POCOX6PRO5G";
const char* password = "q1111111";
// UPDATE THIS: Change to your Render URL after deploying (e.g., https://your-app.onrender.com/data)
const char* serverUrl = "http://10.124.58.105:8000/data"; 

// DS18B20
#define ONE_WIRE_BUS D2
OneWire oneWire(ONE_WIRE_BUS);
DallasTemperature sensors(&oneWire);

// Turbidity
#define TURBIDITY_PIN A0

// Flow
#define FLOW_PIN D5
volatile int pulseCount = 0;
void IRAM_ATTR onPulse() { pulseCount++; }

// Ultrasonic
#define TRIG D6
#define ECHO D7

float getDistance() {
  digitalWrite(TRIG, LOW); delayMicroseconds(2);
  digitalWrite(TRIG, HIGH); delayMicroseconds(10);
  digitalWrite(TRIG, LOW);

  long duration = pulseIn(ECHO, HIGH, 30000);
  if (duration == 0) return -1;
  return duration * 0.034 / 2;
}

void setup() {
  Serial.begin(9600);

  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) delay(500);

  sensors.begin();

  pinMode(FLOW_PIN, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(FLOW_PIN), onPulse, RISING);

  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);
}

void loop() {
  sensors.requestTemperatures();
  float tempC = sensors.getTempCByIndex(0);

  int turbidity = analogRead(TURBIDITY_PIN);

  pulseCount = 0;
  delay(1000);
  int flow = pulseCount;

  float distance = getDistance();
  if (distance < 0) distance = 0;

  Serial.println("Sending data...");

  if (WiFi.status() == WL_CONNECTED) {
    WiFiClient client;
    HTTPClient http;

    http.begin(client, serverUrl);
    http.addHeader("Content-Type", "application/json");

    String json = "{";
    json += "\"temperature\":" + String(tempC) + ",";
    json += "\"turbidity\":" + String(turbidity) + ",";
    json += "\"flow\":" + String(flow) + ",";
    json += "\"distance\":" + String(distance);
    json += "}";

    http.POST(json);
    http.end();
  }

  delay(2000);
}