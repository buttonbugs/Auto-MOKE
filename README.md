# Magneto-Optic Kerr Effect (MOKE) System Automation

## Hardware

- **Microcontroller:** Arduino UNO R3
- **Motor Driver:** DQ542MA
- **Joystick:** [KY-023](https://www.amazon.com/dp/B0DH2G1PVP)

### Pin Configuration

| Module Name       | Module Pin    | Arduino Pin   |
| -                 | -             | -             |
| DQ542MA (x-axis)  | PUL+          | 2             |
| DQ542MA (x-axis)  | PUL-          | GND           |
| DQ542MA (x-axis)  | DIR+          | 3             |
| DQ542MA (x-axis)  | DIR-          | GND           |
| DQ542MA (y-axis)  | PUL+          | 4             |
| DQ542MA (y-axis)  | PUL-          | GND           |
| DQ542MA (y-axis)  | DIR+          | 5             |
| DQ542MA (y-axis)  | DIR-          | GND           |
| KY-023            | GND           | GND           |
| KY-023            | 5V            | 5V            |
| KY-023            | VRx           | A0            |
| KY-023            | VRy           | A1            |
| KY-023            | SW            | 6             |

### Motor Driver Switch Configuration

- **SW1: OFF**
- SW2: ON
- SW3: ON
- **SW4: OFF**
- **SW5: OFF**
- SW6: ON
- SW7: ON
- SW8: ON

## Communication Protocol

The communication between the Arduino UNO and the computer is through serial. It is a text-based communication (ASCII) with a baud rate is `115200`. The messages sent from the computer to the Arduino UNO use standard **g-code** syntax, while the messages sent from the Arduino UNO to the computer use `x,y` format (no space). Each mesage ends with a new line (`\n`).

### G-Code Table

| Code  | Description                                   | Code_Example              |
| -     | -                                             | -                         |
| G0    | Rapid move                                    | G0 X-10 Y5 F1000          |
| G1    | Slow move                                     | G1 X20 Y2 F200            |
| G92   | Set current position as a new coordinate.     | G92 X0 Y0 Z0              |

### Units

| Quantity      | Example       | Unit              | Data Type |
| -             | -             | -                 | -         |
| Coordinates   | X-10 Y5       | steps             | `int32_t` |
| Feed rates    | F1000         | steps per second  | `uint32_t`|