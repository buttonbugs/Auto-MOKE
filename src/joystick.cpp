#include <Arduino.h>
#include "config.h"
#include "math_tools.h"

void init_joystick() {

    #ifdef ENABLE_JOYSTICK

        pinMode(JOYSTICK_X, INPUT);
        pinMode(JOYSTICK_Y, INPUT);
        pinMode(JOYSTICK_SW, INPUT_PULLUP);

    #endif

}

float read_joystick_axis(uint8_t pin, bool flip_direction) {
    int raw_data = analogRead(pin);     // 0-1023
    if (abs(raw_data - 512) > JOYSTICK_DEADZONE) {
        float mapped_feed_rate = mapf(raw_data, 0, 1023, -1.0f, 1.0f);
        if (flip_direction) {
            mapped_feed_rate = -mapped_feed_rate;
        }
        return mapped_feed_rate;
    } else {
        return 0.0f;
    }
}

void read_joystick(int current_x, int current_y, int* target_x, int* target_y, int* feed_rate) {

    #ifdef ENABLE_JOYSTICK

        float mapped_feed_rate_x = read_joystick_axis(JOYSTICK_X, FLIP_JOYSTICK_X);
        float mapped_feed_rate_y = read_joystick_axis(JOYSTICK_Y, FLIP_JOYSTICK_Y);

        float mapped_feed_rate = sqrtf(sq(mapped_feed_rate_x) + sq(mapped_feed_rate_y));

        if (mapped_feed_rate > 0.0f) {
            *feed_rate = powf(mapped_feed_rate, 3) * MAX_FEED_RATE;
            if (SWAP_JOYSTICK_XY) {
                *target_x = current_x + sgn(mapped_feed_rate_y);
                *target_y = current_y + sgn(mapped_feed_rate_x);
            } else {
                *target_x = current_x + sgn(mapped_feed_rate_x);
                *target_y = current_y + sgn(mapped_feed_rate_y);
            }
        }

    #endif

}