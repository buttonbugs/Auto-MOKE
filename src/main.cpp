#include <Arduino.h>
#include "config.h"

void setup() {
    pinMode(MOTOR_X_PUL, OUTPUT);
    pinMode(MOTOR_X_DIR, OUTPUT);
    digitalWrite(MOTOR_X_DIR, LOW);
}

void loop() {
    for (int i = 0; i < 4000; i++) {
      digitalWrite(MOTOR_X_PUL, HIGH);
      delay(1);
      digitalWrite(MOTOR_X_PUL, LOW);
      delay(1);
    }
    digitalWrite(MOTOR_X_DIR, !digitalRead(MOTOR_X_DIR));
}