#ifndef JOYSTICK
#define JOYSTICK

void init_joystick();
void read_joystick(int current_x, int current_y, int* target_x, int* target_y, int* feed_rate);

#endif