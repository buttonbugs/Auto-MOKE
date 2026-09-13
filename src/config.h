#ifndef CONFIG
#define CONFIG

/* ------------ Direction Configuration ------------ */
// Stepper Motor
#define FLIP_MOTOR_X false
#define FLIP_MOTOR_Y false

// Joystick
#define FLIP_JOYSTICK_X false
#define FLIP_JOYSTICK_Y false
#define SWAP_JOYSTICK_XY false

/* ------------ Serial Configuration ------------ */
#define BAUD_RATE 115200

/* ------------ Pin Configuration ------------ */
// Motor
#define MOTOR_X_PUL 5
#define MOTOR_X_DIR 4
#define MOTOR_Y_PUL 7
#define MOTOR_Y_DIR 6

// Joystick KY-023
#define JOYSTICK_X A0
#define JOYSTICK_Y A2
#define JOYSTICK_SW A4

/* ------------ Stepping Configuration ------------ */
#define MIN_MS_PER_HALF_STEP 1          // Minimum duration in ms (milliseconds) for each half step
#define MAX_FEED_RATE 1000 / (MIN_MS_PER_HALF_STEP * 2)         // Maximum feed rate in (full) steps per second
#define TOTAL_STEP_X 7650
#define DIRECTION_SETUP_TIME_MS 10      // The direction setup time of DQ542MA is 5 ms

/* ------------ Joystick Configuration ------------ */
#define ENABLE_JOYSTICK

// analogRead() returns numbers from 0 to 1023
#define JOYSTICK_DEADZONE 50

#endif