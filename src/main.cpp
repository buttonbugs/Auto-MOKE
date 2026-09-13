/* ------------ Include Libraries ------------ */
// Arduino
#include <Arduino.h>

// Custom
#include "config.h"
#include "serial_handler.h"
#include "motor_driver.h"

/* ------------ Variables ------------ */
// Motor status
int current_x = 0;
int current_y = 0;
int target_x = 0;
int target_y = 0;

// Timing
int feed_rate = MAX_FEED_RATE;        // (full) steps per second
uint32_t last_motor_half_step_timestamp = 0;

/* ------------ Functions ------------ */
void setup() {
    Serial.begin(BAUD_RATE);
    init_serial_handler(&current_x, &current_y, &target_x, &target_y, &feed_rate);
    init_motor_driver();
    Serial.println("0,0");
}

void loop() {
    // check serial
    check_serial();

    // check joystick


    // update motor
    if (millis() - last_motor_half_step_timestamp >= max(MIN_MS_PER_HALF_STEP, 1000 / (feed_rate * 2))) {
        last_motor_half_step_timestamp = millis();
        motor_stepping(&current_x, &current_y, target_x, target_y);
    }

}