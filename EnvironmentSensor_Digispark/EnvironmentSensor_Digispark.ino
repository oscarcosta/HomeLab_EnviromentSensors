#include <dht.h>
#include <DigiUSB.h>

#define DHT22_PIN 0
#define LED_PIN 1

dht DHT;

void setup() {
  pinMode(LED_PIN, OUTPUT);

  // Init DigiUSB
  DigiUSB.begin();
}

void loop() {
  // Read DHT
  int chk = DHT.read22(DHT22_PIN);
  unsigned long timestamp = millis() / 1000;

  if (chk == DHTLIB_OK) {
    // OK led signal - 1 flash
    blinkLed(false);

    // Write data
    writeToUSB(timestamp, (int)(DHT.temperature * 100), (int)(DHT.humidity * 100), 0);
  } else {
    // ERROR led signal - 2 flashes
    blinkLed(true);
    
    // Write error
    writeToUSB(timestamp, 0, 0, chk);
  }

  DigiUSB.delay(5000);
}

void writeToUSB(unsigned long timestamp, int temp, int hum, int code) {
  DigiUSB.print(timestamp);
  DigiUSB.print(';');
  DigiUSB.print(temp);
  DigiUSB.print(';');
  DigiUSB.print(hum);
  DigiUSB.print(';');
  DigiUSB.println(code);
}

void blinkLed(bool error) {
  digitalWrite(LED_PIN, HIGH);
  DigiUSB.delay(50);
  digitalWrite(LED_PIN, LOW);
  if (error) {
    DigiUSB.delay(100);
    digitalWrite(LED_PIN, HIGH);
    DigiUSB.delay(50);
    digitalWrite(LED_PIN, LOW);
  }
}
