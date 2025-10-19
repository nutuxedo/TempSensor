/*
 * Created by ArduinoGetStarted.com
 *
 * This example code is in the public domain
 *
 * Tutorial page: https://arduinogetstarted.com/tutorials/arduino-dht11
 */

#include "DHT.h"
#define DHT11_PIN 2
#define REDLED_PIN 7
#define GRNLED_PIN 8

DHT dht11(DHT11_PIN, DHT11);

void setup() {
  Serial.begin(9600);
  // initialize the sensor
  dht11.begin();

  // Ensure LED pins are configured for output so digitalWrite() reliably controls them.
  // (Previously pinMode wasn't set; setting it avoids undefined behavior on some boards.)
  pinMode(REDLED_PIN, OUTPUT);
  pinMode(GRNLED_PIN, OUTPUT);
  // Start with both LEDs off
  digitalWrite(REDLED_PIN, LOW);
  digitalWrite(GRNLED_PIN, LOW);
}

void loop() {
  // wait a few seconds between measurements.
  delay(2000);

  // read humidity
  float humi = dht11.readHumidity();
  // read temperature as Celsius
  float tempC = dht11.readTemperature();
  // read temperature as Fahrenheit
  float tempF = dht11.readTemperature(true);

  // check if any reads failed
  if (isnan(humi) || isnan(tempC) || isnan(tempF)) {
    Serial.println("Failed to read from DHT11 sensor!");
  } else {
    Serial.print("\nDHT11# Humidity: ");
    Serial.print(humi);
    Serial.print("%");

    Serial.print("  |  ");

    Serial.print("Temperature: ");
    Serial.print(tempC);
    Serial.print("°C ~ ");
    Serial.print(tempF);
    Serial.println("°F");
  }

    // Machine-readable metric line for external logging tools (CSV-friendly).
    // Format: METRIC:millis(),tempC,tempF,humi
    // Example: METRIC:123456,25.3,77.5,53.2
    Serial.print("METRIC:");
    Serial.print(millis());
    Serial.print(",");
    Serial.print(tempC);
    Serial.print(",");
    Serial.print(tempF);
    Serial.print(",");
    Serial.println(humi);

  // led will turn on when a certain temp reaches
  if (tempC >= 30) {
    Serial.print("\nConsider cooling down the room!");
    digitalWrite(GRNLED_PIN, LOW);
    digitalWrite(REDLED_PIN, HIGH);
  } else {  // green led = good to go
    digitalWrite(REDLED_PIN, LOW);
    digitalWrite(GRNLED_PIN, HIGH);
  }
}
