#include <Arduino.h>
#include "config.h"

bool motor_direction_x = true;
bool motor_direction_y = true;
bool print_coordinate = false;

void init_motor_driver() {

    pinMode(MOTOR_X_PUL, OUTPUT);
    pinMode(MOTOR_X_DIR, OUTPUT);

    pinMode(MOTOR_Y_PUL, OUTPUT);
    pinMode(MOTOR_Y_DIR, OUTPUT);

    digitalWrite(MOTOR_X_DIR, HIGH);
    digitalWrite(MOTOR_Y_DIR, HIGH);

}

void motor_stepping(int* current_x, int* current_y, int target_x, int target_y) {

    // x direction
    if (digitalRead(MOTOR_X_PUL)) {
        digitalWrite(MOTOR_X_PUL, LOW);
    } else {
        if (target_x != *current_x) {
            bool new_motor_direction_x = (target_x >= *current_x) == !FLIP_MOTOR_X;
            if (new_motor_direction_x != motor_direction_x) {
                digitalWrite(MOTOR_X_DIR, new_motor_direction_x);
                motor_direction_x = new_motor_direction_x;
                delayMicroseconds(DIRECTION_SETUP_TIME_MS);
            }
            digitalWrite(MOTOR_X_PUL, HIGH);
            if (target_x > *current_x) {
                (*current_x)++;
            } else {
                (*current_x)--;
            }
            print_coordinate = true;
        }
    }

    // y direction
    if (digitalRead(MOTOR_Y_PUL)) {
        digitalWrite(MOTOR_Y_PUL, LOW);
    } else {
        if (target_y != *current_y) {
            bool new_motor_direction_y = (target_y >= *current_y) == !FLIP_MOTOR_Y;
            if (new_motor_direction_y != motor_direction_y) {
                digitalWrite(MOTOR_Y_DIR, new_motor_direction_y);
                motor_direction_y = new_motor_direction_y;
                delayMicroseconds(DIRECTION_SETUP_TIME_MS);
            }
            digitalWrite(MOTOR_Y_PUL, HIGH);
            if (target_y > *current_y) {
                (*current_y)++;
            } else {
                (*current_y)--;
            }
            print_coordinate = true;
        }
    }

    // Print coordinate
    if (print_coordinate) {
        print_coordinate = false;
        Serial.print(*current_x);
        Serial.print(",");
        Serial.println(*current_y);
    }
}