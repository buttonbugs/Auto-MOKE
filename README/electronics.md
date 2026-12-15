# Electronics

- **Microcontroller:** Arduino UNO R3
- **Motor Driver:** DQ542MA
- **Joystick:** [KY-023](https://www.amazon.com/dp/B0DH2G1PVP)

## Electrical Wiring Diagram

The electrical wiring diagram illustrates the connections between the Arduino UNO R3, DQ542MA motor drivers, stepper motors, and motor power supply.

## Pin Configuration

The Arduino pinout documentation specifies the connections between the Arduino and the two motor drivers.

| Module Name       | Module Pin    | Arduino Pin   |
| -                 | -             | -             |
| DQ542MA (x-axis)  | PUL+          | 5             |
| DQ542MA (x-axis)  | PUL-          | GND           |
| DQ542MA (x-axis)  | DIR+          | 4             |
| DQ542MA (x-axis)  | DIR-          | GND           |
| DQ542MA (y-axis)  | PUL+          | 7             |
| DQ542MA (y-axis)  | PUL-          | GND           |
| DQ542MA (y-axis)  | DIR+          | 6             |
| DQ542MA (y-axis)  | DIR-          | GND           |
| KY-023            | GND           | GND           |
| KY-023            | 5V            | 5V            |
| KY-023            | VRx           | A0            |
| KY-023            | VRy           | A2            |
| KY-023            | SW            | A4            |

## DQ542MA Driver Configuration

The driver configuration documentation describes the DIP-switch settings used in the implemented system, including the configured motor current and microstep resolution.

- **SW1: OFF**
- SW2: ON
- SW3: ON
- **SW4: OFF**
- **SW5: OFF**
- SW6: ON
- SW7: ON
- SW8: ON

**Note:** Driver wiring and DIP-switch configurations should be checked against the actual motor and driver specifications. Disconnect power before modifying electrical connections or DIP-switch settings.