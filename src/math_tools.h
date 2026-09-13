#ifndef MATH_TOOLS
#define MATH_TOOLS

#define sgn(x) ((x) < 0 ? -1 : ((x) > 0 ? 1 : 0))

float mapf(float x, float in_min, float in_max, float out_min, float out_max) {
    return (x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min;
}

#endif