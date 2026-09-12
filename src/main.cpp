/* ------------ Include Libraries ------------ */
// Arduino
#include <Arduino.h>

// Custom
#include "config.h"
#include "serial_handler.h"

/* ------------ Variables ------------ */
// Motor status
int current_x = 0;
int current_y = 0;
int target_x = 0;
int target_y = 0;

// Timing
int feed_rate = 500;
uint32_t last_motor_step_timestamp = 0;

/* ------------ Functions ------------ */
void setup() {
    Serial.begin(BAUD_RATE);
    init_serial_handler(&current_x, &current_y, &target_x, &target_y, &feed_rate);

    // Pin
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
    // check serial
    check_serial();

    // check joystick


    // update motor


}