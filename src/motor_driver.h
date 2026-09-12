#ifndef MOTOR_DRIVER
#define MOTOR_DRIVER

void init_motor_driver();
void motor_stepping(int* current_x, int* current_y, int target_x, int target_y);

#endif