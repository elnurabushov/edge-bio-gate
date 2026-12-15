#include <WiFi.h>
#include <HTTPClient.h>

const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";
const char* endpointUrl = "http://localhost/api/esp32/verify";

void setup() {
  Serial.begin(115200);
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) { delay(500); }
  HTTPClient http;
  http.begin(endpointUrl);
  http.addHeader("Content-Type", "application/json");
  String payload = "{\"device_id\":\"esp32-gate-01\",\"qr_code\":\"SAMPLE-QR-001\",\"image_base64\":\"\"}";
  int httpCode = http.POST(payload);
  Serial.printf("HTTP status: %d\n", httpCode);
  Serial.println(http.getString());
  http.end();
}

void loop() {}
