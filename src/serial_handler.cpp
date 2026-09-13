#include <Arduino.h>
#include "config.h"

// Letter parsing
char incoming_byte = 0;                         // 0-255
char last_letter = 'G';                         // e.g. 'G', 'X', 'Y', 'F', etc.
int last_number = 0;                            // 0-9

// Temporary Parameters
char gcode_primary_command_letter = 'G';        // G92 -> gcode_primary_command_letter = 'G'
int gcode_primary_command = 0;                  // G91 -> primary_command = 91
int gcode_x = 0;
int gcode_y = 0;
int gcode_f = 0;

bool gcode_x_negative = false;
bool gcode_y_negative = false;

bool gcode_x_included = false;
bool gcode_y_included = false;
bool gcode_f_included = false;

// Inherited Settings
bool absolute_mode = true;
int inherited_rapid_feed_rate = MAX_FEED_RATE;
int inherited_slow_feed_rate = 100;

// Pointers
int* current_x_p = nullptr;
int* current_y_p = nullptr;
int* target_x_p = nullptr;
int* target_y_p = nullptr;
int* feed_rate_p = nullptr;

void init_serial_handler(int* current_x, int* current_y, int* target_x, int* target_y, int* feed_rate) {
    current_x_p = current_x;
    current_y_p = current_y;
    target_x_p = target_x;
    target_y_p = target_y;
    feed_rate_p = feed_rate;
}

void apply_motor_status() {
    // Modify the value of the varibles in main.cpp
    if (absolute_mode) {
        if (gcode_x_included) {
            *target_x_p = gcode_x;
        }
        if (gcode_y_included) {
            *target_y_p = gcode_y;
        }
    } else {
        if (gcode_x_included) {
            *target_x_p = (*current_x_p) + gcode_x;
        }
        if (gcode_y_included) {
            *target_y_p = (*current_y_p) + gcode_y;
        }
    }
}

void apply_gcode() {
    // Check negative sign
    if (gcode_x_negative) {
        gcode_x *= -1;
    }
    if (gcode_y_negative) {
        gcode_y *= -1;
    }

    switch (gcode_primary_command_letter) {
        case 'G':
            switch (gcode_primary_command) {
                case 0:
                    // Rapid move

                    // Handle feed rates
                    if (gcode_f_included) {
                        inherited_rapid_feed_rate = gcode_f;
                    }
                    *feed_rate_p = inherited_rapid_feed_rate;

                    apply_motor_status();
                    break;

                case 1:
                    // Slow move

                    if (gcode_f_included) {
                        inherited_slow_feed_rate = gcode_f;
                    }
                    *feed_rate_p = inherited_slow_feed_rate;

                    apply_motor_status();
                    break;

                case 90:
                    // Absolute mode
                    absolute_mode = true;
                    break;

                case 91:
                    // Relative mode
                    absolute_mode = false;
                    break;

                case 92:
                    // Set current position as a new coordinate.
                    *current_x_p = gcode_x;
                    *target_x_p = gcode_x;
                    *current_y_p = gcode_y;
                    *target_y_p = gcode_y;

                    // Send coordinate
                    Serial.print(*current_x_p);
                    Serial.print(",");
                    Serial.println(*current_y_p);
                    break;

                default:
                    break;
            }
            break;

        case 'M':
            /* code */
            break;

        default:
            break;
    }
}

void reset_temporary_variables() {

    incoming_byte = 0;
    last_letter = '\n';
    last_number = 0;

    gcode_primary_command_letter = 'G';
    gcode_primary_command = 0;
    gcode_x = 0;
    gcode_y = 0;
    gcode_f = 0;

    gcode_x_negative = false;
    gcode_y_negative = false;

    gcode_x_included = false;
    gcode_y_included = false;
    gcode_f_included = false;

}

void check_serial() {
    if (Serial.available() > 0) {
        incoming_byte = Serial.read();

        // Transform lower case to upper case
        if (incoming_byte >= 'a' && incoming_byte <= 'z') {
            incoming_byte += 'A' - 'a';
        }

        if (incoming_byte == '\n') {
            apply_gcode();
            reset_temporary_variables();

        } else if (incoming_byte >= 'A' && incoming_byte <= 'Z') {
            last_letter = incoming_byte;
            if (last_letter == 'G' || last_letter == 'M') {
                gcode_primary_command_letter = last_letter;
            }

        } else if (incoming_byte == '-') {
            switch (last_letter) {
                case 'X':
                    gcode_x_negative = true;
                    break;

                case 'Y':
                    gcode_y_negative = true;
                    break;

                default:
                    break;
            }

        } else if (incoming_byte >= '0' && incoming_byte <= '9') {
            // Convert charater to number
            last_number = incoming_byte - '0';

            switch (last_letter) {
                case 'G':
                    gcode_primary_command = gcode_primary_command * 10 + last_number;
                    break;

                case 'X':
                    gcode_x = gcode_x * 10 + last_number;
                    gcode_x_included = true;
                    break;

                case 'Y':
                    gcode_y = gcode_y * 10 + last_number;
                    gcode_y_included = true;
                    break;

                case 'F':
                    gcode_f = gcode_f * 10 + last_number;
                    gcode_f_included = true;
                    break;

                default:
                    break;
            }
            
        }
    }
}