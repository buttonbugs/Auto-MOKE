#include <Arduino.h>
#include "config.h"

void setup() {
    pinMode(MOTOR_X_PUL, OUTPUT);
    pinMode(MOTOR_X_DIR, OUTPUT);
    digitalWrite(MOTOR_X_DIR, LOW);
    for (int i = 0; i < 1000; i++) {
        digitalWrite(MOTOR_X_PUL, HIGH);
        delay(1);
        digitalWrite(MOTOR_X_PUL, LOW);
        delay(1);
    }
    // digitalWrite(MOTOR_X_DIR, !digitalRead(MOTOR_X_DIR));
}

void loop() {
}
// 4000+3000+600+50