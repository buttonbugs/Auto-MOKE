/* This code handles the incoming commands sent from the computer and sends messages back to the computer. */

#ifndef SERIAL_HANDLER
#define SERIAL_HANDLER

void init_serial_handler(int* current_x_p, int* current_y_p, int* target_x_p, int* target_y_p, int* feed_rate_p);
void check_serial();

#endif